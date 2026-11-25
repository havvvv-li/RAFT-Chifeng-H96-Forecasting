"""Lightweight WP14 target heads with an explicit off-model retrieval interface."""
from dataclasses import dataclass
from pathlib import Path
import sys
import tempfile
import numpy as np
import torch
from torch import nn

from retrieval import L,H,SPANS,TARGETS,Query,ranking,K_VALUES,GROUPS
from assets import PROJECT

def exact_mask():
    source=PROJECT/'WP11_20261123'
    sys.path.insert(0,str(source))
    try:
        from wp11_runner import official_mask
    finally:
        sys.path.remove(str(source))
    return official_mask

@dataclass(frozen=True)
class Config:
    group:str
    k:int
    shared:bool=False
    oracle:bool=True
    historical_weather:bool=True
    calendar:bool=True
    cold_state:bool=False
    capacity:int=32
    target_version:str='Phys-v1'
    target_groups:tuple[str,str,str]|None=None
    @property
    def groups(self):
        return self.target_groups or (self.group,)*3
    def __post_init__(self):
        if self.group not in GROUPS or self.k not in K_VALUES or self.capacity<=0 or self.target_version!='Phys-v1':
            raise ValueError('Unsupported engineering configuration')
        if self.target_groups is not None and (len(self.target_groups)!=3
            or self.shared or any(g not in GROUPS for g in self.target_groups)):
            raise ValueError('Target views need one registered group per independent head')
        required=set().union(*(GROUPS[g] for g in self.groups))
        for name,on in [('weather_history',self.historical_weather),('weather_future',self.oracle),
                        ('calendar',self.calendar),('cold_state',self.cold_state)]:
            if name in required and not on:raise ValueError(f'{name} is required for {self.group}')
        if self.cold_state and not (self.historical_weather and self.oracle):
            raise ValueError('Cold-state context requires both temperatures')

class WindowDataset(torch.utils.data.Dataset):
    """Compatible raw stride-1 identity; supervision deliberately comes separately from Query."""
    def __init__(self,power,weather,calendar,train_rows):
        if not L+H<=train_rows<=len(power) or power.shape[1:]!=(3,):
            raise ValueError('Power interval/shape invalid')
        if any(a is not None and len(a)!=len(power) for a in (weather,calendar)):
            raise ValueError('Metadata axes differ')
        self.power,self.weather,self.calendar=power,weather,calendar
        self.train_rows=train_rows

    def __len__(self):return self.train_rows-L-H+1

    def query(self,i):
        if i<0 or i+L+H>len(self.power):raise IndexError(i)
        edge=i+L
        return Query(i,self.power[i:edge],None if self.weather is None else self.weather[i:edge],
            None if self.weather is None else self.weather[edge:edge+H],
            None if self.calendar is None else self.calendar[edge:edge+H])

    def __getitem__(self,i):
        if i>=len(self):raise IndexError(i)
        return self.query(i),self.power[i+L:i+L+H]

def gather(bank,queries,cfg,*,train):
    normalized=[]
    weights=[]
    audits=[]
    for q in queries:
        comps=bank.components(q)
        ratings=[ranking(bank,q,g,c,train=train,shared=cfg.shared,components=comps) for c,g in enumerate(cfg.groups)]
        normalized.append([(bank.joint(r.value_ids[:cfg.k])-bank.pmean)/bank.pscale for r in ratings])
        weights.append([r.weights(cfg.k) for r in ratings])
        audits.append([dict(target=t,group=g,key_ids=r.key_ids[:cfg.k].tolist(),
                            value_ids=r.value_ids[:cfg.k].tolist(),fused_scores=r.score[:cfg.k].tolist(),
                            components={name:s[:cfg.k].tolist() for name,s in r.component.items()},
                            weights=r.weights(cfg.k).tolist()) for t,g,r in zip(TARGETS,cfg.groups,ratings)])
    return np.asarray(normalized,dtype=np.float32),np.asarray(weights,dtype=np.float32),audits

class RAFTWeather(nn.Module):
    def __init__(self,cfg):
        super().__init__()
        self.cfg=cfg
        context=3+3*3+int(cfg.historical_weather)*8*4+int(cfg.cold_state)*20
        known=int(cfg.oracle)*8+int(cfg.calendar)*13
        self.context=nn.Sequential(nn.Linear(context,cfg.capacity),nn.GELU())
        self.local=nn.ModuleList([nn.Sequential(nn.Linear(cfg.capacity+known,cfg.capacity),
                              nn.GELU(),nn.Linear(cfg.capacity,1)) for _ in TARGETS])
        self.heads=nn.ModuleList([nn.Linear(cfg.capacity+known+3+1,1) for _ in TARGETS])

    def forward(self,p_hist,*,w_hist=None,w_oracle=None,calendar=None,cold_state=None,value,weight):
        b=len(p_hist)
        cfg=self.cfg
        if (p_hist.shape!=(b,L,3) or value.shape!=(b,3,cfg.k,H,3)
            or weight.shape!=(b,3,cfg.k)):
            raise ValueError('Expected historical power and aligned joint Value shapes')
        if torch.any(weight<0) or not torch.allclose(weight.sum(-1),torch.ones_like(weight[...,0])):
            raise ValueError('Expected normalized nonnegative Top-K weight')
        def add(dst,x,need,shape):
            if need:
                if x is None or x.shape!=shape:raise ValueError(f'Missing enabled input {shape}')
                dst.append(x)
        history=[p_hist[:,-1],*[p_hist[:,-i:].mean(1) for i in SPANS]]
        if cfg.historical_weather:
            original=[]
            add(original,w_hist,True,(b,L,8))
            history.extend([w_hist[:,-1],*[w_hist[:,-i:].mean(1) for i in SPANS]])
        add(history,cold_state,cfg.cold_state,(b,20))
        future=[self.context(torch.cat(history,dim=-1))[:,None,:].expand(-1,H,-1)]
        add(future,w_oracle,cfg.oracle,(b,H,8))
        add(future,calendar,cfg.calendar,(b,H,13))
        context=torch.cat(future,dim=-1)
        joint=torch.einsum('btk,btkhc->bthc',weight,value)
        base=[h(context) for h in self.local]
        output=[head(torch.cat((context,joint[:,c],base[c]),dim=-1)) for c,head in enumerate(self.heads)]
        return dict(estimate=torch.cat(output,dim=-1),context_only=torch.cat(base,dim=-1),joint_reference=joint)

class Checkpoints:
    def __init__(self,directory,identity):
        self.path=Path(directory)
        self.identity=identity
        self.best={'O':float('inf'),'C':float('inf')}
    def observe(self,epoch,model,scores):
        if set(scores)!=set(self.best) or not all(np.isfinite(v) and v>=0 for v in scores.values()):
            raise ValueError('O/C each require their own finite criterion')
        self.path.mkdir(parents=True,exist_ok=True)
        for slot,x in scores.items():
            if x>=self.best[slot]:continue
            with tempfile.NamedTemporaryFile(dir=self.path,delete=False) as f:
                tmp=Path(f.name)
            try:
                torch.save(dict(binding=self.identity,epoch=int(epoch),score=float(x),
                             slot=slot,state=model.state_dict()),tmp)
                tmp.replace(self.path/f'{slot}.pt')
            finally:
                tmp.unlink(missing_ok=True)
            self.best[slot]=x
    def restore(self,slot,model):
        if slot not in self.best:raise ValueError('Only O/C slots defined')
        z=torch.load(self.path/f'{slot}.pt',weights_only=True,map_location='cpu')
        if z['binding']!=self.identity or z['slot']!=slot:raise ValueError('Checkpoint identity differs')
        model.load_state_dict(z['state'])
        self.best[slot]=z['score']
        return z['epoch']

@torch.no_grad()
def cross_evaluate(checkpoints,model,domains):
    if set(domains)!= {'Ordinary Val','Cold-Val'}:raise PermissionError('Only both development domains allowed')
    model.eval()
    out=[]
    for slot in ('O','C'):
        epoch=checkpoints.restore(slot,model)
        for domain,(p,features,y) in domains.items():
            residual=model(p,**features)['estimate']-y
            per_target=residual.square().mean((0,1)).sqrt()
            out.append(dict(slot=slot,epoch=epoch,domain=domain,rmse=per_target.detach().cpu().tolist(),
                mae=residual.abs().mean((0,1)).detach().cpu().tolist()))
    return out

def supervised_loss(output,y):
    estimate=output['estimate']
    if estimate.shape!=y.shape or not torch.isfinite(y).all():raise ValueError('Invalid target')
    return (estimate-y).square().mean()

