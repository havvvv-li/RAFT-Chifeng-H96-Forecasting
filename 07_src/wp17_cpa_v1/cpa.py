"""Full WP17 D/DS/W architecture; synthetic-only callers during engineering."""
from pathlib import Path
import sys,hashlib
import numpy as np
import torch
from torch import nn
from torch.nn import functional as fn
FROZEN=Path('D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125')
sys.path.insert(0,str(FROZEN))
from model import create as old_create
from core import Temporal

def position(values):
    values=torch.as_tensor(values,dtype=torch.float32)
    frequencies=torch.exp(torch.arange(0,12,2)*(-np.log(10000.)/12))
    angles=values[:,None]*frequencies[None,:]
    return torch.stack((angles.sin(),angles.cos()),-1).flatten(-2)

class ColdEncoder(nn.Module):
    groups=((0,1,2,3),(1,4,5,6),(5,6,7,0))
    def __init__(self,mean,sd):
        super().__init__()
        self.register_buffer('mean',torch.tensor(mean,dtype=torch.float32))
        self.register_buffer('sd',torch.tensor(sd,dtype=torch.float32))
        self.branches=nn.ModuleList(Temporal(4,12,d,True,.05) for d in ((1,2,4,8),(1,2,4,8,16,32),(1,2,4,8,16)))
        self.fuse=nn.Conv1d(36,12,1);self.norm=nn.LayerNorm(12)
    def forward(self,s):
        if s.shape[1:]!=(480,8) or not torch.isfinite(s).all():raise ValueError('Expected finite [B,480,8]')
        s=(s-self.mean)/self.sd
        x=torch.cat([branch(s[:,:,list(group)].transpose(1,2)) for group,branch in zip(self.groups,self.branches)],1)
        return fn.gelu(self.norm(self.fuse(x).transpose(1,2)))[:,-96:]

class Dynamics(nn.Module):
    def __init__(self):
        super().__init__()
        self.patch=(4,16,96)
        self.projections=nn.ModuleList(nn.Linear(24,12) for _ in self.patch)
        self.scale=nn.Parameter(torch.empty(3,12));nn.init.normal_(self.scale,std=.02)
        self.key=nn.Linear(12,12);self.value=nn.Linear(12,12)
        self.query=nn.ModuleList(nn.Linear(12,12) for _ in range(3))
        self.output=nn.ModuleList(nn.Linear(12,12) for _ in range(3))
        self.gate=nn.Parameter(torch.full((3,),.1))
        self.register_buffer('lead',position(torch.arange(96)))
        for i,patch in enumerate(self.patch):
            starts=torch.arange(0,720,patch);length=(720-starts).clamp(max=patch)
            mask=torch.arange(patch)[None,:]<length[:,None]
            self.register_buffer(f'mask{i}',mask)
            self.register_buffer(f'pos{i}',position((starts+(length-1)/2)-719))
    def tokens(self,x,y):
        tokens=[]
        for i,(patch,linear) in enumerate(zip(self.patch,self.projections)):
            mask=getattr(self,f'mask{i}')
            def pool(a):
                padded=fn.pad(a,(0,len(mask)*patch-720)).reshape(len(a),12,len(mask),patch)
                return (padded*mask).sum(-1)/mask.sum(-1)
            v=torch.cat((pool(x),pool(y)),1).transpose(1,2)
            tokens.append(linear(v)+self.scale[i]+getattr(self,f'pos{i}'))
        return torch.cat(tokens,1)
    def attend(self,h,tokens,k,condition=None):
        q=self.query[k](h)+self.lead
        if condition is not None:q=q+condition
        def heads(v):return v.reshape(len(v),-1,3,4).transpose(1,2)
        weights=(heads(q)@heads(self.key(tokens)).transpose(-1,-2)/2).softmax(-1)
        context=(weights@heads(self.value(tokens))).transpose(1,2).reshape(len(h),96,12)
        delta=self.gate[k]*self.output[k](context)
        return h+delta,dict(query=q,attention=weights,context=context,delta=delta)

class CPA(nn.Module):
    def __init__(self,base,arm,seed,mean,sd):
        super().__init__();self.base=base;self.arm=arm
        if arm not in ('D','D+S','W'):raise ValueError(arm)
        if arm!='W':
            # Each independent stream leaves base/shared-D tensors and ambient RNG unchanged.
            with torch.random.fork_rng(devices=list(range(torch.cuda.device_count()))):
                torch.manual_seed(seed+170000);self.dynamic=Dynamics()
        if arm=='D+S':
            with torch.random.fork_rng(devices=list(range(torch.cuda.device_count()))):
                torch.manual_seed(seed+270000);self.cold=ColdEncoder(mean,sd)
                self.zquery=nn.ModuleList(nn.Linear(12,12) for _ in range(3))
                self.qgate=nn.Parameter(torch.full((3,),.1))
                self.film=nn.ModuleList(nn.Linear(12,24) for _ in range(3))
                for layer in self.film:nn.init.zeros_(layer.weight);nn.init.zeros_(layer.bias)
    def forward(self,p,w,u,c,state=None,diagnostics=False,query_mode='normal',film_mode='normal'):
        if self.arm=='W':
            out=self.base(p,w,u,c,arm='B0')
            return (out,{}) if diagnostics else out
        b=len(p);origin=p[:,-1:].detach();base=self.base
        x=base.power((p-origin).transpose(1,2));y=base.weather(w.transpose(1,2))
        g=base.global_mix(torch.cat((x[:,:,-1],x.mean(-1),y[:,:,-1],y.mean(-1)),1))
        future=base.oracle(u.transpose(1,2));known=base.calendar(c.transpose(1,2));tokens=self.dynamic.tokens(x,y)
        Z=self.cold(state) if self.arm=='D+S' else None
        def intervention(z,mode):
            if mode=='normal':return z
            if mode=='zero':return torch.zeros_like(z)
            if mode=='shuffle':return z[:,torch.arange(95,-1,-1,device=z.device)]
            raise ValueError(mode)
        result=[];evidence={'tokens':tokens};
        if Z is not None:evidence['Z']=Z
        for k in range(3):
            local=base.local[k](x[:,:,-1])[:,:,None].expand(-1,-1,96)
            hidden=base.decoder[k](torch.cat((g[:,:,None].expand(-1,-1,96),future,known,local,p.new_zeros((b,3,96))),1)).transpose(1,2)
            cond=self.qgate[k]*self.zquery[k](intervention(Z,query_mode)) if Z is not None else None
            h,ev=self.dynamic.attend(hidden,tokens,k,cond)
            if Z is not None:
                gamma,beta=(.5*self.film[k](intervention(Z,film_mode)).tanh()).chunk(2,-1)
                h=(1+gamma)*h+beta;ev.update(gamma=gamma,beta=beta,q_condition=cond)
            ev.update(base_hidden=hidden,final_hidden=h)
            evidence[str(k)]=ev
            result.append(base.heads[k](h.transpose(1,2)))
        out=torch.cat(result,1).transpose(1,2)+origin
        return (out,evidence) if diagnostics else out

def create(arm,seed,device='cpu',stats=None):
    if stats is None:stats={'state_mean':[0.]*8,'state_sd':[1.]*8}
    base=old_create('E0',seed,{'width':12,'dropout':.05},'cpu')
    return CPA(base,arm,seed,stats['state_mean'],stats['state_sd']).to(device)

def weighted_loss(pred,truth,weights=None):
    if pred.shape!=truth.shape or pred.shape[1:]!=(96,3):raise ValueError('H96 target shape')
    err=(pred-truth).square()
    if weights is not None:
        if weights.shape!=pred.shape[:2] or not torch.isfinite(weights).all() or (weights<=0).any():raise ValueError('Global occurrence weights required')
        err=err*weights[:,:,None]
    if not torch.isfinite(err).all():raise FloatingPointError('Nonfinite loss')
    return err.mean()

def tensor_hashes(model):
    return {k:hashlib.sha256(v.detach().cpu().contiguous().numpy().tobytes()).hexdigest() for k,v in model.state_dict().items()}

