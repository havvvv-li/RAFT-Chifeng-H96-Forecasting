"""Synthetic-only mechanism and recovery acceptance; never loads real values."""
from pathlib import Path
import sys,time,json,tempfile,random
import numpy as np
import torch
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'07_src/wp17_cpa_v1'))
from cpa import create,weighted_loss,tensor_hashes
from process import physical_states,state_window,fit_statistics
from transactions import atomic,capture,restore,lock,better
O=R/'13_reports/wp17_cpa_v1/P1_20261128';O.mkdir(exist_ok=True,parents=True)
torch.set_num_threads(2);device='cuda' if torch.cuda.is_available() else 'cpu'
results=[]
def passed(n):results.append(dict(test=n,status='PASS'));print(n,flush=True)
x=[torch.randn(2,t,c,device=device) for t,c in ((720,3),(720,8),(96,8),(96,13))];s=torch.randn(2,480,8,device=device);target=torch.randn(2,96,3,device=device)
for seed in (42,3407):
    models={a:create(a,seed,device) for a in ('D','D+S','W')}
    hashes={a:tensor_hashes(m) for a,m in models.items()}
    for k,v in hashes['D'].items():
        if k.startswith('base.'):assert all(h[k]==v for h in hashes.values())
        if k.startswith('dynamic.'):assert hashes['D+S'][k]==v
    passed(f'seed{seed} exact common B0 and D initialization')
    for arm,m in models.items():
        m.eval();pred,ev=m(*x,state=s,diagnostics=True);assert pred.shape==target.shape and torch.isfinite(pred).all()
        if arm!='W':
            assert ev['tokens'].shape==(2,233,12)
            for k in range(3):
                assert ev[str(k)]['attention'].shape==(2,3,96,233)
                assert torch.allclose(ev[str(k)]['attention'].sum(-1),torch.ones(2,3,96,device=device),atol=1e-6)
            assert m.dynamic.mask2[-1].sum()==48
            # Every partial-patch mean excludes zeros outside the720 valid positions.
            xx=torch.ones(2,12,720,device=device);yy=xx*2
            tok=m.dynamic.tokens(xx,yy);expected=m.dynamic.projections[2](torch.cat((xx[:,:,-1],yy[:,:,-1]),1))+m.dynamic.scale[2]+m.dynamic.pos2[-1]
            assert torch.allclose(tok[:,-1],expected,atol=1e-6)
        if arm=='D+S':
            changed=s.clone();changed[:,430:]+=10
            z0=m.cold(s);z1=m.cold(changed);assert torch.equal(z0[:,:46],z1[:,:46])
            assert all(torch.count_nonzero(ev[str(k)]['gamma'])==0 for k in range(3))
        weights=torch.ones(2,96,device=device)*1.2 if arm=='W' else None
        loss=weighted_loss(pred,target,weights);loss.backward()
        for k,p in m.named_parameters():
            if k.startswith(('dynamic.','zquery.','qgate','film.','cold.')):
                assert p.grad is not None and torch.isfinite(p.grad).all(),k
                # Encoder gradients arrive via Query even though FiLM outputs start at zero.
                assert p.grad.abs().sum()>0,k
        opt=torch.optim.AdamW(m.parameters(),lr=3e-4);torch.nn.utils.clip_grad_norm_(m.parameters(),1.,error_if_nonfinite=True);opt.step()
        passed(f'{arm} seed{seed} synthetic shape causal partial-patch and mechanism gradients')
# Exact dropout/optimizer/RNG interrupted-resume equivalence.
m=create('D+S',42,device);m.train();opt=torch.optim.AdamW(m.parameters(),lr=3e-4)
def step():
    opt.zero_grad(set_to_none=True);loss=weighted_loss(m(*x,state=s),target);loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.,error_if_nonfinite=True);opt.step();return float(loss)
step()
with tempfile.TemporaryDirectory(dir=O,prefix='synthetic_transaction_') as tmp:
    path=Path(tmp)/'LAST.pt';ident={'synthetic':True}
    atomic(path,capture(m,opt,ident,1,{},[]));before=path.read_bytes()
    path.with_name('LAST.pt.pending').write_bytes(b'interrupted')
    assert path.read_bytes()==before
    a=step();expected=tensor_hashes(m);rand1=(np.random.rand(),random.random(),torch.rand(1).item())
    restore(path,m,opt,ident,device);b=step();actual=tensor_hashes(m);rand2=(np.random.rand(),random.random(),torch.rand(1).item())
    assert a==b and expected==actual and rand1==rand2
    try:restore(path,m,opt,{},device)
    except ValueError:pass
    else:raise AssertionError('identity bypass')
    with lock(Path(tmp)/'LOCK'):
        try:
            with lock(Path(tmp)/'LOCK'):pass
        except OSError:pass
        else:raise AssertionError('duplicate launch')
passed('atomic interruption optimizer Torch CUDA NumPy Python RNG exact resume identity and lock')
slots={};better(slots,m,1,1.,2.);better(slots,m,2,1.,2.);assert slots['V']['epoch']==1 and slots['C']['epoch']==1
try:better(slots,m,3,float('nan'),2.)
except FloatingPointError:pass
else:raise AssertionError('NaN accepted')
passed('independent earliest V/C slots and nonfinite rejection')
# Pure mathematical state/window tests on synthetic temperatures only.
T=np.repeat(10*np.sin(np.arange(9000)/80),4);state,sev,stats=fit_statistics(T)
for phase in range(96):assert state_window(state,phase,train=True).shape==(480,8)
mut=T.copy();mut[2000:]+=30
assert np.allclose(physical_states(mut,-5,0,2,8)[:2000],physical_states(T,-5,0,2,8)[:2000],equal_nan=True)
for bad in (-1,32209):
    try:state_window(state,bad,train=True)
    except PermissionError:pass
    else:raise AssertionError('Train boundary bypass')
ww=1+2*sev[720:33024];counts=np.convolve(np.ones(32209),np.ones(96));assert np.isclose(np.average(ww/stats['weight_normalizer'],weights=counts),1)
p=torch.randn(5,96,3);truth=torch.randn_like(p);weight=torch.rand(5,96)+.2
whole=weighted_loss(p,truth,weight);parts=(weighted_loss(p[:2],truth[:2],weight[:2])*2+weighted_loss(p[2:],truth[2:],weight[2:])*3)/5
assert torch.allclose(whole,parts)
passed('all96 state phases causal physical features Train boundaries occurrence normalization batch invariance')
bench=[]
for arm in ('D','D+S','W'):
    m=create(arm,42,device);m.train();opt=torch.optim.AdamW(m.parameters(),lr=3e-4,weight_decay=1e-4)
    bx=[torch.randn(32,t,c,device=device) for t,c in ((720,3),(720,8),(96,8),(96,13))];bs=torch.randn(32,480,8,device=device);by=torch.randn(32,96,3,device=device)
    if device=='cuda':torch.cuda.reset_peak_memory_stats();torch.cuda.synchronize()
    start=time.perf_counter()
    for i in range(100):
        opt.zero_grad(set_to_none=True);pred=m(*bx,state=bs);loss=weighted_loss(pred,by,torch.ones(32,96,device=device) if arm=='W' else None);loss.backward();torch.nn.utils.clip_grad_norm_(m.parameters(),1.,error_if_nonfinite=True);opt.step()
    if device=='cuda':torch.cuda.synchronize()
    sec=(time.perf_counter()-start)/100
    bench.append(dict(arm=arm,synthetic=True,batch=32,steps=100,parameters=sum(p.numel() for p in m.parameters()),seconds_per_step=sec,peak_allocated=torch.cuda.max_memory_allocated() if device=='cuda' else None,peak_reserved=torch.cuda.max_memory_reserved() if device=='cuda' else None,estimated_two_fits_training_seconds=sec*20140*2))
    passed(f'{arm} synthetic100step full Batch32 benchmark')
(O/'TEST_MATRIX.json').write_text(json.dumps(results,indent=2),encoding='utf8')
(O/'SYNTHETIC_BENCHMARK.json').write_text(json.dumps(dict(device=device,gpu=torch.cuda.get_device_name() if device=='cuda' else None,arms=bench,total_six_fits_training_seconds=sum(b['estimated_two_fits_training_seconds'] for b in bench),note='training estimate only; validation/checkpoint/plot overhead additional; no real model execution'),indent=2),encoding='utf8')
print('ALL_SYNTHETIC_TESTS_PASS',flush=True)
