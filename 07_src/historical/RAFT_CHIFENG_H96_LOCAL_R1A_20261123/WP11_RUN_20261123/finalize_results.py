"""Collect completed formal fit results. Does not train or open source data."""
from pathlib import Path
from collections import defaultdict
from statistics import fmean,stdev
import json
from run_first12 import rows,emit

def summarize(out, listing):
    mapping={'step_log.csv':'TRAIN_STEP_LOG.csv','epoch_log.csv':'EPOCH_LOG.csv',
             'CHECKPOINT_METRICS.csv':'CHECKPOINT_METRICS.csv','DAILY_METRICS.csv':'DAILY_METRICS.csv',
             'ECF_GB_STRATIFIED_RESULTS.csv':'ECF_GB_STRATIFIED_RESULTS.csv',
             'CHECKPOINT_SHA256.csv':'CHECKPOINT_SHA256.csv'}
    for source,target in mapping.items():
        data=[]
        for row in listing:
            p=out/'fits'/row['fit_id']/source
            if p.is_file():
                data.extend(dict(fit_id=row['fit_id'],**{k:v for k,v in r.items() if k!='fit_id'}) for r in rows(p))
        emit(out/target,data)
    ramp_and_pv = []
    for r in rows(out/'CHECKPOINT_METRICS.csv'):
        ramp_and_pv.append(dict(fit_id=r['fit_id'], checkpoint=r['checkpoint'], epoch=r['epoch'],
                                domain=r['domain'], target=r['target'], segment='all_ramps',
                                points='', mae=r['ramp_mae'], rmse=r['ramp_rmse']))
    for fit in listing:
        pv = out/'fits'/fit['fit_id']/'PV_DAY_NIGHT.csv'
        if pv.is_file():
            ramp_and_pv.extend(dict(fit_id=fit['fit_id'], **r) for r in rows(pv))
    emit(out/'RAMP_AND_PV_DAY_NIGHT_RESULTS.csv', ramp_and_pv)
    dispatch = out/'DISPATCH_AUDIT.jsonl'
    with dispatch.open(encoding='utf-8') as stream:
        events = [json.loads(line) for line in stream]
    fields=('time','fit_id','status','phase','scope','receipt_sha256','rss','allocated','error','command')
    emit(out/'DISPATCH_AUDIT.csv', events, fields)
    emit(out/'FAILED_OR_SKIPPED_TASKS.csv',
         [{'time':r['time'],'fit_id':r['fit_id'],'status':r['status'],'error':r.get('error','')}
          for r in events if r.get('status') in ('STOP','verified_skip')], ('time','fit_id','status','error'))
    results=rows(out/'WP11_FIRST_BATCH_12_FIT_RESULTS.csv')
    emit(out/'UPDATE_COUNT_BY_FIT.csv',[{k:r[k] for k in ('fit_id','epochs','updates','O_epoch','C_epoch')} for r in results])
    emit(out/'RESOURCE_AND_RUNTIME_ACTUAL.csv',results)
    root=out.parent.parent
    previous=rows(root/'RAFT_CHIFENG_H96_WP9_20261123'/'RAFT_LAG96_PER_SEED.csv')
    keys=lambda mode,seed,ck,domain,target:(mode,seed,ck,domain,target)
    old={keys(r['mode'],r['seed'],r['checkpoint'],'Ordinary Val' if r['domain']=='ordinary' else 'Cold-Val',r['channel']):r for r in previous}
    fitinfo={r['fit_id']:r for r in listing};paired=[]
    for row in rows(out/'CHECKPOINT_METRICS.csv'):
        f=fitinfo[row['fit_id']]
        k=keys(f['mode'],f['seed'],row['checkpoint'],row['domain'],row['target'])
        h=old[k]
        paired.append(dict(fit_id=row['fit_id'],mode=f['mode'],seed=f['seed'],domain=row['domain'],target=row['target'],
                           checkpoint=row['checkpoint'],wp11_rmse=row['rmse'],r1a_rmse=h['raft_rmse'],lag96_rmse=h['lag96_rmse'],
                           wp11_mae=row['mae'],r1a_mae=h['raft_mae'],lag96_mae=h['lag96_mae'],
                           wp11_ramp_mae=row['ramp_mae'],r1a_ramp_mae=h['raft_ramp_mae'],lag96_ramp_mae=h['lag96_ramp_mae']))
    emit(out/'PAIRED_R1A_AND_LAG96_RESULTS.csv',paired)
    by=defaultdict(list)
    for r in paired:by[r['mode'],r['domain'],r['target'],r['checkpoint']].append(r)
    for name,reference in [('R1A_VS_WP11_STRIDE1_COMPARISON.md','r1a'),('LAG96_BASELINE_COMPARISON.md','lag96')]:
        text=['# Same-domain physical RMSE comparison','','| Mode | Domain | Target | Slot | WP11 mean ± seed SD | Reference mean | Change |',
              '|---|---|---|---|---:|---:|---:|']
        for k,v in by.items():
            vals=[float(r['wp11_rmse']) for r in v];ref=fmean(float(r[reference+'_rmse']) for r in v)
            text.append('| '+' | '.join(k)+f' | {fmean(vals):.3f} ± {stdev(vals):.3f} | {ref:.3f} | {100*(fmean(vals)/ref-1):+.2f}% |')
        text += ['', 'Cold-Val consists of one continuous three-day event. C results are selection-conditioned development results.']
        (out/name).write_text('\n'.join(text)+'\n',encoding='utf-8')

