"""Two WP15-A PV candidate previews from saved predictions only."""
from pathlib import Path
import csv,json,hashlib,datetime
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
R=Path(__file__).resolve().parents[3];O=Path(__file__).parent;F=R/'12_figures/curve_candidate_audit/20261130';F.mkdir(parents=True,exist_ok=True)
S=Path('D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_A_20261124');source=S/'DEVELOPMENT_FIGURE_SOURCE.npz';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
expected=next(line.split()[0] for line in (S/'SHA256_MANIFEST.txt').read_text(encoding='utf-8-sig').splitlines() if line.rstrip().endswith('DEVELOPMENT_FIGURE_SOURCE.npz'));assert sha(source)==expected
font=Path('C:/Windows/Fonts/msyh.ttc')
if font.exists():font_manager.fontManager.addfont(str(font));plt.rcParams['font.family']=font_manager.FontProperties(fname=str(font)).get_name()
plt.rcParams['axes.unicode_minus']=False
candidates=[];points=[];previews=[]
with np.load(source,allow_pickle=False) as z:
 dates=z['Cold-Val/dates'].astype(str);truth=z['Cold-Val/truth'];pred={a:z[f'Cold-Val/{a}-s0/C'] for a in ('B0','B1','B2')}
 assert truth.shape==(3,96,3) and all(v.shape==truth.shape and np.isfinite(v).all() for v in pred.values())
 for n,date in enumerate(('2022-11-28','2022-11-30'),1):
  i=list(dates).index(date);y=truth[i,:,1];values={a:pred[a][i,:,1] for a in pred};metrics={a:dict(mae=float(abs(v-y).mean()),rmse=float(np.sqrt(np.mean((v-y)**2)))) for a,v in values.items()}
  for arm in ('B1','B2'):
   candidates.append(dict(candidate_id=f'PV-S0-{date}-{arm}',experiment='WP15-A frozen WP14 V1.1.2 model outputs',domain='Cold-Val',date=date,origin=str(np.datetime64(date)-np.timedelta64(15,'m')),horizon=96,frequency='15min',target='PV',seed=0,checkpoint='C',baseline='B0 (no retrieval), epoch18',retrieval=arm+' (retrieval), epoch6',pair_class='same-seed separately trained arms; NOT same-checkpoint intervention',mae_baseline=metrics['B0']['mae'],mae_retrieval=metrics[arm]['mae'],delta_mae=metrics[arm]['mae']-metrics['B0']['mae'],rmse_baseline=metrics['B0']['rmse'],rmse_retrieval=metrics[arm]['rmse'],delta_rmse=metrics[arm]['rmse']-metrics['B0']['rmse'],recommendation='preview candidate' if arm=='B2' else 'checked alternative; B2 lower MAE/RMSE',source_sha256=expected,preview_path=f'12_figures/curve_candidate_audit/20261130/CANDIDATE_{n}.png' if arm=='B2' else 'not plotted to keep 3-line preview'))
  for h in range(96):points.append(dict(date=date,target_time=str(np.datetime64(date)+np.timedelta64(h*15,'m')),lead=h+1,seed=0,slot='C',truth=float(y[h]),B0=float(values['B0'][h]),B1=float(values['B1'][h]),B2=float(values['B2'][h])))
  fig,ax=plt.subplots(figsize=(10,4));hours=np.arange(96)/4
  ax.plot(hours,y,color='black',lw=1.6,label='真实值');ax.plot(hours,values['B0'],color='#777777',lw=1.2,label='B0：无检索');ax.plot(hours,values['B2'],color='#0072B2',lw=1.4,label='B2：有检索')
  ax.set(title=f'候选{n}｜WP15-A · PV · {date} · Seed 0 · C槽',xlabel='目标日时间（小时，北京时间）',ylabel='PV功率（原始物理尺度，单位未独立认证）');ax.set_xticks([0,6,12,18,23.75],['00:00','06:00','12:00','18:00','23:45']);ax.legend();ax.grid(alpha=.15)
  fig.text(.02,.025,'同Seed、不同训练模型及各自C槽；不是同Checkpoint检索开关干预。仅为候选预览，不代表整体稳定增益。',fontsize=8);fig.tight_layout(rect=(0,.07,1,1));path=F/f'CANDIDATE_{n}.png';fig.savefig(path,dpi=180);plt.close(fig);previews.append(path.relative_to(R).as_posix())
for name,data in [('CURVE_CANDIDATE_TABLE.csv',candidates),('SELECTED_CURVES.csv',points)]:
 with (O/name).open('w',newline='',encoding='utf-8-sig') as f:w=csv.DictWriter(f,list(data[0]));w.writeheader();w.writerows(data)
receipt=dict(task_id='RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130',scope='V1.0.1 lightweight',input_commit='d4efc519f1c066b5bf9171ba65dd2729eb410895',status='CANDIDATES_READY / WAITING_FOR_RESEARCHER_SELECTION',selected_seed=0,selected_dates=['2022-11-28','2022-11-30'],target='PV',checkpoint='C',source_path=str(source),source_sha256=expected,members_read=['Cold-Val/dates','Cold-Val/truth','Cold-Val/B0-s0/C','Cold-Val/B1-s0/C','Cold-Val/B2-s0/C'],source_shape=[3,96,3],projection='raw physical final prediction; inverse-scaled in archived runner.predict',checkpoint_epochs={'B0':18,'B1':6,'B2':6},previews=previews,wp10_wp15b_wp17='not inspected; WP15-A provides valid pairs',training=0,forward=0,new_prediction=0,retrieval=0,test_access=0,final_test='SEALED')
(O/'AUDIT_RECEIPT.json').write_text(json.dumps(receipt,indent=2),encoding='utf8');print(json.dumps(candidates,indent=2))
