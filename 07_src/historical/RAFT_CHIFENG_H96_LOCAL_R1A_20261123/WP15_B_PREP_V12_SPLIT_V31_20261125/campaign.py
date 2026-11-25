"""V3.1 development-only manual campaign. The old V1.1 command is retired."""
import argparse
from collections import defaultdict
import hashlib
import math
import statistics
import time
import numpy as np
import torch
from campaign_base import (HERE,ROOT,WP14,ARMS,SEEDS,LOCK_SCOPE,H,create,forward,loss,registry,cuda,
    write,read,digest,rate,errors,normalized_mse,atomic_save,resume_state,snapshot,epoch_commit,
    configuration,projections,evaluate,completed,lock_file,step,DevelopmentInput,DOMS)
from derive import NPZ

def advance(slots,model,epoch,v,c):
    for key,x in [('V',v),('C',c)]:
        if not math.isfinite(x) or x<0:raise ValueError('Invalid normalized MSE')
        if key not in slots or x<slots[key]['normalized_mse']:
            slots[key]=dict(epoch=epoch,normalized_mse=x,weights=snapshot(model))

@torch.inference_mode()
def val_predict(d,model,arm):
    model.eval()
    p=forward(model,arm,d.input(d.val)).cpu().numpy()
    return p,p*d.ps+d.pm

def protection(y,p,e0,day):
    if (y.shape!=p.shape or p.shape!=e0.shape or y.shape!=(7,96,3) or day.shape!=(7,96) or
       not day.any() or not (day[:,1:]&day[:,:-1]).any() or not all(np.isfinite(v).all() for v in (y,p,e0))):
        raise ValueError('Invalid paired seven-day protection')
    a,b=errors(y,p,day),errors(y,e0,day)
    out=[]
    for key in ('mae','rmse','ramp_mae','pv_day_mae','pv_day_rmse','pv_day_ramp_mae'):
        for i,(x,y) in enumerate(zip(np.atleast_1d(a[key]),np.atleast_1d(b[key]))):
            if not (np.isfinite(x) and np.isfinite(y) and x>=0 and y>=0):raise ValueError(key)
            target='PV' if key.startswith('pv_') else ('Wind','PV','Load')[i]
            out.append(dict(target=target,metric=key,candidate=float(x),reference=float(y),
                            threshold=float(1.05*y),passed=bool(x<=1.05*y)))
    return out

def select(records):
    if sorted((x['arm'],x['seed']) for x in records)!=sorted((a,s) for a in ARMS for s in SEEDS):
        raise ValueError('Exact dual-seed matrix missing')
    out=[]
    for arm in ARMS:
        r=[next(x for x in records if x['arm']==arm and x['seed']==s) for s in SEEDS]
        vals=[x['cold_normalized_mse'] for x in r]
        if any(not math.isfinite(x) or x<0 for x in vals):raise ValueError('Invalid selection score')
        ok=all(x['eligible'] for x in r)
        if arm=='E0' and not ok:raise ValueError('E0 invalid')
        out.append(dict(arm=arm,eligible=ok,mean=math.fsum(vals)/len(vals),sample_sd=statistics.stdev(vals),
                        per_seed=dict(zip(SEEDS,vals))))
    out.sort(key=lambda x:(not x['eligible'],x['mean'],x['arm']!='E0',x['arm']))
    return dict(selected=out[0]['arm'],decision='NO_ENHANCEMENT' if out[0]['arm']=='E0' else 'CANDIDATE_FOR_REVIEW',
                ranking=out,results=records)

def reporting(d,normalized,p):
    arrays={};metrics=[]
    truth=d.p[d.idx]; day=d.day[d.idx]; night=d.night[d.idx]
    positive,phys=projections(p,night)
    for dom,s in DOMS.items():
        for key,v in dict(normalized_raw=normalized,raw=p,nonnegative=positive,night_projected=phys,truth=truth,
                          day=day,night=night,dates=d.dates).items(): arrays[f'{dom}/{key}']=v[s]
        arrays[f'{dom}/train_sd']=d.ps
        for name,v in [('raw',p),('nonnegative',positive),('night_projected',phys)]:
            metrics.extend(dict(domain=dom,projection=name,**r)
                for r in evaluate(truth[s],v[s],d.ps,day[s],night[s],d.dates[s]))
            ep=np.diff(v[s,:,1],axis=1)-np.diff(truth[s,:,1],axis=1)
            edge=night[s,1:]^night[s,:-1]
            for date,i in [('ALL',slice(None))]+[(dt,slice(j,j+1)) for j,dt in enumerate(d.dates[s])]:
                e=ep[i][edge[i]]
                metrics.append(dict(domain=dom,projection=name,target='PV',segment='night_transition_pairs',date=str(date),
                    ramp_points=int(len(e)),ramp_mae=float(abs(e).mean()) if len(e) else None,
                    ramp_rmse=float(np.sqrt(np.square(e).mean())) if len(e) else None))
    return arrays,metrics

def reference_prediction(e0_dir,expected,d):
    rec=completed(e0_dir,expected)
    if rec is None or not rec['eligible']:raise ValueError('Same-seed E0 receipt missing or invalid')
    with np.load(e0_dir/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as z:
        for name,value in dict(truth=d.p[d.idx],day=d.day[d.idx],night=d.night[d.idx],dates=d.dates,train_sd=d.ps).items():
            np.testing.assert_array_equal(z[f'C/Val/{name}'],value)
        p=z['C/Val/raw']
    score=normalized_mse(d.p[d.idx[:5]],p[:5],d.ps)
    if not math.isclose(score,rec['cold_normalized_mse'],rel_tol=1e-6,abs_tol=1e-7):raise ValueError('E0 raw scores differ')
    return p

def fit(directory,row,cfg,d,identity,reference):
    existing=completed(directory,identity)
    if existing is not None:return existing
    directory.mkdir(exist_ok=True)
    if any('.stage.' in f.name or f.suffix=='.tmp' for f in directory.iterdir()):
        raise ValueError('Interrupted staged write. Inspect preserved evidence.')
    last=directory/'LAST.pt'
    if not last.exists() and any(directory.iterdir()):raise ValueError('Unrecognized Fit state')
    arm,seed=row['arm'],int(row['seed'])
    model=create(arm,seed,cfg,'cuda')
    opt=torch.optim.AdamW(model.parameters(),lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
    slots,log,start={},[],1
    if last.exists():
        state=resume_state(last,model,opt,identity,'cuda')
        slots,log,start=state['slots'],state['log'],state['epoch']+1
        if set(slots)!={'V','C'} or len(log)!=start-1 or not 2<=start<=21:raise ValueError('V/C epoch state mismatch')
    truth=d.p[d.idx]
    for epoch in range(start,cfg['epochs']+1):
        t=time.perf_counter()
        opt.param_groups[0]['lr']=rate(cfg,epoch)
        order=np.random.default_rng(seed*100000+epoch).permutation(len(d.train))
        model.train()
        values=defaultdict(list)
        for i in range(0,len(order),32):
            pos=order[i:i+32]
            for k,v in step(arm,model,opt,d.train_batch(pos),cfg).items():
                values[k].append((v,len(pos)))
        steps=(len(order)+31)//32
        if steps!=1007 or len(pos)!=17:raise ValueError('Frozen update budget')
        _,p=val_predict(d,model,arm)
        v=normalized_mse(truth,p,d.ps); c=normalized_mse(truth[:5],p[:5],d.ps)
        advance(slots,model,epoch,v,c)
        log.append(dict(epoch=epoch,updates=steps,lr=rate(cfg,epoch),V_normalized_mse=v,C_normalized_mse=c,
            seconds=time.perf_counter()-t,**{k:sum(x*n for x,n in v)/sum(n for _,n in v) for k,v in values.items()}))
        epoch_commit(last,model,opt,identity,epoch,slots,log)
        print(row['fit_id'],epoch,flush=True)
    arrays={}; metrics=[]; guards=None
    for slot,s in slots.items():
        model.load_state_dict(s['weights'])
        atomic_save(directory/(slot+'.pt'),dict(identity=identity,**s))
        n,p=val_predict(d,model,arm)
        if slot=='C':
            guards=protection(truth,p,p if arm=='E0' else reference,d.day[d.idx])
        a,m=reporting(d,n,p)
        arrays.update({f'{slot}/{k}':v for k,v in a.items()}); metrics.extend(dict(slot=slot,**z) for z in m)
    import os
    temp=directory/'predictions.tmp'
    with temp.open('wb') as f:
        np.savez_compressed(f,**arrays)
        f.flush();os.fsync(f.fileno())
    temp.replace(directory/'DEVELOPMENT_PREDICTIONS.npz')
    from plot_cold import save_curves
    tmp_plot=directory/'curves.tmp'
    save_curves(tmp_plot,d,arrays)
    tmp_plot.replace(directory/'COLD_CURVES.svg')
    write(directory/'VALIDATION_METRICS.json',metrics)
    write(directory/'EPOCH_LOG.json',log)
    selection=dict(arm=arm,seed=seed,eligible=all(r['passed'] for r in guards),gate=guards,
        cold_normalized_mse=slots['C']['normalized_mse'],v_epoch=slots['V']['epoch'],c_epoch=slots['C']['epoch'])
    outputs={n:digest(directory/n) for n in ('LAST.pt','V.pt','C.pt','EPOCH_LOG.json','DEVELOPMENT_PREDICTIONS.npz',
                                            'VALIDATION_METRICS.json','COLD_CURVES.svg')}
    write(directory/'COMPLETE.json',dict(identity=identity,outputs=outputs,selection=selection))
    return selection

def paired(root,rows):
    all_rows={}
    for r in rows:
        key=(r['arm'],int(r['seed']))
        metrics=read(root/r['fit_id']/'VALIDATION_METRICS.json')
        all_rows[key]={tuple(m[k] for k in ('slot','domain','projection','date','target','segment')):m for m in metrics}
    pairs=[]; summaries=defaultdict(list)
    for (arm,s),v in all_rows.items():
        for k,m in v.items():
            ref=all_rows['E0',s][k]
            for n in ('mae','rmse','normalized_mse','ramp_mae','centered_mse','amplitude_ratio'):
                if m.get(n) is None or ref.get(n) is None:continue
                diff=m[n]-ref[n]
                pairs.append(dict(arm=arm,seed=s,key=k,metric=n,value=m[n],E0=ref[n],delta=diff))
                summaries[arm,k,n].append(diff)
    mechanism=[]
    for arm in ARMS[1:]:
        for seed in SEEDS:
            def block(group,target,segment,metric,daily=False,transform=lambda a:a):
                ref=all_rows[group,seed]
                v=[transform(row[metric]) for (sl,dom,proj,date,t,part),row in ref.items()
                   if sl=='C' and dom=='Cold-Val' and proj=='raw' and (date!='ALL')==daily
                   and t==target and part==segment and row.get(metric) is not None]
                return statistics.mean(v) if v else None
            spec=({'E1':[(t,'all','centered_mse',False) for t in ('Wind','PV','Load')],
                   'E2':[('Wind','all','ramp_mae',False),('PV','day','ramp_mae',False),('Load','all','ramp_mae',False)],
                   'E3':[('Load','all','amplitude_ratio',True)],
                   'E4':[(t,'all','normalized_mse',False) for t in ('Wind','PV','Load')]})[arm]
            for target,seg,key,daily in spec:
                fun=(lambda a:abs(a-1)) if arm=='E3' else (lambda a:a)
                x=block(arm,target,seg,key,daily,fun); y=block('E0',target,seg,key,daily,fun)
                mechanism.append(dict(arm=arm,seed=seed,target=target,segment=seg,metric=key,
                      definition='mean daily abs(amplitude_ratio-1)' if arm=='E3' else key,
                      candidate=x,E0=y,delta=x-y if x is not None and y is not None else None))
    write(root/'MECHANISM_EVIDENCE.json',mechanism)
    write(root/'PAIRED_METRICS.json',pairs)
    write(root/'PAIRED_SUMMARY.json',[dict(arm=a,key=k,metric=n,mean=statistics.mean(v),
      sample_sd=statistics.stdev(v) if len(v)==2 else None,seed_count=len(v)) for (a,k,n),v in summaries.items()])

def launch():
    cuda()
    lock=HERE/'RELEASE_BINDING.json'
    binding=read(lock)
    if binding.get('scope')!=LOCK_SCOPE or any(digest(HERE/n)!=h for n,h in binding['files'].items()):
        raise ValueError('V1.2 release identity differs')
    rows=registry()
    cfg=read(HERE/'RUN_CONFIG.json')
    if cfg!=dict(configuration()[0],arms=list(ARMS),seeds=list(SEEDS)):raise ValueError('Inherited optimization config differs')
    parent=HERE/'manual_runs_v12_v31_seed42_3407'
    parent.mkdir(exist_ok=True)
    def identity(r):return dict(scope=LOCK_SCOPE,row=r,release=digest(lock))
    with lock_file(parent/'CAMPAIGN.lock'):
        dev=DevelopmentInput()
        base={}; results=[]
        for r in rows:
            seed=int(r['seed'])
            e0=base.get(seed)
            if r['arm']!='E0' and e0 is None:raise ValueError('E0 must be verified first')
            ident=identity(r)
            if r['arm']!='E0':
                e0_row=next(x for x in rows if x['arm']=='E0' and x['seed']==r['seed'])
                ident['e0_receipt']=digest(parent/e0_row['fit_id']/'COMPLETE.json')
            results.append(fit(parent/r['fit_id'],r,cfg,dev,ident,e0))
            if r['arm']=='E0':base[seed]=reference_prediction(parent/r['fit_id'],ident,dev)
        paired(parent,rows)
        write(parent/'SELECTION.json',select(results))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--researcher-launch-wp15b-v12-v31',action='store_true')
    if not parser.parse_args().researcher_launch_wp15b_v12_v31:parser.exit(2,'PREPARATION_ONLY. Manual launch required.\n')
    launch()
