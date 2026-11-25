"""WP14 multiview ranking, restricted to Train candidates and target-free queries."""
from dataclasses import dataclass
from collections.abc import Mapping

import numpy as np
from scipy.stats import rankdata
import torch

L,H=720,96
SPANS=(24,96,288)
PERIODS=(1,2,4)
K_VALUES=(1,5,10,20)
TARGETS=('Wind','PV','Load')
GROUPS={'D0':('shared_power',),'D1':('power',),'D2':('power','calendar'),
        'D3':('power','weather_history'),'D4':('power','weather_future'),
        'D5':('power','weather_history','weather_future'),
        'D6':('power','weather_history','weather_future','calendar'),
        'D7':('power','weather_history','weather_future','calendar','cold_state')}
# Each direction pair is one field in the fusion.
WEATHER_MAP=((('ground_wind',(4,)),('wind_direction',(5,6)),('temperature',(0,))),
             (('diffuse_radiation',(7,)),('temperature',(0,))),
             (('temperature',(0,)),('humidity',(1,))))

def scaled(a):
    s=a.std(axis=0)
    return a.mean(axis=0),np.where(s>0,s,1.)

def summarize_window(v):
    return np.column_stack((v.mean(1),v.min(1),v[:,0]-v[:,-1],
        np.maximum(-v,0).mean(1),v[:,-1]-v.min(1)))

def rolling(a,n):
    return np.lib.stride_tricks.sliding_window_view(a,n)

def states(temp,starts,threshold):
    cols=[summarize_window(rolling(temp,k)[starts+L-k]-threshold) for k in SPANS]
    cols.append(summarize_window(rolling(temp,H)[starts+L]-threshold))
    return np.column_stack(cols)

def features(tensor,g):
    x=tensor.reshape(tensor.shape[0],-1,g,tensor.shape[-1]).mean(2)
    x=(x-x[:,-1:]).repeat_interleave(g,dim=1).flatten(start_dim=1)
    return torch.nn.functional.normalize(x-x.mean(1,keepdim=True),dim=1)

@dataclass(frozen=True)
class Query:
    start:int
    power_history:np.ndarray
    weather_history:np.ndarray|None
    weather_future_oracle:np.ndarray|None
    calendar_future:np.ndarray|None

@dataclass(frozen=True)
class Ranking:
    key_ids:np.ndarray
    value_ids:np.ndarray
    score:np.ndarray
    component:Mapping[str,np.ndarray]
    def weights(self,k):
        rank=self.score[:k]
        z=np.exp((rank-rank.max())/.1)
        return z/z.sum()

class Bank:
    def __init__(self,power,weather,calendar,*,device='cpu',mask=None):
        if power.ndim!=2 or power.shape[1]!=3 or len(power)<L+H:
            raise ValueError('Train power requires [N,3] and complete H96 windows')
        for a in (power,weather,calendar):
            if a is not None and (len(a)!=len(power) or not np.isfinite(a).all()):
                raise ValueError('Train metadata/time axes or finiteness differs')
        self.power=power.copy()
        self.weather=None if weather is None else weather.copy()
        self.calendar=None if calendar is None else calendar.copy()
        self.ids=np.arange(len(power)-L-H+1)
        self.pmean,self.pscale=scaled(power)
        self.mask=mask
        self.device=device
        self.ps=(power-self.pmean)/self.pscale
        self.p_tensor=torch.as_tensor(self.ps,dtype=torch.float32,device=device)
        with torch.no_grad():
            p=self.p_tensor.unfold(0,L,1).transpose(1,2)[:len(self.ids)]
            self.powers={g:torch.empty((len(self.ids),L*3),device=device) for g in PERIODS}
            self.targets=torch.empty((3,len(self.ids),L),device=device)
            for ix in range(0,len(self.ids),512):
                sel=slice(ix,ix+512)
                for g in PERIODS:self.powers[g][sel]=features(p[sel],g)
                for c in range(3):self.targets[c,sel]=features(p[sel,:,c:c+1],1)
        self.cold=None
        if weather is not None:
            self.wmean,self.wscale=scaled(weather)
            # The encoded direction pair shares one physical scale.
            self.wmean[5:7]=0
            self.wscale[5:7]=1
            self.ws=(weather-self.wmean)/self.wscale
            self.threshold=float(np.quantile(weather[:,0],.10))
            self.cold=states(weather[:,0],self.ids,self.threshold)
            self.cmean,self.cscale=scaled(self.cold)
            self.cold=(self.cold-self.cmean)/self.cscale

    def joint(self,ids):
        return self.power[np.asarray(ids)[:,None]+L+np.arange(H)]

    def metadata(self,ids):
        offsets=np.asarray(ids)[:,None]+L+np.arange(H)
        return (None if self.weather is None else self.weather[offsets],
                None if self.calendar is None else self.calendar[offsets])

    def legal(self,start,train=False):
        if train:
            if self.mask is None or not 0<=start<len(self.ids):
                raise ValueError('Train queries need the accepted WP11 mask')
            return ~self.mask(torch.tensor([start]),len(self.ids))[0].numpy()
        if start<len(self.ids):raise ValueError('Validation query does not precede a held-out target')
        return self.ids+L+H-1 < start+L-1

    @torch.no_grad()
    def components(self,q):
        if q.power_history.shape!=(L,3) or not np.isfinite(q.power_history).all():
            raise ValueError('Query power must contain only finite historical input')
        device=self.device
        x=(q.power_history-self.pmean)/self.pscale
        qp=torch.as_tensor(x[None],dtype=torch.float32,device=device)
        comps={}
        for g in PERIODS:
            comps[f'shared_power_p{g}']=(self.powers[g]@features(qp,g)[0]).cpu().numpy()
        for c in range(3):
            comps[f'power_{c}']=(self.targets[c]@features(qp[:,:,c:c+1],1)[0]).cpu().numpy()
        if self.calendar is not None and q.calendar_future is not None:
            comps['calendar']=self.window_score(self.calendar,q.calendar_future,self.ids+L)[0]
        if self.weather is not None:
            for role,window in [('weather_history',q.weather_history),('weather_future',q.weather_future_oracle)]:
                if window is None:continue
                expected=L if role=='weather_history' else H
                if window.shape!=(expected,8) or not np.isfinite(window).all():
                    raise ValueError(f'{role} shape or finiteness differs')
                xw=(window-self.wmean)/self.wscale
                spans=SPANS if role=='weather_history' else (H,)
                vals=[]
                for n in spans:
                    offset=self.ids+(L-n if role=='weather_history' else L)
                    _,column=self.window_score(self.ws,xw[-n:],offset)
                    vals.append(column)
                    for field,inds in {f:s for fieldmap in WEATHER_MAP for f,s in fieldmap}.items():
                        comps[f'{role}_{field}_{n}']=column[:,inds].mean(1)
                average=np.mean(vals,axis=0)
                for c,fieldmap in enumerate(WEATHER_MAP):
                    comps[f'{role}_{c}']=np.column_stack([average[:,ix].mean(1) for _,ix in fieldmap]).mean(1)
            if q.weather_history is not None and q.weather_future_oracle is not None:
                continuous=np.r_[q.weather_history[:,0],q.weather_future_oracle[:,0]]
                target=(states(continuous,np.array([0]),self.threshold)[0]-self.cmean)/self.cscale
                comps['cold_state']=-np.mean((self.cold-target)**2,axis=1)
        return comps

    @staticmethod
    def window_score(series,query,offset):
        size=len(query)
        if query.ndim!=2 or query.shape[1]!=series.shape[1] or not np.isfinite(query).all():
            raise ValueError('Window metadata axes differ')
        scores=[]
        for a,b in zip(series.T,query.T):
            sq=np.r_[0.,np.cumsum(a*a)]
            corr=np.correlate(a,b,'valid')[offset]
            d=(sq[offset+size]-sq[offset]+np.dot(b,b)-2*corr)/size
            scores.append(-np.maximum(0.,d))
        matrix=np.stack(scores,1)
        return matrix.mean(1),matrix

def resolve_components(comps,group,c):
    keys=GROUPS.get(group,(group,))
    if group=='D0':keys=('shared_power_p1',)
    return {name:comps[name if name in comps else f'{name}_{c}'] for name in keys}

def ranking(bank,q,group,c,*,train=False,shared=False,components=None):
    comps=bank.components(q) if components is None else components
    if shared and group!='D0':
        comps=dict(comps)
        comps['power']=comps['shared_power_p1']
        for view in ('weather_future','weather_history'):
            if f'{view}_0' in comps:
                comps[view]=np.mean([comps[f'{view}_{j}'] for j in range(3)],axis=0)
    available=np.flatnonzero(bank.legal(q.start,train))
    if len(available)<max(K_VALUES):raise ValueError('Too few legal cases')
    parts=resolve_components(comps,group,c)
    columns={name:val[available] for name,val in parts.items()}
    if len(columns)==1:
        name,raw=next(iter(columns.items()))
        score=raw if group in ('D0','D1','shared_power_p2','shared_power_p4') else rankdata(raw)/len(raw)
    else:
        score=np.mean([rankdata(x)/len(x) for x in columns.values()],axis=0)
    order=np.lexsort((available,-score))[:max(K_VALUES)]
    selected=available[order]
    return Ranking(selected,selected,score[order],{name:arr[order] for name,arr in columns.items()})

def controls(bank,q,base,seed):
    allowed=np.flatnonzero(bank.legal(q.start))
    rng=np.random.default_rng(seed)
    ids=rng.choice(allowed,size=max(K_VALUES),replace=False)
    random=Ranking(ids,ids,np.zeros(len(ids)),{})
    idx=np.searchsorted(allowed,base.key_ids)
    shifted=allowed[(idx+len(allowed)//2)%len(allowed)]
    return {'NC1':random,'NC2':Ranking(base.key_ids,shifted,base.score,base.component)}

