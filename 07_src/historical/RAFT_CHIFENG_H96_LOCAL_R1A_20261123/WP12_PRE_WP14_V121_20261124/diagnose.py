"""One-pass development diagnostic. Ranking and offline labels are separate calls."""
import csv
import math
import os
from pathlib import Path
from time import perf_counter
import sys

import numpy as np
import torch

from assets import (ROOT, PROJECT, WP11, PRE, GRID, N, END, L, H, DOMAINS, load_assets,
                    calendar, solar, csv_out, write, digest)
from retrieval import Bank, Query, TARGETS, K_VALUES, GROUPS, ranking, controls

OUT=ROOT/'WP14_LAYER_A'
PIPELINE=ROOT/'protocol'
AUDIT_VIEWS=('calendar','weather_history','weather_future','cold_state','shared_power_p2','shared_power_p4')

def stamp(index):return str(GRID[index])
def correlation(a,b):
    a=a-a.mean()
    b=b-b.mean()
    den=np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/den) if den>1e-12 else ''

def value_metrics(pred,truth,region,scale,threshold=None):
    p,y=pred[region],truth[region]
    error=p-y
    diff=np.diff(region.astype(np.int8))
    ramp=region[1:]&region[:-1]
    dp,dy=np.diff(pred)[ramp],np.diff(truth)[ramp]
    mden=y>=threshold if threshold is not None else np.zeros(len(y),bool)
    return dict(points=len(y),mae=float(np.abs(error).mean()),rmse=float(np.sqrt(np.mean(error**2))),
        nrmse_train_sd=float(np.sqrt(np.mean(error**2))/scale),bias=float(error.mean()),
        r2=float(1-np.sum(error**2)/np.sum((y-y.mean())**2)) if np.ptp(y)>1e-12 else '',
        intraday_corr=correlation(p,y),diff_corr=correlation(dp,dy) if len(dp)>1 else '',
        ramp_mae=float(np.abs(dp-dy).mean()) if len(dp) else '',ramp_points=len(dp),
        mape_pct=float(100*np.mean(abs(error[mden])/y[mden])) if mden.any() else '',mape_points=int(mden.sum()))

def timing_rows():
    from collections import Counter
    base=PROJECT/'WP11_20261123/MEMORY_BANK_STRIDE1_INDEX.csv'
    assert digest(base)=='882669ad769e7a911cef7aba5489940d4173ddf2db96d371e1789325adc448ce'
    with base.open(encoding='utf-8-sig',newline='') as f:
        frozen=list(csv.DictReader(f))
    assert len(frozen)==24433
    cases=[]
    for i,r in enumerate(frozen):
        info=dict(key_start=stamp(i),key_end=stamp(i+L-1),value_start=stamp(i+L),value_end=stamp(i+L+H-1))
        assert i==int(r['raw_start_index']) and r['split']=='Train' and all(r[k]==v for k,v in info.items())
        cases.append(dict(candidate_id=i,split='Train',**info,available_at_observation=info['value_end'],
                          weather_native_valid_start=stamp((i+L)//4*4),
                          weather_native_valid_end=stamp((i+L+H-1)//4*4),
                          weather_points=96,calendar_points=96,target_version='Phys-v1'))
    csv_out(PRE/'MEMORY_BANK_INDEX.csv',cases)
    csv_out(PRE/'CANDIDATE_TIME_AUDIT.csv',[
        dict(check='frozen index and Train-only bounds',rows=len(cases),mismatches=0,
             first=cases[0]['key_start'],last=cases[-1]['value_end']),
        dict(check='future weather and calendar timestamp join',rows=len(cases)*96,mismatches=0,
             first=cases[0]['value_start'],last=cases[-1]['value_end'])])
    vals=[]
    for dom,(a,b) in DOMAINS.items():
        for i in range(a,b,H):
            vals.append(dict(domain=dom,date=stamp(i)[:10],history_start=stamp(i-L),origin=stamp(i-1),
                target_start=stamp(i),target_end=stamp(i+H-1),eligible_train_candidates=24432 if i==N else 24433,
                weather_history_slots=L,weather_oracle_slots=H))
    csv_out(PRE/'QUERY_INDEX.csv',vals)
    csv_out(PRE/'H96_WEATHER_ALIGNMENT_AUDIT.csv',vals)

def versioned_baseline():
    done=WP11/'FORMAL_BATCH_COMPLETE.json'
    assert __import__('json').loads(done.read_text(encoding='utf-8'))['completed']==12
    out={}
    files=[]
    import json
    tasks=list(csv.DictReader((WP11/'workpackage_v1_1/04_FIRST_BATCH_12_FIT_IDS.csv').open(encoding='utf-8-sig')))
    for t in tasks:
        d=WP11/'fits'/t['fit_id']
        p=d/'DEVELOPMENT_PREDICTIONS.npz'
        receipt=json.loads((d/'FIT_RECEIPT.json').read_text(encoding='utf-8'))
        assert receipt['status']=='complete' and receipt['summary']['updates']==7640
        assert digest(p)==receipt['outputs_sha256'][p.name]
        for slot in ('O','C','final'):
            cp=d/f'checkpoint/{slot}.pt'
            assert digest(cp)==receipt['outputs_sha256'][f'checkpoint/{slot}.pt']
            files.append(dict(fit_id=t['fit_id'],artifact=f'checkpoint/{slot}.pt',sha256=digest(cp)))
        files.append(dict(fit_id=t['fit_id'],artifact=p.name,sha256=digest(p)))
        with np.load(p,allow_pickle=False) as z:
            for dom,(start,end) in DOMAINS.items():
                short='ordinary' if dom=='Ordinary Val' else 'cold'
                dates=z[f'{short}_dates']
                assert list(dates)==[stamp(i)[:10] for i in range(start,end,H)]
                for c,name in enumerate(TARGETS):
                    if t['mode'] in ('Multi',f'Uni-{name}'):
                        j=c if t['mode']=='Multi' else 0
                        for i,dt in enumerate(dates):
                            out[dom,dt,c,t['mode'],int(t['seed'])]=(
                                z[f'O_{short}_pred'][i,:,j].copy(),z[f'O_{short}_true'][i,:,j].copy())
    csv_out(PRE/'WP11_BASELINE_FINGERPRINTS.csv',files)
    return out

def frozen_method():
    return dict(views=GROUPS,single_views=list(AUDIT_VIEWS),k=list(K_VALUES),temperature=.1,spans=[24,96,288],
          source_target='Phys-v1',normalization='Train only',daylight='NOAA city proxy altitude >0',
          mape_floor='0.01 * Train daytime positive PV p95',nrmse='Train target population sd',
          fusion='average tie percentile then equal group mean; native Pearson D0/D1',
          random='seed 20261124 + target_start*3 + target index; nested uniform sample',
          mismatch='rotate by floor(eligible_count/2), keep D0 key score and weights',
          availability='strictly earlier recorded Value end; weather release latency outside scope',
          prescribed_researcher_scope='D0-D7 and controls; no training or threshold selection on Cold',
          wp11_reference='Checkpoint O, three seeds each for matching Uni and Multi',
          d0_transfer='native Value with each scale ranking separately; original forecast reference loaded from WP11')

def domain_results(bank,power,weather,cal,alt,baseline,pv_floor,domain,chosen=None):
    a,b=DOMAINS[domain]
    traces,errors,stats=[],[],[]
    for t in range(a,b,H):
        q=Query(t-L,power[t-L:t],weather[t-L:t],weather[t:t+H],cal[t:t+H])
        comps=bank.components(q)
        dt=stamp(t)[:10]
        for c,name in enumerate(TARGETS):
            if chosen is None:
                matrix={key:K_VALUES for key in (*GROUPS,*AUDIT_VIEWS)}
            else:
                selected=chosen[name]
                matrix={'D0':[20]}
                matrix.setdefault(selected['group'],[])
                matrix[selected['group']]=sorted(set(matrix[selected['group']]+[selected['k']]))
            ranks={key:ranking(bank,q,key,c,components=comps) for key in matrix}
            d0=ranks['D0']
            ranks.update(controls(bank,q,d0,20261124+t*3+c))
            for key in ('NC1','NC2'):
                matrix[key]=K_VALUES if chosen is None else sorted({20,chosen[name]['k']})
            # Truth becomes visible to this evaluator only after rankings and control IDs are fixed.
            y=power[t:t+H,c]
            day=alt[t:t+H]>0
            regions={'all':np.ones(H,bool)}
            if c==1:regions['daylight']=day
            def metric_row(group,k,p,seed=''):
                for segment,r in regions.items():
                    errors.append(dict(domain=domain,date=dt,target=name,group=group,k=k,segment=segment,
                          seed=seed,target_version='Phys-v1',**value_metrics(p,y,r,bank.pscale[c],
                                                                              pv_floor if c==1 else None)))
            metric_row('lag96',0,power[t-H:t,c])
            for mode in (f'Uni-{name}','Multi'):
                for seed in range(3):
                    p,y0=baseline[domain,dt,c,mode,seed]
                    np.testing.assert_allclose(y0,y,rtol=1e-5,atol=3e-4)
                    metric_row(f'WP11-{mode}-O',0,p,seed)
            legal=bank.legal(q.start)
            for group,ks in matrix.items():
                rank=ranks[group]
                for k in ks:
                    keys=rank.key_ids[:k]
                    values=rank.value_ids[:k]
                    assert legal[keys].all() and legal[values].all()
                    weights=rank.weights(k)
                    joint=bank.joint(values)
                    pred=np.einsum('k,ktc->tc',weights,joint)
                    metric_row(group,k,pred[:,c])
                    pair=np.abs(values[:,None]-values)
                    tri=np.triu_indices(k,1)
                    overlap=float(np.maximum(0,L+H-pair[tri]).mean()/(L+H)) if k>1 else 0.0
                    stats.append(dict(domain=domain,date=dt,target=name,group=group,k=k,eligible=int(legal.sum()),
                         top1_score=float(rank.score[0]),mean_score=float(rank.score[:k].mean()),
                         min_score=float(rank.score[k-1]),entropy=float(-np.sum(weights*np.log(weights))),
                         effective_neighbors=float(1/(weights@weights)),reference_dates=len(set((values+L)//H)),
                         footprint_overlap_mean=overlap,adjacent_pairs=int((pair[tri]==1).sum())))
                    for j,(key,val,weight) in enumerate(zip(keys,values,weights)):
                        dif=bank.power[key:key+L,c]-q.power_history[:,c]
                        fields={s:float(v[key]) for s,v in comps.items() if
                                s in ('calendar','cold_state',f'power_{c}',f'weather_history_{c}',f'weather_future_{c}') or
                                s.startswith(('shared_power_','weather_history_','weather_future_'))}
                        traces.append(dict(domain=domain,query_date=dt,query_origin=stamp(t-1),target=name,group=group,k=k,
                              rank=j+1,key_id=int(key),value_id=int(val),split='Train',key_start=stamp(key),key_end=stamp(key+L-1),
                              value_start=stamp(val+L),value_end=stamp(val+L+H-1),available_at_observation=stamp(val+L+H-1),
                              reference_date=stamp(val+L)[:10],fusion_score=float(rank.score[j]),weight=float(weight),
                              key_level_bias=float(np.mean(dif)),key_ramp_mae=float(np.abs(np.diff(dif)).mean()),
                              value_mae=float(np.abs(joint[j,:,c]-y).mean()),min_other_start_gap=int(np.min(pair[j,np.arange(k)!=j])) if k>1 else '',
                              footprint_overlap_mean=overlap,view_scores=__import__('json').dumps(fields,separators=(',',':'))))
    return traces,errors,stats

def aggregate(rows):
    groups={}
    for r in rows:
        key=tuple(r[k] for k in ('domain','target','group','k','segment','seed'))
        groups.setdefault(key,[]).append(r)
    out=[]
    for key,rs in groups.items():
        row=dict(zip(('domain','target','group','k','segment','seed'),key))
        row.update(days=len(rs),points=sum(r['points'] for r in rs),ramp_points=sum(r['ramp_points'] for r in rs))
        for metric in ('mae','rmse','nrmse_train_sd','bias','r2','intraday_corr','diff_corr','ramp_mae','mape_pct'):
            weight={'ramp_mae':'ramp_points','mape_pct':'mape_points'}.get(metric,'points')
            pairs=[(r[metric],r[weight]) for r in rs if r[metric]!='' and r[weight]]
            if metric in ('rmse','nrmse_train_sd'):
                row[metric]=math.sqrt(sum(v*v*w for v,w in pairs)/sum(w for _,w in pairs)) if pairs else ''
            else:
                row[metric]=sum(v*w for v,w in pairs)/sum(w for _,w in pairs) if pairs else ''
        row['mape_points']=sum(r['mape_points'] for r in rs)
        out.append(row)
    return out

def events(weather):
    daily=weather[:N,0].reshape(-1,H).mean(1)
    q=float(np.quantile(daily,.10))
    days=np.flatnonzero(daily<=q)
    groups=np.split(days,np.flatnonzero(np.diff(days)>1)+1)
    rows=[]
    for i,g in enumerate(groups,1):
        # Rolling histories require separation by at least one 816-point footprint.
        prev=int(g[0]-groups[i-2][-1]-1) if i>1 else ''
        rows.append(dict(event=i,start=stamp(g[0]*H)[:10],end=stamp(g[-1]*H)[:10],days=len(g),
            threshold_train_daily_p10=q,min_daily_mean=float(daily[g].min()),gap_days_before=prev,
            passes_nine_day_purge_separation=bool(prev>=9) if prev!='' else True))
    csv_out(PRE/'TRAIN_CONTINUOUS_COLD_EVENT_SCREEN.csv',rows)
    return rows

def main():
    if (OUT/'COLD_CONFIRMATION_STARTED.json').exists():
        raise PermissionError('Cold-Val diagnostic has already started for this package')
    theory=frozen_method()
    write(OUT/'LAYER_A_PREREGISTRATION.json',theory)
    timing_rows()
    torch.set_num_threads(2)
    if not torch.cuda.is_available():raise RuntimeError('Expected RTX3050 CUDA resource path')
    start=perf_counter()
    power,_,_,_,weather=load_assets()
    cal=calendar()
    alt=solar(GRID)
    ready=perf_counter()
    event=events(weather)
    baseline=versioned_baseline()
    bank=Bank(power[:N],weather[:N],cal[:N],device='cuda')
    tbank=perf_counter()
    positive=power[:N,1][(alt[:N]>0)&(power[:N,1]>0)]
    pv_floor=.01*float(np.quantile(positive,.95))
    top,metric,support=domain_results(bank,power,weather,cal,alt,baseline,pv_floor,'Ordinary Val')
    res=aggregate(metric)
    chosen={}
    for c,n in enumerate(TARGETS):
        candidates=[r for r in res if r['target']==n and r['group'] in GROUPS and
                    r['segment']==('daylight' if n=='PV' else 'all')]
        row=min(candidates,key=lambda r:(r['rmse'],r['ramp_mae'],r['group'],r['k']))
        chosen[n]={k:row[k] for k in ('group','k','rmse','segment')}
    freeze=OUT/'ORDINARY_SELECTION_FREEZE.json'
    write(freeze,dict(chosen=chosen,mape_floor_native_pv=pv_floor,rule='min Ordinary pooled RMSE; PV daylight; then Ramp MAE; D/K tie break',
                       preregistration_sha256=digest(OUT/'LAYER_A_PREREGISTRATION.json'),once_cold=True))
    csv_out(OUT/'ORDINARY_FROZEN_SELECTION_CANDIDATES.csv',[r for r in res if r['group'] in GROUPS])
    ordinary_end=perf_counter()
    marker=OUT/'COLD_CONFIRMATION_STARTED.json'
    with marker.open('x',encoding='utf-8') as f:
        __import__('json').dump(dict(selection_sha256=digest(freeze),days=3,events=1),f)
    more,errors,near=domain_results(bank,power,weather,cal,alt,baseline,pv_floor,'Cold-Val',chosen)
    top.extend(more)
    metric.extend(errors)
    support.extend(near)
    cold_end=perf_counter()
    csv_out(OUT/'RETRIEVAL_TOPK_CASES.csv',top)
    csv_out(OUT/'RETRIEVAL_VALUE_METRICS.csv',metric)
    csv_out(OUT/'RETRIEVAL_VIEW_RESULTS.csv',aggregate(metric))
    csv_out(OUT/'RETRIEVAL_SUPPORT_DIVERSITY.csv',support)
    csv_out(OUT/'RETRIEVAL_NEGATIVE_CONTROLS.csv',[r for r in aggregate(metric) if r['group'] in ('NC1','NC2')])
    props=torch.cuda.get_device_properties(0)
    write(OUT/'LAYER_A_RUN_RECEIPT.json',dict(train_candidates=len(bank.ids),ordinary_days=68,cold_days=3,cold_events=1,
        freezes=1,cold_diagnostic_runs=1,topk_rows=len(top),metric_rows=len(metric),support_rows=len(support),
        target_version='Phys-v1',python=sys.version.split()[0],torch=str(torch.__version__),cuda=torch.version.cuda,
        cudnn=torch.backends.cudnn.version(),gpu=props.name,gpu_bytes=props.total_memory,
        gpu_allocated_peak=torch.cuda.max_memory_allocated(),gpu_reserved_peak=torch.cuda.max_memory_reserved(),
        asset_seconds=ready-start,bank_and_frozen_baseline_seconds=tbank-ready,ordinary_seconds=ordinary_end-tbank,
        cold_seconds=cold_end-ordinary_end,total_seconds=perf_counter()-start,optimizer_steps=0,
        backward_calls=0,formally_fitted_models=0,final_test_access=0,screened_train_temperature_runs=len(event)))
    print('Layer A complete',len(top),len(metric),chosen,flush=True)

if __name__=='__main__':main()

