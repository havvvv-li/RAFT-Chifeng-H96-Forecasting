"""Independent WP17 figures from saved results; --synthetic never opens real inputs."""
from pathlib import Path
import argparse,csv,json,hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[2]
FIELDS='figure_id,protocol,split,stage,batch_id,experiment_ids,seed,checkpoint,domain,date_range,target,figure_type,source_result_paths,source_commit,script_path,config_path,output_paths,status,notes'.split(',')

def render(directory,synthetic=False):
    directory=Path(directory)
    with np.load(directory/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as z:a={k:z[k] for k in z.files}
    with np.load(directory/'MECHANISM_EVIDENCE.npz',allow_pickle=False) as z:e={k:z[k] for k in z.files}
    manifest=[];prefix='SYNTHETIC' if synthetic else directory.name
    out=ROOT/'12_figures/wp17_cpa_v1'/prefix;out.mkdir(parents=True,exist_ok=True)
    log=json.loads((directory/'EPOCH_LOG.json').read_text())
    def save(fig,name,kind,notes=''):
        fig.suptitle(prefix+' | '+name);fig.tight_layout(rect=(0,0,1,.97));p=out/(name+'.png');fig.savefig(p,dpi=160 if synthetic else 300);plt.close(fig)
        manifest.append(dict(figure_id=prefix+'__'+name,protocol='WP17-CPA V1.0',split='V3.1',stage='SYNTHETIC' if synthetic else 'FORMAL',batch_id=prefix,experiment_ids=directory.name,seed=directory.name.split('S')[-1] if not synthetic else 'SYNTHETIC',checkpoint='C',domain='Val/Cold-Val/Val-Aux',date_range='SYNTHETIC' if synthetic else '2022-12-13/2022-12-19',target='Wind/PV/Load',figure_type=kind,source_result_paths=str(directory),source_commit='bound by RUN_MANIFEST/release',script_path='07_src/wp17_cpa_v1/figures.py',config_path='08_configs/wp17_cpa_v1/RELEASE_MANIFEST.json',output_paths=str(p.relative_to(ROOT)),status='SYNTHETIC' if synthetic else 'COMPLETE',notes=notes))
    y=a['C/Val/truth'];p=a['C/Val/raw'];dates=a['C/Val/dates']
    fig,axes=plt.subplots(7,3,figsize=(15,14))
    for j in range(7):
        for k,label in enumerate(('Wind','PV','Load')):
            ax=axes[j,k];ax.plot(y[j,:,k],color='black',lw=1,label='Truth');ax.plot(p[j,:,k],color='#0072B2',lw=1,label='Raw')
            for name,style in [('E0','-.'),('previous_day',':'),('last_observation','--')]:
                if f'baseline/{name}' in a:ax.plot(a[f'baseline/{name}'][j,:,k],style,lw=.7,label=name)
            ax.set_title(f'{dates[j]} {label}');ax.set_xlabel('15-min lead');
            if j==0:ax.legend(fontsize=6)
    save(fig,'all_dates_h96','daily curves','All seven dates and three targets; no smoothing')
    fig,axes=plt.subplots(3,2,figsize=(13,8))
    for k,label in enumerate(('Wind','PV','Load')):
        axes[k,0].plot(y[:5,:,k].ravel(),color='black',label='Truth');axes[k,0].plot(p[:5,:,k].ravel(),color='#0072B2',label='Raw')
        for bound in range(96,480,96):axes[k,0].axvline(bound,color='gray',lw=.4)
        axes[k,0].set_title(label+' Cold-Val continuous');axes[k,0].legend()
        axes[k,1].scatter(np.diff(y[:5,:,k],axis=1).ravel(),np.diff(p[:5,:,k],axis=1).ravel(),s=3,alpha=.4);axes[k,1].set_xlabel('True within-day ramp');axes[k,1].set_ylabel('Predicted ramp')
    save(fig,'cold_trend_and_ramps','continuous and ramp')
    fig,axes=plt.subplots(2,2,figsize=(12,7))
    for label in ('loss','V_normalized_mse','C_normalized_mse'):axes[0,0].plot([r['epoch'] for r in log],[r[label] for r in log],label=label)
    axes[0,0].legend();axes[0,1].plot([r['epoch'] for r in log],[r['lr'] for r in log]);axes[0,1].set_title('Learning rate')
    axes[1,0].imshow(np.sqrt(np.mean((p-y)**2,axis=1)).T,aspect='auto');axes[1,0].set_title('Daily target RMSE');axes[1,0].set_yticks(range(3),['Wind','PV','Load'])
    night=a['C/Val/night'];day=a['C/Val/day'];axes[1,1].plot(p[:5,:,1].ravel(),label='PV raw');axes[1,1].plot(a['C/Val/night_projected'][:5,:,1].ravel(),label='PV night projected');axes[1,1].legend()
    save(fig,'training_metrics_and_pv','convergence metrics PV')
    if 'physical_state' in e:
        fig,axes=plt.subplots(3,1,figsize=(14,8));state=e['physical_state'].reshape(-1,8)
        for k,label in enumerate(('T*','I','C24','C48','R24','R72','D','U')):axes[0].plot(state[:,k],label=label,lw=.8)
        axes[0].legend(ncol=8);axes[1].plot(e['severity'].ravel());axes[1].set_title('Continuous severity, Train-only scales')
        if 'train_weight_hist_count' in e:
            edges=e['train_weight_hist_edges'];axes[2].bar((edges[:-1]+edges[1:])/2,e['train_weight_hist_count'],width=np.diff(edges));axes[2].set_title('Train occurrence-weighted normalized loss weights')
        else:axes[2].hist(e['severity'].ravel(),bins=30);axes[2].set_title('SYNTHETIC severity support')
        save(fig,'cold_process_and_severity','process state')
    if 'C/0/attention' in e:
        fig,axes=plt.subplots(3,2,figsize=(14,8))
        for k,label in enumerate(('Wind','PV','Load')):
            att=e[f'C/{k}/attention'].mean((0,1));axes[k,0].imshow(att,aspect='auto',origin='lower');axes[k,0].set_title(label+' mean per-lead attention');axes[k,0].set_xlabel('233 historical tokens');axes[k,0].set_ylabel('96 future queries')
            axes[k,1].plot(att[:,:180].sum(1),label='1h');axes[k,1].plot(att[:,180:225].sum(1),label='4h');axes[k,1].plot(att[:,225:].sum(1),label='24h');axes[k,1].legend()
        save(fig,'history_cross_attention','mechanism attention','Display averages across seven days/three heads; full arrays retain each date/head/target')
    if 'C/Z' in e:
        fig,axes=plt.subplots(4,2,figsize=(14,10));axes[0,0].imshow(e['C/Z'].reshape(-1,12).T,aspect='auto');axes[0,0].set_title('Z channels over all seven days')
        if 'probe_val_estimates' in e:axes[0,1].scatter(state[:,1],e['probe_val_estimates'].reshape(-1,8)[:,1],s=2);axes[0,1].set_title('Train-only OLS probe: I')
        for k,label in enumerate(('Wind','PV','Load')):
            axes[k+1,0].plot(e[f'C/{k}/gamma'].reshape(-1,12),lw=.5);axes[k+1,0].set_title(label+' gamma');axes[k+1,1].plot(e[f'C/{k}/beta'].reshape(-1,12),lw=.5);axes[k+1,1].set_title(label+' beta')
        save(fig,'state_probe_and_target_film','mechanism state film')
    if (directory/'PROTECTION.json').exists():
        guards=json.loads((directory/'PROTECTION.json').read_text());fig,ax=plt.subplots(figsize=(13,4));values=[g['candidate']/g['reference'] if g['reference']>0 else (0 if g['candidate']==0 else np.nan) for g in guards];ax.bar(range(len(values)),values,color='#0072B2');ax.axhline(1.05,color='red',linestyle='--');ax.set_xticks(range(len(values)),[g['target']+' '+g['metric'] for g in guards],rotation=45,ha='right');ax.set_ylabel('Candidate / same-seed E0');save(fig,'seven_day_protection','12 item protection')
    with (out/'FIGURE_MANIFEST.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,FIELDS);w.writeheader();w.writerows(manifest)
    (directory/'FIGURE_MANIFEST.csv').write_bytes((out/'FIGURE_MANIFEST.csv').read_bytes())
    return manifest

def synthetic():
    directory=ROOT/'13_reports/wp17_cpa_v1/P1_20261128/SYNTHETIC_FIGURE_INPUTS';directory.mkdir(parents=True,exist_ok=True)
    rng=np.random.default_rng(42);truth=rng.normal(size=(7,96,3));pred=truth+rng.normal(size=truth.shape)*.3;day=np.tile((np.arange(96)>30)&(np.arange(96)<65),(7,1));night=~day
    dates=np.array(['SYNTHETIC-'+str(i) for i in range(7)]);a={f'C/Val/{k}':v for k,v in dict(truth=truth,raw=pred,night_projected=pred*np.stack((np.ones_like(day),day,np.ones_like(day)),-1),day=day,night=night,dates=dates).items()}
    np.savez_compressed(directory/'DEVELOPMENT_PREDICTIONS.npz',**a)
    ev={'physical_state':rng.normal(size=(7,96,8)),'severity':rng.random((7,96)),'C/Z':rng.normal(size=(7,96,12)),'probe_val_estimates':rng.normal(size=(7,96,8))}
    for k in range(3):
        att=rng.random((7,3,96,233));ev[f'C/{k}/attention']=att/att.sum(-1,keepdims=True);ev[f'C/{k}/gamma']=rng.normal(size=(7,96,12))*.1;ev[f'C/{k}/beta']=rng.normal(size=(7,96,12))*.1
    np.savez_compressed(directory/'MECHANISM_EVIDENCE.npz',**ev)
    (directory/'EPOCH_LOG.json').write_text(json.dumps([dict(epoch=i,loss=1/i,V_normalized_mse=1/i+.1,C_normalized_mse=1/i+.2,lr=.0003/i) for i in range(1,21)]),encoding='utf8')
    return render(directory,True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--synthetic',action='store_true');p.add_argument('--fit-dir',type=Path);a=p.parse_args()
    if a.synthetic:synthetic()
    elif a.fit_dir:render(a.fit_dir)
    else:p.error('Explicit saved fit directory or --synthetic required')

def render_batch(directory,summary):
    """One paired-seed comparison figure; every registered arm/seed is retained."""
    directory=Path(directory);fig,axes=plt.subplots(1,2,figsize=(12,4));colors=['#0072B2','#D55E00']
    for j,seed in enumerate((42,3407)):
        vals=[next(r['cold_normalized_mse'] for r in summary['results'] if r['arm']==arm and r['seed']==seed) for arm in ('D','D+S','W')]
        axes[0].plot(range(3),vals,marker='o',color=colors[j],label=f'Seed{seed}')
    axes[0].set_xticks(range(3),['D','D+S','W']);axes[0].set_ylabel('C Cold-Val raw normalized MSE');axes[0].legend()
    for j,row in enumerate(summary['comparisons']):
        axes[1].scatter([j-.08,j+.08],row['per_seed_delta']);axes[1].plot([j-.08,j+.08],row['per_seed_delta'],lw=.8)
    axes[1].axhline(0,color='black',lw=.7);axes[1].set_xticks(range(3),['D-E0','D+S-D','W-E0']);axes[1].set_ylabel('Paired same-seed delta; negative improves')
    fig.tight_layout();out=ROOT/'12_figures/wp17_cpa_v1/BATCH';out.mkdir(parents=True,exist_ok=True);target=out/'paired_seed_comparison.png';fig.savefig(target,dpi=300);plt.close(fig)
    row=dict.fromkeys(FIELDS,'');row.update(figure_id='WP17CPA_V1_PAIRED',protocol='WP17-CPA V1.0',split='V3.1',stage='FORMAL',batch_id='SIX_FITS',experiment_ids='D/DS/W',seed='42/3407',checkpoint='C',domain='Cold-Val',date_range='2022-12-13/17',target='Wind/PV/Load',figure_type='paired seeds',source_result_paths=str(directory/'PAIRED_SUMMARY.json'),script_path='07_src/wp17_cpa_v1/figures.py',output_paths=str(target.relative_to(ROOT)),status='COMPLETE',notes='No automatic combination or best-seed selection')
    with (out/'FIGURE_MANIFEST.csv').open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,FIELDS);w.writeheader();w.writerow(row)
