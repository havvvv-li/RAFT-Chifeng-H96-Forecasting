import csv, hashlib, io, json, sys, time
from collections import defaultdict
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
import torch

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
SRC=ROOT/'WP14_FIT_V10_20261124'/'V1_1'/'V1_1_1'/'V1_1_2'
sys.path.insert(0,str(SRC))
from core import ARMS, PERIODS, TARGETS, L, H, development, solar, digest
from cache import query_indices, _load_committed, binding
from runner import configuration, ready_model, predict, normalized_batch, rate, label_strata
from multiscale import MultiScale
from retrieval import WEATHER_MAP

DOMS=('Ordinary Val','Cold-Val')
RNGS=(4201,4202,4203)
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name,rows): pd.DataFrame(rows).to_csv(OUT/(name+'.csv'),index=False,encoding='utf-8-sig')
def rms(x): return float(np.sqrt(np.mean(np.square(x)))) if np.size(x) else np.nan
def corr(x,y):
    x=np.ravel(x); y=np.ravel(y)
    return float(np.corrcoef(x,y)[0,1]) if len(x)>1 and x.std()>1e-12 and y.std()>1e-12 else np.nan
def metrics(y,p,sd,mask=None):
    yc=y-y.mean(1,keepdims=True); pc=p-p.mean(1,keepdims=True)
    yr=np.diff(y,axis=1); pr=np.diff(p,axis=1)
    err=p-y; e=err.mean(1); ec=pc-yc
    ramp=pr-yr
    a=np.ones_like(y,dtype=bool) if mask is None else mask
    ar=a[:,1:] & a[:,:-1]
    den=y[a].var() if a.any() else np.nan
    mae=lambda x: float(np.mean(np.abs(x))) if x.size else np.nan
    mse=rms(err[a])**2
    return dict(days=len(y),points=int(a.sum()),ramp_points=int(ar.sum()),mae=mae(err[a]),mse=mse,
        rmse=float(np.sqrt(mse)),nmse=mse/sd**2,r2=1-mse/den if den>(sd*1e-6)**2 else np.nan,
        bias=float(err[a].mean()) if a.any() else np.nan, daily_mean_bias=float(e.mean()),
        daily_mean_error_mse=rms(e)**2, centered_error_mse=rms(ec)**2, centered_rmse=rms(ec),
        decomp_residual=(rms(e)**2+rms(ec)**2-rms(err)**2),
        truth_between_variance=float(y.mean(1).var()),truth_within_variance=rms(yc)**2,
        intraday_corr=corr(yc[a],pc[a]),diff_corr=corr(yr[ar],pr[ar]),
        ramp_mae=mae(ramp[ar]),ramp_rmse=rms(ramp[ar]),
        amplitude_ratio=rms(pc)/rms(yc) if rms(yc)>1e-12 else np.nan,
        peak_bias=float((p.max(1)-y.max(1)).mean()),valley_bias=float((p.min(1)-y.min(1)).mean()),
        peak_timing_mae_steps=mae(p.argmax(1)-y.argmax(1)),
        valley_timing_mae_steps=mae(p.argmin(1)-y.argmin(1)))
def metrics_rows(y,p,sd,meta,dates,*,daily=False):
    out=[]
    for j,t in enumerate(TARGETS):
        out.append(dict(meta,target=t,date='ALL',**metrics(y[:,:,j],p[:,:,j],sd[j])))
        if daily:
            for i,d in enumerate(dates):
                out.append(dict(meta,target=t,date=d,**metrics(y[i:i+1,:,j],p[i:i+1,:,j],sd[j])))
    return out

def physical(data,pos,case,a,g,ps):
    ids=case['ids'][a,pos,g]; weights=case['weights'][a,pos,g]
    vals=data.power[ids[...,None]+L+np.arange(H)]
    w=weights[...,None,None]
    period=PERIODS[g]
    pooled=vals.reshape(*vals.shape[:3],H//period,period,3).mean(-2)
    raw=(w*vals).sum(2)
    v0=(w*pooled).sum(2).repeat(period,axis=2)
    anchor=data.power[case['raw'][pos]+L-1][:,None,None]
    old_anchor=data.power[ids+L-1][...,None,:]
    v2=(w*(vals-old_anchor)).sum(2)+anchor
    diffs=np.diff(vals,axis=-2,prepend=old_anchor)
    v3=(w*diffs).sum(2).cumsum(2)+anchor
    v1=v0-(w*old_anchor).sum(2)+anchor
    return ids,weights,vals,raw,(v0,v1,v2,v3)

def pieces(m,x):
    p,w,u,c=x
    last=p[:,-1:]
    a=m.power((p-last).transpose(1,2)); b=m.weather(w.transpose(1,2))
    return last,a,b,m.oracle(u.transpose(1,2)),m.calendar(c.transpose(1,2))
def decode(m,ctx,joint,ablate=''):
    last,a,b,u,c=ctx
    part=[a[:,:,-1],a.mean(-1),b[:,:,-1],b.mean(-1)]
    names=['power_last','power_mean','weather_last','weather_mean']
    for i,n in enumerate(names):
        if ablate==n: part[i]=torch.zeros_like(part[i])
    g=m.global_mix(torch.cat(part,dim=1))[:,:,None].expand(-1,-1,H)
    guesses=[]
    for t in range(3):
        local=m.local[t](a[:,:,-1])[:,:,None].expand(-1,-1,H)
        if ablate=='local': local=torch.zeros_like(local)
        if ablate=='global': g=torch.zeros_like(g)
        guesses.append(m.heads[t](m.decoder[t](torch.cat(
            (g,u,c,local,joint[:,t].transpose(1,2)),dim=1))))
    return torch.cat(guesses,dim=1).transpose(1,2)+last
def interventions(m,x,sc,arm,bank,case,pos,domain):
    ctx=pieces(m,x)
    B=len(pos)
    zero=x[0].new_zeros((B,3,H,3))
    out={}; lat={}
    jnt=zero
    rep=lambda q,i,r:tuple(r if n==i else b for n,b in enumerate(q))
    if sc is not None:
        alpha=m.retrieval.scale_weights().T[:,None,:,None,None]
        proj=torch.stack([linear(v.transpose(-1,-2)).transpose(-1,-2)
                          for linear,v in zip(m.retrieval.projections,sc)])*alpha
        jnt=proj.sum(0)
        out['I1_zero_joint']=decode(m,ctx,zero)
        a=ARMS.index(arm)-1
        rng_hash=sum(ord(k) for k in domain)
        q=case['raw'][pos]
        source=(pos+1)%len(case['raw'])
        for g,p in enumerate(PERIODS):
            out[f'drop_P{p}']=decode(m,ctx,jnt-proj[g])
            out[f'keep_P{p}']=decode(m,ctx,proj[g])
            for t,target in enumerate(TARGETS):
                z=proj[g,:,t]
                lat[f'{target}_P{p}']=(float(z.square().mean().sqrt()),float(alpha[g,0,t,0,0]))
        for t,n in enumerate(TARGETS):
            j=jnt.clone();j[:,:,:,t]=0
            out['remove_value_'+n]=decode(m,ctx,j)
        diag=jnt.clone()
        for t in range(3):
            for u in range(3):
                if t!=u: diag[:,t,:,u]=0
        out['own_value_channel_only']=decode(m,ctx,diag)
        for mode,seed in [('I2_random',s) for s in RNGS]+[('I3_mismatch',4201),('I4_swap',4201)]:
            vals=[]
            for g in range(3):
                ids=case['ids'][a,pos,g].copy()
                w=case['weights'][a,pos,g].copy()
                for i,raw in enumerate(q):
                    stop=min(bank.size,int(raw)-H)
                    for t in range(3):
                        rng=np.random.default_rng([seed,rng_hash,int(raw),g,t])
                        if mode=='I2_random': ids[i,t]=rng.choice(stop,20,replace=False)
                        elif mode=='I3_mismatch':
                            shift=int(rng.integers(1,stop))
                            ids[i,t]=(ids[i,t]+shift)%stop
                        else:
                            alt=case['ids'][a,source[i],g,t]
                            if (alt<stop).all():
                                ids[i,t]=alt
                                w[i,t]=case['weights'][a,source[i],g,t]
                vals.append(torch.as_tensor(bank.aggregate(g,ids,w),device=x[0].device))
            out[f'{mode}_{seed}']=decode(m,ctx,m.retrieval(vals))
    out['matched']=decode(m,ctx,jnt)
    out['oracle_decoder_zero']=decode(m,rep(ctx,3,torch.zeros_like(ctx[3])),jnt)
    if sc is not None:
        out['oracle_decoder_zero_and_retrieval_zero']=decode(m,rep(ctx,3,torch.zeros_like(ctx[3])),zero)
    if arm=='B0':
        for j,n in enumerate(('power','history_weather','oracle','calendar'),1):
            z=ctx[j]
            lat[n]=(float(z.square().mean().sqrt()),float(z.std(dim=0,unbiased=False).mean()))
            out[n+'_representation_zero']=decode(m,rep(ctx,j,torch.zeros_like(z)),zero)
            out[n+'_representation_roll']=decode(m,rep(ctx,j,z.roll(1,0)),zero)
            x_j=x[j-1]
            altered=rep(x,j-1,torch.zeros_like(x_j))
            out[n+'_input_zero']=decode(m,pieces(m,altered),zero)
        for n in ('power_last','power_mean','weather_last','weather_mean','local','global'):
            out[n+'_zero']=decode(m,ctx,zero,n)
        for hours in (6,24,72):
            for j,n in enumerate(('power','history_weather')):
                filled=x[j].clone()
                filled[:,:-4*hours]=0
                out[n+f'_last_{hours}h']=decode(m,pieces(m,rep(x,j,filled)),zero)
        for j,n,k in ((1,'past_temperature',0),(2,'oracle_temperature',0),
                      (2,'oracle_windspeed',4),(2,'oracle_diffuse',7)):
            v=x[j].clone()
            v[:,:,k]+=.1
            out[n+'_plus_point1_sd']=decode(m,pieces(m,rep(x,j,v)),zero)
        v=x[2].clone()
        theta=np.pi/18
        s,c=v[:,:,5].clone(),v[:,:,6].clone()
        v[:,:,5]=s*np.cos(theta)+c*np.sin(theta)
        v[:,:,6]=c*np.cos(theta)-s*np.sin(theta)
        out['oracle_direction_plus_10deg']=decode(m,pieces(m,rep(x,2,v)),zero)
        altered=rep(x,0,x[0]+.1)
        out['power_translate_point1_sd']=decode(m,pieces(m,altered),zero)
    return out,lat
def tag(fit,slot,domain,variant):
    return dict(fit=fit,arm=fit.split('-')[0],seed=int(fit[-1]) if fit[-1].isdigit() else -1,
                slot=slot,domain=domain,variant=variant)
def model_state(path,identity):
    if path.name=='LAST.pt':
        with ZipFile(path) as z:
            payload=z.read('state.pt')
            assert hashlib.sha256(payload).hexdigest()==z.read('SHA256').decode().strip()
        state=torch.load(io.BytesIO(payload),map_location='cpu',weights_only=True)
        state['weights']=state['model']
    else: state=torch.load(path,map_location='cpu',weights_only=True)
    assert state['identity']==identity
    return state
def main():
    begin=time.perf_counter()
    assert torch.cuda.is_available(), 'Expected existing CUDA runtime'
    torch.set_num_threads(3)
    pd.set_option('display.max_columns',20)
    identities=read(SRC/'RELEASE_INPUTS_SHA256.json')
    for name,value in identities.items():
        assert digest(SRC/name)==value,name
    receipt_root=SRC/'manual_formal_runs_v112'
    cfg,_=configuration()
    selection=read(receipt_root/'SELECTION.json')
    logs=[]; hashes=[]; rr={}
    for arm in ARMS:
        for seed in range(3):
            f=f'{arm}-s{seed}'; d=receipt_root/f
            receipt=rr[f]=read(d/'COMPLETE.json')
            ident=receipt['identity']
            assert ident['configuration']==cfg and ident['row']['fit_id']==f
            assert ident['release_sha256']==digest(SRC/'RELEASE_INPUTS_SHA256.json')
            assert ident['cache_sha256']==('none' if arm=='B0' else identities['FROZEN_RETRIEVAL_B1_B2/COMPLETE.json'])
            for name,value in receipt['outputs_sha256'].items():
                assert digest(d/name)==value,(f,name)
                hashes.append(dict(fit=f,file=name,sha256=value))
            l=pd.read_csv(d/'EPOCH_LOG.csv')
            assert l.epoch.tolist()==list(range(1,21))
            np.testing.assert_array_equal(l.optimizer_updates,l.epoch*764)
            np.testing.assert_allclose(l.lr,[rate(cfg,i) for i in l.epoch],rtol=1e-9)
            logs.append(l.assign(fit=f,arm=arm,seed=seed))
    save('VERIFIED_SOURCE_FIT_HASHES',hashes)
    pd.concat(logs).to_csv(OUT/'FIT_EPOCH_LOG.csv',index=False,encoding='utf-8-sig')
    data=development('formal-development')
    qidx={k:query_indices(k) for k in (*DOMS,'Train')}
    targets={d:qidx[d][:,None]+L+np.arange(H) for d in DOMS}
    truth={d:data.power[t] for d,t in targets.items()}
    lag={d:data.power[t-H] for d,t in targets.items()}
    dates={d:data.times[t[:,0]].astype('datetime64[D]').astype(str) for d,t in targets.items()}
    daylight={d:solar(data.times[t])>0 for d,t in targets.items()}
    with np.load(SRC/'PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz',allow_pickle=False) as z:
        print('phys fields',z.files,flush=True)
        night={d:z['mask'][t].astype(bool) for d,t in targets.items()}
    assert len(qidx['Train'])==24433 and len(dates[DOMS[0]])==68 and len(dates[DOMS[1]])==3
    assert all(np.all(data.times[idx+L-1].astype(str).astype('U16').view('U1').reshape(-1,16)[:,11:]==
                     np.array(list('23:45'))) for idx in [qidx[d] for d in DOMS])
    bank=MultiScale(data,'cuda')
    cache=_load_committed(SRC/'FROZEN_RETRIEVAL_B1_B2',binding(),bank,qidx)
    for d,v in cache.items():
        np.testing.assert_array_equal(v['ids'][0,:,:,2],v['ids'][1,:,:,2])
        np.testing.assert_array_equal(v['weights'][0,:,:,2],v['weights'][1,:,:,2])
        for i in range(0,len(v['raw']),512):
            idx=v['raw'][i:i+512]; ids=v['ids'][:,i:i+512]
            if d=='Train': assert (np.abs(ids-idx[None,:,None,None,None])>=L+H).all()
            else: assert (ids+L+H-1 < idx[None,:,None,None,None]+L-1).all()
    print('Provenance, data and cache verified',flush=True)
    scalers=bank.ps,bank.ws
    pm,sd=bank.ps
    predictions={}; replay=[]; epochs=[]; intervention_rows=[]; latency=[]; traincheck=[]
    strat=[]; pv=[]; hourly=[]; offsets=[]
    labels=label_strata()
    temp=data.weather[:data.train_rows,0].reshape(-1,H).mean(-1)
    threshold=float(np.quantile(temp,.1))
    train_ix=qidx['Train']
    train_t=train_ix+L
    relevant=([(int(i), 'daily_2345') for i in np.flatnonzero(train_t%H==0)[::5]]+
              [(int(i), 'all_phase_uniform') for i in range(47,len(train_ix),251)] +
              [(int(i), 'low_temperature') for i in np.flatnonzero(temp[train_t//H]<=threshold)[::59]])
    train_pos=np.asarray([i for i,_ in relevant])
    immutable={}
    with torch.inference_mode():
        for f,receipt in rr.items():
            arm=f.split('-')[0]; seed=int(f[-1]); d0=receipt_root/f
            hist=next(x for x in logs if x.fit.iloc[0]==f)
            model=ready_model(seed,cfg,'cuda').eval()
            with np.load(d0/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as ar:
                for slot in ('O','C','LAST'):
                    state=model_state(d0/(slot+'.pt'),receipt['identity'])
                    model.load_state_dict(state['weights'])
                    mt=model.state_dict()
                    immutable[f+'/'+slot]=hashlib.sha256(b''.join(t.cpu().numpy().tobytes() for t in mt.values())).hexdigest()
                    chosen=int(hist.loc[hist[f'{slot}_normalized_mse'].idxmin(),'epoch']) if slot!='LAST' else 20
                    assert state['epoch']==chosen
                    if slot!='LAST': np.testing.assert_allclose(state['normalized_mse'],hist.loc[chosen-1,f'{slot}_normalized_mse'])
                    epochs.append(dict(fit=f,slot=slot,epoch=chosen,tensor_sha256=immutable[f+'/'+slot]))
                    if arm=='B0' and slot!='LAST':
                        result=[]
                        for i in range(0,len(train_pos),16):
                            pp=train_pos[i:i+16]
                            x,sc=normalized_batch(data,train_ix[pp],*scalers,arm,bank,cache,'Train',pp,'cuda')
                            result.extend(model(*x,arm=arm,scales=sc).cpu().numpy()*sd+pm)
                        for i,(pos,group) in enumerate(relevant):
                            raw=train_ix[pos]; t=raw+L+np.arange(H); y=data.power[t]
                            for j,target in enumerate(TARGETS):
                                traincheck.append(dict(fit=f,slot=slot,group=group,raw=raw,
                                  month=str(data.times[t[0]].astype('datetime64[M]')),phase=str(data.times[raw+L-1])[-5:],
                                  target=target,temperature=float(data.weather[t,0].mean()),
                                  **metrics(y[None,:,j],np.asarray(result)[i:i+1,:,j],sd[j])))
                    for dom in DOMS:
                        q=qidx[dom]
                        p=predict(model,arm,data,q,scalers,bank,cache,dom,'cuda')
                        predictions[(f,slot,dom)]=p
                        np.testing.assert_array_equal(ar[dom+'/truth'],truth[dom])
                        np.testing.assert_array_equal(ar[dom+'/dates'],dates[dom])
                        if slot=='LAST':
                            expected=float(hist[f'{"O" if dom==DOMS[0] else "C"}_normalized_mse'].iloc[-1])
                            got=float(np.mean(((truth[dom]-p)/sd)**2))
                            np.testing.assert_allclose(got,expected,rtol=1e-5,atol=5e-6)
                            replay.append(dict(fit=f,slot=slot,domain=dom,epoch=chosen,archive_nmse=expected,replay_nmse=got,
                                               max_abs=np.nan,comparison='epoch metric'))
                            continue
                        a=ar[f'{slot}/{dom}/pred']
                        np.testing.assert_allclose(p,a,rtol=1e-5,atol=.0005)
                        replay.append(dict(fit=f,slot=slot,domain=dom,epoch=chosen,
                            archive_nmse=np.mean(((a-truth[dom])/sd)**2),replay_nmse=np.mean(((p-truth[dom])/sd)**2),
                            max_abs=np.max(np.abs(p-a)),comparison='archived pointwise'))
                        out=defaultdict(list)
                        for i in range(0,len(q),16):
                            pos=np.arange(i,min(i+16,len(q)))
                            x,sc=normalized_batch(data,q[pos],*scalers,arm,bank,cache,dom,pos,'cuda')
                            res,latent=interventions(model,x,sc,arm,bank,cache[dom],pos,dom)
                            for k,v in res.items():out[k].append(v.cpu().numpy()*sd+pm)
                            for k,(norm,extra) in latent.items():
                                latency.append(dict(fit=f,slot=slot,domain=dom,batch=i,feature=k,rms=norm,alpha_or_batch_sd=extra))
                        for k,v in out.items():
                            v=np.concatenate(v)
                            if k=='matched':np.testing.assert_allclose(v,p,rtol=1e-5,atol=.0005)
                            m=tag(f,slot,dom,k)
                            for row in metrics_rows(truth[dom],v,sd,m,dates[dom],daily=True):
                                j=TARGETS.index(row['target'])
                                row['prediction_delta_rmse']=rms((v-p)[:,:,j]) if row['date']=='ALL' else rms((v-p)[list(dates[dom]).index(row['date']),:,j])
                                intervention_rows.append(row)
                        if arm=='B0':
                            h=q[:,None]+np.arange(L)
                            old=data.power[h]
                            for j,t in enumerate(TARGETS):
                                offset=old[:,-1,j]
                                for name,z in [('last_level',offset),('last_ramp',offset-old[:,-2,j]),
                                    ('6h_trend',offset-old[:,-25,j]),('24h_trend',offset-old[:,-97,j])]:
                                    offsets.append(dict(fit=f,slot=slot,domain=dom,target=t,feature=name,
                                       predicted_mean_shift_corr=corr(z,p[:,:,j].mean(1)-offset),
                                       truth_mean_shift_corr=corr(z,truth[dom][:,:,j].mean(1)-offset)))
                    now=hashlib.sha256(b''.join(t.cpu().numpy().tobytes() for t in model.state_dict().values())).hexdigest()
                    assert now==immutable[f+'/'+slot]
            print('Read-only fit replay and interventions:',f,flush=True)
            save('WP14_PREDICTION_REPLAY',replay)
            save('FROZEN_INTERVENTION_RESULTS',intervention_rows)
    save('CHECKPOINT_EPOCH_AND_TENSOR_IDENTITY',epochs)
    save('REPRESENTATION_AND_SCALE_ACTIVITY',latency)
    save('OFFSET_CONTEXT_SENSITIVITY',offsets)
    save('TRAIN_IN_SAMPLE_PHASE_METRICS',traincheck)
    save('RANDOM_RETRIEVAL_NEGATIVE_CONTROLS',[x for x in intervention_rows if x['variant'].startswith(('I2','I3'))])
    save('CROSS_TARGET_TRANSFER_DIAGNOSTIC',[x for x in intervention_rows if x['variant'].startswith(('remove_value','own_value','matched')) and x['arm']!='B0'])
    for dom in DOMS: predictions['lag96','fixed',dom]=lag[dom]
    for seed in range(3):
        with np.load(SRC/f'BASELINE_Multi_{seed}.npz',allow_pickle=False) as z:
            assert np.array_equal(z['dates'],dates[DOMS[0]])
            predictions[f'WP11-s{seed}','O',DOMS[0]]=z['prediction']
    decomp=[]; stash={}
    for (fit,slot,dom),p in predictions.items():
        m=tag(fit,slot,dom,'raw')
        y=truth[dom]
        stash[f'{dom}/{fit}/{slot}']=p
        decomp.extend(metrics_rows(y,p,sd,m,dates[dom],daily=True))
        for segment in range(4):
            z=slice(segment*24,(segment+1)*24)
            hourly.extend(metrics_rows(y[:,z],p[:,z],sd,dict(m,lead_15min_start=segment*24+1),dates[dom]))
        dates0=dates[dom]
        for scheme in ('ECF-B2','GB'):
            flags=[({'COLD':'positive','UNDETERMINED':'unknown'}.get(labels[t]['cold_label'],'negative') if scheme=='ECF-B2'
                   else {'0':'negative','1':'positive'}[labels[t]['gb_trigger_history']] if labels[t]['gb_valid']=='True' else 'unknown') for t in dates0]
            for flag in ('positive','negative','unknown'):
                indices=np.array(flags)==flag
                if indices.any():
                    strat.extend(metrics_rows(y[indices],p[indices],sd,dict(m,scheme=scheme,label=flag),dates0[indices]))
                else:
                    for t in TARGETS:strat.append(dict(m,scheme=scheme,label=flag,target=t,days=0,points=0))
        t=1; y=y[:,:,t]; raw=p[:,:,t]
        v1=np.maximum(0,raw); v2=np.where(night[dom],0,v1)
        for mode,z in [('P0_raw',raw),('P1_clip',v1),('P2_clip_strict_night',v2)]:
            for i,idx in [('ALL',slice(None))]+[(dd,slice(j,j+1)) for j,dd in enumerate(dates0)]:
                for period,mask in [('all',None),('sun_above_zero',daylight[dom]),
                                    ('strict_night',night[dom]),('transition',~night[dom]&~daylight[dom])]:
                    if mask is not None and not mask[idx].any():continue
                    kval=np.ones_like(z[idx],dtype=bool) if mask is None else mask[idx]
                    v=metrics(y[idx],z[idx],sd[1],None if mask is None else kval)
                    pv.append(dict(m,date=i,postprocess=mode,period=period,
                      negative_points=int(((z[idx]<0)&kval).sum()),
                      nonzero_strict_night=int(((z[idx]!=0)&night[dom][idx]&kval).sum()),
                      changed_from_raw=int(((z[idx]!=raw[idx])&kval).sum()),**v))
    save('BASE_PREDICTOR_ERROR_DECOMPOSITION',decomp)
    save('PV_PHYSICAL_OUTPUT_DIAGNOSTIC',pv)
    save('LEAD_TIME_METRICS',hourly)
    save('POST_HOC_ECF_GB_STRATA',strat)
    for dom in DOMS:
        stash[dom+'/truth']=truth[dom];stash[dom+'/dates']=dates[dom];stash[dom+'/daylight']=daylight[dom]
    np.savez_compressed(OUT/'DEVELOPMENT_FIGURE_SOURCE.npz',**stash)
    from retrieval_diagnostics import audit_retrieval
    audit_retrieval(data,bank,cache,dates,truth,lag,predictions,targets,sd,threshold)
    (OUT/'EXECUTION_RECEIPT.json').write_text(json.dumps(dict(torch=str(torch.__version__),
      cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(),cudnn=torch.backends.cudnn.version(),
      peak_allocated=torch.cuda.max_memory_allocated(),peak_reserved=torch.cuda.max_memory_reserved(),
      seconds=time.perf_counter()-begin,train_query_count=len(qidx['Train']),train_in_sample_count=len(relevant),
      checkpoint_count=len(epochs),replayed_cross_eval=len(replay),weights_unchanged=True,
      formal_fit_count=0,optimizer_updates=0,backward_count=0,final_test='SEALED'),indent=2),encoding='utf-8')
    print('WP15-A diagnostic pass complete',flush=True)

if __name__=='__main__':main()