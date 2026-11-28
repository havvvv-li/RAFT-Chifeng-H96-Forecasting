"""WP17 global, causal temperature features. No model or dataset side effects."""
import numpy as np

def physical_states(T, q10, q20, mu, sd):
    T=np.asarray(T,dtype=np.float64)
    if T.ndim!=1 or not np.isfinite(T).all() or q20<=q10 or sd<=0:raise ValueError('Invalid temperature identity')
    n=len(T);I=np.maximum(q10-T,0)/sd;g=np.clip((q20-T)/(q20-q10),0,1)
    def lag(x,d):return np.r_[np.full(d,np.nan),x[:-d]]
    def roll(x,d):
        cs=np.r_[0,np.cumsum(x)];return np.r_[np.full(d-1,np.nan),(cs[d:]-cs[:-d])/d]
    R24,R72=roll(I,96),roll(I,288)
    D=np.zeros(n);run=0
    for j,low in enumerate(T<q10):run=min(run+1,288) if low else 0;D[j]=run/288
    return np.column_stack(((T-mu)/sd,I,g*np.maximum(lag(T,96)-T,0)/sd,g*np.maximum(lag(T,192)-T,0)/sd,R24,R72,D,lag(R72,1)*np.maximum(T-lag(T,96),0)/sd))

def fit_statistics(T,train_rows=33024):
    hour=np.asarray(T[:train_rows:4]);q10,q20=np.quantile(hour,[.1,.2]);mu,sd=hour.mean(),hour.std()
    s=physical_states(T,q10,q20,mu,sd)
    a=np.array([np.quantile(s[:train_rows,k][np.isfinite(s[:train_rows,k])&(s[:train_rows,k]>0)],.9) for k in (1,2,3,5)])
    if not np.isfinite(a).all() or (a<=0).any():raise ValueError('Degenerate positive P90')
    severity=np.max(np.clip(s[:,[1,2,3,5]]/a,0,1),1)
    counts=np.convolve(np.ones(train_rows-815,dtype=np.int64),np.ones(96,dtype=np.int64))
    raw=1+2*severity[720:train_rows];norm=np.average(raw,weights=counts)
    return s,severity,dict(q10=float(q10),q20=float(q20),mu=float(mu),sd=float(sd),positive_p90=a.tolist(),state_mean=s[288:train_rows].mean(0).tolist(),state_sd=s[288:train_rows].std(0).tolist(),weight_normalizer=float(norm))

def state_window(states,start,train=False):
    end=start+816
    if start<0 or end>len(states) or (train and end>33024):raise PermissionError('Unauthorized window')
    out=states[start+336:end]
    if out.shape!=(480,8) or not np.isfinite(out).all():raise ValueError('State warmup/index mismatch')
    return out
