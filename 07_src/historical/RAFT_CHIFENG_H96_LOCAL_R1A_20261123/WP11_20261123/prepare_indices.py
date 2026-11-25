from pathlib import Path
from datetime import datetime,timedelta
from hashlib import sha256,sha1
from zipfile import ZipFile
from io import BytesIO
import csv,json,math
import numpy as np
import torch
from wp11_runner import ROOT,N,L,H,SIZE,COMMIT,official_mask,interval_mask,candidates,evaluation_index
from src.data import windows

out=Path(__file__).resolve().parent
base=ROOT.parent
def digest(p): return sha256(p.read_bytes()).hexdigest()
def write(n,rows):
    with (out/n).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def readcsv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def js(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def stamp(v):return str(v)[:16]
archive=Path(r'C:\Users\fudih\Downloads\RAFT_CHIFENG_H96_WP11_V1_0_20261123.zip')
assets=[]
def asset(p,expected=None):
    h=digest(p)
    assert expected is None or h==expected,p
    assets.append(dict(path=str(p),sha256=h,verified=True))
    return h
asset(archive)
with ZipFile(archive) as z:
    by={Path(n).name:n for n in z.namelist() if not n.endswith('/')}
    for line in z.read(by['SHA256_MANIFEST.txt']).decode().splitlines():
        h,n=line.split('  ',1);content=z.read(by[n]);assert sha256(content).hexdigest()==h
        target=out/('WP11_INPUT_START_HERE.md' if n=='START_HERE.md' else n)
        target.write_bytes(content)
for n,h in [('RAFT_CHIFENG_H96_WP8_1_AUDIT_20261123.zip','7f190e9b19a53c9ac20fe602acd5d0271e38268a702441a31e56e632eb70ef3a'),
            ('RAFT_CHIFENG_H96_WP8_2_R1A_RELEASE_20261123.zip','41c79a30cdaac34247127435e6bef1a1e80a2a6ea0b02a130f4f5dd32419fb52'),
            ('RAFT_CHIFENG_H96_WP9_20261123.zip','6366c257c196889588cc05cd504c6078273c3eadc32b8d80ceec88919d374c1f')]:
    asset(base/n,h)
asset(ROOT/'WP10_20261123.zip','526bb79d40bc8fefee3e9676d19c654429647be9e201c8ac45303b7916b0daf7')
wp10=ROOT/'WP10_20261123'
for line in (wp10/'SHA256_MANIFEST.txt').read_text(encoding='utf-8').splitlines():
    h,f=line.split('  ',1);asset(wp10/f,h)
for row in readcsv(ROOT/'audit/OFFICIAL_SOURCE_BLOB_HASHES.csv'):
    assert row['git_commit']==COMMIT
    p=ROOT/row['local'];h=asset(p,row['sha256']);data=p.read_bytes()
    assert sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==row['git_blob_sha']
approval=js(ROOT/'LOCAL_R1A_APPROVAL.json')
for p,h in approval['artifacts'].items():asset(ROOT/p,h)
runs=base/'RAFT_CHIFENG_H96_LOCAL_R1A_RUNS'
selection,=(runs/'_campaign_logs').glob('*_R1A_SELECTION_AUDIT.json')
wp9=js(base/'RAFT_CHIFENG_H96_WP9_20261123/READONLY_AUDIT_RECEIPT.json')
asset(selection,wp9['source_selection_sha256'])
refs=js(selection)['receipts_sha256']
registry={r['fit_id']:r for r in readcsv(wp10/'WP10_MODEL_REGISTRY.csv')}
assert len(registry)==len({r['state_sha256'] for r in registry.values()})==12
assert len(refs)==48 and set(refs)==set(approval['fit_ids'])
for fit,h in refs.items():
    d=runs/fit.replace(':','__');p=d/'TASK_RECEIPT.json';asset(p,h)
    r=js(p);assert r['status']=='complete' and r['fit_id']==fit
    for name,h2 in r['outputs_sha256'].items():
        asset(d/name,h2)
        if fit in registry and name.startswith('checkpoint/'):
            assert h2==registry[fit][Path(name).stem+'_sha256']
from src.formal_runner import PHYS_PATH,LABEL_PATH
from src.phys import PHYS_SHA,LABEL_SHA
asset(PHYS_PATH,PHYS_SHA);asset(LABEL_PATH,LABEL_SHA)
# Read only the stored timestamp member. No power/member decode or label parse.
with np.load(PHYS_PATH,allow_pickle=False) as f: time=f['time'].copy()
assert np.array_equal(time,np.arange('2022-01-01','2022-12-01',np.timedelta64(15,'m'),dtype='datetime64[m]'))
old=ROOT/'audit/H96_SAMPLE_INDEX.csv'
asset(old)
history=[r for r in readcsv(old) if r['L']=='720' and r['domain']=='Train']
write('WP11_INPUT_HASHES.csv',assets)
def fields(i,length=L):
    return dict(raw_start_index=i,input_start=stamp(time[i]),input_end=stamp(time[i+length-1]),
            origin_time=stamp(time[i+length-1]),target_start=stamp(time[i+length]),target_end=stamp(time[i+length+H-1]))
q=[dict(query_id=i,**fields(i),split='Train',L=L,H=H) for i in range(SIZE)]
assert q[0]['target_start']=='2022-01-08T12:00' and q[-1]['target_end']=='2022-09-20T23:45'
write('TRAIN_QUERY_STRIDE1_INDEX_L720.csv',q)
write('MEMORY_BANK_STRIDE1_INDEX.csv',[dict(candidate_index=r['raw_start_index'],raw_start_index=r['raw_start_index'],
      key_start=r['input_start'],key_end=r['input_end'],value_start=r['target_start'],value_end=r['target_end'],split='Train') for r in q])
phase={str(time[i])[11:16]:0 for i in range(96)}
for r in q:phase[r['origin_time'][11:16]]+=1
write('TRAIN_QUERY_PHASE_COUNTS.csv',[dict(origin_phase=k,train_queries=v,fraction=v/SIZE,
      ordinary_queries=68 if k=='23:45' else 0,cold_queries=3 if k=='23:45' else 0) for k,v in phase.items()])
aligned=[r for r in q if r['origin_time'].endswith('23:45')]
assert len(aligned)==len(history)==255
cross=[]
for r,h in zip(aligned,history):
    assert (r['raw_start_index'],r['input_start'],r['origin_time'],r['target_start'],r['target_end'])==(
           int(h['query_start_slot']),h['query_start'],h['origin_inclusive'],h['target_start'],h['target_end_inclusive'])
    cross.append(dict(**r,source_r1a_raw_slot=h['query_start_slot'],same=True))
write('DAILY_ALIGNED_SUBSET_CROSSWALK.csv',cross)
splits=[]
for d in ('Ordinary Val','Cold-Val'):
    rows=evaluation_index(d)
    for w in rows:
        row=fields(w.start);assert row['origin_time'].endswith('23:45') and row['target_start'].endswith('00:00')
        assert w.target>=N and w.end<=len(time)
        splits.append(dict(split=d,**row))
assert len(splits)==71
write('SPLIT_QUERY_MANIFEST.csv',splits)
counts=[]
for expected in readcsv(out/'04_EXPECTED_WINDOW_COUNTS.csv'):
    ll=int(expected['history_length']);n=N-ll-H+1;b=math.ceil(n/32)
    assert (n,b,n%32,len(windows(ll,'Train')))==tuple(int(expected[k]) for k in ('stride1_train_queries','batches_per_epoch','tail_batch_size','daily_aligned_queries_r1a'))
    counts.append(dict(L=ll,H=H,n_train=N,query=n,memory=n,batches=b,tail=n%32,updates_10=10*b,daily_subset=len(windows(ll,'Train'))))
write('WINDOW_COUNT_AUDIT.csv',counts)
torch.set_num_threads(2)
c=torch.arange(SIZE); masks=[]
for start in range(0,SIZE,128):
    i=c[start:start+128]
    official=official_mask(i,SIZE)
    expected=interval_mask(i,c)
    assert torch.equal(official,expected)
    for idx,masked in zip(i.tolist(),official.sum(1).tolist()):
        assert SIZE-masked>=20
        masks.append(dict(raw_start_index=idx,first_masked=max(0,idx-815),last_masked=min(SIZE-1,idx+815),
                          count_masked=masked,eligible=SIZE-masked,self_masked=True,exact_parity=True))
write('MASK_PARITY_ALL_QUERIES.csv',masks)
write('MASK_BOUNDARY_TESTS.csv',[masks[i] for i in (0,1,814,815,816,1799,SIZE//2,SIZE-817,SIZE-816,SIZE-815,SIZE-2,SIZE-1)])
config=digest(out/'03_WP11_CANDIDATE_CONFIGS.yaml')
index=digest(out/'TRAIN_QUERY_STRIDE1_INDEX_L720.csv'); bank=digest(out/'MEMORY_BANK_STRIDE1_INDEX.csv')
write('WP11_CANDIDATE_TASK_REGISTRY.csv',[dict(fit_id=fit,mode=mode,lr=lr,seed=seed,L=720,H=96,stride=1,
    memory_stride=1,batch=32,drop_last=False,epochs=10,updates=7640,m=20,temperature=.1,periods='1|2|4',
    optimizer='Adam',loss='MSE',scheduler='type1',commit=COMMIT,config_sha256=config,index_sha256=index,memory_sha256=bank,status='PREPARATION_ONLY') for fit,mode,lr,seed in candidates()])
print('verified assets',len(assets),'windows',SIZE,'mask pairs',SIZE**2)

