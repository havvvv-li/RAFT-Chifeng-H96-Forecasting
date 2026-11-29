"""Read-only audit and recomputation from saved WP17/E0 outputs; no model imports."""
from pathlib import Path
import json,csv,hashlib,shutil
import numpy as np
R=Path(__file__).resolve().parents[2];B=R/'10_experiments/WP17-CPA/V1.0/SPLIT_V3.1';O=B/'ARCHIVE_REVIEW_20261129'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,rows):
    with (O/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for row in rows for k in row)));w.writeheader();w.writerows(rows)
fits=[];points=[];metricrows=[];sensitivity=[];strata=[];inventory=[];mechanisms=[];figures=[];state_rows=[]
for tag,arm in [('D','D'),('DS','D+S'),('W','W')]:
    for seed in (42,3407):
        d=B/f'WP17CPA-V1-{tag}-S{seed}';rec=json.loads((d/'COMPLETE.json').read_text());log=json.loads((d/'EPOCH_LOG.json').read_text())
        assert rec['identity']['release_sha256']=='b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a'
        assert len(log)==20 and [x['epoch'] for x in log]==list(range(1,21)) and sum(x['updates'] for x in log)==20140
        for name,h in rec['outputs'].items():assert sha(d/name)==h,(d,name)
        for name,h in rec['figure_outputs'].items():assert sha(R/name)==h,name
        for slot,key in [('C','C_normalized_mse'),('V','V_normalized_mse')]:assert rec['selection'][slot.lower()+'_epoch']==min(log,key=lambda x:x[key])['epoch']
        sel=rec['selection'];fits.append(dict(fit_id=d.name,arm=arm,seed=seed,epochs=20,updates=20140,c_epoch=sel['c_epoch'],v_epoch=sel['v_epoch'],cold_nmse=sel['cold_normalized_mse'],guard_pass=sel['eligible'],guard_failures=sum(not x['passed'] for x in sel['gate']),seconds=sum(x['seconds'] for x in log)))
        metricrows.extend(json.loads((d/'VALIDATION_METRICS.json').read_text()))
        with np.load(d/'MECHANISM_EVIDENCE.npz',allow_pickle=False) as z:e={k:z[k] for k in z.files}
        for k,v in e.items():
            mechanisms.append(dict(fit_id=d.name,key=k,shape=str(v.shape),dtype=str(v.dtype),finite=bool(np.isfinite(v).all()) if v.dtype.kind in 'fiu' else '',mean=float(v.mean()) if v.dtype.kind in 'fiu' else '',sd=float(v.std()) if v.dtype.kind in 'fiu' else ''))
        if not state_rows:
            for j in range(7):
                for h in range(96):state_rows.append(dict(date=str(e['dates'][j]),lead=h+1,severity=float(e['severity'][j,h]),**dict(zip(['Tstar','I','C24','C48','R24','R72','D','U'],map(float,e['physical_state'][j,h])))))
        with np.load(d/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as z:
            z={k:z[k] for k in z.files}
            raw=z['C/Val/raw'];truth=z['C/Val/truth'];sd=z['C/Val/train_sd'];dates=z['C/Val/dates']
            assert np.isclose(np.mean(((raw[:5]-truth[:5])/sd)**2),sel['cold_normalized_mse'],rtol=1e-6)
            for slot in ('C','V'):
                for j,date in enumerate(dates):
                    for h in range(96):
                        for k,target in enumerate(('Wind','PV','Load')):points.append(dict(fit_id=d.name,arm=arm,seed=seed,slot=slot,date=str(date),domain='Cold-Val' if j<5 else 'Val-Aux',lead=h+1,target=target,truth=float(z[f'{slot}/Val/truth'][j,h,k]),raw=float(z[f'{slot}/Val/raw'][j,h,k]),nonnegative=float(z[f'{slot}/Val/nonnegative'][j,h,k]),night_projected=float(z[f'{slot}/Val/night_projected'][j,h,k]),train_sd=float(sd[k]),day=int(z[f'{slot}/Val/day'][j,h]),night=int(z[f'{slot}/Val/night'][j,h])))
        for key,alt in e.items():
            if key.startswith('sensitivity/'):
                for j,date in enumerate(dates):
                    for k,target in enumerate(('Wind','PV','Load')):sensitivity.append(dict(fit_id=d.name,intervention=key,date=str(date),target=target,raw_mae=float(abs(raw[j,:,k]-truth[j,:,k]).mean()),intervened_mae=float(abs(alt[j,:,k]-truth[j,:,k]).mean()),prediction_delta_rmse=float(np.sqrt(np.mean((alt[j,:,k]-raw[j,:,k])**2))),interpretation='saved zero-Z / reverse-time dependence, not strict path-off or causal effect'))
        figures.extend(list(csv.DictReader((d/'FIGURE_MANIFEST.csv').open(encoding='utf-8-sig'))))
# E0 exact existing assets: no duplicates, references and text exports only.
for seed in (42,3407):
    p=R/f'10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1/assets/WP15B-V12-E0-S{seed}/DEVELOPMENT_PREDICTIONS.npz'
    inventory.append(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p),role='existing E0 reference'))
    with np.load(p,allow_pickle=False) as z:
        z={k:z[k] for k in z.files}
        for slot in ('C','V'):
            for j,date in enumerate(z[f'{slot}/Val/dates']):
                for h in range(96):
                    for k,target in enumerate(('Wind','PV','Load')):points.append(dict(fit_id=f'WP15B-V12-E0-S{seed}',arm='E0',seed=seed,slot=slot,date=str(date),domain='Cold-Val' if j<5 else 'Val-Aux',lead=h+1,target=target,truth=float(z[f'{slot}/Val/truth'][j,h,k]),raw=float(z[f'{slot}/Val/raw'][j,h,k]),nonnegative=float(z[f'{slot}/Val/nonnegative'][j,h,k]),night_projected=float(z[f'{slot}/Val/night_projected'][j,h,k]),train_sd=float(z[f'{slot}/Val/train_sd'][k]),day=int(z[f'{slot}/Val/day'][j,h]),night=int(z[f'{slot}/Val/night'][j,h])))
write('FIT_COMPLETION_AND_SELECTION.csv',fits);write('POINTWISE_ALL_MODELS.csv',points);write('SAVED_SENSITIVITY_RECOMPUTED.csv',sensitivity);write('MECHANISM_ARRAY_INDEX.csv',mechanisms);write('PROCESS_STATE_AND_SEVERITY.csv',state_rows);write('FIGURE_MANIFEST.csv',figures)
# Consolidated row-format metrics preserve every numeric field and provenance.
allmetrics=[]
for tag,arm in [('D','D'),('DS','D+S'),('W','W')]:
    for seed in (42,3407):
        p=B/f'WP17CPA-V1-{tag}-S{seed}/METRICS_LONG.csv'
        for row in csv.DictReader(p.open(encoding='utf-8-sig')):allmetrics.append(dict(fit_id=f'WP17CPA-V1-{tag}-S{seed}',**row))
write('METRICS_LONG.csv',allmetrics)
# Only copy the authorized standalone DEVELOPMENT container, never the annual source/Test.
src=Path('D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125/PHYS_V31_DEVELOPMENT.npz');dest=R/'02_data/wp17_cpa_v1/PHYS_V31_DEVELOPMENT.npz'
assert sha(src)=='d160ac1906707dd57b8b6f86cf0df8ece3316da7404240565846a92e9369f0ab'
if not dest.exists():shutil.copyfile(src,dest)
assert sha(dest)==sha(src)
for folder in (B,R/'12_figures/wp17_cpa_v1'):
    for p in sorted(folder.rglob('*')):
        if p.is_file() and O not in p.parents and p.suffix not in ('.lock',) and p.name!='OWNER.json':inventory.append(dict(path=p.relative_to(R).as_posix(),bytes=p.stat().st_size,sha256=sha(p),role='frozen result' if B in p.parents else 'figure'))
inventory.append(dict(path=dest.relative_to(R).as_posix(),bytes=dest.stat().st_size,sha256=sha(dest),role='standalone development-only reproduction input'))
write('ARTIFACT_MANIFEST.csv',inventory)
(O/'AUDIT_RECEIPT.json').write_text(json.dumps(dict(status='SIX_FITS_COMPLETE_AND_HASH_VERIFIED',fits=6,epochs=120,updates=120840,pointwise_rows=len(points),input_commit='60d91a49997eb87455aeda2429d806ade7a6b570',forward=0,backward=0,optimizer_updates_by_archive=0,test_payload_reads=0,excluded=['CAMPAIGN.lock','OWNER.json (stale process metadata)'],scientific_limits=['Existing final-epoch online probe is not a fixed C-checkpoint Train-only probe.','Zero Z with biased projections is not strict path disabling; reverse-time is not random shuffle.','No new real encoding/inference authorized or performed; future independent scientific diagnostics may require separately authorized calculations, not missing source assets.']),indent=2),encoding='utf8')
print(json.dumps(fits,indent=2))
