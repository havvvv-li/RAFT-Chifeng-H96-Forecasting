"""WP14-FIT controlled temporal architecture and pinned development input contracts."""
from dataclasses import dataclass
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import torch
from torch import nn

HERE=Path(__file__).resolve().parent
PARENT_V11=HERE.parent.parent
ROOT=PARENT_V11.parent.parent
PRE=ROOT/'WP12_PRE_WP14_V121_20261124'
WP11=ROOT/'WP11_RUN_20261123'
sys.path[:0]=[str(PRE),str(ROOT/'WP11_20261123'),str(ROOT)]
from assets import GRID, L, H, N, END, ORDINARY_END, PILOT, PHYS, calendar, solar, digest
from wp11_runner import official_mask
PERIODS=(4,2,1)
K=20
TARGETS=('Wind','PV','Load')
ARMS=('B0','B1','B2')
DILATIONS=(1,2,4,8,16,32,64,128,256)
FUTURE=(1,2,4,8)
DECODE=(1,2,4,8,16,32)

@dataclass
class Development:
    power:np.ndarray
    weather:np.ndarray
    cal:np.ndarray
    times:np.ndarray
    train_rows:int=N
    def __post_init__(self):
        s=len(self.times)
        if self.power.shape!=(s,3) or self.weather.shape!=(s,8) or self.cal.shape!=(s,13):
            raise ValueError('Modal timelines differ')
        if (np.any(np.diff(self.times)!=np.timedelta64(15,'m')) or
            not all(np.isfinite(x).all() for x in (self.power,self.weather,self.cal))):
            raise ValueError('Nonfinite or noncontiguous development tensors')

def _prefix(z,field,total,limit,dtype):
    with z.open(field+'.npy') as f:
        version=np.lib.format.read_magic(f)
        shape,fortran,actual=np.lib.format._read_array_header(f,version)
        if shape!=total or fortran or actual!=np.dtype(dtype):
            raise ValueError(f'Unexpected {field} array')
        length=limit*int(np.prod(shape[1:]))*actual.itemsize
        return np.frombuffer(f.read(length),actual).reshape((limit,*shape[1:]))

def target_freeze():
    import json
    return json.loads((HERE/'PHYS_TARGET_FREEZE.json').read_text(encoding='utf-8'))

def development(scope,*,audit_parent=False):
    if audit_parent:
        if scope!='ordinary-diagnostic':
            raise PermissionError('Parent diagnostic permits Train and Ordinary only')
        identity_path=PARENT_V11/'PHYS_VERSION_BINDING.json'
        filename='PHYS_V1_1_PVDAY0_DEVELOPMENT.npz'
        version='Phys-v1.1-PVday0'
        limit=ORDINARY_END
    else:
        if scope not in ('ordinary-diagnostic','formal-development'):
            raise PermissionError('Development-only asset')
        if target_freeze()['status']!='FROZEN':
            raise PermissionError('PREPARATION_ONLY: PV solar provenance unresolved')
        identity_path=HERE/'PHYS_TARGET_FREEZE.json'
        filename='PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz'
        version='Phys-v1.1-PVnonneg'
        limit=ORDINARY_END if scope=='ordinary-diagnostic' else END
    import json
    identity=json.loads(identity_path.read_text(encoding='utf-8'))
    if identity['version']!=version:
        raise ValueError('Target identity differs')
    path=identity_path.parent/filename
    expected=identity['sha256']
    if path.resolve()!=path:raise PermissionError('Redirected data path')
    payload=path.read_bytes()
    if sha256(payload).hexdigest()!=expected:raise ValueError('Phys-v1 fingerprint differs')
    with ZipFile(BytesIO(payload)) as z:
        grid=_prefix(z,'time',(END,),limit,'datetime64[m]')
        values=_prefix(z,'values',(END,17),limit,'float64')
    if not np.array_equal(grid,GRID[:limit]):raise ValueError('H96 time identity differs')
    weather=values[:,3:11]
    if not np.all(weather.reshape(-1,4,8)==weather[::4,None,:]):
        raise ValueError('Weather is not the frozen hourly repeat')
    return Development(values[:,:3],weather,calendar(limit),grid)

class Residual(nn.Module):
    def __init__(self,channels,dilation,causal,drop):
        super().__init__()
        self.pad=(2*dilation,0) if causal else (dilation,dilation)
        self.dilation=dilation
        self.conv=nn.Conv1d(channels,channels,3,dilation=dilation,groups=channels)
        self.mix=nn.Conv1d(channels,channels,1)
        self.dropout=nn.Dropout(drop)
    def forward(self,x):
        v=self.conv(torch.nn.functional.pad(x,self.pad))
        return x+self.dropout(self.mix(torch.nn.functional.gelu(v)))

class Temporal(nn.Module):
    def __init__(self,width_in,width,dilations,causal=False,drop=.05):
        super().__init__()
        self.project=nn.Conv1d(width_in,width,1)
        self.layers=nn.Sequential(*(Residual(width,d,causal,drop) for d in dilations))
    def forward(self,x):return self.layers(self.project(x))

class RetrievalProjection(nn.Module):
    """WP11 original independent H/P→H maps and sum; target axis remains independent."""
    def __init__(self):
        super().__init__()
        self.periods=PERIODS
        self.scale_logits=nn.Parameter(torch.zeros(len(TARGETS),len(PERIODS)))
        self.projections=nn.ModuleList(nn.Linear(H//p,H) for p in self.periods)
    def scale_weights(self):
        return 3*self.scale_logits.softmax(dim=1)
    def forward(self,offset_values):
        projected=torch.stack([linear(v.transpose(-1,-2)).transpose(-1,-2)
                            for linear,v in zip(self.projections,offset_values)])
        weights=self.scale_weights().T[:,None,:,None,None]
        return (projected*weights).sum(0)

class Model(nn.Module):
    def __init__(self,width=12,drop=.05):
        super().__init__()
        self.power=Temporal(3,width,DILATIONS,True,drop)
        self.weather=Temporal(8,width,DILATIONS,True,drop)
        self.oracle=Temporal(8,width,FUTURE,False,drop)
        self.calendar=Temporal(13,width,(1,2),False,drop)
        self.global_mix=nn.Sequential(nn.Linear(4*width,width),nn.LayerNorm(width),nn.GELU())
        self.local=nn.ModuleList(nn.Linear(width,width) for _ in TARGETS)
        self.decoder=nn.ModuleList(Temporal(4*width+3,width,DECODE,False,drop) for _ in TARGETS)
        self.heads=nn.ModuleList(nn.Conv1d(width,1,1) for _ in TARGETS)
        self.retrieval=RetrievalProjection()
    def forward(self,p,w,u,c,*,arm,scales=None):
        b=len(p)
        if (arm not in ARMS or p.shape!=(b,L,3) or w.shape!=(b,L,8) or
            u.shape!=(b,H,8) or c.shape!=(b,H,13)):
            raise ValueError('WP14-FIT model input axes differ')
        offset=p[:,-1:].detach()
        x=self.power((p-offset).transpose(1,2))
        y=self.weather(w.transpose(1,2))
        g=self.global_mix(torch.cat((x[:,:,-1],x.mean(-1),y[:,:,-1],y.mean(-1)),dim=1))
        global_seq=g[:,:,None].expand(-1,-1,H)
        future=self.oracle(u.transpose(1,2))
        known=self.calendar(c.transpose(1,2))
        if arm=='B0':
            if scales is not None:raise ValueError('B0 has no retrieval')
            joint=p.new_zeros((b,3,H,3))
        else:
            if scales is None or len(scales)!=3 or any(v.shape!=(b,3,H//s,3) for s,v in zip(PERIODS,scales)):
                raise ValueError('Expected independent scales and complete joint Values')
            joint=self.retrieval(scales)
        result=[]
        for t in range(3):
            local=self.local[t](x[:,:,-1])[:,:,None].expand(-1,-1,H)
            features=torch.cat((global_seq,future,known,local,joint[:,t].transpose(1,2)),dim=1)
            result.append(self.heads[t](self.decoder[t](features)))
        return torch.cat(result,dim=1).transpose(1,2)+offset

def macs(width=12):
    """Per example affine/Conv MACs, excluding nonlinearities, norm and rank calculation."""
    def seq(inc,count,length):
        return length*(inc*width+count*(3*width+width*width))
    return dict(power=seq(3,9,L),weather=seq(8,9,L),oracle=seq(8,4,H),
                calendar=seq(13,2,H),global_and_local=7*width**2,
                decoder_and_heads=3*(seq(4*width+3,6,H)+width*H),
                projection=9*sum(H*(H//p) for p in PERIODS))

