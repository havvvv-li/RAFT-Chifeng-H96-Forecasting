"""Independent audit of completed WP15-B results. CPU-only and no model inference."""
import io,csv,json,statistics,math
from collections import defaultdict
from datetime import datetime,timedelta,timezone
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import torch
from preflight import HERE,RUN,NAMES,f,table,dump

HK=timezone(timedelta(hours=8))
FIELDS=('mae','rmse','normalized_mse','ramp_mae','centered_mse','amplitude_ratio')
def eq(a,b,where=''):
    if isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),where
        for k,v in a.items():eq(v,b[k],f'{where}/{k}')
    elif isinstance(a,(tuple,list)):
        assert isinstance(b,(list,tuple)) and len(a)==len(b),where
        for j,(v,w) in enumerate(zip(a,b)):eq(v,w,f'{where}/{j}')
    elif isinstance(a,(float,np.floating)):
        assert isinstance(b,(float,int,np.floating)) and math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-9),(where,a,b)
    else:assert a==b,(where,a,b)

def verify_checkpoints(d,rec,epochs):
    with ZipFile(d/'LAST.pt') as z:
        data=z.read('state.pt')
        from hashlib import sha256
        assert sha256(data).hexdigest()==z.read('SHA256').decode().strip()
    last=torch.load(io.BytesIO(data),weights_only=True,map_location='cpu')
    assert last['identity']==rec['identity'] and last['epoch']==20
    eq(last['log'],epochs,'LAST journal')
    steps=[int(s['step'].item()) for s in last['optimizer']['state'].values() if 'step' in s]
    assert steps and set(steps)=={20140}
    for s in ('V','C'):
        state=torch.load(d/(s+'.pt'),weights_only=True,map_location='cpu')
        chosen=last['slots'][s]; assert state['identity']==rec['identity']
        assert state['epoch']==chosen['epoch']==rec['selection'][s.lower()+'_epoch']
        eq(state['normalized_mse'],chosen['normalized_mse'],s+' checkpoint')
        eq(state['normalized_mse'],epochs[state['epoch']-1][s+'_normalized_mse'],s+' log')
        assert set(state['weights'])==set(chosen['weights'])
        assert all(torch.equal(t,chosen['weights'][k]) and bool(torch.isfinite(t).all()) for k,t in state['weights'].items())
    return len(steps)

def physical_stats(y,p,mask,sd):
    e=p-y
    a,b=y[mask],p[mask]
    valid=mask.sum(1)
    def centered(x):
        return (x-(x*mask).sum(1,keepdims=True)/valid[:,None].clip(1))[mask]
    mse=float(np.mean((a-b)**2))
    q=mask[:,1:]&mask[:,:-1]
    re=np.diff(e,axis=1)[q]
    return dict(mae=float(np.abs(a-b).mean()),rmse=math.sqrt(mse),normalized_mse=mse/sd**2,
                ramp_mae=float(np.abs(re).mean()) if re.size else None,
                centered_mse=float(np.mean((centered(a.reshape(y.shape))-centered(b.reshape(p.shape)))**2)) if mask.all()
                    else float(np.mean((centered(y)-centered(p))**2)),
                amplitude_ratio=float(centered(p).std()/centered(y).std()) if centered(y).std()>0 else None)

def check_metrics(a,index):
    for k,m in index.items():
        slot,d,proj,day,t,segment=k
        s=slice(None) if day=='ALL' else slice(list(f.DAYS[f.DOMS[d]]).index(day),list(f.DAYS[f.DOMS[d]]).index(day)+1)
        get=lambda key:a[f'{slot}/{d}/{key}']
        j=f.TARGETS.index(t)
        y,p=get('truth')[s,:,j],get(proj)[s,:,j]
        night,daylight=get('night')[s],get('day')[s]
        if segment=='night_transition_pairs':
            mask=night[:,1:]^night[:,:-1]
            e=np.diff(p-y,axis=1)[mask]
            eq(m['ramp_mae'],float(np.abs(e).mean()) if e.size else None,k)
            continue
        msk={'all':np.ones_like(night),'day':daylight,'transition':~night&~daylight}[segment]
        assert msk.any()
        expected=physical_stats(y,p,msk,get('train_sd')[j])
        for name,v in expected.items():eq(v,m[name],k+(name,))

def guard(a,b):
    t=a['C/Val/truth'];sd=a['C/Val/train_sd']; day=a['C/Val/day']; out=[]
    for metric in ('mae','rmse','ramp_mae','pv_day_mae','pv_day_rmse','pv_day_ramp_mae'):
        jseq=(1,) if metric.startswith('pv_') else range(3)
        for j in jseq:
            mask=day if metric.startswith('pv_') else np.ones_like(day)
            values=[physical_stats(t[:,:,j],d['C/Val/raw'][:,:,j],mask,sd[j])[metric.replace('pv_day_','')] for d in (a,b)]
            x,y=values
            out.append(dict(target=f.TARGETS[j],metric=metric,candidate=x,reference=y,threshold=1.05*y,passed=x<=1.05*y))
    return out

def nmse(a,slot,domain):
    p=f'{slot}/{domain}/'
    return float(np.mean(np.square((a[p+'raw']-a[p+'truth'])/a[p+'train_sd'])))

def main():
    torch.set_num_threads(2)
    forecasts={};metrics={};results=[];timing=[];gates=[];checkpoint=[];keepers=[]
    begin=(RUN/'CAMPAIGN.lock').stat().st_mtime
    prev=begin
    for arm in f.ARMS:
        for seed in f.SEEDS:
            fid=f.fit_id(arm,seed);d=RUN/fid; rec=f.read(d/'COMPLETE.json')
            a,index,epochs,sel=f.load_fit(RUN,arm,seed);forecasts[arm,seed]=a;metrics[arm,seed]=index
            check_metrics(a,index)
            param_states=verify_checkpoints(d,rec,epochs)
            for row in epochs:
                e=row['epoch']
                lr=3e-5+(3e-4-3e-5)*.5*(1+math.cos(math.pi*(e-1)/19))
                eq(lr,row['lr'],f'{fid}/{e}/lr')
            for slot,dom in [('V','Val'),('C','Cold-Val')]:
                val=nmse(a,slot,dom)
                best=min(epochs,key=lambda x:x[slot+'_normalized_mse'])
                eq(val,best[slot+'_normalized_mse'],f'{fid}/{slot}/raw')
                checkpoint.append(dict(fit_id=fid,slot=slot,domain=dom,epoch=best['epoch'],raw_nmse=val))
            gate=guard(a,forecasts['E0',seed]);cold=nmse(a,'C','Cold-Val')
            ours=dict(arm=arm,seed=seed,eligible=all(x['passed'] for x in gate),gate=gate,
                      cold_normalized_mse=cold,v_epoch=sel['v_epoch'],c_epoch=sel['c_epoch'])
            eq(ours,sel,fid+' selection')
            results.append(ours)
            gates.extend(dict(fit_id=fid,arm=arm,seed=seed,**x) for x in gate)
            end=(d/'COMPLETE.json').stat().st_mtime
            epoch_sec=sum(x['seconds'] for x in epochs)
            timing.append(dict(fit_id=fid,status='PASS',epochs=20,committed_updates=20140,adamw_parameter_states=param_states,
                               start_proxy_HKT=datetime.fromtimestamp(prev,HK).isoformat(timespec='seconds'),
                               end_receipt_mtime_HKT=datetime.fromtimestamp(end,HK).isoformat(timespec='seconds'),
                               epoch_seconds=epoch_sec,receipt_interval_seconds=end-prev,
                               recovery_or_replay='UNKNOWN_UNLOGGED'))
            prev=end
            for n in ('COMPLETE.json',f.NAMES[1],f.NAMES[2]):
                payload=f.read(d/n)
                assert not any(k in json.dumps(payload) for k in ('PRIVATE KEY','ghp_','\\\\Users\\\\','D:\\\\'))
                out=HERE/'fits'/fid;out.mkdir(parents=True,exist_ok=True)
                (out/n).write_bytes((d/n).read_bytes())
            for n in ('V.pt','C.pt','LAST.pt','DEVELOPMENT_PREDICTIONS.npz','COLD_CURVES.svg'):
                p=d/n;keepers.append(dict(role='formal_run',relative_path=f'{fid}/{n}',bytes=p.stat().st_size,sha256=f.sha(p),
                                         reason='restricted checkpoint or mixed observations/predictions',transfer_permission='none'))
            print('PASS independent audit',fid,flush=True)
    ranking=[]
    for arm in f.ARMS:
        rr=[x for x in results if x['arm']==arm]
        v=[x['cold_normalized_mse'] for x in rr]
        ranking.append(dict(arm=arm,eligible=all(x['eligible'] for x in rr),mean=statistics.mean(v),
                            sample_sd=statistics.stdev(v),per_seed=dict(zip(map(str,f.SEEDS),v))))
    ranking.sort(key=lambda x:(not x['eligible'],x['mean'],x['arm']!='E0',x['arm']))
    winner=ranking[0]['arm']
    recomputed=dict(selected=winner,decision='NO_ENHANCEMENT' if winner=='E0' else 'CANDIDATE_FOR_REVIEW',
                    ranking=ranking,results=results)
    eq(recomputed,f.read(RUN/'SELECTION.json'),'selection')
    paired=[];val=defaultdict(list)
    for (arm,seed),index in metrics.items():
        for k,m in index.items():
            b=metrics['E0',seed][k]
            for key in FIELDS:
                x,y=m.get(key),b.get(key)
                if x is None or y is None:continue
                paired.append(dict(arm=arm,seed=seed,key=list(k),metric=key,value=x,E0=y,delta=x-y))
                val[arm,k,key].append(x-y)
    avg=[dict(arm=a,key=list(k),metric=m,mean=statistics.mean(v),sample_sd=statistics.stdev(v) if len(v)==2 else None,
              seed_count=len(v)) for (a,k,m),v in val.items()]
    eq(paired,f.read(RUN/'PAIRED_METRICS.json'),'paired rows')
    eq(avg,f.read(RUN/'PAIRED_SUMMARY.json'),'paired aggregate')
    spec={'E1':[(t,'all','centered_mse') for t in f.TARGETS],
          'E2':[('Wind','all','ramp_mae'),('PV','day','ramp_mae'),('Load','all','ramp_mae')],
          'E3':[('Load','all','amplitude_ratio')],
          'E4':[(t,'all','normalized_mse') for t in f.TARGETS]}
    mechanisms=[]
    for arm in f.ARMS[1:]:
        for s in f.SEEDS:
            for t,seg,k in spec[arm]:
                def metric(g):
                    m=metrics[g,s]
                    if arm=='E3':
                        v=[m['C','Cold-Val','raw',d,t,seg][k] for d in f.DAYS[:5]]
                        return statistics.mean(abs(x-1) for x in v if x is not None)
                    return m['C','Cold-Val','raw','ALL',t,seg][k]
                x,y=metric(arm),metric('E0')
                mechanisms.append(dict(arm=arm,seed=s,target=t,segment=seg,metric=k,
                      definition='mean daily abs(amplitude_ratio-1)' if arm=='E3' else k,candidate=x,E0=y,delta=x-y))
    eq(mechanisms,f.read(RUN/'MECHANISM_EVIDENCE.json'),'mechanisms')
    for n in ('SELECTION.json','MECHANISM_EVIDENCE.json','PAIRED_METRICS.json','PAIRED_SUMMARY.json'):
        (HERE/n).write_bytes((RUN/n).read_bytes())
    dump('SELECTION_RECOMPUTED.json',recomputed)
    table('CHECKPOINT_SELECTION.csv',checkpoint);table('VAL_GUARDRAILS.csv',gates)
    table('FIT_TIMING_AND_RECOVERY.csv',timing);table('LOCAL_ONLY_RUN_ASSETS.csv',keepers)
    dump('INDEPENDENT_AUDIT_RECEIPT.json',dict(fits=10,epochs=200,committed_updates=201400,planned_updates=201400,
         sum_epoch_seconds=sum(r['epoch_seconds'] for r in timing),campaign_lock_to_final_selection_seconds=(RUN/'SELECTION.json').stat().st_mtime-begin,
         recovery_or_extra_updates='No recovery journal in provided output; total physical replay and count unknown',
         guardrails=len(gates),pair_rows=len(paired),pair_summary_rows=len(avg),mechanism_rows=len(mechanisms),
         last_optimizer_steps_per_active_state=20140,selected=winner,final_test='SEALED',
         test_payload_reads=0,test_predictions=0,test_metrics=0,new_fits=0,new_predictions=0))
    print('PASS selection, paired and mechanism outputs:',winner,flush=True)
if __name__=='__main__':main()

