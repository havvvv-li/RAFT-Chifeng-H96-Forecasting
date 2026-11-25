"""WP15-B frozen development-only campaign and atomic epoch transactions."""
import argparse
import csv
import json
import math
import msvcrt
import os
import time
import sys
from hashlib import sha256
from collections import defaultdict
from pathlib import Path

from model import HERE,ROOT,WP14,ARMS,H,L,create,forward,loss,phase_weights
import numpy as np
import torch
from core import development,solar,digest,N,END,GRID
from runner import (configuration,atomic_save,resume_state,snapshot,rate,slot_better,errors,
                    normalized_mse,ordinary_pass,ordinary_reference,plain)
from cache import query_indices,pack_windows
from multiscale import train_scale

DOMS=('Ordinary Val','Cold-Val')
TARGET='Phys-v1.1-PVnonneg'
LOCK_SCOPE='WP15-B-PREP V1.1'
PHYS='PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))
def write(path,x):
    temp=path.with_name(path.name+'.tmp')
    with temp.open('w',encoding='utf8') as f:
        json.dump(x,f,indent=2,allow_nan=False)
        f.flush()
        os.fsync(f.fileno())
    temp.replace(path)
def csv_rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def registry():
    rows=csv_rows(HERE/'FIT_REGISTRY.csv')
    expect=[dict(fit_id=f'WP15B-{a}-S{s}',arm=a,seed=str(s)) for a in ARMS for s in range(3)]
    if rows!=expect:raise ValueError('Exact 12-fit identity required')
    return rows

def frozen_hashes():
    expected=read(WP14/'RELEASE_INPUTS_SHA256.json')
    allowed=('core.py','runner.py','cache.py','multiscale.py',PHYS,'PHYS_TARGET_FREEZE.json',
             'B0_B1_B2_CONFIG.yaml','B0_B1_B2_TASK_REGISTRY.csv','DEVELOPMENT_QUERY_HASHES.csv',
             'TRAIN_SCALER_AUDIT.csv',*(f'BASELINE_Multi_{s}.npz' for s in range(3)))
    actual={name:digest(WP14/name) for name in allowed}
    if any(actual[n]!=expected[n] for n in actual):raise ValueError('WP14 release dependency differs')
    deps=read(WP14/'DEPENDENCY_FINGERPRINTS.json')['hashes']
    for name in ('WP12_PRE_WP14_V121_20261124\\assets.py','WP11_20261123\\TRAIN_QUERY_STRIDE1_INDEX_L720.csv'):
        actual[name]=digest(ROOT/name)
        if actual[name]!=deps[name]:raise ValueError(name)
    for seed in range(3):
        root=WP14/'manual_formal_runs_v112'/f'B0-s{seed}'
        receipt=read(root/'COMPLETE.json')
        ident=receipt['identity']
        if ident['target']!=TARGET or ident['row']['fit_id']!=f'B0-s{seed}' or ident['cache_sha256']!='none':
            raise ValueError(f'B0-s{seed} receipt identity')
        if ident['configuration']!=configuration()[0] or ident['release_sha256']!=digest(WP14/'RELEASE_INPUTS_SHA256.json'):
            raise ValueError(f'B0-s{seed} release identity')
        for k,h in receipt['outputs_sha256'].items():
            if Path(k).name!=k or digest(root/k)!=h:raise ValueError(k)
            actual[f'B0-s{seed}/{k}']=h
        actual[f'B0-s{seed}/COMPLETE.json']=digest(root/'COMPLETE.json')
    return actual

class DevelopmentInput:
    def __init__(self,device='cuda'):
        self.dev=development('formal-development')
        data=self.dev
        with np.load(WP14/PHYS,allow_pickle=False) as archive:
            self.night=archive['mask']
            if self.night.shape!=(END,) or self.night.dtype!=bool:
                raise ValueError('Unexpected night mask')
        self.day=solar(data.times)>0
        if not np.array_equal(data.times,GRID) or self.night[self.day].any() or (data.power[:,1]<0).any() or (data.power[self.night,1]!=0).any():
            raise ValueError('Phys/time/mask mismatch')
        self.pm,self.ps=train_scale(data.power[:N])
        frozen=csv_rows(WP14/'TRAIN_SCALER_AUDIT.csv')
        if any(int(r['rows'])!=N for r in frozen):
            raise ValueError('Frozen Train scaler row count mismatch')
        np.testing.assert_allclose(self.pm,[float(r['mean']) for r in frozen],rtol=1e-12)
        np.testing.assert_allclose(self.ps,[float(r['sd']) for r in frozen],rtol=1e-12)
        target=read(WP14/'PHYS_TARGET_FREEZE.json')
        if sha256(self.night.tobytes()).hexdigest()!=target['night_mask_sha256']:
            raise ValueError('Frozen PV night mask mismatch')
        self.wm,self.ws=train_scale(data.weather[:N])
        self.wm[5:7]=0; self.ws[5:7]=1
        self.rs=train_scale(np.diff(data.power[:N],axis=0))[1]
        self.device=device
        self.train=query_indices('Train')
        self.phase,self.raw_weight,self.weights=phase_weights(self.train)
        audit=csv_rows(ROOT/'WP11_20261123/TRAIN_QUERY_STRIDE1_INDEX_L720.csv')
        if len(self.train)!=24433 or not np.array_equal(self.train,[int(r['raw_start_index']) for r in audit]):
            raise ValueError('Train raw starts differ')
        origins=data.times[self.train+L-1].astype(str)
        if not np.array_equal(origins,[r['origin_time'] for r in audit]) or int((self.phase==95).sum())!=255:
            raise ValueError('Train origin rows differ')
        self.domains={}
        for dom in DOMS:
            raw=query_indices(dom)
            target=raw[:,None]+L+np.arange(H)
            if not all(s.endswith('T23:45') for s in data.times[raw+L-1].astype(str)):
                raise ValueError('Development origin is not 23:45')
            self.domains[dom]=(raw,target,data.times[target[:,0]].astype('datetime64[D]').astype(str))
        if [len(self.domains[d][0]) for d in DOMS]!=[68,3] or data.times[-1]!=np.datetime64('2022-11-30T23:45'):
            raise ValueError('Development intervals differ')

    def tensor(self,x,dtype=torch.float32):
        return torch.as_tensor(x,dtype=dtype,device=self.device)
    def input(self,raw):
        p,w,u,c=pack_windows(self.dev,raw)
        return tuple(self.tensor(v) for v in ((p-self.pm)/self.ps,(w-self.wm)/self.ws,(u-self.wm)/self.ws,c))
    def train_batch(self,pos):
        raw=self.train[pos]
        idx=raw[:,None]+L+np.arange(H)
        return (self.input(raw),self.tensor((self.dev.power[idx]-self.pm)/self.ps),
                self.tensor(self.night[idx],torch.bool),self.tensor(self.day[idx],torch.bool),
                self.tensor(self.weights[pos]),self.tensor(self.rs/self.ps))
    @torch.inference_mode()
    def predict(self,model,arm,dom):
        raw,idx,dates=self.domains[dom]
        model.eval()
        pred=np.concatenate([forward(model,arm,self.input(raw[i:i+32])).cpu().numpy()
                             for i in range(0,len(raw),32)])
        return self.dev.power[idx],pred,pred*self.ps+self.pm,self.day[idx],self.night[idx],dates

def projections(p,night):
    pos=p.copy()
    pos[:,:,1]=np.maximum(0.,p[:,:,1])
    phys=pos.copy()
    phys[:,:,1]=np.where(night,0.,phys[:,:,1])
    return pos,phys

def correlation(a,b):
    if a.size<2 or a.std()==0 or b.std()==0:return None
    return float(np.corrcoef(a,b)[0,1])
def mean(x):
    return float(x.mean()) if x.size else None

def evaluate(y,p,sd,day,night,dates):
    rows=[]
    for date,pos in [('ALL',slice(None))]+[(d,slice(i,i+1)) for i,d in enumerate(dates)]:
        for t,target in enumerate(('Wind','PV','Load')):
            a,b=y[pos,:,t],p[pos,:,t]
            for name,mask in [('all',np.ones_like(a,dtype=bool))]+(
                [('day',day[pos]),('transition',~night[pos]&~day[pos])] if t==1 else []):
                if not mask.any():continue
                e=b-a
                rp=np.diff(b,axis=1);rt=np.diff(a,axis=1)
                pair=mask[:,1:]&mask[:,:-1]
                pv_mask=mask & (np.abs(a)>=0.01*sd[t])
                den=np.abs(a[mask]).sum()
                var=a[mask].var()
                def center(x):
                    return x-(x*mask).sum(1,keepdims=True)/mask.sum(1,keepdims=True).clip(1)
                ac,bc=center(a)[mask],center(b)[mask]
                ya=np.where(mask,a,-np.inf);yb=np.where(mask,b,-np.inf)
                yl=np.where(mask,a,np.inf);ym=np.where(mask,b,np.inf)
                val=mask.any(1)
                mse=mean(e[mask]**2)
                rows.append(dict(date=str(date),target=target,segment=name,points=int(mask.sum()),
                    mae=mean(np.abs(e[mask])),rmse=math.sqrt(mse),mse=mse,normalized_mse=mse/sd[t]**2,
                    truth_variance=float(var),r2=1-mse/var if var>0 else None,
                    wape=float(np.abs(e[mask]).sum()/den) if den>0 else None,
                    mape=mean(np.abs(e[pv_mask]/a[pv_mask])),mape_points=int(pv_mask.sum()),
                    within_corr=correlation(ac,bc),amplitude_ratio=float(bc.std()/ac.std()) if ac.std()>0 else None,
                    ramp_mae=mean(np.abs(rp[pair]-rt[pair])),ramp_rmse=math.sqrt(mean((rp[pair]-rt[pair])**2)) if pair.any() else None,
                    ramp_corr=correlation(rt[pair],rp[pair]),peak_bias=mean(yb[val].max(1)-ya[val].max(1)),
                    peak_timing_mae_steps=mean(np.abs(yb[val].argmax(1)-ya[val].argmax(1))),
                    valley_bias=mean(ym[val].min(1)-yl[val].min(1)),
                    peak_valley_span_bias=mean((yb[val].max(1)-ym[val].min(1))-(ya[val].max(1)-yl[val].min(1)))))
    return rows

def cuda():
    executable=Path(r'D:/ProgramData/anaconda/envs/pytorch/python.exe')
    if Path(sys.executable).resolve()!=executable.resolve() or sys.version_info[:3]!=(3,10,18) or str(torch.__version__)!='2.2.2+cu121':
        raise RuntimeError('Frozen Windows Python/PyTorch identity differs')
    if not torch.cuda.is_available() or 'RTX 3050 Laptop' not in torch.cuda.get_device_name():
        raise RuntimeError('Expected frozen RTX 3050 CUDA runtime')
    torch.set_num_threads(2)

def step(arm,model,opt,batch,cfg):
    x,y,*extras=batch
    opt.zero_grad(set_to_none=True)
    extra={}
    if arm=='E1':
        a,b=model(*x,parts=True)
        v=a+b
        with torch.no_grad():
            dot=((a-a.mean(1,keepdim=True))*b).mean((0,1))
            den=a.std((0,1),unbiased=False)*b.std((0,1),unbiased=False)
            for t,name in enumerate(('Wind','PV','Load')):
                extra[name+'_level_mean']=a[:,:,t].mean()
                extra[name+'_dynamic_mean']=b[:,:,t].mean()
                extra[name+'_level_std']=a[:,:,t].std(unbiased=False)
                extra[name+'_dynamic_std']=b[:,:,t].std(unbiased=False)
                extra[name+'_level_l2']=a[:,:,t].norm()
                extra[name+'_dynamic_l2']=b[:,:,t].norm()
                extra[name+'_max_daily_mean']=b[:,:,t].mean(1).abs().max()
                extra[name+'_dynamic_collapsed']=b[:,:,t].std(unbiased=False)<1e-7
                if den[t]>0:extra[name+'_level_dynamic_corr']=dot[t]/den[t]
    else:
        v=forward(model,arm,x)
    vloss,bits=loss(arm,v,y,*extras)
    if not bool(torch.isfinite(vloss)):raise ValueError('Nonfinite loss')
    vloss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(),cfg['gradient_clip_l2'],error_if_nonfinite=True)
    opt.step()
    return dict(loss=float(vloss.detach()),**{k:float(z.detach()) for k,z in {**bits,**extra}.items()})

def epoch_commit(path,model,opt,identity,epoch,slots,log):
    atomic_save(path,dict(identity=identity,epoch=epoch,slots=slots,log=log,model=snapshot(model),
                         optimizer=opt.state_dict(),rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state()))
def update_slots(slots,model,epoch,domain_values):
    for slot,value in domain_values.items():
        if slot_better(slots,slot,value):
            slots[slot]=dict(epoch=epoch,normalized_mse=value,weights=snapshot(model))

def eligibility(d,p,tr,day,night,dates,seed):
    lag=d.dev.power[d.domains[DOMS[0]][1]-H]
    ref=ordinary_reference(seed,{DOMS[0]:(tr,day,errors(tr,lag,day),dates)})
    return ordinary_pass(errors(tr,p,day),ref,candidate_target=TARGET,baseline_target=TARGET,
                         candidate_dates=dates,baseline_dates=dates)

def select(results):
    if sorted((r['arm'],r['seed']) for r in results)!=sorted((a,s) for a in ARMS for s in range(3)):
        raise ValueError('Full 12-result matrix required')
    scores=[]
    for arm in ARMS:
        runs=[r for r in results if r['arm']==arm]
        metric=[r['cold_normalized_mse'] for r in runs]
        if not all(math.isfinite(m) and m>=0 for m in metric):raise ValueError('Invalid C scores')
        if all(r['ordinary_eligible'] for r in runs):
            scores.append((math.fsum(metric)/3,arm))
    return min(scores)[1] if scores else 'NO-GO'

def completed(directory,identity):
    done=directory/'COMPLETE.json'
    if not done.exists():return None
    rec=read(done)
    names={'LAST.pt','O.pt','C.pt','EPOCH_LOG.json','DEVELOPMENT_PREDICTIONS.npz','VALIDATION_METRICS.json'}
    if (rec['identity']!=identity or set(rec['outputs'])!=names or
        any(digest(directory/name)!=h for name,h in rec['outputs'].items())):
        raise ValueError('Completion receipt mismatch')
    return rec['selection']

def fit(directory,row,cfg,d,identity):
    receipt=completed(directory,identity)
    if receipt is not None:return receipt
    directory.mkdir(exist_ok=True)
    if any('.stage.' in f.name or f.suffix=='.tmp' for f in directory.iterdir()):
        raise ValueError('Incomplete staged write: inspect before restarting')
    last=directory/'LAST.pt'
    if not last.exists() and any(directory.iterdir()):
        raise ValueError('Unrecognized existing Fit state')
    model=create(row['arm'],int(row['seed']),cfg,'cuda')
    opt=torch.optim.AdamW(model.parameters(),lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
    slots,logs,begin={},[],1
    if last.exists():
        restored=resume_state(last,model,opt,identity,'cuda')
        slots,logs,begin=restored['slots'],restored['log'],restored['epoch']+1
        if not 1<=begin<=cfg['epochs']+1 or len(logs)!=begin-1:raise ValueError('Epoch state mismatch')
    arm,seed=row['arm'],int(row['seed'])
    for epoch in range(begin,cfg['epochs']+1):
        started=time.perf_counter()
        opt.param_groups[0]['lr']=rate(cfg,epoch)
        order=np.random.default_rng(seed*100000+epoch).permutation(len(d.train))
        model.train()
        vals=defaultdict(list)
        count=0
        for i in range(0,len(order),cfg['batch']):
            pos=order[i:i+cfg['batch']]
            for k,v in step(arm,model,opt,d.train_batch(pos),cfg).items():vals[k].append((v,len(pos)))
            count+=1
        if count!=764:raise ValueError('Batch budget differs')
        normalized={}
        for slot,dom in zip(('O','C'),DOMS):
            y,_,pred,*_=d.predict(model,arm,dom)
            normalized[slot]=normalized_mse(y,pred,d.ps)
        update_slots(slots,model,epoch,normalized)
        vals={k:sum(v*n for v,n in x)/sum(n for _,n in x) for k,x in vals.items()}
        logs.append(dict(epoch=epoch,updates=count,lr=rate(cfg,epoch),seconds=time.perf_counter()-started,**vals,
                         O_normalized_mse=normalized['O'],C_normalized_mse=normalized['C']))
        epoch_commit(last,model,opt,identity,epoch,slots,logs)
        print(row['fit_id'],epoch,flush=True)
    arrays,results={},[]
    good=False
    for slot,selection in slots.items():
        model.load_state_dict(selection['weights'])
        atomic_save(directory/(slot+'.pt'),dict(identity=identity,**selection))
        for dom in DOMS:
            y,n,p,day,night,dates=d.predict(model,arm,dom)
            pp,phys=projections(p,night)
            for variant,v in [('raw',p),('nonnegative',pp),('night_projected',phys)]:
                arrays[f'{slot}/{dom}/{variant}']=v
                results.extend(dict(slot=slot,domain=dom,projection=variant,**r)
                               for r in evaluate(y,v,d.ps,day,night,dates))
            for k,v in [('normalized_raw',n),('truth',y),('dates',dates)]:
                arrays[f'{slot}/{dom}/{k}']=v
            if slot=='C' and dom==DOMS[0]:
                good=eligibility(d,p,y,day,night,dates,seed)
    temp=directory/'predictions.tmp'
    with temp.open('wb') as f:
        np.savez_compressed(f,**arrays)
        f.flush();os.fsync(f.fileno())
    temp.replace(directory/'DEVELOPMENT_PREDICTIONS.npz')
    write(directory/'VALIDATION_METRICS.json',results)
    write(directory/'EPOCH_LOG.json',logs)
    selection=dict(arm=arm,seed=seed,ordinary_eligible=good,cold_normalized_mse=slots['C']['normalized_mse'],
                   o_epoch=slots['O']['epoch'],c_epoch=slots['C']['epoch'])
    outputs={n:digest(directory/n) for n in ('LAST.pt','O.pt','C.pt','EPOCH_LOG.json','DEVELOPMENT_PREDICTIONS.npz','VALIDATION_METRICS.json')}
    write(directory/'COMPLETE.json',dict(identity=identity,outputs=outputs,selection=selection))
    return selection

def lock_file(path):
    f=path.open('a+b')
    try:
        f.seek(0)
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
    except BaseException:
        f.close()
        raise
    return f

def launch():
    # Sole real fit path. Only the unique, later researcher-run CLI calls it.
    cuda()
    expected=read(HERE/'RELEASE_BINDING.json')
    if any(digest(HERE/n)!=h for n,h in expected['files'].items()) or frozen_hashes()!=expected['external']:
        raise ValueError('Local release binding differs')
    rows=registry()
    cfg,_=configuration()
    out=HERE/'manual_runs_v11'
    out.mkdir(exist_ok=True)
    with lock_file(out/'CAMPAIGN.lock'):
        d=DevelopmentInput()
        results=[fit(out/r['fit_id'],r,cfg,d,dict(scope=LOCK_SCOPE,row=r,binding=digest(HERE/'RELEASE_BINDING.json'))) for r in rows]
        baseline=read(WP14/'manual_formal_runs_v112'/'SELECTION.json')
        write(out/'SELECTION.json',dict(selected=select(results),results=results,E0=[r for r in baseline['results'] if r['arm']=='B0'],
              ordinary_reference='WP11 Multi O matched seed',cold_val_processes=1,final_test='SEALED'))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--researcher-launch-wp15b-v11',action='store_true')
    if not parser.parse_args().researcher_launch_wp15b_v11:
        parser.exit(2,'PREPARATION_ONLY. Researcher manual launch required.\n')
    launch()
