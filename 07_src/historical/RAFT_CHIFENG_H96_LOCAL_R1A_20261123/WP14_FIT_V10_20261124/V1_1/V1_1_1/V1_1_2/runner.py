"""Nine-fit WP14 runner. Default and rejected manual gates touch no real data or output."""
import argparse
import csv
import io
import itertools
import json
import math,os
from uuid import uuid4
from zipfile import ZipFile,ZIP_STORED
import msvcrt
from pathlib import Path

import numpy as np
import torch

from core import HERE,WP11,N,END,L,H,ARMS,GRID,development,Model,solar,digest,target_freeze,ROOT
from cache import query_indices,get_cache,pack_windows,trajectories,binding
from multiscale import MultiScale,train_scale
from assets import csv_out,write
from identity import dependencies
from hashlib import sha256

SCOPE='WP14-FIT-V112-B012-S0-S2'
TARGET='Phys-v1.1-PVnonneg'
LABEL_PATH=ROOT.parent/'ECF_DATA_ROOT/12_CHIFENG_COLDWAVE_DEFINITION_SENSITIVITY_20261111/DAILY_CROSS_LABELS.csv'
LABEL_SHA='8075bfa0d79cb6a31a2ec6d9d598b4430056b0b77610f2bb996851de204bd8a5'

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def configuration():
    c=read(HERE/'B0_B1_B2_CONFIG.yaml')
    matrix=rows(HERE/'B0_B1_B2_TASK_REGISTRY.csv')
    expected=[(f'{a}-s{s}',a,s) for a,s in itertools.product(ARMS,range(3))]
    got=[(r['fit_id'],r['arm'],int(r['seed'])) for r in matrix]
    if (got!=expected or c['arms']!=list(ARMS) or c['seeds']!=[0,1,2] or
        c['target']!=TARGET or c['periods']!=[4,2,1] or c['k']!=20 or c['batch']!=32 or
        c['temperature']!=.1 or c['checkpoint_every_epochs']!=1 or c['weather_future']!='Oracle' or
        c['horizon']!=96 or c['history']!=720 or c['ordinary_limit']!=1.05 or
        any((float(r['lr']),int(r['epochs']),int(r['batch']))!=(c['learning_rate'],c['epochs'],c['batch'])
            for r in matrix)):
        raise ValueError('Frozen task matrix mismatch')
    return c,matrix

def verify_launch(action):
    if action!=SCOPE:raise PermissionError('PREPARATION_ONLY')
    if target_freeze()['status']!='FROZEN':
        raise PermissionError('PREPARATION_ONLY: PV solar provenance unresolved')
    manifest=HERE/'RELEASE_INPUTS_SHA256.json'
    for name,h in read(manifest).items():
        p=(HERE/name).resolve()
        if HERE not in p.parents or digest(p)!=h:raise PermissionError('Release file identity differs')
    evidence=read(HERE/'FINAL_ACCEPTANCE.json')
    if evidence.get('status')!='ENGINEERING_READY' or evidence.get('real_updates')!=0:
        raise PermissionError('PREPARATION_ONLY: release has not passed engineering acceptance')
    if dependencies()!=read(HERE/'DEPENDENCY_FINGERPRINTS.json'):
        raise PermissionError('Dependency fingerprints differ')

def ready_model(seed,c,device):
    torch.manual_seed(seed)
    return Model(c['width'],c['dropout']).to(device)

def atomic_save(p,data):
    tmp=p.with_name(p.name+'.stage.'+uuid4().hex)
    try:
        with tmp.open('xb') as f:
            if p.name=='LAST.pt':
                buf=io.BytesIO()
                torch.save(data,buf)
                payload=buf.getvalue()
                with ZipFile(f,'w',compression=ZIP_STORED) as z:
                    z.writestr('state.pt',payload)
                    z.writestr('SHA256',sha256(payload).hexdigest())
            else:
                torch.save(data,f)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(p)
    except BaseException:
        if tmp.exists():
            tmp.rename(tmp.with_name(tmp.name+'.quarantine'))
        raise

def isolate_checkpoint_staging(d):
    for path in d.glob('*.stage.*'):
        if not path.name.endswith('.quarantine'):
            path.rename(path.with_name(path.name+'.quarantine'))

def snapshot(model):
    return {k:v.detach().cpu().clone() for k,v in model.state_dict().items()}

def rate(c,epoch):
    start,end=c['learning_rate'],c['minimum_learning_rate']
    return end+(start-end)*(.5+.5*math.cos(math.pi*(epoch-1)/(c['epochs']-1)))

def resume_state(p,model,opt,identity,device):
    with ZipFile(p) as z:
        data=z.read('state.pt')
        if sha256(data).hexdigest()!=z.read('SHA256').decode():
            raise ValueError('Checkpoint payload fingerprint differs')
    current=torch.load(io.BytesIO(data),weights_only=True,map_location='cpu')
    if current['identity']!=identity:raise ValueError('Resume identity differs')
    model.load_state_dict(current['model'])
    opt.load_state_dict(current['optimizer'])
    torch.set_rng_state(current['rng'])
    if device=='cuda':torch.cuda.set_rng_state(current['cuda_rng'])
    return current

def errors(y,p,daylight):
    err=p-y
    mae=np.abs(err).mean((0,1))
    rmse=np.sqrt((err**2).mean((0,1)))
    ramp=np.abs(np.diff(err,axis=1)).mean((0,1))
    cube=np.sum((y-y.mean((0,1)))**2,axis=(0,1))
    r2=np.divide(np.sum(err**2,axis=(0,1)),cube,out=np.full(3,np.nan),where=cube>0)
    return dict(mae=mae,rmse=rmse,ramp_mae=ramp,r2=(1-r2),
                pv_day_mae=float(np.abs(err[:,:,1][daylight]).mean()),
                pv_day_rmse=float(np.sqrt((err[:,:,1][daylight]**2).mean())),
                pv_day_ramp_mae=float(np.abs(np.diff(err[:,:,1],axis=1))[daylight[:,1:]&daylight[:,:-1]].mean()))

def plain(metrics):
    return {k:[None if not np.isfinite(a) else float(a) for a in v] if isinstance(v,np.ndarray) else v
            for k,v in metrics.items()}

def normalized_mse(truth,prediction,train_sd):
    truth,prediction,train_sd=(np.asarray(a,dtype=np.float64) for a in (truth,prediction,train_sd))
    if (truth.shape!=prediction.shape or truth.ndim!=3 or truth.shape[1:]!=(H,3)
        or len(truth)==0 or train_sd.shape!=(3,) or np.any(train_sd<=0)
        or not all(np.isfinite(a).all() for a in (truth,prediction,train_sd))):
        raise ValueError('Normalized MSE requires a finite [days,H96,3] domain and positive Train scale')
    value=float(np.square((prediction-truth)/train_sd).mean())
    if not math.isfinite(value):raise ValueError('Normalized MSE is nonfinite')
    return value

def slot_better(slots,slot,value):
    if slot not in ('O','C') or not math.isfinite(value) or value<0:
        raise ValueError('Invalid Checkpoint metric')
    return slot not in slots or value<slots[slot]['normalized_mse']

def select_c(results):
    candidates=[]
    for arm in ARMS:
        group=[r for r in results if r['arm']==arm]
        if sorted(r['seed'] for r in group)!=[0,1,2]:
            raise ValueError(f'Seed identity differs for {arm}')
        values=[r['cold_normalized_mse'] for r in group]
        if not all(math.isfinite(v) and v>=0 for v in values):
            raise ValueError('Invalid Cold normalized MSE')
        if all(r['ordinary_eligible'] for r in group):
            candidates.append((math.fsum(values)/3,arm))
    return min(candidates)[1] if candidates else 'NO-GO'

def diagnostic_metrics(truth,pred,daylight,sd,lag):
    m=errors(truth,pred,daylight)
    m['normalized_mse']=normalized_mse(truth,pred,sd)
    m['max_target_normalized_rmse']=float(np.max(m['rmse']/sd))
    for key in ('mae','ramp_mae'):
        m[f'{key}_relative_to_lag96']=np.divide(m[key],lag[key],
            out=np.full(3,np.nan),where=lag[key]>0)
    return m

def normalized_batch(data,q,raw_scale,weather_scale,arm,bank,cache,domain,positions,device):
    def ten(x):return torch.as_tensor(x,dtype=torch.float32,device=device)
    p,w,u,c=pack_windows(data,q)
    pm,ps=raw_scale
    wm,ws=weather_scale
    values=trajectories(arm,bank,cache,domain,positions)
    return (ten((p-pm)/ps),ten((w-wm)/ws),ten((u-wm)/ws),ten(c)),(
        None if values is None else tuple(ten(v) for v in values))

@torch.no_grad()
def predict(model,arm,data,indices,scalers,bank,cache,domain,device):
    if domain not in ('Ordinary Val','Cold-Val'):raise PermissionError('Development evaluation only')
    model.eval()
    result=[]
    for i in range(0,len(indices),32):
        pos=np.arange(i,min(i+32,len(indices)))
        p,sc=normalized_batch(data,indices[pos],*scalers,arm,bank,cache,domain,pos,device)
        result.append(model(*p,arm=arm,scales=sc).cpu().numpy())
    pm,ps=scalers[0]
    y=np.concatenate(result)*ps+pm
    if not np.isfinite(y).all():raise ValueError('Nonfinite prediction')
    return y

def label_strata():
    if digest(LABEL_PATH)!=LABEL_SHA:raise ValueError('Frozen labels differ')
    label=rows(LABEL_PATH)
    if [x['date'] for x in label]!=GRID[::H].astype('datetime64[D]').astype(str).tolist():
        raise ValueError('Development label timeline differs')
    return {r['date']:r for r in label}

def export_strata(d,estimates,info,labels):
    records=[]
    for (slot,dom),p in estimates.items():
        y,day,_,dates=info[dom]
        for scheme in ('ECF-B2','GB/T 20484-2017'):
            if scheme=='ECF-B2':
                flags=[{'COLD':'positive','NONCOLD':'negative','NOT_COLD':'negative','NON_COLD':'negative',
                        'NORMAL':'negative','UNDETERMINED':'unknown'}[labels[t]['cold_label']] for t in dates]
            else:
                flags=[{'0':'negative','1':'positive'}[labels[t]['gb_trigger_history']]
                       if labels[t]['gb_valid']=='True' else 'unknown' for t in dates]
            for flag in ('positive','negative','unknown'):
                use=np.asarray([x==flag for x in flags])
                metric=plain(errors(y[use],p[use],day[use])) if use.any() else None
                records.append(dict(slot=slot,domain=dom,scheme=scheme,group=flag,days=int(use.sum()),
                                    metrics=json.dumps(metric,ensure_ascii=False)))
    csv_out(d/'ECF_GB_POSTHOC.csv',records)

def ordinary_reference(seed,info):
    y,day,_,dates=info['Ordinary Val']
    path=HERE/f'BASELINE_Multi_{seed}.npz'
    with np.load(path,allow_pickle=False) as z:
        if str(z['target_version'])!=TARGET or list(z['dates'])!=list(dates):
            raise ValueError('Baseline validation identity differs')
        if z['prediction'].shape!=y.shape or not np.isfinite(z['prediction']).all():
            raise ValueError('Baseline predictions invalid')
        return errors(y,z['prediction'],day)

def ordinary_pass(candidate,baseline,*,candidate_target,baseline_target,candidate_dates,baseline_dates):
    a_dates=list(candidate_dates)
    if (candidate_target!=TARGET or baseline_target!=TARGET or not a_dates
        or a_dates!=list(baseline_dates)
        or a_dates!=GRID[N:331*96:96].astype("datetime64[D]").astype(str).tolist()):
        return False
    metrics={'mae':(3,),'rmse':(3,),'ramp_mae':(3,),
             'pv_day_mae':(),'pv_day_rmse':(),'pv_day_ramp_mae':()}
    for key,shape in metrics.items():
        if key not in candidate or key not in baseline:return False
        a,b=np.asarray(candidate[key],dtype=float),np.asarray(baseline[key],dtype=float)
        if (a.shape!=shape or b.shape!=shape or not np.isfinite(a).all() or not np.isfinite(b).all()
            or np.any(a<0) or np.any(b<0) or np.any(a>1.05*b)):
            return False
    return True

def run_fit(d,row,c,data,indices,scalers,bank,cache,cache_hash,device):
    arm,seed=row['arm'],int(row['seed'])
    reference=dict(row=row,cache_sha256='none' if arm=='B0' else cache_hash,configuration=c,
                   scope=SCOPE,target=TARGET,checkpoint_metric='normalized_mse',release_sha256=digest(HERE/'RELEASE_INPUTS_SHA256.json'))
    done=d/'COMPLETE.json'
    if done.exists():
        receipt=read(done)
        if receipt['identity']!=reference or any(digest(d/p)!=h for p,h in receipt['outputs_sha256'].items()):
            raise ValueError('Completed Fit identity differs')
        return receipt['selection']
    started=d/'LAST.pt'
    d.mkdir(exist_ok=True)
    isolate_checkpoint_staging(d)
    model=ready_model(seed,c,device)
    opt=torch.optim.AdamW(model.parameters(),lr=c['learning_rate'],weight_decay=c['weight_decay'])
    slots,log={},[]
    begin=1
    if started.exists():
        state=resume_state(started,model,opt,reference,device)
        slots,log=state['slots'],state['log']
        begin=state['epoch']+1
    elif any(not p.name.endswith('.quarantine') for p in d.iterdir()):
        raise ValueError('No complete checkpoint in existing task directory')
    train=indices['Train']
    pm,ps=scalers[0]
    info={}
    for dom,ix in indices.items():
        if dom=='Train':continue
        target=ix[:,None]+L+np.arange(H)
        y=data.power[target]
        daylight=solar(data.times[target])>0
        lag=data.power[target-H]
        info[dom]=(y,daylight,errors(y,lag,daylight),data.times[target[:,0]].astype('datetime64[D]').astype(str))
    for epoch in range(begin,c['epochs']+1):
        model.train()
        for params in opt.param_groups:params['lr']=rate(c,epoch)
        order=np.random.default_rng(seed*100000+epoch).permutation(len(train))
        sq=0.0
        count=0
        grad_max=0.0
        scale_grad=None
        for i in range(0,len(order),c['batch']):
            pos=order[i:i+c['batch']]
            q=train[pos]
            x,sc=normalized_batch(data,q,*scalers,arm,bank,cache,'Train',pos,device)
            y=torch.as_tensor((data.power[q[:,None]+L+np.arange(H)]-pm)/ps,dtype=torch.float32,device=device)
            opt.zero_grad(set_to_none=True)
            loss=(model(*x,arm=arm,scales=sc)-y).square().mean()
            if not bool(torch.isfinite(loss)):raise ValueError('Nonfinite training loss')
            loss.backward()
            sg=model.retrieval.scale_logits.grad
            scale_grad=sg.detach().cpu().tolist() if sg is not None else None
            norm=torch.nn.utils.clip_grad_norm_(model.parameters(),c['gradient_clip_l2'],error_if_nonfinite=True)
            grad_max=max(grad_max,float(norm))
            opt.step()
            count+=y.numel()
            sq+=float(loss.detach())*y.numel()
        record=dict(epoch=epoch,optimizer_updates=epoch*math.ceil(len(train)/c['batch']),
                    lr=rate(c,epoch),train_mse=sq/count,grad_max=grad_max,
                    last_batch_scale_gradient=scale_grad)
        for slot,dom in [('O','Ordinary Val'),('C','Cold-Val')]:
            truth,day,lag,_=info[dom]
            pred=predict(model,arm,data,indices[dom],scalers,bank,cache,dom,device)
            if len(truth)!=len(indices[dom]):raise ValueError('Incomplete validation domain')
            metrics=diagnostic_metrics(truth,pred,day,ps,lag)
            value=metrics['normalized_mse']
            record[f'{slot}_normalized_mse']=value
            record[f'{slot}_metrics']=json.dumps(plain(metrics),ensure_ascii=False)
            if slot_better(slots,slot,value):
                slots[slot]=dict(epoch=epoch,normalized_mse=value,weights=snapshot(model),last_batch_scale_gradient=scale_grad)
        log.append(record)
        state=dict(epoch=epoch,identity=reference,model=snapshot(model),optimizer=opt.state_dict(),
                   rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state() if device=='cuda' else None,
                   log=log,slots=slots)
        atomic_save(started,state)
        csv_out(d/'EPOCH_LOG.csv',log)
        print(row['fit_id'],epoch,f'train={record["train_mse"]:.6g}',flush=True)
    csv_out(d/'EPOCH_LOG.csv',log)
    estimates,arr,cross,scale_audit={}, {}, [], []
    for slot,selected in slots.items():
        model.load_state_dict(selected['weights'])
        atomic_save(d/f'{slot}.pt',dict(identity=reference,**selected))
        alpha=model.retrieval.scale_weights().detach().cpu().numpy() if arm!='B0' else None
        if alpha is not None and (not np.isfinite(alpha).all() or not np.allclose(alpha.sum(1),3)):
            raise ValueError('Scale weights invalid')
        scale_audit.append(dict(fit=row['fit_id'],seed=seed,slot=slot,epoch=selected['epoch'],
                         targets=['Wind','PV','Load'],periods=['P4','P2','P1'],
                         alpha=None if alpha is None else alpha.tolist(),
                         sum=None if alpha is None else alpha.sum(1).tolist(),
                         finite=None if alpha is None else bool(np.isfinite(alpha).all()),
                         last_batch_gradient=selected['last_batch_scale_gradient']))

        for domain,(truth,day,lag,dates) in info.items():
            pred=predict(model,arm,data,indices[domain],scalers,bank,cache,domain,device)
            estimates[slot,domain]=pred
            cross.append(dict(slot=slot,domain=domain,epoch=selected['epoch'],
                              metrics=plain(diagnostic_metrics(truth,pred,day,ps,lag))))
            arr.update({f'{slot}/{domain}/pred':pred,f'{domain}/truth':truth,f'{domain}/dates':dates})
    np.savez_compressed(d/'DEVELOPMENT_PREDICTIONS.npz',**arr)
    write(d/'CHECKPOINT_CROSS_EVALUATION.json',cross)
    write(d/'SCALE_WEIGHTS_O_C.json',scale_audit)
    export_strata(d,estimates,info,label_strata())
    ref=ordinary_reference(seed,info)
    y,day,_,_=info['Ordinary Val']
    comp=errors(y,estimates['C','Ordinary Val'],day)
    dates=info['Ordinary Val'][3]
    eligible=ordinary_pass(comp,ref,candidate_target=TARGET,baseline_target=TARGET,
                           candidate_dates=dates,baseline_dates=dates)
    selection=dict(fit=row['fit_id'],arm=arm,seed=seed,ordinary_eligible=eligible,
                  ordinary_reference='Reevaluated WP11 Multi Checkpoint-O matched seed and derived target',
                  ordinary_metrics=plain(comp),ordinary_reference_metrics=plain(ref),
                  cold_normalized_mse=slots['C']['normalized_mse'],o_epoch=slots['O']['epoch'],c_epoch=slots['C']['epoch'])
    files={p.name:digest(p) for p in d.iterdir() if p.is_file() and not p.name.endswith('.quarantine')}
    write(done,dict(identity=reference,outputs_sha256=files,selection=selection))
    return selection

def manual_run():
    c,matrix=configuration()
    out=HERE/'manual_formal_runs_v112'
    out.mkdir(exist_ok=True)
    with (out/'BATCH.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            device='cuda'
            torch.set_num_threads(2)
            data=development('formal-development')
            indices={d:query_indices(d) for d in ('Train','Ordinary Val','Cold-Val')}
            if len(indices['Train'])!=24433:raise ValueError('Train query count differs')
            ps=train_scale(data.power[:N])
            wm,ws=train_scale(data.weather[:N])
            wm[5:7]=0
            ws[5:7]=1
            bank=cache=cache_hash=None
            results=[]
            for r in matrix:
                if r['arm']!='B0' and bank is None:
                    bank=MultiScale(data,device)
                    p=HERE/'FROZEN_RETRIEVAL_B1_B2'
                    cache=get_cache(p,data,bank,indices)
                    cache_hash=digest(p/'COMPLETE.json')
                results.append(run_fit(out/r['fit_id'],r,c,data,indices,(ps,(wm,ws)),bank,cache,cache_hash,device))
            write(out/'SELECTION.json',dict(results=results,selected=select_c(results),
                  qualifier='One Cold development episode; no independent test'))
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--researcher-launch',choices=[SCOPE])
    args=parser.parse_args()
    verify_launch(args.researcher_launch)
    manual_run()

if __name__=='__main__':main()

