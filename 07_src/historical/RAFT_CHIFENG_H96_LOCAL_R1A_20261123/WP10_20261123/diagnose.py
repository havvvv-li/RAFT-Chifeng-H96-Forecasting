"""Read-only checkpoint replay and diagnostic gradients. No optimizer is created."""
from pathlib import Path
from hashlib import sha256
from itertools import product
from io import BytesIO
import csv,json,sys
import numpy as np
import torch
import torch.nn.functional as F

out=Path(__file__).resolve().parent
root=out.parent
base=root.parent
runs=base/'RAFT_CHIFENG_H96_LOCAL_R1A_RUNS'
sys.path.insert(0,str(root))
from src.data import DOMAINS,LENGTHS,MODES,Scaler,channel_values,windows
from src.phys import PHYS_SHA,LABEL_SHA,decode_phys
from src.formal_runner import PHYS_PATH,LABEL_PATH,read_bound_file,check_labels
from src.raft import RAFT, MemoryBank, pooled
from src.runner import metrics,BATCH,LR,type1_after_epoch

torch.set_num_threads(2)
device='cuda' if torch.cuda.is_available() else 'cpu'
def sha(p): return sha256(p.read_bytes()).hexdigest()
def js(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def write(name,rows):
    with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def metric(pred,target,channels):
    return [dict(channel=ch,**{k:m[i] for k,m in metrics(torch.from_numpy(pred),torch.from_numpy(target)).items()
                               if k in ('mae','rmse','mse','r2','ramp_mae')}) for i,ch in enumerate(channels)]
def weight_digest(state):
    return [(n,str(t.dtype),tuple(t.shape),sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()) for n,t in state.items()]
approval=js(root/'LOCAL_R1A_APPROVAL.json')
assert all(sha(root/f)==h for f,h in approval['artifacts'].items())
wp9=js(base/'RAFT_CHIFENG_H96_WP9_20261123/READONLY_AUDIT_RECEIPT.json')
selection,=(runs/'_campaign_logs').glob('*_R1A_SELECTION_AUDIT.json')
assert sha(selection)==wp9['source_selection_sha256']
receipts=js(selection)['receipts_sha256']
payload=read_bound_file(PHYS_PATH); power,night,alt=decode_phys(payload,PHYS_SHA)
with np.load(BytesIO(payload),allow_pickle=False) as asset: time=asset['time'].copy()
labels=check_labels(read_bound_file(LABEL_PATH))
assert len(labels)==334
dreg=[dict(role='Phys development',sha256=PHYS_SHA,first=str(time[0]),last=str(time[-1]),points_or_days=len(time)),
      dict(role='ECF and GB development labels',sha256=LABEL_SHA,first=labels[0]['date'],last=labels[-1]['date'],points_or_days=len(labels))]
write('WP10_DATA_IDENTITY.csv',dreg)
query_rows=[]; train=[]; schedules=[]
from datetime import datetime
for L in LENGTHS:
    for domain in DOMAINS:
        ws=windows(L,domain)
        for w in ws:
            a=time[w.target]
            assert str(a).endswith('T00:00') and time[w.start]==a-np.timedelta64(L*15,'m')
            assert time[w.target-1]==a-np.timedelta64(15,'m') and str(time[w.target-1]).endswith('T23:45')
            assert len(time[w.target:w.end])==96 and time[w.end-1]==a+np.timedelta64(95*15,'m')
            assert str(time[w.end-1])<'2022-12-01'
            row=dict(L=L,domain=domain,date=str(a)[:10],query_start=str(time[w.start]),
                     origin=str(time[w.target-1]),target_start=str(a),target_end=str(time[w.end-1]))
            if L==720: query_rows.append(row)
            if domain=='Train': train.append(row)
    n=len(windows(L,'Train')); b=(n+BATCH-1)//BATCH
    for epoch in range(1,11):
        schedules.append(dict(L=L,epoch=epoch,train_queries=n,batch_size=BATCH,batches=b,last_batch=n-(b-1)*BATCH,
             lr_used_code=LR if epoch==1 else type1_after_epoch(epoch-1),evidence='source reconstruction; epoch10 checked in checkpoint'))
write('L720_QUERY_INDEX.csv',query_rows);write('TRAIN_QUERY_COVERAGE.csv',train)
write('OPTIMIZER_SCHEDULER_AUDIT.csv',schedules)
for g in (1,2,4):
    t=torch.arange(96*3,dtype=torch.float64).reshape(1,96,3)
    torch.testing.assert_close(pooled(t+torch.tensor([20.,-40.,80.]),g,True),pooled(t,g,True),rtol=0,atol=0)
assert np.all(power[night,1]==0) and np.count_nonzero(power[~night,1]<0)==149
traces=[];weights=[];registry=[];repro=[]; grads=[]; summary=[]; daily=[];ramps=[];pvs=[]; points=[]
raw_outputs={}; neighbor_arrays={}; worst_replay=0.0
ntrain=263*96
for mode in MODES:
    selected=channel_values(power,mode)
    channels=('Wind','PV','Load') if mode=='Multi' else (mode.split('-')[1],)
    scaler_ref=Scaler.fit_train(selected[:ntrain])
    values=torch.from_numpy(scaler_ref.transform(selected))
    bank=MemoryBank(values[:ntrain],720)
    assert bank.count==24433
    domains={}
    for domain in ('Ordinary Val','Cold-Val'):
        ws=windows(720,domain)
        q=torch.stack([values[w.start:w.target] for w in ws])
        target=torch.stack([values[w.target:w.end] for w in ws])
        cached=[[] for _ in bank.periods]
        for lo in range(0,len(ws),BATCH):
            result=bank.retrieve(q[lo:lo+BATCH].to(device),20)
            for i,g in enumerate(bank.periods):
                cached[i].append(result.trajectories[i].cpu())
                for j in range(len(result.indices[i])):
                    w=ws[lo+j]
                    ix=result.indices[i][j].cpu()
                    scores=result.scores[i][j].cpu().numpy(); probs=result.weights[i][j].cpu().numpy()
                    assert len(ix.unique())==20 and int(ix.max())+816 <= ntrain and np.isclose(probs.sum(),1)
                    day=str(time[w.target])[:10]
                    trace_key=f'{mode}_{day}_p{g}'
                    vals=bank.values[ix]
                    neighbor_arrays[trace_key]=vals.numpy().copy()
                    for k,s in enumerate(ix.tolist()):
                        traces.append(dict(mode=mode,domain=domain,date=day,period=g,rank=k+1,key_start_slot=s,
                            key_start=str(time[s]),key_end=str(time[s+719]),value_start=str(time[s+720]),value_end=str(time[s+815]),npz_key=trace_key))
                        weights.append(dict(mode=mode,domain=domain,date=day,period=g,rank=k+1,pearson=float(scores[k]),weight=float(probs[k])))
        domains[domain]=(ws,q,target,tuple(torch.cat(a) for a in cached))
    for seed in range(3):
        fit=f'{mode}:720:20:{seed}:full'; path=runs/fit.replace(':','__')
        rp=path/'TASK_RECEIPT.json'; r=js(rp)
        assert sha(rp)==receipts[fit] and r['fit_id']==fit and r['status']=='complete'
        for f,h in r['outputs_sha256'].items(): assert sha(path/f)==h
        ck={k:torch.load(path/'checkpoint'/f'{k}.pt',map_location='cpu',weights_only=True) for k in ('O','C','final')}
        saved=ck['O']; identity=weight_digest(saved['model'])
        assert all(weight_digest(s['model'])==identity and s['epoch']==10 and s['identity']==dict(mode=mode,length=720,m=20,seed=seed,variant='full') for s in ck.values())
        assert np.array_equal(saved['scaler_mean'],scaler_ref.mean) and np.array_equal(saved['scaler_scale'],scaler_ref.scale)
        assert saved['optimizer']['param_groups'][0]['lr']==type1_after_epoch(9)
        assert {int(v['step']) for v in saved['optimizer']['state'].values()}=={80}
        registry.append(dict(fit_id=fit,epoch=10,**{f'{k}_sha256':r['outputs_sha256'][f'checkpoint/{k}.pt'] for k in ck},
                             state_sha256=sha256(repr(identity).encode()).hexdigest(),replayed_slot='O'))
        model=RAFT(720,len(channels),20).to(device)
        model.load_state_dict(saved['model']);model.eval()
        if seed==0:
            ws=windows(720,'Train')[:BATCH]
            x=torch.stack([values[w.start:w.target] for w in ws]).to(device)
            y=torch.stack([values[w.target:w.end] for w in ws]).to(device)
            retrieved=bank.retrieve(x,20,[w.start for w in ws])
            for ix in retrieved.indices:
                assert torch.all((ix-torch.tensor([w.start for w in ws],device=device)[:,None]).abs()>=816)
            yp=model(x,retrieved.trajectories)
            assert yp.shape==y.shape
            loss=F.mse_loss(yp,y)
            params=list(model.named_parameters())
            gradients=torch.autograd.grad(loss,[v for _,v in params])
            for (name,param),grad in zip(params,gradients):
                grads.append(dict(fit_id=fit,module=name,partition='Train',batch_days=len(ws),mse=loss.item(),
                    grad_l2=grad.norm().item(),grad_absmax=grad.abs().max().item(),
                    finite=bool(torch.isfinite(grad).all()),nonzero=int(grad.count_nonzero()),elements=grad.numel()))
        report=js(path/'CHECKPOINT_METRICS.json')
        for domain,(ws,q,y,cache) in domains.items():
            collected={}
            def put(name,value):
                collected.setdefault(name,[]).append(value.detach().cpu().numpy())
            with torch.no_grad():
                for start in range(0,len(q),BATCH):
                    sl=slice(start,start+BATCH)
                    x=q[sl].to(device); vals=tuple(v[sl].to(device) for v in cache)
                    end=x[:,-1:]
                    normal=model(x,vals)
                    captured={}
                    def hook(name):
                        def observe(module, args, result):
                            captured[name]=(args[0],result)
                        return observe
                    hooks=[model.linear_x.register_forward_hook(hook('local')),model.linear_pred.register_forward_hook(hook('head'))]
                    hooks.extend(p.register_forward_hook(hook(f'p{g}')) for g,p in zip(model.periods,model.retrieval_pred))
                    try: observed=model(x,vals)
                    finally:
                        for h in hooks: h.remove()
                    assert torch.equal(normal,observed) and normal.shape==y[sl].shape
                    put('final',normal); put('local',captured['local'][1].transpose(1,2)+end)
                    put('offset',end); head_in,head_out=captured['head']
                    put('concat_normalized',head_in.transpose(1,2));put('head_normalized',head_out.transpose(1,2))
                    loc=head_in[...,:96];ret=head_in[...,96:]
                    weight=model.linear_pred.weight; bias=model.linear_pred.bias
                    local_term=F.linear(loc,weight[:,:96],bias)
                    retrieval_term=F.linear(ret,weight[:,96:])
                    torch.testing.assert_close(local_term+retrieval_term,head_out,atol=5e-6,rtol=3e-5)
                    put('head_local_bias',local_term.transpose(1,2)+end)
                    put('head_retrieval_delta_normalized',retrieval_term.transpose(1,2))
                    put('retrieval_sum_normalized',ret.transpose(1,2))
                    for g,v in zip(model.periods,vals):
                        put(f'pure_p{g}',v.repeat_interleave(g,dim=1)+end)
                        put(f'weighted_value_p{g}_normalized',v)
                        put(f'projection_p{g}_normalized',captured[f'p{g}'][1].transpose(1,2))
            z={k:np.concatenate(v) for k,v in collected.items()}
            physical={k:scaler_ref.inverse(z[k]) for k in ('final','local','pure_p1','pure_p2','pure_p4','head_local_bias')}
            for g in (1,2,4):
                physical[f'projection_p{g}_proxy']=scaler_ref.inverse(z[f'projection_p{g}_normalized']+z['offset'])
                z[f'query_p{g}_normalized']=pooled(q,g,True).numpy()
            physical['retrieval_sum_proxy']=scaler_ref.inverse(z['retrieval_sum_normalized']+z['offset'])
            physical['lag96']=np.stack([selected[w.target-96:w.target] for w in ws])
            target=scaler_ref.inverse(y.numpy())
            raw_target=np.stack([selected[w.target:w.end] for w in ws])
            expected=report['cross_domains']['O']['ordinary' if domain=='Ordinary Val' else 'cold']
            assert np.max(np.abs(target-raw_target))<0.0001
            recomputed=metrics(torch.from_numpy(physical['final']),torch.from_numpy(target))
            for key in ('mae','rmse','mse','r2','ramp_mae'):
                diff=np.max(np.abs(np.asarray(expected[key])-np.asarray(recomputed[key])))
                assert np.allclose(expected[key],recomputed[key],rtol=5e-5,atol=1e-5),(fit,domain,key,diff)
                repro.append(dict(fit_id=fit,domain=domain,metric=key,max_abs_difference=diff,hook_exact=True))
            assert np.isclose(float(((z['final']-y.numpy())**2).mean()),expected['normalized_mse'],rtol=5e-5,atol=1e-6)
            prefix=f'{mode}_s{seed}_'+('O' if domain=='Ordinary Val' else 'C')
            for name,val in {**z,**{k+'_phys':v for k,v in physical.items()},'target_phys':target}.items():
                raw_outputs[prefix+'__'+name]=val
            for name,pred in physical.items():
                for row in metric(pred,target,channels): summary.append(dict(fit_id=fit,mode=mode,seed=seed,domain=domain,branch=name,**row))
                d1=np.diff(pred,axis=1);d2=np.diff(target,axis=1)
                for i,ch in enumerate(channels):
                    v=d1[:,:,i];t=d2[:,:,i];err=np.abs(v-t)
                    ramps.append(dict(fit_id=fit,domain=domain,branch=name,channel=ch,mae=err.mean(),
                         rmse=np.sqrt(((v-t)**2).mean()),sign_accuracy=(np.sign(v)==np.sign(t)).mean(),
                         up_mae=err[t>0].mean() if np.any(t>0) else None,down_mae=err[t<0].mean() if np.any(t<0) else None))
                    for j,w in enumerate(ws):
                        x=pred[j,:,i];y_=target[j,:,i]
                        daily.append(dict(fit_id=fit,domain=domain,date=str(time[w.target])[:10],branch=name,channel=ch,
                           mae=np.abs(x-y_).mean(),rmse=np.sqrt(((x-y_)**2).mean()),pred_mean=x.mean(),true_mean=y_.mean(),
                           signed_bias=(x-y_).mean(),pred_std=x.std(),true_std=y_.std(),std_ratio=x.std()/y_.std() if y_.std() else None,
                           correlation=np.corrcoef(x,y_)[0,1] if x.std() and y_.std() else None,
                           peak_amp_error=x.max()-y_.max(),valley_amp_error=x.min()-y_.min(),
                           peak_lag_minutes=int((x.argmax()-y_.argmax())*15),valley_lag_minutes=int((x.argmin()-y_.argmin())*15)))
                    if ch=='PV':
                        mask=np.stack([night[w.target:w.end] for w in ws]); y_=target[:,:,i]; x=pred[:,:,i]
                        raw=raw_target[:,:,i]
                        for label,who in [('day',~mask),('night',mask),('negative_day',(~mask)&(raw<0)),('zero_night',mask&(raw==0))]:
                            e=(x-y_)[who]
                            pvs.append(dict(fit_id=fit,domain=domain,branch=name,segment=label,count=len(e),
                                            mae=np.abs(e).mean() if len(e) else None,rmse=np.sqrt((e**2).mean()) if len(e) else None))
            for j,w in enumerate(ws):
                for k in range(96):
                    for i,ch in enumerate(channels):
                        points.append(dict(fit_id=fit,domain=domain,target_time=str(time[w.target+k]),channel=ch,
                             actual=raw_target[j,k,i],evaluation_target=target[j,k,i],**{n:v[j,k,i] for n,v in physical.items()}))
        assert weight_digest(model.state_dict())==identity
        print(fit,'verified',flush=True)
for filename,rows in [('WP10_MODEL_REGISTRY.csv',registry),('GRADIENT_FLOW_AUDIT.csv',grads),('INFERENCE_REPLAY.csv',repro),
 ('RETRIEVAL_CASES.csv',traces),('RETRIEVAL_WEIGHTS.csv',weights),('BRANCH_METRICS.csv',summary),
 ('PURE_RETRIEVAL_DIAGNOSTICS.csv',[r for r in summary if r['branch'].startswith('pure_')]),
 ('L720_PREDICTION_OUTPUTS.csv',points),('DAILY_METRICS.csv',daily),('RAMP_METRICS.csv',ramps),('PV_DAY_NIGHT_METRICS.csv',pvs)]:
    write(filename,rows)
np.savez_compressed(out/'LOCAL_FORECAST_OUTPUTS.npz',**{k:v for k,v in raw_outputs.items() if k.endswith('__local') or k.endswith('__local_phys')})
np.savez_compressed(out/'MULTISCALE_BRANCH_OUTPUTS.npz',**raw_outputs)
np.savez_compressed(out/'RETRIEVED_VALUE_TRAJECTORIES.npz',**neighbor_arrays)
print('DONE',device,len(points),len(traces),len(grads))

