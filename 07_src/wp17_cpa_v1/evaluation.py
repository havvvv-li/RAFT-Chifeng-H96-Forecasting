"""Development metrics use inherited raw contracts plus explicit mechanism diagnostics."""
import sys,csv
import numpy as np
from cpa import FROZEN
sys.path.insert(0,str(FROZEN))
from campaign import reporting,protection

def metrics(d,normalized,p):
    arrays,rows=reporting(d,normalized,p)
    y=d.p[d.idx]
    for domain,sl in [('Val',slice(None)),('Cold-Val',slice(0,5)),('Val-Aux',slice(5,7))]:
        for projection in ('raw','nonnegative','night_projected'):
            a=arrays[f'{domain}/truth'];b=arrays[f'{domain}/{projection}'];day=arrays[f'{domain}/day'];night=arrays[f'{domain}/night']
            for k,target in enumerate(('Wind','PV','Load')):
                for date,j in [('ALL',slice(None))]+[(str(v),slice(i,i+1)) for i,v in enumerate(d.dates[sl])]:
                    aa,bb=a[j,:,k],b[j,:,k];dy=np.diff(aa,axis=1);dp=np.diff(bb,axis=1)
                    masks={'all':np.ones_like(aa,dtype=bool)}
                    if k==1:masks.update(day=day[j],night=night[j],transition=~day[j]&~night[j])
                    for segment,mask in masks.items():
                        pair=mask[:,1:]&mask[:,:-1]
                        if mask.any():
                            err=(bb-aa)[mask];base=dict(domain=domain,projection=projection,date=date,target=target,segment=segment)
                            rows.append(dict(**base,bias=float(err.mean()),direction_hit=float((np.sign(dy[pair])==np.sign(dp[pair])).mean()) if pair.any() else None,valley_timing_mae_steps=float(np.abs(bb.argmin(1)-aa.argmin(1)).mean()) if segment=='all' else None))
                    # P90/P95 pooled true-ramp thresholds: inherited WP15 diagnostic definition, descriptive only.
                    for q in (.9,.95):
                        threshold=float(np.quantile(abs(dy),q));actual=abs(dy)>=threshold;predicted=abs(dp)>=threshold
                        rows.append(dict(domain=domain,projection=projection,date=date,target=target,segment=f'ramp_tail_P{int(q*100)}',threshold=threshold,threshold_scope='same authorized domain/date true ramps; descriptive, not training/selection',tail_recall=float((actual&predicted).sum()/actual.sum()) if actual.any() else None,tail_points=int(actual.sum())))
                    if k==1:
                        pair=night[j,:-1]&night[j,1:]
                        rows.append(dict(domain=domain,projection=projection,date=date,target=target,segment='night_night',ramp_mae=float(np.abs(dp[pair]-dy[pair]).mean()) if pair.any() else None))
    return arrays,rows

def write_long(path,rows):
    long=[]
    for row in rows:
        keys=('slot','domain','projection','date','target','segment','arm','seed')
        identity={k:row.get(k,'') for k in keys}
        for key,value in row.items():
            if key not in keys:long.append(dict(**identity,metric=key,value=value))
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        out=csv.DictWriter(f,list(long[0]));out.writeheader();out.writerows(long)

def severity_rows(y,p,sd,severity,states,dates,domain="Val"):
    rows=[]
    # Fixed physical meaning (0, unclipped-continuous, clipped1), not validation-tuned quantiles.
    groups={'S=0':severity==0,'0<S<1':(severity>0)&(severity<1),'S=1':severity==1}
    for k,name in enumerate(('I','C24','C48','R24','R72','D','U'),1):groups[name+'>0']=states[:,:,k]>0
    for label,mask in groups.items():
        for k,target in enumerate(('Wind','PV','Load')):
            e=(p-y)[:,:,k][mask]
            rows.append(dict(slot='C',domain=domain,projection='raw',date='ALL',target=target,segment=label,points=len(e),mae=float(abs(e).mean()) if len(e) else None,normalized_mse=float((e**2).mean()/sd[k]**2) if len(e) else None,scope='descriptive fixed process strata; no independent-event inference'))
    return rows
