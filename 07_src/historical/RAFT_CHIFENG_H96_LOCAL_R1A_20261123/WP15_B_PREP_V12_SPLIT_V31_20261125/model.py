"""WP15-B single-factor alternatives on the frozen B0 backbone."""
from pathlib import Path
import sys
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
WP14=ROOT/'WP14_FIT_V10_20261124/V1_1/V1_1_1/V1_1_2'
sys.path.insert(0,str(WP14))
from core import Model as B0, H,L
from runner import ready_model

ARMS=('E0','E1','E2','E3','E4')

class LevelDynamic(B0):
    def __init__(self,base,width,dropout):
        super().__init__(width,dropout)
        self.load_state_dict(base.state_dict())
        del self.heads
        self.level=nn.ModuleList(nn.Linear(width,12) for _ in range(3))
        self.dynamic=nn.ModuleList(nn.Conv1d(width,1,1) for _ in range(3))
        for head in self.dynamic:
            nn.init.zeros_(head.weight)
            nn.init.zeros_(head.bias)
    def forward(self,p,w,u,c,*,parts=False):
        origin=p[:,-1:].detach()
        x=self.power((p-origin).transpose(1,2))
        y=self.weather(w.transpose(1,2))
        g=self.global_mix(torch.cat((x[:,:,-1],x.mean(-1),y[:,:,-1],y.mean(-1)),1))
        shared=(g[:,:,None].expand(-1,-1,H),self.oracle(u.transpose(1,2)),self.calendar(c.transpose(1,2)))
        level,dynamic=[],[]
        for t in range(3):
            local=self.local[t](x[:,:,-1])[:,:,None].expand(-1,-1,H)
            hidden=self.decoder[t](torch.cat((*shared,local,p.new_zeros((len(p),3,H))),1))
            knots=self.level[t](hidden.mean(-1)).unsqueeze(1)
            level.append(F.interpolate(knots,size=H,mode='linear',align_corners=True))
            d=self.dynamic[t](hidden)
            dynamic.append(d-d.mean(-1,keepdim=True))
        a=torch.cat(level,1).transpose(1,2)+origin
        b=torch.cat(dynamic,1).transpose(1,2)
        return (a,b) if parts else a+b

def create(arm,seed,config,device):
    model=ready_model(seed,config,device)
    if arm=='E1':
        return LevelDynamic(model,config['width'],config['dropout']).to(device)
    if arm not in ARMS:raise ValueError(arm)
    return model

def forward(model,arm,x):
    return model(*x) if arm=='E1' else model(*x,arm='B0')

def phase_weights(raw,L=L):
    phase=(np.asarray(raw)+L-1)%96
    d=np.abs(phase-95)
    d=np.minimum(d,96-d)
    raw_weight=1+.25*np.exp(-d*d/8.)
    return phase,raw_weight,raw_weight/raw_weight.mean()

def masked_std(x,mask):
    count=mask.sum(1).clamp_min(1)
    mean=(x*mask).sum(1)/count
    v=((x-mean[:,None]).square()*mask).sum(1)/count
    # Exact zero, with a finite derivative at zero variance.
    pos=v>0
    return torch.where(pos,torch.where(pos,v,1.).sqrt(),0.)

def loss(arm,p,y,night,day,phase,ramp_ratio):
    e=p-y
    point=e.square().mean()
    if arm in ('E0','E1'):return point, {'point':point}
    if arm=='E2':
        mask=torch.ones_like(e[:,1:],dtype=torch.bool)
        mask[:,:,1]=~(night[:,1:]&night[:,:-1])
        sq=(e.diff(dim=1)/ramp_ratio).square()
        ramp=((sq*mask).sum((0,1))/mask.sum((0,1)).clamp_min(1)).mean()
        return point+.1*ramp,{'point':point,'ramp':ramp}
    if arm=='E3':
        mask=torch.ones_like(e,dtype=torch.bool)
        mask[:,:,1]=day
        valid=mask.sum(1)>=2
        sq=(masked_std(p,mask)-masked_std(y,mask)).square()
        amp=((sq*valid).sum(0)/valid.sum(0).clamp_min(1)).mean()
        return point+.1*amp,{'point':point,'amplitude':amp}
    if arm!='E4':raise ValueError(arm)
    return (e.square().mean((1,2))*phase).mean(),{'point':point}
