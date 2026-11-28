"""Synthetic integration of actual runner update/predict, exports, diagnostics and plots."""
from pathlib import Path
import sys,json,tempfile
import numpy as np
import torch
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'07_src/wp17_cpa_v1'))
from campaign_wp17 import Development,update,predict,registry
from cpa import create,tensor_hashes
from process import fit_statistics
from evaluation import metrics,write_long,protection,severity_rows
from diagnostics import summarize
from figures import render
from transactions import atomic,sha,capture,restore
O=R/'13_reports/wp17_cpa_v1/P1_20261128';torch.set_num_threads(2)
rng=np.random.default_rng(1700);d=Development.__new__(Development)
d.device='cuda';d.p=rng.normal(size=(33888,3));d.w=np.repeat(rng.normal(size=(8472,8)),4,axis=0);d.w[:,0]=np.repeat(10*np.sin(np.arange(8472)/80),4)
d.c=rng.normal(size=(33888,13));d.day=np.tile((np.arange(96)>=30)&(np.arange(96)<65),353);d.night=~d.day
d.t=np.datetime64('2022-01-01','m')+np.arange(33888)*np.timedelta64(15,'m');d.pm=d.p[:33024].mean(0);d.ps=d.p[:33024].std(0);d.wm=d.w[:33024].mean(0);d.ws=d.w[:33024].std(0);d.wm[5:7]=0;d.ws[5:7]=1
d.states,d.severity,d.stats=fit_statistics(d.w[:,0]);d.val=np.arange(346,353)*96-720;d.idx=d.val[:,None]+720+np.arange(96);d.dates=np.array(['SYNTHETIC'+str(j) for j in range(7)])
records=[]
for arm in ('D','D+S','W'):
    m=create(arm,42,'cuda',d.stats);opt=torch.optim.AdamW(m.parameters(),lr=3e-4,weight_decay=1e-4);m.train();log=[]
    # Full production Batch32 and tail17, using synthetic-only observations.
    for epoch in (1,2):
        losses=[]
        for starts in (np.arange(32),np.arange(32,49)):
            x,s,y,w,fi=d.train_batch(starts);pred,ev,loss=update(m,opt,x,s,y,w if arm=='W' else None);losses.append(float(loss.detach()))
        n,ev=predict(m,d);p=n*d.ps+d.pm;a,rows=metrics(d,n,p);gate=protection(d.p[d.idx],p,p,d.day[d.idx]);assert len(gate)==12 and all(g['passed'] for g in gate)
        log.append(dict(epoch=epoch,updates=2,loss=float(np.mean(losses)),lr=.0003,V_normalized_mse=float(np.mean(((p-d.p[d.idx])/d.ps)**2)),C_normalized_mse=float(np.mean(((p[:5]-d.p[d.idx[:5]])/d.ps)**2))))
    assert np.isfinite(p).all() and p.shape==(7,96,3)
    ev={f'C/{k}':v for k,v in ev.items()};ev.update(physical_state=d.states[d.idx],severity=d.severity[d.idx])
    hist,edges=np.histogram((1+2*d.severity[720:33024])/d.stats['weight_normalizer'],bins=32,weights=np.convolve(np.ones(32209,dtype=np.int64),np.ones(96,dtype=np.int64)));ev['train_weight_hist_count']=hist;ev['train_weight_hist_edges']=edges
    if arm=='D+S':
        m.eval();x,s,_=d.inputs(d.val)
        with torch.inference_mode():
            normal=m(*x,state=s)
            for route in ('query','film'):
                for mode in ('zero','shuffle'):
                    different=m(*x,state=s,**{route+'_mode':mode});assert (normal-different).abs().max()>0,(route,mode)
                    ev[f'sensitivity/{route}/{mode}/prediction']=different.cpu().numpy()
    if arm=='D+S':
        with torch.inference_mode():
            tx,ts,ti=d.inputs(np.arange(49),True);_,te=m(*tx,state=ts,diagnostics=True)
        zz=te['Z'].cpu().numpy().reshape(-1,12);xx=np.column_stack((np.ones(len(zz)),zz));coeff=np.linalg.lstsq(xx,ts[:,-96:].cpu().numpy().reshape(-1,8),rcond=None)[0]
        ev['probe_train_ols_coefficients']=coeff;ev['probe_val_estimates']=np.concatenate((np.ones((7,96,1)),ev['C/Z']),-1)@coeff
    summary=summarize(ev);assert isinstance(summary,dict)
    with tempfile.TemporaryDirectory(dir=O,prefix='synthetic_runner_') as temp:
        path=Path(temp);arrays={f'C/{k}':v for k,v in a.items()};arrays['baseline/E0']=p
        atomic(path/'DEVELOPMENT_PREDICTIONS.npz',arrays,'npz');atomic(path/'MECHANISM_EVIDENCE.npz',ev,'npz');atomic(path/'EPOCH_LOG.json',log,'json');atomic(path/'PROTECTION.json',gate,'json');write_long(path/'METRICS_LONG.csv',rows)
        with np.load(path/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as z:assert np.array_equal(z['C/Val/raw'],p)
        # One integrated D+S composite; source values are all explicitly synthetic.
        if arm=='D+S':
            import shutil
            core=O/'SYNTHETIC_FIGURE_INPUTS';core.mkdir(exist_ok=True)
            for name in ('DEVELOPMENT_PREDICTIONS.npz','MECHANISM_EVIDENCE.npz','EPOCH_LOG.json','PROTECTION.json'):shutil.copyfile(path/name,core/name)
            render(core,synthetic=True)
        before=tensor_hashes(m);identity={'synthetic_integration':True,'arm':arm};atomic(path/'LAST.pt',capture(m,opt,identity,2,{},log));restore(path/'LAST.pt',m,opt,identity,'cuda');assert tensor_hashes(m)==before
    records.append(dict(arm=arm,status='PASS',synthetic_epochs=2,synthetic_updates=4,production_batch32_tail17=True,real_forward=0,export_metrics_protection_diagnostics=True))
assert len(registry())==6
from paired import pair_tables
with tempfile.TemporaryDirectory(dir=O,prefix='synthetic_pairs_') as temp:
    root=Path(temp);baseroot=root/'synthetic_E0';fixture=[]
    for seed in (42,3407):
        bd=baseroot/f'manual_runs_v12_v31_seed42_3407/WP15B-V12-E0-S{seed}';bd.mkdir(parents=True)
        fixture_arrays={f'{slot}/{k}':v for slot in ('C','V') for k,v in a.items()};atomic(bd/'DEVELOPMENT_PREDICTIONS.npz',fixture_arrays,'npz')
        for arm,tag in [('D','D'),('D+S','DS'),('W','W')]:
            dd=root/f'WP17CPA-V1-{tag}-S{seed}';dd.mkdir();fixture.append(dict(arm=arm,seed=seed))
            atomic(dd/'VALIDATION_METRICS.json',[dict(slot=slot,arm=arm,**row) for slot in ('V','C') for row in rows],'json')
    pair_tables(root,fixture,d,baseroot)
    import csv
    paired=list(csv.DictReader((root/'PAIRED_METRICS_SUMMARY.csv').open(encoding='utf-8-sig')))
    assert len(paired)>0 and all(int(r['seed_count'])==2 for r in paired)

(O/'RUNNER_INTEGRATION.json').write_text(json.dumps(dict(status='PASS',records=records,registry='exact six fits',paired_metrics='PASS with synthetic E0 fixtures and two seeds',real_model_forward=0,real_backward=0,formal_fits=0,test_payload_reads=0),indent=2),encoding='utf8')
print('SYNTHETIC_RUNNER_INTEGRATION_PASS')

