"""Generate the targeted V1.2 source from the preserved V1.1 implementation."""
from pathlib import Path
import csv
p=Path(__file__).resolve().parent
old=p.parent/'WP15_B_PREP_V11_20261125'
s=(old/'model.py').read_text(encoding='utf-8-sig')
s=s.replace("ARMS=('E1'","ARMS=('E0','E1'").replace("if arm=='E1':return point","if arm in ('E0','E1'):return point")
(p/'model.py').write_text(s,encoding='utf8')
s=(old/'campaign.py').read_text(encoding='utf-8-sig')
s=s[:s.index('def frozen_hashes()')]+s[s.index('def projections('):s.index('def update_slots(')]+s[s.index('def completed('):s.index('def fit(')]+s[s.index('def lock_file('):s.index('def launch(')]
a=s.index('from core import ')
b=s.index('def read(path)')
s=s[:a]+"""from core import digest
from runner import configuration,atomic_save,resume_state,snapshot,rate,errors,normalized_mse
from development_v31 import DevelopmentInput,DOMS

SEEDS=(42,3407)
LOCK_SCOPE='WP15-B V1.2 / SPLIT V3.1 / DUAL SEED'

"""+s[b:]
s=s.replace("f'WP15B-{a}-S{s}'","f'WP15B-V12-{a}-S{s}'").replace('range(3)]','SEEDS]').replace('Exact 12-fit','Exact 10-fit')
s=s.replace("'TRAIN_SCALER", "'TRAIN_SCALER")
s=s.replace("truth_variance=float(var),r2=1-mse/var if var>0 else None,",
"""truth_variance=float(var),r2=1-mse/var if var>(1e-6*sd[t])**2 else None,
                    centered_rmse=math.sqrt(mean((bc-ac)**2)),centered_mse=mean((bc-ac)**2),
                    daily_mean_error=mean((e*mask).sum(1)[val]/mask.sum(1)[val]),
                    daily_mean_error_mse=float(np.average(((e*mask).sum(1)[val]/mask.sum(1)[val])**2,weights=mask.sum(1)[val])),""")
s=s.replace("            return receipt", "            return receipt")
s=s.replace("'O.pt'","'V.pt'")
s=s.replace("'VALIDATION_METRICS.json'}","'VALIDATION_METRICS.json','COLD_CURVES.svg'}")
(p/'campaign_base.py').write_text(s,encoding='utf8')
with (p/'FIT_REGISTRY.csv').open('w',newline='',encoding='utf8') as f:
    w=csv.writer(f);w.writerow(['fit_id','arm','seed'])
    w.writerows((f'WP15B-V12-{a}-S{s}',a,s) for a in ('E0','E1','E2','E3','E4') for s in (42,3407))
