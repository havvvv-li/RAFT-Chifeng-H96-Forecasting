"""Audit saved development outputs before the frozen renderer runs."""
from pathlib import Path
import csv,sys,json,hashlib
import numpy as np

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT/'07_src/wp15b_v12_figures'))
import render as f
NAMES=set(f.NAMES)|{'V.pt','C.pt','LAST.pt','COLD_CURVES.svg'}
RUN=f.FROZEN/f.RUNNAME
def dump(name,data):
    (HERE/name).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf8')
def table(name,rs):
    with (HERE/name).open('w',encoding='utf8',newline='') as p:
        w=csv.DictWriter(p,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def main():
    rel=f.FROZEN/'RELEASE_BINDING.json'
    assert f.sha(rel)==f.RELEASE
    binding=f.read(rel)
    for n,proc in binding['files'].items():
        assert f.sha(f.FROZEN/n)==proc,n
    with (f.FROZEN/'FIT_REGISTRY.csv').open(encoding='utf-8-sig') as k: registry=list(csv.DictReader(k))
    with (f.FROZEN/'TRAIN_SCALER_AUDIT.csv').open(encoding='utf-8-sig') as k:scales=list(csv.DictReader(k))[:3]
    assert len(registry)==10 and {p.name for p in RUN.iterdir() if p.is_dir()}=={r['fit_id'] for r in registry}
    assert all(x['source_rows']=='33024' for x in scales)
    sd=np.array([float(x['sd']) for x in scales]);mu=np.array([float(x['mean']) for x in scales])
    hashes=[];results=[]; errors={}
    reference=None
    common={}
    for r in registry:
        fid=r['fit_id'];d=RUN/fid
        try:
            rec=f.read(d/'COMPLETE.json');assert set(rec['outputs'])==NAMES
            for n in sorted(NAMES):
                p=d/n; actual=f.sha(p)
                hashes.append(dict(path=f'{fid}/{n}',bytes=p.stat().st_size,expected=rec['outputs'][n],sha256=actual,
                                  status='PASS' if actual==rec['outputs'][n] else 'FAIL'))
            assert all(x['status']=='PASS' for x in hashes[-7:])
            a,_,epochs,sel=f.load_fit(RUN,r['arm'],int(r['seed']))
            if reference is None:reference=a
            f.check_pair(a,reference)
            for slot in f.SLOTS:
                for dom in f.DOMS:
                    p=f'{slot}/{dom}/'
                    np.testing.assert_array_equal(a[p+'train_sd'],sd)
                    np.testing.assert_allclose(a[p+'normalized_raw']*sd+mu,a[p+'raw'],atol=1e-9,rtol=1e-12)
                    for k in ('nonnegative','night_projected'):
                        expected=a[p+'raw'].copy()
                        expected[:,:,1]=np.maximum(expected[:,:,1],0)
                        if k=='night_projected':expected[:,:,1][a[p+'night']]=0
                        np.testing.assert_array_equal(expected,a[p+k])
            assert all(x['updates']==1007 and all(np.isfinite(x[y]) for y in ('lr','loss','point','seconds','V_normalized_mse','C_normalized_mse')) for x in epochs)
            results.append(dict(fit_id=fid,status='PASS',epochs=len(epochs),committed_updates=sum(x['updates'] for x in epochs),
                v_epoch=sel['v_epoch'],c_epoch=sel['c_epoch'],epoch_seconds=sum(x['seconds'] for x in epochs)))
        except Exception as ex:
            errors[fid]=f'{type(ex).__name__}: {ex}'
            results.append(dict(fit_id=fid,status='PARTIAL',epochs='',committed_updates='',v_epoch='',c_epoch='',epoch_seconds=''))
    table('FIT_AUDIT.csv',results)
    if hashes:table('OUTPUT_SHA256_AUDIT.csv',hashes)
    dump('PRECHECK.json',dict(verified_launch_binding=f.RELEASE,development_dates=list(f.DAYS),fit_count=10,
          fits_passed=10-len(errors),errors=errors,sealed_test_payload_reads=0,actual_update_replay='not observable from committed epoch logs'))
    print('preflight:',10-len(errors),'of 10',flush=True)
    if errors:raise SystemExit(1)
if __name__=='__main__':main()

