"""Derived auditable examples and complementary effects from the frozen WP15-A evidence."""
import numpy as np
import pandas as pd
from wp15_diagnose import OUT,SRC,DOMS,TARGETS,PERIODS,L,H,development,solar,save,physical
from cache import query_indices

def main():
    data=development('formal-development')
    with np.load(OUT/'DEVELOPMENT_FIGURE_SOURCE.npz',allow_pickle=False) as z:
        preds=dict(z)
    with np.load(SRC/'PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz',allow_pickle=False) as z:
        night=z['mask']
    pv=[]; vals=[]
    with np.load(SRC/'FROZEN_RETRIEVAL_B1_B2/arrays.npz',allow_pickle=False) as cachefile:
        for dom in DOMS:
            raw=query_indices(dom)
            t=raw[:,None]+L+np.arange(H)
            dates=preds[dom+'/dates']
            alts=solar(data.times[t])
            for key,pred in preds.items():
                if not key.startswith(dom+'/') or key.count('/')!=2:continue
                fit,slot=key.split('/')[1:]
                original=pred[:,:,1]; y=preds[dom+'/truth'][:,:,1]
                for scope,s in [('ALL',np.arange(len(t)))]+[(d,np.array([i])) for i,d in enumerate(dates)]:
                    for label,mask in [('day',alts>0),('transition',(alts<=0)&~night[t]),('night',night[t])]:
                        a=original[s][mask[s]]
                        b=y[s][mask[s]]
                        if not len(a):continue
                        negative=a[a<0]
                        vp1=np.maximum(0,a); vp2=np.zeros_like(a) if label=='night' else vp1
                        pv.append(dict(fit=fit,slot=slot,domain=dom,date=scope,segment=label,
                           points=len(a),negative_points=len(negative),negative_max_magnitude=max(0,-a.min()),
                           negative_mean_magnitude=-negative.mean() if len(negative) else 0.,
                           negative_squared_error=float(((a[a<0]-b[a<0])**2).sum()),
                           raw_sse=float(((a-b)**2).sum()),clip_sse=float(((vp1-b)**2).sum()),
                           clip_night_sse=float(((vp2-b)**2).sum())))
            case={k:cachefile[dom+'/'+k] for k in ('raw','ids','weights')}
            ps=data.power[:data.train_rows].std(0)
            pm=data.power[:data.train_rows].mean(0)
            j=np.array([0,len(t)//2,len(t)-1])
            for arm in ('B1','B2'):
                for g,period in enumerate(PERIODS):
                    ids,w,v,rawval,variants=physical(data,j,case,int(arm[-1])-1,g,ps)
                    v0,_,v2,v3=variants
                    pooled=v.reshape(*v.shape[:3],H//period,period,3).mean(-2)
                    off=pooled-pooled[...,-1:,:]
                    weighted=np.einsum('btk,btkhc->bthc',w,off).repeat(period,axis=2)
                    anchor=data.power[raw[j]+L-1][:,None,None]
                    for i,ix in enumerate(j):
                        for target,tt in enumerate(TARGETS):
                            for h in range(H):
                                vals.append(dict(domain=dom,date=dates[ix],lead=h,target=tt,arm=arm,period=period,
                                  truth=preds[dom+'/truth'][ix,h,target],v0_raw=rawval[i,target,h,target],
                                  pooled_unoffset=v0[i,target,h,target],leading_candidate=v[i,target,0,h,target],
                                  v1_diagnostic_reanchor=weighted[i,target,h,target]+anchor[i,0,0,target],
                                  v2_query_origin_reanchor=v2[i,target,h,target],
                                  v3_delta_integrate=v3[i,target,h,target],
                                  lag96=preds[dom+'/lag96/fixed'][ix,h,target]))
    save('PV_NEGATIVE_AMPLITUDE_AND_SSE',pv)
    save('REPRESENTATIVE_VALUE_TRAJECTORIES',vals)
    df=pd.read_csv(OUT/'RETRIEVAL_CANDIDATE_ABSOLUTE_DISTANCES.csv')
    dd=pd.read_csv(OUT/'RETRIEVAL_TIME_PHASE_AUDIT.csv')
    lk=['domain','date','arm','target','period','rank']
    f=df.merge(dd[lk+['oracle_percentile','raw_value_mae','phase_circular_distance','weight']],on=lk,validate='one_to_one')
    f['high_oracle_percentile']=f.oracle_percentile>=.9
    f['large_absolute_temp_gap']=f.temperature_rmse>.5*data.weather[:data.train_rows,0].std()
    subset=f.query('high_oracle_percentile').groupby(['domain','arm','target']).large_absolute_temp_gap.agg(['size','sum','mean'])
    subset.to_csv(OUT/'HIGH_RELATIVE_RANK_ABSOLUTE_TEMP_GAPS.csv',encoding='utf-8-sig')
if __name__=='__main__':main()
