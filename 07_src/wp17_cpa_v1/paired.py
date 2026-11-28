"""Complete same-seed pair tables, with raw deltas and no automatic scientific selection."""
import json,csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from cpa import FROZEN
from evaluation import metrics

def pair_tables(root,results,d,baseline_root=FROZEN):
    tables={}
    def numeric(rows,arm=None):
        out={}
        for r in rows:
            if arm is not None and r.get('arm',arm)!=arm:continue
            identity=tuple(r.get(k,'') for k in ('slot','domain','projection','date','target','segment'))
            for metric,value in r.items():
                if metric in ('seed',) or metric in ('slot','domain','projection','date','target','segment','arm'):continue
                if isinstance(value,(int,float)) and value is not None and np.isfinite(value):out[identity+(metric,)]=float(value)
        return out
    for result in results:
        arm,seed=result['arm'],result['seed'];tag='DS' if arm=='D+S' else arm;path=root/f'WP17CPA-V1-{tag}-S{seed}'/'VALIDATION_METRICS.json'
        tables[arm,seed]=numeric(json.loads(path.read_text()),arm)
    for seed in (42,3407):
        path=baseline_root/f'manual_runs_v12_v31_seed42_3407/WP15B-V12-E0-S{seed}/DEVELOPMENT_PREDICTIONS.npz';rows=[]
        with np.load(path,allow_pickle=False) as z:
            for slot in ('V','C'):
                _,r=metrics(d,z[f'{slot}/Val/normalized_raw'],z[f'{slot}/Val/raw']);rows.extend(dict(slot=slot,**x) for x in r)
        tables['E0',seed]=numeric(rows)
    paired=[];groups=defaultdict(list)
    for arm,ref in [('D','E0'),('D+S','D'),('W','E0')]:
        for seed in (42,3407):
            a,b=tables[arm,seed],tables[ref,seed]
            for key in sorted(a.keys()&b.keys()):
                names=('slot','domain','projection','date','target','segment','metric');row=dict(zip(names,key));row.update(arm=arm,reference=ref,seed=seed,candidate=a[key],reference_value=b[key],delta=a[key]-b[key]);paired.append(row);groups[arm,ref,key].append(row['delta'])
    summaries=[]
    for (arm,ref,key),values in groups.items():
        row=dict(zip(('slot','domain','projection','date','target','segment','metric'),key));row.update(arm=arm,reference=ref,seed_count=len(values),mean_delta=float(np.mean(values)),sample_sd=float(np.std(values,ddof=1)) if len(values)>1 else None,sign='MIXED' if min(values)<0<max(values) else 'NONPOSITIVE' if max(values)<=0 else 'NONNEGATIVE',note='Raw signs; metric-specific desirability requires review');summaries.append(row)
    for name,rows in [('PAIRED_METRICS_LONG.csv',paired),('PAIRED_METRICS_SUMMARY.csv',summaries)]:
        with (root/name).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
