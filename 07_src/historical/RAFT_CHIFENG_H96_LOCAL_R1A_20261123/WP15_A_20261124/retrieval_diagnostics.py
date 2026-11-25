import numpy as np
import torch
from scipy.stats import rankdata
from wp15_diagnose import save, physical, metrics, corr, rms, DOMS, TARGETS, PERIODS, H, L

def evidence(a,b):
    x=np.asarray(a);y=np.asarray(b)
    return dict(rmse=rms(x-y),shape_corr=corr(x-x.mean(-1,keepdims=True),y-y.mean(-1,keepdims=True)),
                ramp_corr=corr(np.diff(x),np.diff(y)),level_bias=float((x-y).mean()),
                ramp_mae=float(np.abs(np.diff(x)-np.diff(y)).mean()))
def event_ids(temp,threshold):
    ids=np.full(len(temp),-1)
    event=-1
    for i,t in enumerate(temp):
        if t<=threshold:
            if i==0 or temp[i-1]>threshold: event+=1
            ids[i]=event
    return ids
def margin(y,b,r):
    e=y-b; d=r-b; c=np.mean(e*d); d2=np.mean(d*d)
    best=float(np.clip(c/d2,0,1)) if d2>0 else 0.
    return [dict(lambda_value=w,lambda_rule=kind,projection=c,delta_norm_squared=d2,
                 mse_gain=float(2*w*c-w*w*d2),mse=float(np.mean((e-w*d)**2)))
            for w,kind in [(z,'fixed') for z in (0.,.25,.5,.75,1.)]+[(best,'oracle_diagnostic')]]
def pool_overlap(ids):
    sorted_ids=np.sort(ids)
    if len(sorted_ids)<2:return 1
    return 1+int(np.count_nonzero(np.diff(sorted_ids)>=H))
def temperature_stats(data,start):
    j=start+L
    history=data.weather[j-288:j,0]
    futures=data.weather[j:j+H,0]
    return [float(history[-1]-history[-1-h*4]) for h in (3,6,12,24)]+[
        float(history[-h*4:].mean()) for h in (24,48,72)]+[
        float(futures.mean()),float(futures.min()),float(futures[-4:].mean()-futures[:4].mean())]

@torch.inference_mode()
def audit_retrieval(data,bank,cache,dates,truth,lag,predictions,targets,sd,threshold):
    support=[]; phase=[]; scales=[]; value=[]; marginal=[]; profiles=[]; sensitivity=[]
    temps=data.weather[:data.train_rows,0].reshape(-1,H).mean(-1)
    events=event_ids(temps,threshold)
    save('TRAIN_TEMPERATURE_EVENTS',[dict(date=str(data.times[i*H].astype('datetime64[D]')),
        mean_temperature=t,threshold=threshold,event_id=int(events[i])) for i,t in enumerate(temps)])
    for dom in DOMS:
        case=cache[dom]; Q=len(case['raw']); poss=np.arange(Q)
        q=case['raw']
        h=q[:,None]+np.arange(L)
        history=data.power[h]
        oracle=data.weather[targets[dom]]
        qp=bank.tensor((history-bank.ps[0])/bank.ps[1])
        future=(oracle-bank.ws[0])/bank.ws[1]
        computed={}; all_v={}
        for g,p in enumerate(PERIODS):
            shared=(bank.pearson_features(qp,p)@bank.power[g].T).cpu().numpy()
            separate=[]
            for t in range(3):
                feat=bank.pearson_features(qp[:,:,t:t+1],p)
                if t<2: basis=bank.target[g][t]
                else:
                    pp=bank.tensor((data.power[:data.train_rows,t:t+1]-bank.ps[0][t])/sd[t])
                    key=pp.unfold(0,L,1).transpose(1,2)[:bank.size]
                    basis=bank.pearson_features(key,p)
                separate.append((feat@basis.T).cpu().numpy())
            for i,raw in enumerate(q):
                allowed=np.arange(min(bank.size,int(raw)-H))
                weather=bank.weather_score(future[i],p)
                for t in range(3):
                    pw=separate[t][i][allowed]
                    weather_cols=np.column_stack([weather[allowed][:,ix].mean(1) for _,ix in __import__('retrieval').WEATHER_MAP[t]])
                    ws=weather_cols.mean(1)
                    pr=rankdata(pw)/len(pw); wr=rankdata(ws)/len(ws)
                    computed[i,g,t]=(shared[i],pw,ws,pr,wr,weather_cols)
                    for method,scores in [('D0_same_phase',np.where((allowed+L)%H==0,shared[i][allowed],-np.inf)),('D4_same_phase',np.where((allowed+L)%H==0,(pr+wr)/2,-np.inf)),('D1_pearson',pw),('D1_percentile_softmax',pr),('D4_equal_percentiles',(pr+wr)/2)]:
                        sel=np.lexsort((allowed,-scores))[:20]
                        s=scores[sel]; weights=np.exp((s-s.max())/.1);weights/=weights.sum()
                        traj=np.einsum('k,kh->h',weights,data.power[sel[:,None]+L+np.arange(H),t])
                        sensitivity.append(dict(domain=dom,date=dates[dom][i],target=TARGETS[t],period=p,method=method,
                                                overlap_D0=len(np.intersect1d(sel,case['ids'][0,i,g,t])),
                                                overlap_B2=len(np.intersect1d(sel,case['ids'][1,i,g,t])),
                                                **evidence(traj[None],truth[dom][i:i+1,:,t])))
            for a,arm in enumerate(('B1','B2')):
                idx,w,vals,raw,variants=physical(data,poss,case,a,g,sd)
                all_v[arm,p]=raw
                for t,target in enumerate(TARGETS):
                    v=raw[:,t,:,t]; y=truth[dom][:,:,t]
                    projected_v1=bank.aggregate(g,idx,w).repeat(p,axis=2)*sd+data.power[case['raw']+L-1][:,None,None]
                    for mode,tr in zip(('V0_raw_unpooled','pooled_unoffset','V1_actual_pooled_last_diagnostic_reanchor','V2_origin_translate','V3_delta_integrate'),
                                       (raw,variants[0],projected_v1,*variants[2:])):
                        x=tr[:,t,:,t]
                        for d,j in [('ALL',slice(None))]+[(dd,slice(i,i+1)) for i,dd in enumerate(dates[dom])]:
                            value.append(dict(arm=arm,period=p,domain=dom,target=target,variant=mode,date=d,
                                              **metrics(y[j],x[j],sd[t])))
                    np.testing.assert_allclose(variants[-1],variants[-2],rtol=1e-7,atol=1e-6)
                    for i,day in enumerate(dates[dom]):
                        support_ids=idx[i,t]; ww=w[i,t]; ids=idx[i,t]
                        ps0,pw,ws,pr,wr,wcols=computed[i,g,t]
                        groups=np.asarray((ids+L)//H); weather_start=temperature_stats(data,int(q[i]))
                        future_climate=data.weather[targets[dom][i]]
                        d0=cache[dom]['ids'][0,i,g,t]; d1=cache[dom]['ids'][1,i,g,t]
                        same=len(np.intersect1d(d0,d1))
                        supports=np.unique(events[groups]); n_event=int((supports>=0).sum())
                        weighted=np.einsum('k,khc->hc',ww,vals[i,t])
                        corr_other=[corr(weighted[:,t],weighted[:,k]) for k in range(3)]
                        native=bank.aggregate(g,idx[i:i+1],w[i:i+1])[0,t,:,t]
                        vv=vals[i,t,:, :,t]; vals_mean=vv.mean(1)
                        phase_steps=(ids+L)%H
                        phase_dist=np.minimum(phase_steps,H-phase_steps)
                        s=dict(arm=arm,period=p,domain=dom,target=target,date=day,
                               effective_n=float(1/(ww**2).sum()),top1_weight=float(ww[0]),
                               top5_weight=float(ww[:5].sum()),distinct_dates=len(np.unique(groups)),
                               overlap_components=pool_overlap(ids),phase_error_steps=float(ww@phase_dist),
                               off_phase_count=int(np.count_nonzero(phase_steps)),cold_train_events=n_event,
                               cold_train_weight=float(ww@(events[groups]>=0)),d0_d4_intersection=same,
                               weighted_key_pearson=float(ww@(ps0[ids] if a==0 or t==2 else pw[ids])),
                               weighted_target_key_pearson=float(ww@pw[ids]),
                               weighted_oracle_percentile=float(ww@wr[ids]),weighted_power_percentile=float(ww@pr[ids]),
                               neighbor_level_sd=float(np.sqrt(ww@((vals_mean-ww@vals_mean)**2))),
                               truth_train_temperature_p10=threshold,
                               **evidence(v[i:i+1],y[i:i+1]))
                        support.append(s)
                        norm_truth=np.mean(y[i].reshape(H//p,p),1)
                        pooled=vv.reshape(20,H//p,p).mean(-1)
                        key_values=data.power[ids+L-1,t]
                        centered=(pooled-pooled[:,-1:])/sd[t]
                        scales.append(dict(arm=arm,domain=dom,target=target,date=day,period=p,
                            raw_level=float(v[i].mean()),raw_std=float(v[i].std()),
                            pooled_ramp_mae=float(np.abs(np.diff(ww@pooled)-np.diff(norm_truth)).mean()),
                            mean_last_pooled_value=float(ww@pooled[:,-1]),mean_candidate_origin=float(ww@key_values),
                            offset_trajectory_rms=rms(native),offset_replay_error=rms(native-ww@centered),
                            weighted_value_Wind_corr=corr_other[0],weighted_value_PV_corr=corr_other[1],
                            weighted_value_Load_corr=corr_other[2]))
                        one_cold=[]
                        for rank,ix in enumerate(support_ids):
                            st=int(ix+L); ce=int(events[groups[rank]])
                            meta=dict(arm=arm,period=p,domain=dom,target=target,date=day,rank=rank+1,
                                origin=str(data.times[q[i]+L-1]),raw_key_start=int(ix),key_start=str(data.times[ix]),
                                key_end=str(data.times[st-1]),value_start=str(data.times[st]),value_end=str(data.times[st+H-1]),
                                weight=float(ww[rank]),phase_steps=int(phase_steps[rank]),phase_circular_distance=int(phase_dist[rank]),
                                train_cold_event=ce,shared_pearson=ps0[ix],target_pearson=pw[ix],
                                target_power_percentile=pr[ix],oracle_percentile=wr[ix],oracle_sim=ws[ix],
                                raw_value_mae=float(np.abs(vv[rank]-y[i]).mean()))
                            phase.append(meta)
                            val=temperature_stats(data,int(ix))
                            ss=data.weather[st:st+H]
                            angle=np.arctan2(ss[:,5],ss[:,6])-np.arctan2(future_climate[:,5],future_climate[:,6])
                            one_cold.append(dict(weight=float(ww[rank]),candidate=meta['value_start'],train_event=ce,
                                direction_rmse_deg=rms(np.rad2deg(np.arctan2(np.sin(angle),np.cos(angle)))),
                                windspeed_mae=np.abs(ss[:,4]-future_climate[:,4]).mean(),
                                diffuse_mae=np.abs(ss[:,7]-future_climate[:,7]).mean(),
                                diffuse_peak_phase_delta=(int(ss[:,7].argmax())-int(future_climate[:,7].argmax()))))
                            if dom=='Cold-Val':
                                for n,k in enumerate(('drop3h','drop6h','drop12h','drop24h','history_mean24h','history_mean48h','history_mean72h',
                                                       'future_mean','future_min','future_recovery')):
                                    one_cold[-1][k+'_candidate']=val[n];one_cold[-1][k+'_query']=weather_start[n]
                        for rank,row in enumerate(one_cold,1):
                            profiles.append(dict(arm=arm,period=p,domain=dom,target=target,date=day,rank=rank,**row))
            print('Development retrieval evidence',dom,p,flush=True)
        for seed in range(3):
            for slot in ('O','C'):
                B=predictions[f'B0-s{seed}',slot,dom]
                for j,target in enumerate(TARGETS):
                    y=truth[dom][:,:,j];b=B[:,:,j]
                    candidates={(arm,p):v[:,j,:,j] for (arm,p),v in all_v.items()}
                    candidates['lag96',1]=lag[dom][:,:,j]
                    rand=[]
                    for i,raw in enumerate(q):
                        rng=np.random.default_rng([4201,int(raw),j])
                        ids=rng.choice(min(bank.size,int(raw)-H),20,replace=False)
                        rand.append(data.power[ids[:,None]+L+np.arange(H),j].mean(0))
                    candidates['legal_uniform_control',1]=np.asarray(rand)
                    for (arm,p),r in candidates.items():
                        for day,ix in [('ALL',slice(None))]+[(d,slice(i,i+1)) for i,d in enumerate(dates[dom])]:
                            yy=y[ix];bb=b[ix];rr=r[ix]
                            for space,fun in [('raw',lambda x:x),('demeaned',lambda x:x-x.mean(1,keepdims=True)),('ramp',lambda x:np.diff(x))]:
                                for row in margin(fun(yy),fun(bb),fun(rr)):
                                    marginal.append(dict(arm=arm,period=p,domain=dom,date=day,target=target,seed=seed,slot=slot,space=space,**row))
    save('RETRIEVAL_NEIGHBOR_SUPPORT',support)
    save('RETRIEVAL_TIME_PHASE_AUDIT',phase)
    save('RETRIEVAL_VALUE_TRAJECTORY_METRICS',value)
    save('SCALE_AND_OFFSET_DIAGNOSTIC',scales)
    save('RETRIEVAL_MARGIN',marginal)
    save('RETRIEVAL_CONTEXT_PROFILES',profiles)
    save('D1_D4_SCORE_SENSITIVITY',sensitivity)
