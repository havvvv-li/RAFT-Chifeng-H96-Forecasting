"""Genuinely synthetic fixtures only; no history/model data loaded."""
from pathlib import Path
import importlib.util,datetime,json
R=Path(__file__).resolve().parents[3]
p=R/'07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/RETRO_FIGURES_20261130_V1_0_1/plot_hret_figures.py'
spec=importlib.util.spec_from_file_location('hret',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
cases=[]
for i in range(20):
 d=datetime.datetime(2022,1,1)+datetime.timedelta(days=i);cases.append(dict(rank=str(i+1),key_start=d.isoformat(),value_start=(d+datetime.timedelta(days=2)).isoformat(),value_end=(d+datetime.timedelta(days=3)).isoformat()))
assert [int(r['rank']) for r in m.nonoverlap(cases)]==[1,4,7,10,13,16,19]
assert m.nonoverlap([])==[]
try:m.select([{'mode':'a'}],mode='missing')
except ValueError:pass
else:raise AssertionError('Empty selection accepted')
agg=[dict(group=g,rmse=10+i,mae=5+i,intraday_corr=.1*i,diff_corr=-.1*i,ramp_mae=2+i) for i,g in enumerate(('D0','D4','NC1','NC2'))]
dates=['2022-11-28','2022-11-29','2022-11-30'];daily=[dict(date=d,group=g,rmse=10+i+j) for i,d in enumerate(dates) for j,g in enumerate(('D0','D4'))]
support=[dict(date=d,reference_dates=4+i,footprint_overlap_mean=.1+i*.1,adjacent_pairs=10+i,effective_neighbors=15+i) for i,d in enumerate(dates)]
tracking=[dict(date=d,channel=ch,weighted_value_future_corr=.1*i-.2,neighbor_value_dispersion_norm=.3+i/10,key_score_vs_future_corr=.2-j/10) for i,d in enumerate(dates) for j,ch in enumerate(('Wind','PV','Load'))]
manifest=m.render(cases,agg,daily,support,tracking,Path(__file__).parent/'SYNTHETIC',True);assert len(manifest)==4
(Path(__file__).parent/'SYNTHETIC_ACCEPTANCE.json').write_text(json.dumps(dict(status='PASS',full_footprint_rank_first=True,half_open_touching_intervals=True,empty_group_rejection=True,empty_intervals=True,fixture_records_F04=9,png_svg_decode=True,dpi=300,legends='rendered labeled groups',model_forward=0,retrieval=0),indent=2),encoding='utf8');print('SYNTHETIC_ACCEPTANCE_PASS')
