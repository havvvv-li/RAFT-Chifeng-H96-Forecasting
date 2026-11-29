"""Independent metrics from archived text exports only; no checkpoints or model calls."""
from pathlib import Path
import csv,json
from collections import defaultdict
import numpy as np
R=Path(__file__).resolve().parents[2];O=R/'10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/ARCHIVE_REVIEW_20261129'
def save(name,rows):
    with (O/name).open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
if __name__=='__main__':
    groups=defaultdict(list)
    for r in csv.DictReader((O/'POINTWISE_ALL_MODELS.csv').open(encoding='utf-8-sig')):groups[r['fit_id'],r['arm'],r['seed'],r['slot'],r['target']].append(r)
    out=[];strata=[];states=list(csv.DictReader((O/'PROCESS_STATE_AND_SEVERITY.csv').open(encoding='utf-8-sig')));sev=np.array([float(x['severity']) for x in states]).reshape(7,96)
    for (fit,arm,seed,slot,target),rr in groups.items():
        y=np.array([float(x['truth']) for x in rr]).reshape(7,96);scale=float(rr[0]['train_sd']);day=np.array([int(x['day']) for x in rr],bool).reshape(7,96);night=np.array([int(x['night']) for x in rr],bool).reshape(7,96)
        for proj in ('raw','nonnegative','night_projected'):
            p=np.array([float(x[proj]) for x in rr]).reshape(7,96)
            for dom,sl in [('Val',slice(None)),('Cold-Val',slice(0,5)),('Val-Aux',slice(5,7))]+[(rr[i*96]['date'],slice(i,i+1)) for i in range(7)]:
                a,b=y[sl],p[sl];masks={'all':np.ones_like(a,dtype=bool)}
                if target=='PV':masks.update(day=day[sl],night=night[sl],transition=~day[sl]&~night[sl])
                for part,mask in masks.items():
                    err=(b-a)[mask];pair=mask[:,1:]&mask[:,:-1];dt=np.diff(a,axis=1)[pair];dp=np.diff(b,axis=1)[pair]
                    out.append(dict(fit_id=fit,arm=arm,seed=seed,slot=slot,target=target,projection=proj,domain=dom,segment=part,points=int(mask.sum()),mae=float(abs(err).mean()) if len(err) else None,rmse=float(np.sqrt((err**2).mean())) if len(err) else None,normalized_mse=float((err**2).mean()/scale**2) if len(err) else None,bias=float(err.mean()) if len(err) else None,ramp_mae=float(abs(dt-dp).mean()) if len(dt) else None,ramp_corr=float(np.corrcoef(dt,dp)[0,1]) if len(dt)>1 and dt.std()>0 and dp.std()>0 else None))
            if slot=='C' and proj=='raw':
                masks={'S=0':sev==0,'0<S<1':(sev>0)&(sev<1),'S=1':sev==1}
                for field in ('I','C24','C48','R24','R72','D','U'):masks[field+'>0']=np.array([float(x[field]) for x in states]).reshape(7,96)>0
                for name,mask in masks.items():
                    for dom,sl in [('Val',slice(None)),('Cold-Val',slice(0,5)),('Val-Aux',slice(5,7))]:
                        er=(p-y)[sl][mask[sl]];strata.append(dict(fit_id=fit,arm=arm,seed=seed,target=target,domain=dom,stratum=name,points=len(er),mae=float(abs(er).mean()) if len(er) else None,normalized_mse=float((er**2).mean()/scale**2) if len(er) else None))
    save('INDEPENDENT_METRICS.csv',out);save('ALL_MODELS_SEVERITY_STRATA.csv',strata)
    summaries=[]
    for arm in ('E0','D','D+S','W'):
        v=[r for r in out if r['arm']==arm and r['slot']=='C' and r['projection']=='raw' and r['domain']=='Cold-Val' and r['segment']=='all'];per=[float(np.mean([x['normalized_mse'] for x in v if x['seed']==str(seed)])) for seed in (42,3407)];summaries.append(dict(arm=arm,seed42=per[0],seed3407=per[1],mean=float(np.mean(per)),sample_sd=float(np.std(per,ddof=1))))
    (O/'INDEPENDENT_SUMMARY.json').write_text(json.dumps(summaries,indent=2),encoding='utf8');print(json.dumps(summaries,indent=2))
