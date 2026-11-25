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
from core import digest
from runner import configuration,atomic_save,resume_state,snapshot,rate,errors,normalized_mse
from development_v31 import DevelopmentInput,DOMS

SEEDS=(42,3407)
LOCK_SCOPE='WP15-B V1.2 / SPLIT V3.1 / DUAL SEED'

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
    expect=[dict(fit_id=f'WP15B-V12-{a}-S{s}',arm=a,seed=str(s)) for a in ARMS for s in SEEDS]
    if rows!=expect:raise ValueError('Exact 10-fit identity required')
    return rows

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
                    truth_variance=float(var),r2=1-mse/var if var>(1e-6*sd[t])**2 else None,
                    centered_rmse=math.sqrt(mean((bc-ac)**2)),centered_mse=mean((bc-ac)**2),
                    daily_mean_error=mean((e*mask).sum(1)[val]/mask.sum(1)[val]),
                    daily_mean_error_mse=float(np.average(((e*mask).sum(1)[val]/mask.sum(1)[val])**2,weights=mask.sum(1)[val])),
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
def completed(directory,identity):
    done=directory/'COMPLETE.json'
    if not done.exists():return None
    rec=read(done)
    names={'LAST.pt','V.pt','C.pt','EPOCH_LOG.json','DEVELOPMENT_PREDICTIONS.npz','VALIDATION_METRICS.json','COLD_CURVES.svg'}
    if (rec['identity']!=identity or set(rec['outputs'])!=names or
        any(digest(directory/name)!=h for name,h in rec['outputs'].items())):
        raise ValueError('Completion receipt mismatch')
    return rec['selection']

def lock_file(path):
    f=path.open('a+b')
    try:
        f.seek(0)
        msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
    except BaseException:
        f.close()
        raise
    return f

