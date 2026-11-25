from pathlib import Path
import sys,csv,json,math
from hashlib import sha256
from datetime import datetime,timezone,date,timedelta
from statistics import fmean,stdev
from collections import defaultdict
import numpy as np
import torch

out=Path.cwd()
base=out.parent
src=base/'RAFT_CHIFENG_H96_LOCAL_R1A_20261123'
runs=base/'RAFT_CHIFENG_H96_LOCAL_R1A_RUNS'
sys.path.insert(0,str(src))
from src.runner import metrics, BATCH, LR, type1_after_epoch
from src.evaluation import stratified_metrics
from src.formal_runner import PHYS_PATH,LABEL_PATH,check_labels,development_strata,read_bound_file
from src.phys import PHYS_SHA,decode_phys
from src.data import DOMAINS, CHANNELS, windows, channel_values

def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def digest(p): return sha256(p.read_bytes()).hexdigest()
def stamp(t): return datetime.fromtimestamp(t,timezone.utc).isoformat()
def write(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def atomictext(name,v):
    (out/name).write_text(v,encoding='utf-8')
def sha(t): return sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()
def group_state(state):
    parts=[(k,str(v.dtype),list(v.shape),sha(v)) for k,v in sorted(state.items())]
    return parts,sha256(json.dumps(parts,separators=(',',':')).encode()).hexdigest()

approval=load(src/'LOCAL_R1A_APPROVAL.json')
assert all(digest(src/p)==h for p,h in approval['artifacts'].items())
audit_path,= (runs/'_campaign_logs').glob('*_R1A_SELECTION_AUDIT.json')
audit=load(audit_path)
logpath=audit_path.with_name(audit_path.name.replace('_R1A_SELECTION_AUDIT.json','.jsonl'))
events=[json.loads(x) for x in logpath.read_text(encoding='utf-8').splitlines()]
assert events[-1]['event']=='campaign_complete' and events[-1]['selection_audit_sha256']==digest(audit_path)
times={(e['fit_id'], e['event']):datetime.fromisoformat(e['time_utc']) for e in events if 'fit_id' in e}
ids=approval['fit_ids']; assert len(ids)==len(set(ids))==audit['completed_fits']==48
assert set(audit['receipts_sha256'])==set(ids)
assert {p.name for p in runs.iterdir() if p.is_dir()}=={'_campaign_logs',*(f.replace(':','__') for f in ids)}

power,night,_=decode_phys(read_bound_file(PHYS_PATH),PHYS_SHA)
p=power.reshape(334,96,3)
labels=development_strata(check_labels(read_bound_file(LABEL_PATH)))
domains={'ordinary':(263,331),'cold':(331,334)}
base_scores,base_day,base_groups,baselines=[],[],[],{}
keys=['mae','rmse','mse','r2','ramp_mae']
def daystr(d): return str(date(2022,1,1)+timedelta(days=d))
def safely(v): return v if math.isfinite(v) else None
def statcols(result,i): return {k:safely(result[k][i]) for k in keys}
for d,(lo,hi) in domains.items():
    pred=torch.from_numpy(p[lo-1:hi-1])
    true=torch.from_numpy(p[lo:hi])
    assert pred.shape==true.shape and np.isfinite(true.numpy()).all()
    measured=metrics(pred,true)
    baselines[d]=measured
    for i,ch in enumerate(CHANNELS):
        base_scores.append(dict(domain=d,channel=ch,days=hi-lo,points=(hi-lo)*96,**statcols(measured,i)))
    for j in range(hi-lo):
        for i,ch in enumerate(CHANNELS):
            row=(pred[j,:,i]-true[j,:,i]).abs()
            base_day.append(dict(domain=d,date=daystr(lo+j),channel=ch,points=96,mae=row.mean().item(),rmse=row.square().mean().sqrt().item()))
    for scheme, strata in stratified_metrics(pred,true,d,labels[d]).items():
        for group,s in strata.items():
            for i,ch in enumerate(CHANNELS):
                base_groups.append(dict(domain=d,scheme=scheme,group=group,channel=ch,days=s['days'],
                   points=s['days']*96,**(statcols(s['metrics'],i) if s['metrics'] else {k:None for k in keys})))

fits=[]; snapshots=[]; tensors=[]; epochs=[]; comparison=[]; daily=[]; stored=[]
scaler_drift={}; grouped=defaultdict(list)
for fit in ids:
    mode,ls,_,ss,_=fit.split(':'); length=int(ls); seed=int(ss)
    path=runs/fit.replace(':','__')
    receipt=load(path/'TASK_RECEIPT.json')
    assert receipt['status']=='complete' and receipt['fit_id']==fit
    assert digest(path/'TASK_RECEIPT.json')==audit['receipts_sha256'][fit]
    assert receipt['binding']['approval_sha256']==digest(src/'LOCAL_R1A_APPROVAL.json')
    assert set(receipt['outputs_sha256'])=={'checkpoint/O.pt','checkpoint/C.pt','checkpoint/final.pt','CHECKPOINT_METRICS.json'}
    for f,h in receipt['outputs_sha256'].items(): assert digest(path/f)==h
    report=load(path/'CHECKPOINT_METRICS.json')
    channels=CHANNELS if mode=='Multi' else (mode.split('-')[1],)
    metadata={}; snapshots_for={}; counts={}; files={}; dig={}
    for slot in ('O','C','final'):
        fp=path/'checkpoint'/f'{slot}.pt'
        state=torch.load(fp,map_location='cpu',weights_only=True)
        assert state['identity']==dict(mode=mode,length=length,m=20,seed=seed,variant='full') and state['binding']==receipt['binding']
        assert report['slots'][slot]=={'scores':state['scores'],'epoch':state['epoch']}
        params,tensor_hash=group_state(state['model'])
        for name,dtype,shape,h in params:
            tensors.append(dict(fit_id=fit,slot=slot,parameter=name,dtype=dtype,shape=json.dumps(shape),tensor_sha256=h))
        opt=state['optimizer']
        step=sorted({int(s['step'].item()) for s in opt['state'].values()})
        lr=[g['lr'] for g in opt['param_groups']]; assert len(lr)==1
        ep=state['epoch']; n=len(windows(length,'Train')); batch_steps=math.ceil(n/BATCH)
        assert step==[ep*batch_steps]
        assert lr[0]==(LR if ep==1 else type1_after_epoch(ep-1))
        meta={k:v for k,v in state.items() if k not in ('model','optimizer')}
        meta_hash=sha256(json.dumps(meta,sort_keys=True,separators=(',',':')).encode()).hexdigest()
        metadata[slot]=meta_hash; snapshots_for[slot]=tensor_hash; files[slot]=digest(fp); counts[slot]=ep
        snapshots.append(dict(fit_id=fit,slot=slot,epoch=ep,file_sha256=files[slot],state_dict_sha256=tensor_hash,
            metadata_sha256=meta_hash,ordinary_mse=state['scores']['O'],cold_mse=state['scores']['C'],
            optimizer_step=step[0],saved_lr=lr[0],mtime_utc=stamp(fp.stat().st_mtime),
            windows_creation_time_utc=stamp(fp.stat().st_ctime)))
        if slot=='final': final_scores=state['scores']
        mean=np.array(state['scaler_mean']); scale=np.array(state['scaler_scale'])
        if mode not in scaler_drift:
            v=channel_values(power,mode)
            round_trip=((v-mean)/scale).astype(np.float32)*scale+mean
            scaler_drift[mode]=float(np.max(np.abs(v[263*96:]-round_trip[263*96:])))
        if length==720:
            for domain,(lo,hi) in domains.items():
                m=report['cross_domains'][slot][domain]
                for i,ch in enumerate(channels):
                    ci=CHANNELS.index(ch); b=baselines[domain]
                    ident=dict(fit_id=fit,mode=mode,seed=seed,checkpoint=slot,domain=domain,channel=ch)
                    row=dict(**ident,raft_mae=m['mae'][i],raft_rmse=m['rmse'][i],raft_mse=m['mse'][i],raft_r2=m['r2'][i],
                      raft_ramp_mae=m['ramp_mae'][i],lag96_mae=b['mae'][ci],lag96_rmse=b['rmse'][ci],lag96_r2=b['r2'][ci],
                      lag96_ramp_mae=b['ramp_mae'][ci],mae_change_pct=100*(m['mae'][i]/b['mae'][ci]-1),
                      rmse_change_pct=100*(m['rmse'][i]/b['rmse'][ci]-1),r2_delta=m['r2'][i]-b['r2'][ci])
                    win=defaultdict(int)
                    for j,x in enumerate(m['daily_mse']):
                        raft=math.sqrt(x[i]); lag=math.sqrt(b['daily_mse'][j][ci])
                        outcome='tie' if math.isclose(raft,lag,rel_tol=1e-12,abs_tol=1e-12) else 'raft_win' if raft<lag else 'raft_loss'
                        win[outcome]+=1
                        daily.append(dict(**ident,date=daystr(lo+j),raft_rmse=raft,lag96_rmse=lag,outcome=outcome))
                    row.update(raft_wins=win['raft_win'],raft_losses=win['raft_loss'],ties=win['tie'])
                    comparison.append(row);grouped[mode,slot,domain,ch].append(row)
    identical_eval=report['cross_domains']['O']==report['cross_domains']['C']==report['cross_domains']['final']
    status='identical_files' if len(set(files.values()))==1 else 'same_weights_metadata_differs' if len(set(snapshots_for.values()))==1 and len(set(metadata.values()))>1 else 'same_weights_same_metadata_distinct_serialization' if len(set(snapshots_for.values()))==1 else 'different_weights'
    fits.append(dict(fit_id=fit,classification=status,O_epoch=counts['O'],C_epoch=counts['C'],final_epoch=counts['final'],recorded_cross_metrics_exact_match=identical_eval))
    sec=(times[fit,'fit_complete']-times[fit,'fit_start']).total_seconds()
    stored.append(dict(fit_id=fit,mode=mode,L=length,seed=seed,ordinary_saved_mse=final_scores['O'],cold_saved_mse=final_scores['C'],
                       O_best_epoch=counts['O'],C_best_epoch=counts['C'],ended_epoch=counts['final'],fit_wall_seconds=sec,
                       train_windows=n,updates_per_epoch_code=batch_steps,updates_total_adam=step[0],final_epoch_saved_lr=lr[0]))
    for ep in range(1,counts['final']+1):
        epochs.append(dict(fit_id=fit,epoch=ep,train_mse=None,ordinary_mse=final_scores['O'] if ep==counts['final'] else None,
                           cold_mse=final_scores['C'] if ep==counts['final'] else None,
                           lr_inferred=LR if ep==1 else type1_after_epoch(ep-1),updates_inferred=batch_steps,epoch_wall_seconds=None))
aggregate=[]
for (mode,slot,d,ch),rows in grouped.items():
    assert len(rows)==3
    record=dict(mode=mode,checkpoint=slot,domain=d,channel=ch,seed_count=3)
    for field in ('raft_mae','raft_rmse','raft_mse','raft_r2','raft_ramp_mae','mae_change_pct','rmse_change_pct','r2_delta'):
        vals=[r[field] for r in rows];record[field+'_mean']=fmean(vals);record[field+'_sd']=stdev(vals)
    for field in ('lag96_mae','lag96_rmse','lag96_r2','lag96_ramp_mae'):
        record[field]=rows[0][field]
    record['wins_by_seed']='|'.join(str(r['raft_wins']) for r in rows)
    record['losses_by_seed']='|'.join(str(r['raft_losses']) for r in rows)
    record['ties_by_seed']='|'.join(str(r['ties']) for r in rows)
    aggregate.append(record)
tables={'CHECKPOINT_TENSOR_IDENTITY.csv':tensors,'CHECKPOINT_SLOT_IDENTITY.csv':snapshots,'CHECKPOINT_FIT_IDENTITY.csv':fits,
        'R1A_CONVERGENCE_FITS.csv':stored,'R1A_CONVERGENCE_EPOCHS.csv':epochs,'SEASONAL_NAIVE_RESULTS.csv':base_scores,
        'SEASONAL_NAIVE_DAILY_RESULTS.csv':base_day,'SEASONAL_NAIVE_LABEL_STRATA.csv':base_groups,
        'RAFT_LAG96_PER_SEED.csv':comparison,'RAFT_LAG96_SEED_SUMMARY.csv':aggregate,'RAFT_LAG96_DAILY_RMSE.csv':daily}
for name,rows in tables.items(): write(name,rows)
atomictext('READONLY_AUDIT_RECEIPT.json',json.dumps(dict(source_log_sha256=digest(logpath),source_selection_sha256=digest(audit_path),
   phys_sha256=PHYS_SHA,labels_sha256=approval['label_sha256'],fits=48,checkpoints=len(snapshots),
   checkpoint_parameter_tensors=len(tensors),roundtrip_phys_max_abs_by_mode=scaler_drift,
   prediction_executed=False,retrieval_executed=False,fit_executed=False),indent=2)+'\n')
print('checkpoint classifications',dict((k,sum(f['classification']==k for f in fits)) for k in set(f['classification'] for f in fits)))
print('epoch',set((f['O_epoch'],f['C_epoch'],f['final_epoch'],f['recorded_cross_metrics_exact_match']) for f in fits))
print('roundtrip',scaler_drift)
for rec in aggregate:
 if rec['checkpoint']=='O': print(rec['mode'],rec['domain'],rec['channel'],*[round(rec[k],3) for k in ('mae_change_pct_mean','rmse_change_pct_mean','r2_delta_mean','raft_r2_mean','lag96_r2')],rec['wins_by_seed'])
print('wall',min(x['fit_wall_seconds'] for x in stored),max(x['fit_wall_seconds'] for x in stored))