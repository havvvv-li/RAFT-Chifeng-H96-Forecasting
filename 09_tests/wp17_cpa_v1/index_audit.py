"""P1 development indexing only; never instantiate or execute a model."""
from pathlib import Path
import sys,json
import numpy as np
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(R/'07_src/wp17_cpa_v1'))
from campaign_wp17 import Development
from process import state_window
D=Development('cpu');checks=[]
for phase in range(96):
    start=int(np.flatnonzero((np.arange(32209)+719)%96==phase)[0]);states=state_window(D.states,start,True)
    assert states.shape==(480,8) and np.array_equal(states[-96:],D.states[start+720:start+816]);checks.append(phase)
assert np.isfinite(state_window(D.states,32208,True)).all()
for start in D.val:assert np.array_equal(state_window(D.states,int(start))[-96:],D.states[start+720:start+816])
assert D.idx.max()==33887 and D.t[-1]==np.datetime64('2022-12-19T23:45')
P=json.loads((R/'13_reports/wp17_cpa_v1/P0_20261128/P0_STATISTICS.json').read_text())
assert np.allclose(D.stats['state_mean'],P['state_mean'],rtol=0,atol=1e-12)
assert np.allclose(D.stats['state_sd'],P['state_sd'],rtol=0,atol=1e-12)
assert abs(D.stats['weight_normalizer']-P['weights']['normalizer'])<1e-12
result=dict(status='PASS',train_phases=len(checks),windows=32209,val_windows=7,development_end=str(D.t[-1]),statistics_match_p0=True,real_model_forward=0,real_backward=0,optimizer_updates=0,test_payload_reads=0)
(R/'13_reports/wp17_cpa_v1/P1_20261128/DEVELOPMENT_INDEX_AUDIT.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result))
