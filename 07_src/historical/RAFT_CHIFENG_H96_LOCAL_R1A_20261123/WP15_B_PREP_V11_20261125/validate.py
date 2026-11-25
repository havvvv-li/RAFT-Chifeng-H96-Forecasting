"""Preparation tests. Real data executes only inside dry(), under inference mode."""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch
from zipfile import ZipFile
import psutil
import numpy as np
import torch

import campaign as c
from model import create,forward,loss,phase_weights,ARMS,ROOT,WP14,H,L

def assets():
    evidence=c.frozen_hashes()
    idx=c.csv_rows(ROOT/'WP11_20261123/TRAIN_QUERY_STRIDE1_INDEX_L720.csv')
    fixed=[r for r in idx if r['origin_time'].endswith('T23:45')]
    prev=c.csv_rows(ROOT/'WP10_20261123/L720_QUERY_INDEX.csv')
    old=[r['origin'] for r in prev if r['domain']=='Train']
    assert old==[r['origin_time'] for r in fixed] and len(old)==255 and len(idx)==24433
    source=ROOT.parent/'RAFT_CHIFENG_H96_WP9_20261123'/'RAFT_LAG96_PER_SEED.csv'
    rows=[r for r in c.csv_rows(source) if r['fit_id'] in {f'Multi:720:20:{s}:full' for s in range(3)}]
    assert len(rows)==54
    import csv
    with (c.HERE/'HARD_PHASE_R1A_L720_METRICS.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    docs=[ROOT/'src/data.py',ROOT/'protocol/01_PROTOCOL_V1.4.1.md',ROOT/'WP10_20261123/L720_QUERY_INDEX.csv',source]
    docs+=list((ROOT.parent/'RAFT_CHIFENG_H96_LOCAL_R1A_RUNS').glob('Multi__720__20__*__full/TASK_RECEIPT.json'))
    for name,expected in [
        ('RAFT_CHIFENG_WP14_FIT_V1.1.2_ENGINEERING_AUDIT_20261124.zip','2c935a8b6bc3366609cf35ae6d8cb9238385e418d99fb294595c1d8ad9e61aaa'),
        ('RAFT_CHIFENG_WP15_A_FULL_20261124.zip','6ee9bd1808ff761c82712579f130ac22051b7cb7662218b22a10455cecfccf96'),
        ('RAFT_CHIFENG_WP15_A_CHATGPT_20261124.zip','22696b5a0c23713789aaa5cc411b64712c9bfcae35ea7ed67f3995e05375f9bc')]:
        p=ROOT/name
        assert c.digest(p)==expected
        with ZipFile(p) as z:
            assert 'SHA256_MANIFEST.txt' in {x.split('/')[-1] for x in z.namelist()}
        docs.append(p)
    c.write(c.HERE/'ASSET_AUDIT.json',dict(bound=evidence,archives_and_phase={str(p):c.digest(p) for p in docs},train=24433,fixed=255))
    print('PASS archive identities, B0 receipts, R1-A fixed phase and WP11 phase equivalence',flush=True)

def synthetic():
    cfg=c.configuration()[0]
    cuda='cuda'
    g=torch.Generator(device=cuda).manual_seed(2401)
    def rand(*shape):return torch.randn(shape,device=cuda,generator=g)
    x=tuple(rand(*shape) for shape in ((32,720,3),(32,720,8),(32,96,8),(32,96,13)))
    y=rand(32,96,3)
    day=torch.arange(96,device=cuda)[None].expand(32,-1)<48
    night=torch.arange(96,device=cuda)[None].expand(32,-1)>=51
    phase,raw,w=phase_weights(np.arange(24433))
    assert len(set(phase))==96 and (phase==95).sum()==255 and np.isclose(w.mean(),1)
    assert raw[phase==95].max()==1.25 and raw[phase==0].max()==raw[phase==94].max()
    assert np.all(w>0)
    assert ((len(w)+31)//32)==764
    batch=(x,y,night,day,torch.as_tensor(w[:32],device=cuda,dtype=torch.float32),y.new_ones(3))
    base=create('E2',0,cfg,cuda)
    base_count=sum(p.numel() for p in base.parameters())
    base_active=sum(p.numel() for n,p in base.named_parameters() if not n.startswith('retrieval.'))
    e1=create('E1',0,cfg,cuda)
    assert all(torch.equal(v,e1.state_dict()[n]) for n,v in base.state_dict().items() if not n.startswith('heads.'))
    e1.eval()
    level,dynamic=e1(*x,parts=True)
    assert torch.count_nonzero(dynamic)==0 and torch.equal(level,e1(*x)) and level.shape==y.shape
    level[:,:,0].sum().backward()
    assert e1.level[0].weight.grad is not None and not e1.level[1].weight.grad.any()
    with torch.no_grad():
        e1.dynamic[0].weight.fill_(.1)
    _,dr=e1(*x,parts=True)
    torch.testing.assert_close(dr.mean(1),torch.zeros_like(dr.mean(1)),atol=2e-6,rtol=0)
    assert sum(p.numel() for p in e1.parameters())<=1.25*base_count
    assert sum(p.numel() for n,p in e1.named_parameters() if not n.startswith('retrieval.'))<=1.25*base_active
    # Explicit tests isolate transition pairs, PV validity, and sample weighting.
    z=torch.zeros_like(y); p=z.clone()
    p[:,51:,1]=1
    _,b=loss('E2',p,z,*batch[2:])
    assert torch.isclose(b['ramp'],torch.tensor(1/(51*3),device=cuda))
    _,b=loss('E3',p,z,*batch[2:])
    assert b['amplitude']==0
    p[:,0,1]=1
    assert loss('E3',p,z,*batch[2:])[1]['amplitude']>0
    v,_=loss('E4',p,z,*batch[2:])
    torch.testing.assert_close(v,(p.square().mean((1,2))*batch[-2]).mean())
    tr=np.ones((1,96,3)); pred=tr.copy(); pred[0,:4,1]=[-2,5,7,-1]
    mask=np.zeros((1,96),bool); mask[0,1]=True
    positive,phys=c.projections(pred,mask)
    assert positive[0,1,1]==5 and phys[0,1,1]==0 and phys[0,2,1]==7 and (phys[:,:,1]>=0).all()
    vals=c.evaluate(tr,phys,np.ones(3),~mask,mask,['synthetic'])
    assert vals and vals[0]['r2'] is None
    # Scope check, group tie and one-seed gating.
    rg=c.registry()
    assert len(rg)==12 and len({r['fit_id'] for r in rg})==12
    res=[dict(arm=r['arm'],seed=int(r['seed']),ordinary_eligible=True,cold_normalized_mse=.1) for r in rg]
    assert c.select(res)=='E1'
    res[1]['ordinary_eligible']=False
    assert c.select(res)=='E2'
    dates=c.GRID[c.N:331*96:96].astype('datetime64[D]').astype(str)
    ref={k:np.ones(3) for k in ('mae','rmse','ramp_mae')}
    ref.update(pv_day_mae=1.,pv_day_rmse=1.,pv_day_ramp_mae=1.)
    ident=dict(candidate_target=c.TARGET,baseline_target=c.TARGET,candidate_dates=dates,baseline_dates=dates)
    assert c.ordinary_pass(dict(ref,pv_day_ramp_mae=1.05),ref,**ident)
    assert not c.ordinary_pass(dict(ref,pv_day_ramp_mae=1.05001),ref,**ident)
    print('PASS E1 through E4 shape/loss/constraints, PV projections, registry and Cold/Ordinary selection',flush=True)
    del level,dynamic,dr,e1,base
    benchmarks={}
    for arm in ARMS:
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()
        model=create(arm,0,cfg,cuda).train()
        opt=torch.optim.AdamW(model.parameters(),lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
        for _ in range(2):c.step(arm,model,opt,batch,cfg)
        torch.cuda.synchronize()
        t=time.perf_counter()
        for _ in range(10):c.step(arm,model,opt,batch,cfg)
        torch.cuda.synchronize()
        sec=(time.perf_counter()-t)/10
        with tempfile.TemporaryDirectory() as td:
            directory=c.Path(td); path=directory/'LAST.pt'
            slots={}
            c.update_slots(slots,model,1,dict(O=.40,C=.20))
            c.update_slots(slots,model,2,dict(O=.30,C=.25))
            c.update_slots(slots,model,3,dict(O=.30,C=.20))
            assert (slots['O']['epoch'],slots['C']['epoch'])==(2,1)
            tag={'arm':arm}
            t=time.perf_counter()
            c.epoch_commit(path,model,opt,tag,3,slots,[{'epoch':3}])
            io=time.perf_counter()-t
            expected_rng=(torch.rand(8),torch.rand(8,device=cuda))
            c.step(arm,model,opt,batch,cfg)
            expected=c.snapshot(model)
            restore=c.resume_state(path,model,opt,tag,cuda)
            assert restore['epoch']==3 and restore['slots']['O']['epoch']==2
            actual_rng=(torch.rand(8),torch.rand(8,device=cuda))
            assert all(torch.equal(e,a) for e,a in zip(expected_rng,actual_rng))
            c.step(arm,model,opt,batch,cfg)
            for k,v in c.snapshot(model).items():torch.testing.assert_close(v,expected[k],rtol=2e-6,atol=2e-8)
            checkpoint_bytes=path.stat().st_size
            names={'O.pt','C.pt','EPOCH_LOG.json','DEVELOPMENT_PREDICTIONS.npz','VALIDATION_METRICS.json'}
            for n in names:(directory/n).write_bytes(b'synthetic receipt fixture')
            outputs={n:c.digest(directory/n) for n in names|{'LAST.pt'}}
            c.write(directory/'COMPLETE.json',dict(identity=tag,outputs=outputs,selection={'seed':0}))
            assert c.completed(directory,tag)=={'seed':0}
            (directory/'O.pt').write_bytes(b'changed')
            try:c.completed(directory,tag)
            except ValueError:pass
            else:raise AssertionError('Corrupt completed result accepted')
            entry="from campaign import lock_file; import sys; from pathlib import Path; lock_file(Path(sys.argv[1])).close()"
            lock=directory/'test.lock'
            with c.lock_file(lock):
                x1=subprocess.run([sys.executable,'-B','-c',entry,str(lock)],capture_output=True)
                assert x1.returncode!=0 and b'PermissionError' in x1.stderr
            assert subprocess.run([sys.executable,'-B','-c',entry,str(lock)],capture_output=True).returncode==0
        model.eval()
        t=time.perf_counter()
        with torch.inference_mode():
            for n in (32,32,4,3): forward(model,arm,tuple(a[:n] for a in x))
        torch.cuda.synchronize()
        validation=time.perf_counter()-t
        benchmarks[arm]=dict(step_seconds=sec,updates=10,warmup=2,validation_71_seconds=validation,
           checkpoint_io_seconds=io,checkpoint_bytes=checkpoint_bytes,allocated=torch.cuda.max_memory_allocated(),
           reserved=torch.cuda.max_memory_reserved(),rss=psutil.Process().memory_info().rss,
           parameters=sum(p.numel() for p in model.parameters()),
           active_parameters=sum(p.numel() for n,p in model.named_parameters() if not n.startswith('retrieval.')))
        print('PASS synthetic optimizer, numeric resume (RNG bitwise), receipt and Windows lock:',arm,benchmarks[arm],flush=True)
        del model,opt,expected,restore
    c.write(c.HERE/'SYNTHETIC_AND_RESOURCE_RECEIPT.json',dict(gpu=torch.cuda.get_device_name(),torch=str(torch.__version__),
       cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),measurements=benchmarks))

@torch.inference_mode()
def dry():
    # Poison all relevant methods before importing/loading the real development tensors.
    def forbidden(*a,**k):raise AssertionError('Real update attempted')
    with patch('torch.Tensor.backward',forbidden),patch('torch.autograd.backward',forbidden),patch('torch.optim.AdamW.step',forbidden):
        d=c.DevelopmentInput()
        scalers=c.csv_rows(WP14/'TRAIN_SCALER_AUDIT.csv')
        cfg=c.configuration()[0]
        results={}
        for s in range(3):
            model=create('E2',s,cfg,'cuda')
            folder=WP14/'manual_formal_runs_v112'/f'B0-s{s}'
            rec=c.read(folder/'COMPLETE.json')
            with np.load(folder/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as arc:
                for slot in ('O','C'):
                    state=torch.load(folder/(slot+'.pt'),weights_only=True,map_location='cpu')
                    assert state['identity']==rec['identity']
                    model.load_state_dict(state['weights'])
                    for dom in c.DOMS:
                        truth,_,p,day,night,dates=d.predict(model,'E2',dom)
                        np.testing.assert_array_equal(truth,arc[dom+'/truth'])
                        np.testing.assert_array_equal(dates,arc[dom+'/dates'])
                        np.testing.assert_allclose(p,arc[f'{slot}/{dom}/pred'],atol=.0005,rtol=1e-5)
                        m=c.normalized_mse(truth,p,d.ps)
                        if (slot,dom) in [('O',c.DOMS[0]),('C',c.DOMS[1])]:
                            assert abs(m-state['normalized_mse'])<1e-6
                        results[f'B0-s{s}/{slot}/{dom}']=m
        smoke={}
        for arm in ARMS:
            model=create(arm,0,cfg,'cuda').eval()
            batch=d.train_batch(np.r_[np.arange(16),len(d.train)-16+np.arange(16)])
            z=forward(model,arm,batch[0]); value,bits=loss(arm,z,*batch[1:])
            assert torch.isfinite(value) and not value.requires_grad
            domains={}
            for dom in c.DOMS:
                y,n,p,day,night,dates=d.predict(model,arm,dom)
                pos,phys=c.projections(p,night)
                assert phys.shape==y.shape and (phys[:,:,1][night]==0).all()
                records=c.evaluate(y,phys,d.ps,day,night,dates)
                assert records and not any(str(t).startswith('2022-12') for t in dates)
                domains[dom]=dict(days=len(dates),metric_rows=len(records))
            smoke[arm]=dict(batch_shape=list(z.shape),loss_components=list(bits),domains=domains)
        c.write(c.HERE/'REAL_READ_ONLY_RECEIPT.json',dict(archived_b0_replay=results,smoke=smoke,power_mean=d.pm.tolist(),
            power_sd=d.ps.tolist(),ramp_sd=d.rs.tolist(),weather_mean=d.wm.tolist(),weather_sd=d.ws.tolist(),
            train_windows=len(d.train),phase_count=len(np.unique(d.phase)),phase95_windows=int(sum(d.phase==95)),
            phase_raw_peak=float(max(d.raw_weight)),phase_normalized_peak=float(max(d.weights)),
            phase_normalized_mean=float(d.weights.mean()),backward=0,optimizer_step=0,formal_fits=0,
            retrieval_cache_builds=0,final_test='SEALED'))
        print('PASS real read-only E1-E4 and 12 B0 cross-domain replay, no real backward or optimizer step',flush=True)

if __name__=='__main__':
    c.cuda()
    args=argparse.ArgumentParser()
    args.add_argument('stage',choices=('assets','synthetic','dry'))
    globals()[args.parse_args().stage]()
