"""Affected regressions only. Synthetic updates precede poisoned real read-only dry run."""
import importlib.util
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch
import numpy as np
import torch
import campaign as c
from development_v31 import export_indexes
from model import phase_weights
from plot_cold import save_curves

def synthetic():
    cfg=c.configuration()[0]
    rows=c.registry()
    assert len(rows)==10 and {int(x['seed']) for x in rows}=={42,3407}
    assert len(rows)*20*((32209+31)//32)==201400
    def testfixture(n):
        g=torch.Generator(device='cuda').manual_seed(42)
        def r(*s):return torch.randn(s,device='cuda',generator=g)
        x=tuple(r(*s) for s in ((n,720,3),(n,720,8),(n,96,8),(n,96,13)))
        day=torch.arange(96,device='cuda')[None].expand(n,-1)<50
        return (x,r(n,96,3),~day,day,torch.ones(n,device='cuda'),torch.ones(3,device='cuda'))
    full,tail,val=map(testfixture,(32,17,7))
    source=c.ROOT/'WP15_B_PREP_V11_20261125'/'model.py'
    spec=importlib.util.spec_from_file_location('v11_model_ref',source)
    old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    with torch.inference_mode():
        for a in c.ARMS:
            n=c.create(a,42,cfg,'cuda').eval(); prev=old.create('E2' if a=='E0' else a,42,cfg,'cuda').eval()
            p=c.forward(n,a,val[0]); q=old.forward(prev,'E2' if a=='E0' else a,val[0])
            torch.testing.assert_close(p,q)
            loss=c.loss(a,p,*val[1:])[0]
            expect=(p-val[1]).square().mean() if a=='E0' else old.loss(a,q,*val[1:])[0]
            torch.testing.assert_close(loss,expect)
    y=np.zeros((7,96,3)); z=y.copy(); day=np.zeros((7,96),bool);day[:,:10]=True
    z[:,:,1]=1;z[:,:10,1]=0
    q=z.copy();q[:,1,1]=1;q[:,10:,1]=0
    result=c.protection(y,q,z,day)
    assert len(result)==12 and not all(x['passed'] for x in result) and result[-1]['reference']==0
    assert all(x['passed'] for x in c.protection(y,z,z,day))
    assert next(x for x in result if x['metric']=='rmse' and x['target']=='PV')['passed']
    records=[dict(arm=r['arm'],seed=int(r['seed']),eligible=True,cold_normalized_mse=.2, projected=.03) for r in rows]
    assert c.select(records)['decision']=='NO_ENHANCEMENT'
    records[2]['cold_normalized_mse']=records[3]['cold_normalized_mse']=.1
    assert c.select(records)['selected']=='E1'
    records[2]['eligible']=False
    assert c.select(records)['selected']=='E0'
    for invalid in (records[:-1],[dict(r,eligible=False) if r['arm']=='E0' else r for r in records]):
        try:c.select(invalid)
        except ValueError:pass
        else:raise AssertionError('Incomplete or invalid selection passed')
    results={}
    for arm in c.ARMS:
        torch.cuda.empty_cache();torch.cuda.reset_peak_memory_stats()
        m=c.create(arm,42,cfg,'cuda').train()
        opt=torch.optim.AdamW(m.parameters(),lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
        c.step(arm,m,opt,full,cfg)
        torch.cuda.synchronize();t=time.perf_counter()
        for _ in range(8): c.step(arm,m,opt,full,cfg)
        torch.cuda.synchronize(); dt=(time.perf_counter()-t)/8
        t=time.perf_counter();c.step(arm,m,opt,tail,cfg);torch.cuda.synchronize();tt=time.perf_counter()-t
        m.eval()
        with torch.inference_mode():
            t=time.perf_counter()
            for _ in range(8):c.forward(m,arm,val[0])
            torch.cuda.synchronize();v=(time.perf_counter()-t)/8
        m.train()
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);p=root/'LAST.pt'; slots={}
            c.advance(slots,m,1,.3,.2);c.advance(slots,m,2,.2,.3);c.advance(slots,m,3,.2,.2)
            assert (slots['V']['epoch'],slots['C']['epoch'])==(2,1)
            identity={'scope':c.LOCK_SCOPE,'arm':arm}
            t=time.perf_counter();c.epoch_commit(p,m,opt,identity,3,slots,[1,2,3]);io=time.perf_counter()-t
            if arm=='E0':
                try:c.resume_state(p,m,opt,{'scope':'V1.1'},'cuda')
                except ValueError:pass
                else:raise AssertionError('Accepted V1.1 resume')
                a=torch.rand(4,device='cuda')
                c.step(arm,m,opt,tail,cfg);state=c.snapshot(m)
                z=c.resume_state(p,m,opt,identity,'cuda')
                assert z['slots']['V']['epoch']==2 and torch.equal(a,torch.rand(4,device='cuda'))
                c.step(arm,m,opt,tail,cfg)
                for k,x in c.snapshot(m).items():torch.testing.assert_close(x,state[k],atol=2e-8,rtol=2e-6)
                lock=root/'LOCK'
                command=[sys.executable,'-B','-c','from campaign import lock_file; from pathlib import Path; import sys;lock_file(Path(sys.argv[1])).close()',str(lock)]
                with c.lock_file(lock):
                    child=subprocess.run(command,capture_output=True)
                    assert child.returncode and b'PermissionError' in child.stderr
                assert subprocess.run(command,capture_output=True).returncode==0
                assert c.completed(root,identity) is None
                for n in ('V.pt','C.pt','EPOCH_LOG.json','DEVELOPMENT_PREDICTIONS.npz','VALIDATION_METRICS.json','COLD_CURVES.svg'):
                    (root/n).write_bytes(b'fixture')
                outputs={x.name:c.digest(x) for x in root.iterdir() if x.name!='LOCK'}
                c.write(root/'COMPLETE.json',dict(identity=identity,outputs=outputs,selection={'eligible':True}))
                assert c.completed(root,identity)=={'eligible':True}
                (root/'V.pt').write_bytes(b'changed')
                try:c.completed(root,identity)
                except ValueError:pass
                else:raise AssertionError('Changed V accepted')
            size=p.stat().st_size
        results[arm]=dict(full_step_seconds=dt,tail_step_seconds=tt,validation_seconds=v,io_seconds=io,
                          allocated=torch.cuda.max_memory_allocated(),reserved=torch.cuda.max_memory_reserved(),checkpoint_bytes=size)
        print('PASS synthetic',arm,results[arm],flush=True)
        del m,opt
    c.write(c.HERE/'SYNTHETIC_REGRESSION_RECEIPT.json',dict(arms=results,fit_count=10,seeds=list(c.SEEDS),gpu=torch.cuda.get_device_name(),
        checks=['V1.1 E1-E4 forward/loss equivalent','E0 B0 point equivalent','gate and zero reference','two seeds required',
                'E0 tie/fallback','V/C exact-earliest','old identity rejected','CUDA RNG and loss resume','Windows process lock','receipt corruption rejected']))

@torch.inference_mode()
def dry():
    fail=lambda *a,**k:(_ for _ in ()).throw(AssertionError('Real update attempted'))
    with patch('torch.Tensor.backward',fail),patch('torch.autograd.backward',fail),patch('torch.optim.AdamW.step',fail):
        d=c.DevelopmentInput();export_indexes(d)
        assert d.train[-1]+720+96==33024 and len(d.val)==7
        assert np.isclose(d.weights.mean(),1) and d.raw_weight.max()==1.25
        assert d.t[d.val[0]]==np.datetime64('2022-12-05T12:00')
        try:d.input(np.array([33888-720]))
        except PermissionError:pass
        else:raise AssertionError('Sealed window accepted')
        cfg=c.configuration()[0]
        result={}
        for a in c.ARMS:
            m=c.create(a,42,cfg,'cuda').eval()
            for n,i in [(32,0),(17,32209-17)]:
                b=d.train_batch(np.arange(i,i+n))
                p=c.forward(m,a,b[0]); loss,_=c.loss(a,p,*b[1:])
                assert p.shape==(n,96,3) and torch.isfinite(loss) and not p.requires_grad
            n,p=c.val_predict(d,m,a)
            arrays,metrics=c.reporting(d,n,p)
            assert [len(arrays[x+'/dates']) for x in c.DOMS]==[7,5,2]
            assert all(abs(r['mse']-r['centered_mse']-r['daily_mean_error_mse'])<1e-7 for r in metrics if 'mse' in r)
            if a=='E0':
                with tempfile.TemporaryDirectory() as folder:
                    f=Path(folder)/'plot.svg';save_curves(f,d,{f'C/{k}':v for k,v in arrays.items()})
                    assert f.stat().st_size>1000
            result[a]=dict(batch_sizes=[32,17],validation_days=[7,5,2],metric_rows=len(metrics))
            print('PASS real read-only',a,flush=True)
        t=time.perf_counter()
        for i in range(40):d.train_batch(np.arange(i*32,(i+1)*32))
        torch.cuda.synchronize()
        pack=(time.perf_counter()-t)/40
        c.write(c.HERE/'REAL_READ_ONLY_RECEIPT.json',dict(arms=result,pack_host_transfer_seconds=pack,train_windows=len(d.train),phases=96,
            phase95=int((d.phase==95).sum()),phase_norm_mean=float(d.weights.mean()),real_backward=0,real_optimizer_step=0,formal_fits=0,
            final_test_access=0,last_timestamp=str(d.t[-1]),retrieval_builds=0))

if __name__=='__main__':
    c.cuda()
    {'synthetic':synthetic,'dry':dry}[sys.argv[1]]()
