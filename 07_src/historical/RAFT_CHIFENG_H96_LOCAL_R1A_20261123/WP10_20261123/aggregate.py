import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
r=Path.cwd()
figs=r/'WP10_FIGURES';figs.mkdir()
b=pd.read_csv('BRANCH_METRICS.csv')
b['task']=b['mode']+'/'+b['channel']
agg=b.groupby(['task','domain','branch'])[['mae','rmse','mse','r2','ramp_mae']].agg(['mean','std'])
agg.columns=['_'.join(x) for x in agg.columns];agg.reset_index().to_csv('BRANCH_SEED_SUMMARY.csv',index=False)
for d in b.domain.unique():
    sub=b[(b.domain==d)].groupby(['task','branch']).rmse.mean().unstack()
    print(d,'RMSE',sub[['lag96','local','pure_p1','pure_p2','pure_p4','head_local_bias','final']].round(1).to_string())
repro=pd.read_csv('INFERENCE_REPLAY.csv')
print('max replay',repro.groupby('metric').max_abs_difference.max().to_dict())
g=pd.read_csv('GRADIENT_FLOW_AUDIT.csv')
print('grad finite',g.finite.all(),'nonzero',g.nonzero.min(), 'range',g.grad_l2.min(),g.grad_l2.max())
pv=pd.read_csv('PV_DAY_NIGHT_METRICS.csv')
pv['mode']=pv.fit_id.str.split(':').str[0]
print('PV',pv[pv.branch.isin(['final','lag96','pure_p1'])].groupby(['mode','domain','segment','branch']).mae.mean().unstack().round(1).to_string())
t=pd.read_csv('L720_PREDICTION_OUTPUTS.csv')
t['date']=t.target_time.str[:10]
modes={'Wind':'Uni-Wind','PV':'Uni-PV','Load':'Uni-Load'}
daily=pd.read_csv('DAILY_METRICS.csv')
for ch,mode in modes.items():
    uq=t[(t.channel==ch)&(t.fit_id==f'{mode}:720:20:0:full')]
    multi=t[(t.channel==ch)&(t.fit_id=='Multi:720:20:0:full')]
    dates=daily[(daily.channel==ch)&(daily.domain=='Ordinary Val')&(daily.fit_id==f'{mode}:720:20:0:full')&(daily.branch=='final')].sort_values(['rmse','date'])
    ds=[dates.iloc[len(dates)//2].date,'2022-11-28','2022-11-29','2022-11-30']
    fig,axes=plt.subplots(2,2,figsize=(10,6),layout='constrained')
    for ax,d in zip(axes.flat,ds):
        u=uq[uq.date==d]; m=multi[multi.date==d]
        for col in ['actual','lag96','local','pure_p1','final']: ax.plot(u[col].to_numpy(),label='Uni final' if col=='final' else col,lw=1)
        ax.plot(m['final'].to_numpy(),label='Multi final',lw=1)
        ax.set_title(d);ax.set_xlabel('15-minute slot')
    axes[0,0].legend(ncol=2,fontsize=8);fig.suptitle(ch+' | seed 0 | last three panels: one Cold-Val event')
    fig.savefig(figs/f'{ch}_curves.png',dpi=140);plt.close(fig)

fig,ax=plt.subplots(1,3,figsize=(11,4),layout='constrained')
for a,(ch,mode) in zip(ax,modes.items()):
    u=t[(t.channel==ch)&(t.fit_id==f'{mode}:720:20:0:full')]
    for d,q in u.groupby('domain'): a.scatter(q.actual,q.final,s=3,alpha=.25,label=d)
    a.set(title=ch,xlabel='Actual Phys',ylabel='Uni final')
ax[0].legend(fontsize=7)
fig.savefig(figs/'actual_vs_final.png',dpi=140);plt.close(fig)

for value,file in [('mae','daily_mae'),('std_ratio','daily_std_ratio')]:
    fig,ax=plt.subplots(3,1,figsize=(10,7),layout='constrained')
    for a,(ch,mode) in zip(ax,modes.items()):
        q=daily[(daily.fit_id==f'{mode}:720:20:0:full')&(daily.channel==ch)]
        for branch in ('lag96','local','pure_p1','final'):
            s=q[q.branch==branch].sort_values('date')
            a.plot(pd.to_datetime(s.date),s[value],label=branch)
        a.set_ylabel(ch+' '+value)
    ax[0].legend(ncol=4)
    fig.savefig(figs/(file+'.png'),dpi=140);plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for ax,d in zip(axes,b.domain.unique()):
    q=b[(b.domain==d)&b.branch.isin(['lag96','local','pure_p1','final'])]
    z=q.groupby(['task','branch']).ramp_mae.mean().unstack()
    z.plot.bar(ax=ax,rot=45);ax.set_title(d);ax.set_ylabel('Ramp MAE')
fig.savefig(figs/'ramp_comparison.png',dpi=140);plt.close(fig)

w=pd.read_csv('RETRIEVAL_WEIGHTS.csv'); cases=pd.read_csv('RETRIEVAL_CASES.csv')
k=['mode','domain','date','period','rank']
merged=cases.merge(w,on=k,validate='one_to_one')
fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
for g,sub in w.groupby('period'):
    ax.plot(sub.groupby('rank').weight.mean(),label=f'Period {g}')
ax.set(xlabel='Rank',ylabel='Mean attention weight');ax.legend()
fig.savefig(figs/'topm_weight.png',dpi=140);plt.close(fig)
fig,axes=plt.subplots(1,3,figsize=(11,3.5),layout='constrained')
for a,(ch,mode) in zip(axes,modes.items()):
    u=t[(t.fit_id==f'{mode}:720:20:0:full')&(t.date=='2022-11-28')]
    for col in ['actual','pure_p1','pure_p2','pure_p4']: a.plot(u[col].to_numpy(),label=col)
    a.set(title=ch,xlabel='15-minute slot')
axes[0].legend(fontsize=7)
fig.suptitle('2022-11-28 | first day of the same Cold-Val event')
fig.savefig(figs/'value_vs_future.png',dpi=140);plt.close(fig)
def corr(a,b):
    x=a-a.mean();y=b-b.mean()
    den=np.linalg.norm(x)*np.linalg.norm(y)
    return float((x@y)/den) if den else np.nan
rr=[]
with np.load('RETRIEVED_VALUE_TRAJECTORIES.npz') as neighbors:
    for (mode,domain,day,g),q in merged.groupby(k[:4]):
        q=q.sort_values('rank')
        a=neighbors[q.npz_key.iloc[0]]
        cols=['Wind','PV','Load'] if mode=='Multi' else [mode.split('-')[1]]
        t0=t[(t.fit_id==f'{mode}:720:20:0:full')&(t.date==day)]
        for i,ch in enumerate(cols):
            truth=t0[t0.channel==ch].actual.to_numpy()
            values=a[:,:,i].reshape(20,-1,g).mean(2).repeat(g,axis=1)
            correlations=np.array([corr(v,truth) for v in values])
            weighted=q.weight.to_numpy()
            rr.append(dict(mode=mode,domain=domain,date=day,period=g,channel=ch,
                pearson_top1=q.pearson.iloc[0],pearson_mean=q.pearson.mean(),
                effective_neighbors=1/(weighted**2).sum(),
                neighbor_value_dispersion_norm=(values-values[:,-1:]).std(0).mean(),
                top1_value_future_corr=correlations[0],mean_neighbor_value_future_corr=np.nanmean(correlations) if np.isfinite(correlations).any() else np.nan,
                key_score_vs_future_corr=corr(q.pearson.to_numpy(),correlations) if np.isfinite(correlations).all() else np.nan,
                weighted_value_future_corr=corr(t0[t0.channel==ch][f'pure_p{g}'].to_numpy(),truth)))
pd.DataFrame(rr).to_csv('RETRIEVAL_VALUE_TRACKING.csv',index=False)