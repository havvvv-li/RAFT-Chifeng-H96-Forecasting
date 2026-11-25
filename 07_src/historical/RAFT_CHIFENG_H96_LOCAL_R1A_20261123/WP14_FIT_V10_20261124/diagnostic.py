"""Ordinary-only raw-Value transfer. This code never constructs a model or a Cold query."""
from time import perf_counter
import numpy as np
import torch
from core import development,solar,GRID,N,ORDINARY_END,L,H,PERIODS,TARGETS,HERE
from multiscale import MultiScale
from assets import csv_out,write
from diagnose import correlation

def windows(data,b):
    return data.power[b[:,None]+np.arange(L)],data.weather[(b[:,None]+L)+np.arange(H)]

def up(x,g):
    shape=x.shape
    return np.repeat(x.reshape(*shape[:-2],H//g,g,3).mean(-2),g,axis=-2)

def summarize(pred,true,mask):
    ramp=mask[:,1:]&mask[:,:-1]
    err=pred-true
    r=np.diff(err,axis=1)[ramp]
    xy=[(p[m],y[m]) for p,y,m in zip(pred,true,mask)]
    xdy=[(np.diff(p)[m],np.diff(y)[m]) for p,y,m in zip(pred,true,ramp)]
    avg=lambda values:float(np.mean([a for a in values if a!='']))
    return dict(rmse=float(np.sqrt(np.mean(err[mask]**2))),mae=float(np.abs(err[mask]).mean()),
                ramp_mae=float(np.abs(r).mean()),intraday_corr=avg([correlation(p,y) for p,y in xy]),
                difference_corr=avg([correlation(p,y) for p,y in xdy]))

def main():
    start=perf_counter()
    a=development('ordinary-diagnostic')
    bank=MultiScale(a)
    q=np.arange(N,ORDINARY_END,96)-L
    p,w=windows(a,q)
    retrieved=[]
    for x in range(0,len(q),16):
        retrieved.append(bank.retrieve(p[x:x+16],w[x:x+16],q[x:x+16],train=False))
    scores=[]
    keyed=[]
    pred={}
    other={}
    truth=a.power[q[:,None]+L+np.arange(H)]
    daylight=solar(GRID[:ORDINARY_END])[q[:,None]+L+np.arange(H)]>0
    for arm,d in [(0,'D0'),(1,'D4')]:
        for j,g in enumerate(PERIODS):
            ids=np.concatenate([v[j][arm][0] for v in retrieved])
            weights=np.concatenate([v[j][arm][1] for v in retrieved])
            raw=a.power[ids[...,None]+L+np.arange(H)]
            value=up(raw,g)
            pred[d,g]=np.einsum('btk,btkhc->bthc',weights,value)
            for c in range(3):
                target_values=value[:,c,:,:,c]
                for i in range(len(q)):
                    keyed.append(dict(group=f'{d}-P{g}',query_date=str(GRID[q[i]+L])[:10],target=TARGETS[c],
                        dates=len(set((ids[i,c]+L)//96)),neff=float(1/np.sum(weights[i,c]**2)),
                        neighbor_disagreement=float(np.mean(np.std(target_values[i],axis=0))),
                        candidate_ids='|'.join(map(str,ids[i,c])),weights='|'.join(map(str,weights[i,c]))))
            other[d,g]=(ids,weights,value)
    for d in ('D0','D4'):
        methods={f'{d}-P{g}':pred[d,g] for g in PERIODS}
        methods[f'{d}-MS']=np.mean(list(methods.values()),axis=0)
        for group,estimate in methods.items():
            for c,t in enumerate(TARGETS):
                choices=['all','daylight'] if c==1 else ['all']
                for region in choices:
                    mask=daylight if region=='daylight' else np.ones(daylight.shape,dtype=bool)
                    if group.endswith('-MS'):
                        x=np.concatenate([other[d,g][0][:,c,:] for g in PERIODS],axis=1)
                        weight=np.concatenate([other[d,g][1][:,c,:]/3 for g in PERIODS],axis=1)
                        joint=np.concatenate([other[d,g][2][:,c,:,:,c] for g in PERIODS],axis=1)
                        date_count=np.mean([len(set((a+L)//96)) for a in x])
                        neff=np.mean([1/sum(z*z for z in
                            np.bincount(a,weights=b)[np.unique(a)]) for a,b in zip(x,weight)])
                        dis=np.std(joint,axis=1).mean()
                    else:
                        pick=[row for row in keyed if row['group']==group and row['target']==t]
                        date_count=np.mean([r['dates'] for r in pick])
                        neff=np.mean([r['neff'] for r in pick])
                        dis=np.mean([r['neighbor_disagreement'] for r in pick])
                    scores.append(dict(variant=group,target=t,region=region,days=len(q),
                        **summarize(estimate[:,c,:,c],truth[:,:,c],mask),mean_reference_dates=float(date_count),
                        mean_neff=float(neff),mean_neighbor_disagreement=float(dis)))
    csv_out(HERE/'D4_MULTISCALE_ORDINARY_DIAGNOSTIC.csv',scores)
    csv_out(HERE/'D4_MULTISCALE_NEIGHBORS.csv',keyed)
    checks=[]
    for c,t in [(0,'Wind'),(1,'PV')]:
        region='all' if c==0 else 'daylight'
        get=lambda g:next(r for r in scores if r['variant']==g and r['target']==t and r['region']==region)
        ms,reference=get('D4-MS'),get('D4-P1')
        checks.append(dict(target=t,rmse_ratio=ms['rmse']/reference['rmse'],mae_ratio=ms['mae']/reference['mae'],
                           ramp_ratio=ms['ramp_mae']/reference['ramp_mae']))
    write(HERE/'D4_DIAGNOSTIC_RECEIPT.json',dict(ordinary_days=len(q),cold_decoded_rows=0,
        optimizer_updates=0,elapsed=perf_counter()-start,checks=checks))
    print(checks)

if __name__=='__main__':main()

