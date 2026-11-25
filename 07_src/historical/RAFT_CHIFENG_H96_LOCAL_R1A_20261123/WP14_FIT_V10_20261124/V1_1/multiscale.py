"""Exact WP11 power retrieval and D4 multi-period adaptation. The API has no query label."""
import numpy as np
from retrieval import Bank, WEATHER_MAP, ranking, Query
import torch
from torch.nn.functional import normalize
from core import L,H,K,PERIODS,official_mask
from official_adapter import pinned_class

def train_scale(a):
    mean=a.mean(0)
    std=a.std(0)
    return mean,np.where(std>0,std,1.)

def pool(x,g):
    return x.reshape(*x.shape[:-2],x.shape[-2]//g,g,x.shape[-1]).mean(-2)

class MultiScale:
    def __init__(self,data,device='cuda'):
        self.device=device
        n=data.train_rows
        self.size=n-L-H+1
        self.ps=train_scale(data.power[:n])
        wm,ws=train_scale(data.weather[:n])
        wm[5:7]=0
        ws[5:7]=1
        self.ws=wm,ws
        p=self.tensor((data.power[:n]-self.ps[0])/self.ps[1])
        weather=(data.weather[:n]-wm)/ws
        keys=p.unfold(0,L,1).transpose(1,2)[:self.size]
        values=p[L:].unfold(0,H,1).transpose(1,2)
        self.future_weather=weather
        self.power=[]
        self.target=[]
        self.value=[]
        self.oracle=pinned_class()(seq_len=L,pred_len=H,channels=3,n_period=3,topm=K)
        if tuple(self.oracle.period_num)!=PERIODS:raise ValueError('Pinned RAFT periods changed')
        with torch.no_grad():
            for g in PERIODS:
                shape=(self.size,L*3)
                f=torch.empty(shape,device=device)
                t=torch.empty((2,self.size,L),device=device)
                for i in range(0,self.size,512):
                    ix=slice(i,i+512)
                    block=keys[ix].contiguous()
                    for j,pred in enumerate((f,t[0],t[1])):
                        pred[ix]=self.pearson_features(block if j==0 else block[:,:,j-1:j],g)
                self.power.append(f)
                self.target.append(t)
                value=pool(values,g)
                self.value.append((value-value[:,-1:]).cpu().numpy())
    def tensor(self,x):return torch.tensor(x,dtype=torch.float32,device=self.device)

    @staticmethod
    def pearson_features(x,g):
        x=pool(x,g)
        x=(x-x[...,-1:,:]).repeat_interleave(g,dim=-2).flatten(-2)
        return normalize(x-x.mean(-1,keepdim=True),dim=-1)

    def weather_score(self, query, g):
        # Same Layer A float64 window score and target field grouping.
        # Pool first at the candidate raw phase for P2/P4, per the V10 extension.
        n=H//g
        q=query.reshape(n,g,8).mean(axis=1)
        scores=np.empty((self.size,8))
        for phase in range(g):
            raw=np.arange(phase,self.size,g)
            a=self.future_weather[L+phase:]
            series=a[:len(a)//g*g].reshape(-1,g,8).mean(axis=1)
            _,scores[raw]=Bank.window_score(series,q,np.arange(len(raw)))
        return scores

    def masks(self,ids,training):
        ix=torch.as_tensor(ids,device=self.device)
        if training:
            if (ix<0).any() or (ix>=self.size).any():raise ValueError('Train raw index out of range')
            return ~official_mask(ix,self.size)
        if (ix<self.size).any():raise ValueError('Only held-out validation queries')
        return torch.arange(self.size,device=self.device)[None]+L+H-1 < ix[:,None]+L-1

    @torch.no_grad()
    def retrieve(self,history,future_oracle,ids,*,train):
        if history.shape!=(len(ids),L,3) or future_oracle.shape!=(len(ids),H,8):
            raise ValueError('Query/history/Oracle axis mismatch')
        q=self.tensor((history-self.ps[0])/self.ps[1])
        u=(future_oracle-self.ws[0])/self.ws[1]
        legal=self.masks(ids,train)
        scores=[]
        masks=legal.cpu().numpy()
        for i,g in enumerate(PERIODS):
            # Same shared Power score and ranking pass for B1 and B2 Load.
            shared=self.pearson_features(q,g)@self.power[i].T
            sv,si=shared.masked_fill(~legal,-torch.inf).topk(K,dim=-1)
            sid=si.cpu().numpy()
            sw=(sv/.1).softmax(-1).cpu().numpy()
            ids1=np.repeat(sid[:,None],3,axis=1)
            w1=np.repeat(sw[:,None],3,axis=1)
            ids2,w2=ids1.copy(),w1.copy()
            shaped=[self.pearson_features(q[:,:,t:t+1],g) for t in (0,1)]
            for j,mask in enumerate(masks):
                wscore=self.weather_score(u[j],g)
                class Legal:
                    def legal(self,start,train=False):
                        return mask
                for t in (0,1):
                    ps=(self.target[i][t]@shaped[t][j]).cpu().numpy()
                    ws=np.column_stack([wscore[:,ix].mean(1) for _,ix in WEATHER_MAP[t]]).mean(1)
                    match=ranking(Legal(),Query(int(ids[j]),history[j],None,None,None),
                                  'D4',t,components={f'power_{t}':ps,f'weather_future_{t}':ws})
                    ids2[j,t]=match.key_ids
                    w2[j,t]=match.weights(K)

            scores.append(((ids1,w1),(ids2,w2)))
        return scores

    def aggregate(self,j,ids,weights):
        return np.einsum('btk,btkhc->bthc',weights,self.value[j][ids])

