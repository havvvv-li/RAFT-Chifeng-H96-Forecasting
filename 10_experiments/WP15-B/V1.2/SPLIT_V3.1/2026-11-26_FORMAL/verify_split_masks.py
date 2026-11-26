"""Check frozen time geometry and development masks without loading source power or weather."""
from preflight import f,RUN,HERE,dump
import csv,numpy as np

def main():
    dev=next(n for n in f.read(f.FROZEN/'RELEASE_BINDING.json')['files'] if n.endswith('.npz'))
    with np.load(f.FROZEN/dev,allow_pickle=False) as z:
        t=z['time']; masks={k:z[k] for k in ('day','night')}
    assert len(t)==33888 and str(t[-1])=='2022-12-19T23:45'
    assert np.all(np.diff(t)==np.timedelta64(15,'m'))
    with (f.FROZEN/'WINDOW_INDEX_AUDIT.csv').open(encoding='utf-8-sig') as fp:
        rows=list(csv.DictReader(fp))
    train=[r for r in rows if r['role']=='Train']
    assert [int(r['raw_start']) for r in train]==list(range(32209))
    assert train[-1]['target_end']=='2022-12-10T23:45'
    assert set(int(r['phase']) for r in train)==set(range(96))
    assert sum(r['phase']=='95' for r in train)==336
    for domain,s in f.DOMS.items():
        assert [r['target_start'][:10] for r in rows if r['role']==domain]==list(f.DAYS[s])
    idx=np.arange(33216,33888).reshape(7,96)
    assert np.array_equal(t[idx[:,0]].astype('datetime64[D]').astype(str),f.DAYS)
    for arm in f.ARMS:
        for s in f.SEEDS:
            with np.load(RUN/f.fit_id(arm,s)/f.NAMES[0],allow_pickle=False) as z:
                for slot in f.SLOTS:
                    for domain,sl in f.DOMS.items():
                        for mask,v in masks.items():
                            np.testing.assert_array_equal(z[f'{slot}/{domain}/{mask}'],v[idx][sl])
    dump('SPLIT_AND_MASK_AUDIT.json',dict(data_asset_alias='pinned development NPZ from release',rows=len(t),
      partition_days=dict(Train=344,Context=2,Val=7,Cold_Val=5,Val_Aux=2),train_windows=len(train),phases=96,phase95=336,
      prediction_mask_arrays_verified=120,development_power_or_weather_arrays_decoded=0,test_payload_reads=0))
    print('PASS frozen Train timeline and 120 saved day/night mask arrays')
if __name__=='__main__':main()

