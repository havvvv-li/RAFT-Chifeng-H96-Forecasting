"""Use only the frozen development NPZ and common calendar roles."""
import numpy as np
import torch
from derive import HERE,NPZ,END,N,L,H,GRID,split,dump
from model import phase_weights

DOMS={'Val':slice(None),'Cold-Val':slice(0,5),'Val-Aux':slice(5,7)}
class DevelopmentInput:
    def __init__(self,device='cuda'):
        with np.load(HERE/NPZ,allow_pickle=False) as z:
            self.t,self.p,self.w,self.c,self.day,self.night=[z[k] for k in ('time','power','weather','calendar','day','night')]
        assert np.array_equal(self.t,GRID) and self.p.shape==(END,3) and self.w.shape==(END,8) and self.c.shape==(END,13)
        assert all(np.isfinite(a).all() for a in (self.p,self.w,self.c))
        assert (self.p[:,1]>=0).all() and (self.p[self.night,1]==0).all()
        self.pm,self.ps=self.p[:N].mean(0),self.p[:N].std(0)
        self.wm,self.ws=self.w[:N].mean(0),self.w[:N].std(0)
        self.wm[5:7]=0;self.ws[5:7]=1
        self.rs=np.diff(self.p[:N],axis=0).std(0)
        assert all(np.isfinite(a).all() and (a>0).all() for a in (self.ps,self.ws,self.rs))
        self.train=np.arange(N-L-H+1)
        self.phase,self.raw_weight,self.weights=phase_weights(self.train)
        self.device=device
        self.meta=split()
        first=np.array([i*H for i,x in enumerate(self.meta) if x['val_overall_target']=='True'])
        self.val=first-L;self.idx=first[:,None]+np.arange(H)
        self.dates=self.t[first].astype('datetime64[D]').astype(str)
        assert len(self.train)==32209 and len(first)==7 and (self.phase==95).sum()==336 and len(set(self.phase))==96
        assert first[-1]+96==END and not self.day[self.night].any()
    def tensor(self,x,dtype=torch.float32):
        return torch.as_tensor(x,dtype=dtype,device=self.device)
    def input(self,raw):
        raw=np.asarray(raw)
        if (raw<0).any() or (raw+L+H>END).any():raise PermissionError('Only authorized development indices')
        h=raw[:,None]+np.arange(L); f=raw[:,None]+L+np.arange(H)
        return tuple(self.tensor(x) for x in ((self.p[h]-self.pm)/self.ps,(self.w[h]-self.wm)/self.ws,
                                              (self.w[f]-self.wm)/self.ws,self.c[f]))
    def train_batch(self,pos):
        if (np.asarray(pos)<0).any() or (np.asarray(pos)>=len(self.train)).any():raise PermissionError('Train positions only')
        raw=self.train[pos]; t=raw[:,None]+L+np.arange(H)
        return (self.input(raw),self.tensor((self.p[t]-self.pm)/self.ps),self.tensor(self.night[t],torch.bool),
                self.tensor(self.day[t],torch.bool),self.tensor(self.weights[pos]),self.tensor(self.rs/self.ps))

def export_indexes(d):
    records=[]
    def record(q,role):
        stamp=lambda i:str(GRID[0]+np.timedelta64(int(i)*15,'m'))
        return dict(role=role,raw_start=q,history_start=stamp(q),origin=stamp(q+L-1),
                    target_start=stamp(q+L),target_end=stamp(q+L+H-1),phase=(q+L-1)%96)
    records.extend(record(q,'Train') for q in d.train)
    for i,x in enumerate(d.meta):
        if x['partition'] in ('VAL','FINAL_TEST'):
            role='Val' if x['partition']=='VAL' else 'Sealed geometry'
            records.append(record(i*96-L,role))
            if x['partition']=='VAL':
                records.append(record(i*96-L,'Cold-Val' if x['cold_group']=='Cold-Val' else 'Val-Aux'))
            elif x['cold_group']=='Cold-Test':
                records.append(record(i*96-L,'Cold-Test geometry'))
    dump('WINDOW_INDEX_AUDIT.csv',records)
    fields=['Wind','PV','Load','temperature','humidity','pressure','precipitation','wind_speed','direction_sin','direction_cos','diffuse']
    dump('TRAIN_SCALER_AUDIT.csv',[dict(channel=f,mean=m,sd=s,source_rows=N,ramp_sd=d.rs[i] if i<3 else '',
        ramp_rows=N-1 if i<3 else '') for i,(f,m,s) in enumerate(zip(fields,np.r_[d.pm,d.wm],np.r_[d.ps,d.ws]))])
