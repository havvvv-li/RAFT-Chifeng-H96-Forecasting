"""HRET V1.0.1: saved CSV-only figures; no model/retrieval imports."""
from pathlib import Path
import csv,json,hashlib,datetime,zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as md
from PIL import Image
R=Path(__file__).resolve().parents[4];SUFFIX='historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1'
O=R/'10_experiments'/SUFFIX;F=R/'12_figures'/SUFFIX;REPORT=R/'13_reports'/SUFFIX
PKG=R/'06_workpackages/retrospective_retrieval_figures/RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130'
BASE=R/'13_reports/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def select(data,**filters):
 out=[r for r in data if all(r.get(k)==str(v) for k,v in filters.items())]
 if not out:raise ValueError('Empty filtered source: '+str(filters))
 return out

def nonoverlap(data):
 chosen=[]
 for r in sorted(data,key=lambda r:int(r['rank'])):
  a,b=r['key_start'],r['value_end']
  if b<=a:raise ValueError('Invalid footprint')
  if all(b<=s['key_start'] or a>=s['value_end'] for s in chosen):chosen.append(r)
 return chosen

def csvout(path,data):
 with path.open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,list(data[0]));w.writeheader();w.writerows(data)

def render(cases,agg,daily,support,tracking,out,synthetic=False):
 out.mkdir(parents=True,exist_ok=True);manifest=[];plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
 prefix='SYNTHETIC | ' if synthetic else ''
 def save(fig,id,title,caption):
  if synthetic:caption='SYNTHETIC fixture only; no observed data or scientific claim.'
  fig.suptitle(prefix+title,fontsize=14,y=.98);fig.text(.02,.015,caption,fontsize=8,va='bottom');fig.tight_layout(rect=(0,.09,1,.94))
  for ext in ('png','svg'):fig.savefig(out/(id+'.'+ext),dpi=300)
  plt.close(fig)
  with Image.open(out/(id+'.png')) as im:assert min(im.size)>300 and abs(im.info['dpi'][0]-300)<1
  import xml.etree.ElementTree as ET
  ET.parse(out/(id+'.svg'))
  manifest.append(dict(figure_id=id,status='SYNTHETIC' if synthetic else 'COMPLETE',title=title,caption=caption,source_commit='cdf7170c6e5ff04139afa1efaceaed48bc46d64a',script_path=Path(__file__).relative_to(R).as_posix(),png_path=(out/(id+'.png')).relative_to(R).as_posix(),svg_path=(out/(id+'.svg')).relative_to(R).as_posix(),png_sha256=sha(out/(id+'.png')),svg_sha256=sha(out/(id+'.svg')),seed='N/A: no seed dimension',selection='best-evidence showcase; not overall forecast performance'))
 chosen=nonoverlap(cases);ranks={int(x['rank']) for x in chosen}
 fig,ax=plt.subplots(figsize=(13,7))
 for r in cases:
  y=int(r['rank']);a=md.datestr2num(r['key_start']);b=md.datestr2num(r['value_start']);c=md.datestr2num(r['value_end']);highlight=y in ranks
  ax.barh(y,b-a,left=a,height=.65,color='#0072B2' if highlight else '#cbd5dd');ax.barh(y,c-b,left=b,height=.65,color='#D55E00' if highlight else '#e4d2c7')
 ax.invert_yaxis();ax.set_yticks(range(1,21));ax.set_ylabel('Original Top-20 rank');ax.xaxis_date();ax.xaxis.set_major_formatter(md.DateFormatter('%b %d'));ax.tick_params(axis='x',rotation=25)
 from matplotlib.patches import Patch
 ax.legend(handles=[Patch(color='#0072B2',label='Selected Key'),Patch(color='#D55E00',label='Selected Value'),Patch(color='#cbd5dd',label='Other original candidates')],loc='upper right',bbox_to_anchor=(1,1.1),ncol=3,fontsize=8)
 save(fig,'HRET-F01','WP10 Uni-PV | Query 2022-11-28 | Low-overlap historical footprints','Cold-Val; period=1; original ranks preserved. Rank-first full [key_start,value_end) selection: '+', '.join(map(str,sorted(ranks)))+'.\nFive non-overlapping windows are not five independent weather events. Raw Query/Key trajectories unavailable; no fabricated curves.')
 metrics=['rmse','mae','intraday_corr','diff_corr','ramp_mae'];labels=['RMSE (power units)','MAE (power units)','Intraday correlation','Difference correlation','Ramp MAE (power units)'];names=['D0','D4','NC1','NC2'];colors=['#93a6b0','#0072B2','#bdbdbd','#d6c7bd']
 fig,axes=plt.subplots(2,3,figsize=(13,7))
 for ax,key,label in zip(axes.flat,metrics,labels):
  vals=[float(next(r for r in agg if r['group']==g)[key]) for g in names];bars=ax.bar(names,vals,color=colors);ax.axhline(0,color='gray',lw=.5);ax.set_title(label);ax.bar_label(bars,fmt='%.3f' if 'corr' in key else '%.2f',padding=3,fontsize=8);ax.margins(y=.2)
 ax=axes[1,2];dates=sorted({r['date'] for r in daily});x=np.arange(3)
 for i,g in enumerate(['D0','D4']):ax.bar(x+(i-.5)*.33,[float(next(r for r in daily if r['date']==d and r['group']==g)['rmse']) for d in dates],.33,label=g,color=colors[i])
 ax.set_xticks(x,[d[5:]+(' *' if i==0 else '') for i,d in enumerate(dates)]);ax.set_title('All three daily daylight RMSE');ax.legend()
 save(fig,'HRET-F02','WP14 D4-PV | Retrieval-only daylight Value quality','Cold-Val 2022-11-28–30; k=20; aggregate109 daylight points. *11-28 is the positive showcase.\n11-29/30 D4 RMSE is worse than D0. NC1=random; NC2=Key–Value mismatch. Future Oracle Weather; not end-to-end H96 forecast.')
 fig,axes=plt.subplots(2,2,figsize=(11,7));ss=sorted(support,key=lambda r:r['date'])
 for ax,key,title in zip(axes.flat,['reference_dates','footprint_overlap_mean','adjacent_pairs','effective_neighbors'],['Distinct reference dates','Mean full-footprint overlap','Adjacent candidate pairs','Effective neighbors (weight-based)']):
  vals=[float(r[key]) for r in ss];bars=ax.bar([r['date'][5:] for r in ss],vals,color=['#0072B2','#a7b7c0','#a7b7c0']);ax.bar_label(bars,fmt='%.4f' if key in ('footprint_overlap_mean','effective_neighbors') else '%.0f',padding=3);ax.set_title(title);ax.margins(y=.22)
 save(fig,'HRET-F03','WP14 D4-PV | Historical support diversity','Cold-Val; k=20; 11-28 highlighted:8 reference dates and lower mean overlap. All three dates retained.\nEffective neighbors measure weight dispersion, not20 independent samples. Support association is not a causal mechanism proof.')
 fig,axes=plt.subplots(1,3,figsize=(14,5.5));dates=sorted({r['date'] for r in tracking});x=np.arange(3)
 for ax,key,title in zip(axes,['weighted_value_future_corr','neighbor_value_dispersion_norm','key_score_vs_future_corr'],['Weighted Value / future correlation','Neighbor Value dispersion (normalized)','Key-score / future-correlation relationship']):
  for j,(ch,color) in enumerate([('Wind','#a3b2b8'),('PV','#0072B2'),('Load','#c2bab0')]):ax.bar(x+(j-1)*.25,[float(next(r for r in tracking if r['date']==d and r['channel']==ch)[key]) for d in dates],.25,label=ch,color=color)
  ax.set_xticks(x,[d[5:] for d in dates]);ax.axhline(0,color='gray',lw=.6);ax.set_title(title,fontsize=10)
 axes[0].legend(ncol=3,fontsize=9)
 save(fig,'HRET-F04','WP10 Multi | Shared Keys, target-dependent Value transfer','Cold-Val 2022-11-28–30; period=1; all9 target/date records. PV highlighted; Wind/Load provide context.\n11-30 weighted Value correlation: PV0.9487 vs Wind−0.6410. Dispersion is not a confidence interval. This is WP10 Multi, not WP14 D4.')
 return manifest

def run():
 for p in (O,F,REPORT):p.mkdir(parents=True,exist_ok=True)
 bindings=rows(PKG/'DATA_SOURCE_BINDINGS.csv');audit=[]
 for r in bindings:
  p=R/r['repository_path']
  if r['source_sha256']:
   actual=sha(p);assert actual==r['source_sha256'],str(p);audit.append(dict(path=r['repository_path'],expected=r['source_sha256'],actual=actual,status='PASS'))
 cases=select(rows(BASE/'WP10_20261123/RETRIEVAL_CASES.csv'),mode='Uni-PV',domain='Cold-Val',date='2022-11-28',period=1);assert sorted(int(r['rank']) for r in cases)==list(range(1,21));assert [int(r['rank']) for r in nonoverlap(cases)]==[1,4,5,9,18]
 layer=BASE/'WP12_PRE_WP14_V121_20261124/WP14_LAYER_A';agg=[r for name in ('RETRIEVAL_VIEW_RESULTS.csv','RETRIEVAL_NEGATIVE_CONTROLS.csv') for r in rows(layer/name) if r['domain']=='Cold-Val' and r['target']=='PV' and r['segment']=='daylight' and r['k']=='20' and r['group'] in (('D0','D4') if name=='RETRIEVAL_VIEW_RESULTS.csv' else ('NC1','NC2'))];assert len(agg)==4 and all(int(r['points'])==109 for r in agg)
 daily=select(rows(R/'10_experiments/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/WP14_LAYER_A/RETRIEVAL_VALUE_METRICS.csv'),domain='Cold-Val',target='PV',segment='daylight',k=20);daily=[r for r in daily if r['group'] in ('D0','D4')];assert len(daily)==6
 support=select(rows(layer/'RETRIEVAL_SUPPORT_DIVERSITY.csv'),domain='Cold-Val',target='PV',group='D4',k=20);assert len(support)==3
 tracking=select(rows(BASE/'WP10_20261123/RETRIEVAL_VALUE_TRACKING.csv'),mode='Multi',domain='Cold-Val',period=1);assert len(tracking)==9
 for name,data in [('F01_ALL_TOP20.csv',cases),('F01_SELECTED.csv',nonoverlap(cases)),('F02_AGGREGATE.csv',agg),('F02_DAILY.csv',daily),('F03_SUPPORT.csv',support),('F04_VALUE_TRANSFER.csv',tracking)]:csvout(O/name,data)
 # Complete negative/background rows remain separate from the curated main panels.
 csvout(O/'FULL_D4_SUPPORT_ALL_TARGETS.csv',[r for r in rows(layer/'RETRIEVAL_SUPPORT_DIVERSITY.csv') if r['domain']=='Cold-Val' and r['group']=='D4' and r['k']=='20'])
 csvout(O/'WP15A_INDEPENDENT_SUPPORT.csv',rows(BASE/'WP15_A_20261124/NEIGHBOR_SUPPORT_SUMMARY.csv'))
 manifest=render(cases,agg,daily,support,tracking,F)
 for row in manifest:
  row['script_sha256']=sha(Path(__file__));row['source_sha_audit_path']=(O/'SOURCE_SHA_AUDIT.json').relative_to(R).as_posix();row['source_paths']=';'.join(x['path'] for x in audit);row['source_sha256']=';'.join(x['actual'] for x in audit)
 csvout(O/'FIGURE_MANIFEST.csv',manifest)
 (O/'SOURCE_SHA_AUDIT.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
 receipt=dict(task_id='RAFT-HISTORICAL-RETRIEVAL-FIGURES-V1.0.1-20261130',input_commit='cdf7170c6e5ff04139afa1efaceaed48bc46d64a',status='FIGURES_COMPLETE',figures=4,source_sha_pass=True,selected_ranks=[1,4,5,9,18],fit=0,training=0,forward=0,backward=0,optimizer_updates=0,retrieval_recomputation=0,test_access=0,final_test='SEALED')
 (O/'FIGURE_RUN_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf8')
 return cases,agg,daily,support,tracking
if __name__=='__main__':run()
