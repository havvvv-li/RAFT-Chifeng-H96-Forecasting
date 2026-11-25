"""Render saved V3.1 WP15-B artifacts. This module has no model or training imports."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
from collections import defaultdict
from contextlib import nullcontext

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib import font_manager

RUNNAME='manual_runs_v12_v31_seed42_3407'
FROZEN=Path('D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125')
SCOPE='WP15-B V1.2 / SPLIT V3.1 / DUAL SEED'
RELEASE='77eac1601e0c949439e587ea68aa24a3d700dc7dbbb2fa2c3ca30c68daf77282'
DAYS=np.arange(np.datetime64('2022-12-13'),np.datetime64('2022-12-20')).astype(str)
DOMS={'Val':slice(None),'Cold-Val':slice(0,5),'Val-Aux':slice(5,7)}
ARMS=tuple(f'E{i}' for i in range(5))
SEEDS=(42,3407)
SLOTS=('V','C')
TARGETS=('Wind','PV','Load')
PROJECTIONS=('raw','nonnegative','night_projected')
SCRIPT='07_src/wp15b_v12_figures/render.py'
CONFIG='08_configs/wp15b_v12_figures/OUTPUT_CONTRACT.md'
FIELDS='figure_id protocol split stage batch_id experiment_ids seed checkpoint domain date_range target figure_type source_result_paths source_commit script_path config_path output_paths status notes'.split()
NAMES=('DEVELOPMENT_PREDICTIONS.npz','VALIDATION_METRICS.json','EPOCH_LOG.json')
METRICS=('mae','rmse','r2','normalized_mse','ramp_mae','ramp_rmse','ramp_corr','amplitude_ratio','centered_mse',
         'peak_bias','valley_bias','peak_timing_mae_steps','peak_valley_span_bias')
COLORS=('black','#0072B2','#D55E00')

def fit_id(arm,seed):return f'WP15B-V12-{arm}-S{seed}'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text(encoding='utf-8-sig'))

def metadata(fid,seed,slot,dom,target,kind,projection=''):
    dates=DAYS[DOMS[dom]]
    tag='__'.join(filter(None,(fid,slot,dom,target,projection,kind)))
    names=(NAMES[2],) if kind in ('convergence','E1_level_dynamic_logs') else NAMES[:2]
    source=';'.join(f'{RUNNAME}/{fid}/{n}' for n in names)
    if isinstance(seed,int) and 'E0-S' not in fid and kind!='E1_branch_trajectories':
        source+=';'+';'.join(f'{RUNNAME}/WP15B-V12-E0-S{seed}/{n}' for n in names)
    return dict(figure_id=tag,protocol='WP15-B V1.2 dual-seed',split='V3.1',stage='WP15-B',batch_id='seed42_3407',
        experiment_ids=fid,seed=seed,checkpoint=slot,domain=dom,date_range=f'{dates[0]}..{dates[-1]}',
        target=target,figure_type=kind,source_result_paths=source,
        source_commit='b15eea4003fcef9dca3794ec17a62f4be691077d / LOCAL_RELEASE_SHA256:'+RELEASE,script_path=SCRIPT,config_path=CONFIG,
        output_paths=tag+'.pdf',status='PENDING_REAL_RESULTS',notes='Physical projection and raw results have separate files.')

def planned():
    rows=[]
    for arm in ARMS:
        for seed in SEEDS:
            f=fit_id(arm,seed)
            for s in SLOTS:
                for dom in DOMS:
                    for proj in PROJECTIONS:
                        rows.append(metadata(f,seed,s,dom,'all','forecast_dynamics',proj))
            rows.append(metadata(f,seed,'V+C','Val','all','convergence'))
            if arm=='E1':
                rows.append(metadata(f,seed,'training','Val','all','E1_level_dynamic_logs'))
                r=metadata(f,seed,'V+C','Val','all','E1_branch_trajectories')
                r.update(output_paths='',status='PENDING_FIELD_NOT_SAVED',
                         notes='Frozen output contract saves branch epoch summaries but no separate branch trajectories.')
                rows.append(r)
    for arm in ARMS[1:]:
        r=metadata(arm+'-vs-E0','42+3407','V+C','Cold-Val','all','mechanism')
        r['domain']='Val;Cold-Val;Val-Aux'
        r['date_range']=f'{DAYS[0]}..{DAYS[-1]}'
        r['source_result_paths']=';'.join(f'{RUNNAME}/{fit_id(a,s)}/VALIDATION_METRICS.json' for s in SEEDS for a in ('E0',arm))
        rows.append(r)
    return rows

def write_manifest(path,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader();w.writerows(rows)

def load_fit(root,arm,seed,synthetic=False):
    fid=fit_id(arm,seed)
    folder=root/fid
    if folder.resolve()!=root.resolve()/fid or any((folder/n).is_symlink() for n in (*NAMES,'COMPLETE.json')):
        raise ValueError(f'{fid}: redirected formal artifact')
    rec=read(folder/'COMPLETE.json')
    ident=rec['identity']
    expected=dict(arm=arm,seed=str(seed),fit_id=fid)
    if ident.get('row')!=expected or ident.get('scope')!=SCOPE or ident.get('release')!=RELEASE:
        raise ValueError(f'{fid}: unexpected receipt identity')
    if arm!='E0' and ident.get('e0_receipt')!=sha(root/fit_id('E0',seed)/'COMPLETE.json'):
        raise ValueError(f'{fid}: same-seed E0 receipt differs')
    for n in NAMES:
        if sha(folder/n)!=rec['outputs'].get(n):raise ValueError(f'{fid}: {n} hash mismatch')
    with np.load(folder/NAMES[0],allow_pickle=False) as z:
        expected_keys={f'{s}/{d}/{k}' for s in SLOTS for d in DOMS
                       for k in ('dates','day','night','truth','train_sd','normalized_raw',*PROJECTIONS)}
        if set(z.files)!=expected_keys:raise ValueError('Only exactly approved development arrays are permitted')
        a={k:z[k] for k in expected_keys}
    for s in SLOTS:
        for d,sel in DOMS.items():
            def value(k):return a[f'{s}/{d}/{k}']
            if not np.array_equal(value('dates'),DAYS[sel]):raise ValueError('V3.1 dates differ')
            n=len(DAYS[sel])
            sd=value('train_sd')
            if sd.shape!=(3,) or not np.isfinite(sd).all() or (sd<=0).any():raise ValueError('Train scale differs')
            for k in ('day','night'):
                if value(k).shape!=(n,96) or value(k).dtype!=bool:raise ValueError(f'Invalid {k} mask')
            if (value('day') & value('night')).any():raise ValueError('Contradictory masks')
            for k in ('truth','normalized_raw',*PROJECTIONS):
                if value(k).shape!=(n,96,3) or not np.issubdtype(value(k).dtype,np.floating):
                    raise ValueError(f'Invalid {k} array')
                if not np.isfinite(value(k)).all():raise ValueError(f'Missing or nonfinite {k} values')
            if d!='Val':
                for k in ('truth','day','night','normalized_raw',*PROJECTIONS):
                    if not np.array_equal(value(k),a[f'{s}/Val/{k}'][sel]):raise ValueError('Domain slicer differs')
            for k in ('truth','day','night','train_sd'):
                if not np.array_equal(value(k),a[f'V/{d}/{k}']):raise ValueError('V/C truths or masks differ')
    metrics,epochs=read(folder/NAMES[1]),read(folder/NAMES[2])
    selected=rec['selection']
    if [x['epoch'] for x in epochs]!=list(range(1,21)):raise ValueError('Incomplete epoch log')
    for slot in SLOTS:
        key=slot+'_normalized_mse'
        values=[x[key] for x in epochs]
        if not all(np.isfinite(values)) or int(np.argmin(values))+1!=selected[slot.lower()+'_epoch']:
            raise ValueError('Selected epoch inconsistent with log')
    indexes={}
    for m in metrics:
        k=tuple(m[x] for x in ('slot','domain','projection','date','target','segment'))
        if k in indexes or k[0] not in SLOTS or k[1] not in DOMS or k[2] not in PROJECTIONS or k[3] not in ['ALL',*DAYS[DOMS[k[1]]]] or k[4] not in TARGETS:
            raise ValueError('Invalid metric scope or duplicate')
        indexes[k]=m
    for s in SLOTS:
        for d in DOMS:
            for p in PROJECTIONS:
                for t in TARGETS:
                    for day in ['ALL',*DAYS[DOMS[d]]]:
                        if (s,d,p,day,t,'all') not in indexes:raise ValueError('Required metric row missing')
    return a,indexes,epochs,selected

def check_pair(a,b):
    for k,value in a.items():
        if k.rsplit('/',1)[1] in ('dates','truth','day','night','train_sd') and not np.array_equal(value,b[k]):
            raise ValueError(f'Same-seed E0 mismatch: {k}')

def configure_font():
    available={f.name for f in font_manager.fontManager.ttflist}
    names=[x for x in ('Microsoft YaHei','Noto Sans CJK SC','SimHei','DejaVu Sans') if x in available]
    plt.rcParams['font.family']=names or ['sans-serif']
    plt.rcParams['axes.spines.top']=False
    plt.rcParams['axes.spines.right']=False
    return names

def emit(pdf,fig,title,synthetic):
    fig.suptitle(('SYNTHETIC | ' if synthetic else '')+title)
    pdf.savefig(fig)
    plt.close(fig)

def panels(columns=3):
    fig,ax=plt.subplots(3,columns,figsize=(max(10,columns*2.9),8),squeeze=False,layout='constrained')
    return fig,ax

def series(ax,vals,stamp):
    for color,label,y in zip(COLORS,('Observed','Same-seed E0','Candidate'),vals):
        ax.plot(y,color=color,label=label,lw=.85)
    for t in stamp:ax.axvline(t,c='#999999',lw=.5)
    ax.grid(alpha=.2)

def forecast(path,row,fit,ref,projection,synthetic):
    a,index,_,_=fit; b,_,_,_=ref
    s,d=row['checkpoint'],row['domain']; prefix=f'{s}/{d}/'
    t=a[prefix+'truth']; c=a[prefix+projection]; e=b[prefix+projection]
    vals=(t,e,c)
    dates=a[prefix+'dates']; day=a[prefix+'day']; night=a[prefix+'night']
    label=f"{row['experiment_ids']} | {s} {d} | {projection}"
    with PdfPages(path) as pdf:
        fig,ax=panels(len(dates))
        for ch,target in enumerate(TARGETS):
            for i,date in enumerate(dates):
                series(ax[ch,i],[v[i,:,ch] for v in vals],[])
                ax[ch,i].set_title(f'{target} {date}')
                ax[ch,i].set_xlabel('15-min slot')
        ax[0,0].legend(fontsize=7)
        emit(pdf,fig,label+' | daily H96',synthetic)
        fig,ax=panels(1)
        for ch,target in enumerate(TARGETS):
            z=ax[ch,0]; series(z,[v[:,:,ch].ravel() for v in vals],range(96,len(dates)*96,96))
            z.set(ylabel=target);z.set_xticks(np.arange(len(dates))*96,dates)
        ax[0,0].legend(fontsize=7)
        emit(pdf,fig,label+' | consecutive days (vertical day boundaries)',synthetic)
        fig,ax=panels()
        for ch,target in enumerate(TARGETS):
            for j,(name,mask) in enumerate((('all',np.ones(day.shape,bool)),('day',day),('transition',~night&~day))):
                z=ax[ch,j]
                if ch!=1 and j>0:z.axis('off');continue
                if not mask.any():z.text(.1,.5,'NA: empty mask');continue
                for v,color,tag in ((e,COLORS[1],'E0'),(c,COLORS[2],'Candidate')):
                    z.scatter(t[:,:,ch][mask],v[:,:,ch][mask],s=4,c=color,label=tag,alpha=.45)
                lo,hi=min(t[:,:,ch][mask].min(),e[:,:,ch][mask].min(),c[:,:,ch][mask].min()),max(
                          t[:,:,ch][mask].max(),e[:,:,ch][mask].max(),c[:,:,ch][mask].max())
                z.plot([lo,hi],[lo,hi],color='black',lw=.8);z.set_title(f'{target} / {name}');z.set(xlabel='Observed',ylabel='Forecast')
        ax[0,0].legend(fontsize=7)
        emit(pdf,fig,label+' | scatter and 1:1',synthetic)
        fig,ax=panels(1)
        for ch,target in enumerate(TARGETS):
            v=[]
            for p in vals:
                dx=np.diff(p[:,:,ch],axis=1)
                v.append(np.c_[dx,np.full(len(dx),np.nan)].ravel())
            series(ax[ch,0],v,range(96,96*len(dates),96))
            if ch==1:
                both=day[:,:-1]&day[:,1:];edge=night[:,:-1]^night[:,1:]
                for mask,col,name in ((both,'#009E73','Day pair'),(edge,'#CC79A7','Night transition')):
                    i,j=np.where(mask);ax[ch,0].scatter(i*96+j,v[0][i*96+j],s=6,c=col,label=name)
            ax[ch,0].set_ylabel(target+' change'); ax[ch,0].legend(fontsize=7,ncol=5)
        emit(pdf,fig,label+' | signed within-day Ramp',synthetic)
        for column_keys in (('mae','rmse','r2'),('ramp_mae','ramp_rmse','ramp_corr'),
                            ('amplitude_ratio','peak_bias','valley_bias'),('centered_mse','peak_timing_mae_steps','peak_valley_span_bias')):
            fig,ax=panels()
            for ch,target in enumerate(TARGETS):
                for j,metric in enumerate(column_keys):
                    z=ax[ch,j]; xp=np.arange(len(dates)+1)
                    for other,col,name in ((ref[1],COLORS[1],'E0'),(index,COLORS[2],'Candidate')):
                        data=[other[(s,d,projection,date,target,'all')].get(metric) for date in ['ALL',*dates]]
                        z.plot(xp,[math.nan if x is None else x for x in data],marker='o',c=col,label=name)
                    z.set_xticks(xp,['ALL',*[x[-2:] for x in dates]])
                    z.set_title(f'{target} {metric}')
            ax[0,0].legend(fontsize=7)
            emit(pdf,fig,label+' | frozen aggregate and daily metrics',synthetic)
        fig,ax=panels()
        for i,segment in enumerate(('day','transition','night_transition_pairs')):
            for j,metric in enumerate(('ramp_mae','ramp_rmse','rmse')):
                z=ax[i,j]
                for other,col,name in ((ref[1],COLORS[1],'E0'),(index,COLORS[2],'Candidate')):
                    v=[other.get((s,d,projection,date,'PV',segment),{}).get(metric) for date in ['ALL',*dates]]
                    z.plot([math.nan if x is None else x for x in v],marker='o',c=col,label=name)
                z.set_title(segment+' '+metric);z.set_xticks(range(len(dates)+1),['ALL',*[x[-2:] for x in dates]])
        ax[0,0].legend(fontsize=7)
        emit(pdf,fig,label+' | PV daylight and transitions',synthetic)

def log_fig(path,row,fit,ref,synthetic):
    _,_,epochs,selection=fit
    if row['figure_type']=='convergence':
        groups=[('train','loss','point',*(k for k in ('ramp','amplitude') if any(k in x for x in epochs))),('validation','V_normalized_mse','C_normalized_mse'),('schedule','lr')]
    else:
        groups=[(t,*(f'{t}_{k}' for k in ('level_mean','level_std','level_l2','dynamic_mean','dynamic_std','dynamic_l2','max_daily_mean','level_dynamic_corr','dynamic_collapsed'))) for t in TARGETS]
    if row['figure_type']!='convergence' and not any(k in x for g in groups for k in g[1:] for x in epochs):
        return False
    with PdfPages(path) as pdf:
        for label,*keys in groups:
            cols=3; fig,axes=plt.subplots(math.ceil(len(keys)/cols),cols,figsize=(11,2.7*math.ceil(len(keys)/cols)),squeeze=False,layout='constrained')
            for z,k in zip(axes.flat,keys):
                for logs,color,tag in ((ref[2],COLORS[1],'E0'),(epochs,COLORS[2],'Candidate')):
                    values=[x.get(k) for x in logs]
                    if any(x is not None for x in values):
                        z.plot([x['epoch'] for x in logs],[math.nan if x is None else x for x in values],c=color,label=tag)
                if label=='validation':
                    slot=k[0]
                    z.axvline(selection[slot.lower()+'_epoch'],c=COLORS[2],ls=':',label=f'{slot} best')
                    z.axvline(ref[3][slot.lower()+'_epoch'],c=COLORS[1],ls=':',label='E0 best')
                z.set_title(k); z.set_xlabel('Epoch')
                if z.lines:z.legend(fontsize=7)
                else:z.text(.12,.5,'PENDING: field not emitted')
            for z in list(axes.flat)[len(keys):]:z.axis('off')
            emit(pdf,fig,f"{row['experiment_ids']} | {label}",synthetic)
    return True

def mechanism(path,arm,loaded,synthetic):
    specs={
        'E1':[(x,'all','centered_mse') for x in TARGETS],
        'E2':[('Wind','all','ramp_mae'),('PV','day','ramp_mae'),('Load','all','ramp_mae')],
        'E3':[(x,'all','amplitude_ratio') for x in TARGETS],
        'E4':[(x,'all','normalized_mse') for x in TARGETS]}
    with PdfPages(path) as pdf:
        for slot in SLOTS:
            for dom in DOMS:
                fig,axes=plt.subplots(1,3,figsize=(11,3),layout='constrained')
                for ax,(target,segment,key) in zip(axes,specs[arm]):
                    deltas=[]
                    for seed in SEEDS:
                        def measure(g):
                            m=loaded[g,seed][1]
                            if arm=='E3':
                                vv=[m.get((slot,dom,'raw',d,target,segment),{}).get(key) for d in DAYS[DOMS[dom]]]
                                vv=[abs(x-1) for x in vv if x is not None]
                                return np.mean(vv) if vv else np.nan
                            v=m.get((slot,dom,'raw','ALL',target,segment),{}).get(key)
                            return np.nan if v is None else v
                        deltas.append(measure(arm)-measure('E0'))
                    ax.bar([str(s) for s in SEEDS],deltas,color=COLORS[2]);ax.axhline(0,c='black',lw=.8)
                    if np.isfinite(deltas).all():
                        ax.text(.02,.91,f'mean {np.mean(deltas):.3g}; sample SD {np.std(deltas,ddof=1):.3g}',transform=ax.transAxes)
                    ax.set_title(target+' '+key);ax.set_ylabel('Candidate − E0')
                emit(pdf,fig,f'{arm} | {slot} {dom} raw paired mechanism',synthetic)
                for projection in PROJECTIONS:
                    fig,axes=panels()
                    for i,target in enumerate(TARGETS):
                        for j,key in enumerate(('mae','rmse','r2')):
                            z=axes[i,j]
                            for group,color in (('E0',COLORS[1]),(arm,COLORS[2])):
                                v=[loaded[group,seed][1][slot,dom,projection,'ALL',target,'all'].get(key) for seed in SEEDS]
                                a=np.array([np.nan if x is None else x for x in v])
                                label=group
                                if np.isfinite(a).all():
                                    label+=f' {a.mean():.3g} ± {a.std(ddof=1):.3g}'
                                z.plot(['42','3407'],a,marker='o',color=color,label=label)
                            z.set_title(target+' '+key);z.legend(fontsize=7)
                    emit(pdf,fig,f'{arm} | {slot} {dom} {projection} dual-seed metrics',synthetic)
        if arm=='E4':
            fig,ax=plt.subplots(figsize=(8,3),layout='constrained')
            phase=np.arange(96)
            dist=np.minimum(abs(phase-95),96-abs(phase-95))
            raw=1+.25*np.exp(-dist**2/8)
            avg=raw[(np.arange(32209)+719)%96].mean()
            ax.plot(phase,raw/avg,color=COLORS[2]);ax.set(xlabel='15-min origin phase',ylabel='Normalized loss weight')
            emit(pdf,fig,'E4 | frozen weight schedule (protocol, not a measured phase response)',synthetic)

def run(root,out,synthetic=False,choose=None):
    configure_font()
    rows=planned()
    if choose is not None and not synthetic:raise ValueError('Partial rendering is reserved for synthetic tests')
    loaded={}
    failures={}
    for arm in ARMS:
        for seed in SEEDS:
            try:
                f=load_fit(root,arm,seed,synthetic)
                if arm!='E0':check_pair(f[0],loaded['E0',seed][0])
                loaded[arm,seed]=f
            except (ValueError,OSError,KeyError,TypeError) as ex:
                failures[fit_id(arm,seed)]=str(ex)
    out.mkdir(parents=True,exist_ok=False)
    if failures:
        for r in rows:r['notes']+=' Batch rendering held until all ten receipts and same-seed identities verify.'
    else:
        for r in rows:
            if not r['output_paths'] or (choose is not None and not choose(r)):continue
            kind=r['figure_type']; path=out/r['output_paths']
            if kind=='mechanism':
                mechanism(path,r['experiment_ids'].split('-')[0],loaded,synthetic)
            else:
                fid=r['experiment_ids']; seed=int(r['seed']); arm=fid.split('-')[2]
                f,b=loaded[arm,seed],loaded['E0',seed]
                if kind=='forecast_dynamics':
                    projection=next(p for p in PROJECTIONS if '__'+p+'__' in r['figure_id'])
                    forecast(path,r,f,b,projection,synthetic)
                elif not log_fig(path,r,f,b,synthetic):
                    r.update(status='PENDING_FIELD_NOT_SAVED',output_paths='')
                    continue
            r['status']='SYNTHETIC_ONLY' if synthetic else 'READY_LOCAL_RESTRICTED'
            r['notes']+=' SHA256 '+sha(path)
    write_manifest(out/'FIGURE_MANIFEST.csv',rows)
    (out/'FIGURE_RECEIPT.json').write_text(json.dumps(dict(synthetic=synthetic,failures=failures,
        figures=sum(r['status'] in ('SYNTHETIC_ONLY','READY_LOCAL_RESTRICTED') for r in rows),
        fit_count=len(loaded),forecasts_generated=0,final_test_access=0),indent=2),encoding='utf8')
    return rows

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,required=True)
    options=p.parse_args()
    out=options.output.resolve()
    repo=Path(__file__).resolve().parents[2]
    if out.is_relative_to(repo) or out.is_relative_to(FROZEN.parent.resolve()):
        p.error('Real figures must be written outside the repository and frozen engineering tree.')
    root=(FROZEN/RUNNAME).resolve()
    if root!=FROZEN.resolve()/RUNNAME or not root.is_dir():p.error('Frozen formal results directory is absent or redirected.')
    if sha(FROZEN/'RELEASE_BINDING.json')!=RELEASE:p.error('Frozen release fingerprint differs.')
    rows=run(root,out)
    if not any(x['status']=='READY_LOCAL_RESTRICTED' for x in rows):
        raise SystemExit('No real figures rendered. See local receipt.')
if __name__=='__main__':main()

