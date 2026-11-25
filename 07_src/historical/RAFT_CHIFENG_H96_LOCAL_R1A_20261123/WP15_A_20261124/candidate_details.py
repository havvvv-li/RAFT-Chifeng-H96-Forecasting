"""Fixed A3 follow-up. Train rank decomposition uses 12 deterministic phase anchors."""
import numpy as np
import pandas as pd
import torch
from scipy.stats import rankdata
from wp15_diagnose import OUT,SRC,DOMS,TARGETS,PERIODS,L,H,development,MultiScale,save,read,corr
from cache import query_indices,pack_windows
from retrieval import WEATHER_MAP
from retrieval_diagnostics import evidence

@torch.inference_mode()
def main():
    torch.set_num_threads(2)
    data=development('formal-development')
    bank=MultiScale(data,'cuda')
    qtrain=query_indices('Train')
    rows=[];new=[]
    groups=pd.read_csv(OUT/'TRAIN_IN_SAMPLE_PHASE_METRICS.csv')[['raw','group']].drop_duplicates()
    sample=groups.groupby('group',sort=True).apply(lambda g:g.iloc[np.linspace(0,len(g)-1,4,dtype=int)]).reset_index(drop=True)
    ds=pd.read_csv(OUT/'RETRIEVAL_TIME_PHASE_AUDIT.csv')
    alltemp=data.weather[:data.train_rows,0]
    th=float(np.quantile(alltemp.reshape(-1,H).mean(1),.1))
    starts=np.arange(bank.size)
    events=pd.read_csv(OUT/'TRAIN_TEMPERATURE_EVENTS.csv').event_id.to_numpy()
    # Predeclared support distances in the existing standardized temperature space.
    dev_rows=[]
    for dom in DOMS:
        q=query_indices(dom)
        ranges=ds[ds.domain==dom]
        for i,raw in enumerate(q):
            sta=int(raw+L)
            date=str(data.times[sta].astype('datetime64[D]'))
            rec=ranges[ranges.date==date]
            valid=starts[starts<sta-L-H]
            offsets=valid[:,None]+L+np.arange(H)
            query_weather=data.weather[sta:sta+H]
            temps=data.weather[offsets,0]
            temp_rmse=np.sqrt(np.mean((temps-query_weather[:,0])**2,axis=1))
            in_cold=events[(valid+L)//H]>=0
            gap=.5*float(bank.ws[1][0])
            plausible=(temp_rmse<=gap)&in_cold
            h=data.power[raw:sta]
            for (arm,target,g),group in rec.groupby(['arm','target','period']):
                t=TARGETS.index(target); g=int(g)
                sel=group.raw_key_start.to_numpy()
                r=data.power[sel[:,None]+np.arange(L),t]
                u=data.weather[sel[:,None]+L+np.arange(H)]
                ka=data.cal[sel[:,None]+L+np.arange(H)]
                v=data.power[sel[:,None]+L+np.arange(H),t]
                p=data.power[sta:sta+H,t]
                day=(sel+L)//H
                overlap=np.abs(sel[:,None]-sel[None,:])<H
                events_count={e:float(group.weight.to_numpy()[events[day]==e].sum()) for e in np.unique(events[day]) if e>=0}
                count=int(plausible[sel].sum())
                reason=('no_close_low_temperature_candidate' if not plausible.any() else
                        'available_but_not_selected' if not count else
                        'selected_one_or_overlapping' if int((~overlap[np.ix_(plausible[sel],plausible[sel])]).sum())==0 else 'selected_nonoverlapping')
                dev_rows.append(dict(domain=dom,date=date,arm=arm,target=target,period=g,
                        relative_temp_threshold_sd=.5,legal_temp_matches=int(plausible.sum()),selected_temp_matches=count,status=reason,
                        selected_cold_event_max_weight=max(events_count.values(),default=0.),
                        max_overlapping_neighbor_count=int(overlap.sum(1).max()),
                        max_overlapping_neighbor_weight=float((overlap @ group.weight.to_numpy()).max())))
                for j,k in enumerate(sel):
                    a=u[j];c=group.iloc[j]; t0=int(k+L)
                    foot=data.weather[t0-288:t0,0]
                    load_err=abs(int(v[j].argmax())-int(p.argmax())) if t==2 else np.nan
                    score=(c.target_power_percentile+c.oracle_percentile)/2 if arm=='B2' and t<2 else c.shared_pearson
                    obj=dict(domain=dom,date=date,arm=arm,target=target,period=g,rank=int(c['rank']),
                       candidate_date=str(data.times[t0].astype('datetime64[D]')),candidate_origin=str(data.times[t0-1]),
                       candidate_weekday=int((data.times[t0].astype('datetime64[D]').astype(int)+3)%7),
                       candidate_crosses_midnight=bool(t0%H),fusion_score=float(score),
                       power_level_distance=float(abs(h[:,t].mean()-r[j].mean())),
                       power_std_distance=float(abs(h[:,t].std()-r[j].std())),
                       temperature_rmse=float(np.sqrt(np.mean((a[:,0]-query_weather[:,0])**2))),
                       temperature_shape_corr=corr(a[:,0],query_weather[:,0]),
                       wind_speed_shape_corr=corr(a[:,4],query_weather[:,4]),
                       diffuse_shape_corr=corr(a[:,7],query_weather[:,7]),
                       calendar_feature_rms=float(np.sqrt(np.mean((ka[j]-data.cal[sta:sta+H])**2))),
                       future_temp_matches=bool(plausible[k]),load_peak_phase_absolute_steps=load_err)
                    for hlen in (24,48,72):
                        subset=foot[-4*hlen:]
                        obj[f'exposure_degree_hours_{hlen}h']=float(np.maximum(th-subset,0).sum()/4)
                        obj[f'hours_under_threshold_{hlen}h']=float((subset<=th).sum()/4)
                    rows.append(obj)
    save('RETRIEVAL_CANDIDATE_ABSOLUTE_DISTANCES',rows)
    save('COLD_CANDIDATE_COVERAGE_AND_CONCENTRATION',dev_rows)
    for ix in sample.itertuples():
        raw=int(ix.raw); p,_,u,_=pack_windows(data,np.array([raw]))
        norm=bank.tensor((p-bank.ps[0])/bank.ps[1])
        allowed=np.flatnonzero(bank.masks([raw],True).cpu().numpy()[0])
        future=(u[0]-bank.ws[0])/bank.ws[1]
        y=data.power[raw+L:raw+L+H]
        for g,period in enumerate(PERIODS):
            qshared=bank.pearson_features(norm,period)
            shared=(qshared@bank.power[g].T).cpu().numpy()[0,allowed]
            weather=bank.weather_score(future,period)
            for t,target in enumerate(TARGETS):
                f=bank.pearson_features(norm[:,:,t:t+1],period)
                if t<2: basis=bank.target[g][t]
                else:
                    pp=bank.tensor((data.power[:data.train_rows,t:t+1]-bank.ps[0][t])/bank.ps[1][t])
                    basis=bank.pearson_features(pp.unfold(0,L,1).transpose(1,2)[:bank.size],period)
                pw=(f@basis.T).cpu().numpy()[0,allowed]
                ws=np.column_stack([weather[allowed][:,inds].mean(1) for _,inds in WEATHER_MAP[t]]).mean(1)
                pr=rankdata(pw)/len(pw); wr=rankdata(ws)/len(ws)
                base=allowed[np.lexsort((allowed,-shared))[:20]]
                for name,s in [('D0',shared),('D1_pearson',pw),('D1_percentile_softmax',pr),('D4_equal_percentiles',(pr+wr)/2)]:
                    ii=np.lexsort((allowed,-s))[:20]
                    ids=allowed[ii]; w=np.exp((s[ii]-s[ii].max())/.1);w/=w.sum()
                    a=w@data.power[ids[:,None]+L+np.arange(H),t]
                    new.append(dict(group=ix.group,raw=raw,phase=str(data.times[raw+L-1])[-5:],
                       month=str(data.times[raw+L].astype('datetime64[M]')),period=period,target=target,
                       method=name,n_legal=len(allowed),ids=' '.join(map(str,ids)),weight_max=float(w.max()),
                       effective_n=float(1/(w**2).sum()),overlap_D0=len(np.intersect1d(ids,base)),
                       weighted_power_pearson=float(w@pw[ii]),weighted_weather_distance_score=float(w@ws[ii]),
                       **evidence(a[None],y[None,:,t])))
    save('TRAIN_SUBSET_SCORE_DECOMPOSITION',new)
    print('A3 fixed absolute distances, candidate coverage, and Train subset complete',flush=True)

if __name__=='__main__':main()
