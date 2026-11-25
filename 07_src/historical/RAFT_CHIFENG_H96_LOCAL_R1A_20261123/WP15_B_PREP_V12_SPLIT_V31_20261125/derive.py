"""Decode only the V3.1 authorized workbook prefix and preserve the frozen Phys prefix."""
import csv
import json
import sys
import struct
from hashlib import sha256
from datetime import date,datetime,time,timedelta
from itertools import islice
from pathlib import Path
import numpy as np
from openpyxl import load_workbook

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
SRC=HERE/'SOURCE_SPLIT_V3_1'
OLD=ROOT/'WP14_FIT_V10_20261124/V1_1/V1_1_1/V1_1_2'
N=33024
END=33888
L,H=720,96
NPZ='PHYS_V31_DEVELOPMENT.npz'
GRID=np.datetime64('2022-01-01','m')+np.arange(END)*np.timedelta64(15,'m')
sys.path.insert(0,str(ROOT/'WP12_PRE_WP14_V121_20261124'))
from assets import solar,calendar

def digest(p):return sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def dump(name,records):
    with (HERE/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
def verify_manifest(p):
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        if not line.strip():continue
        h,n=line.split('  ',1)
        if digest(p.parent/n)!=h:raise ValueError(f'Manifest mismatch: {n}')

def split():
    r=rows(SRC/'COMMON_SPLIT_MANIFEST.csv')
    assert len(r)==365 and [x['date'] for x in r]==[(date(2022,1,1)+timedelta(days=i)).isoformat() for i in range(365)]
    assert [x['partition'] for x in r]==['TRAIN']*344+['CONTEXT_ONLY']*2+['VAL']*7+['FINAL_TEST']*12
    assert [x['date'] for x in r if x['cold_group']=='Cold-Val']==[f'2022-12-{i}' for i in range(13,18)]
    return r

def cal(grid):
    days=grid.astype('datetime64[D]')
    phase=np.arange(len(grid))%96*2*np.pi/96
    year=(days-np.datetime64('2022-01-01')).astype(float)*2*np.pi/365
    weekdays=(days.astype(np.int64)+3)%7
    holidays=np.zeros(len(grid),dtype=bool)
    for a,b in [('01-01','01-03'),('01-31','02-06'),('04-03','04-05'),('04-30','05-04'),
                ('06-03','06-05'),('09-10','09-12'),('10-01','10-07')]:
        holidays|=(days>=np.datetime64('2022-'+a))&(days<=np.datetime64('2022-'+b))
    makeup=np.isin(days,np.array(['2022-'+d for d in ['01-29','01-30','04-02','04-24','05-07','10-08','10-09']],dtype='datetime64[D]'))
    work=((weekdays<5)&~holidays)|makeup
    return np.column_stack((np.eye(7)[weekdays],holidays,work,np.sin(year),np.cos(year),np.sin(phase),np.cos(phase)))

def derive():
    verify_manifest(HERE/'PACKAGE_SHA256.txt')
    verify_manifest(SRC/'SHA256_MANIFEST.txt')
    r=split()
    cfg=json.loads((SRC/'INPUT_EVIDENCE.json').read_text(encoding='utf-8-sig'))
    dig={k:sha256() for k in ('TRAIN','CONTEXT_ONLY','VAL')}
    v=np.empty((END,10))
    path=Path(cfg['workbook_path'])
    book=load_workbook(path,read_only=True,data_only=True)
    try:
        ix=[0,1,*range(10,20)]
        stream=islice(book[cfg['sheet']].iter_rows(min_row=1,max_row=END+1,max_col=20,values_only=True),END+1)
        header=next(stream)
        assert [header[k] for k in ix]==cfg['selected_fields']
        count=0
        for i,row in enumerate(stream):
            a,b=row[0],row[1]
            d=a.date() if isinstance(a,datetime) else (datetime.strptime(str(a),"%Y%m%d").date() if len(str(a))==8 else date.fromisoformat(str(a)))
            t=b if isinstance(b,time) else time.fromisoformat(str(b))
            stamp=datetime.combine(d,t)
            assert np.datetime64(stamp)==GRID[i]
            val=tuple(row[k] for k in ix[2:])
            assert all(isinstance(x,(int,float)) and np.isfinite(x) for x in val)
            v[i]=val
            dig[r[i//96]['partition']].update(stamp.isoformat().encode('ascii')+struct.pack('<10d',*val))
            count+=1
        assert count==END
    finally:
        book.close()
    actual={k:v.hexdigest() for k,v in dig.items()}
    assert actual=={d['role']:d['selected_prefix_sha256'] for d in cfg['checks']}
    w=v[:,:7].copy()
    assert (w.reshape(-1,4,7)==w[::4,None,:]).all()
    w=np.column_stack((w[:,:5],np.sin(np.deg2rad(w[:,5])),np.cos(np.deg2rad(w[:,5])),w[:,6]))
    corners=[(42.19,119.00833333333334),*((a,b) for a in (41+17/60+10/3600,45+24/60+15/3600)
                for b in (116+21/60+7/3600,120+58/60+52/3600))]
    alt=np.maximum.reduce([solar(GRID+np.timedelta64(dt,'m'),a,b) for a,b in corners for dt in (-15,0,15)])
    night=alt<=-3
    day=solar(GRID)>0
    power=v[:,7:].copy()
    raw=power[:,1].copy()
    power[:,1]=np.where(night,0,np.maximum(0,raw))
    oldpath=OLD/'PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz'
    expected=json.loads((OLD/'PHYS_TARGET_FREEZE.json').read_text(encoding='utf8'))['sha256']
    assert digest(oldpath)==expected
    k=32064
    c=cal(GRID)
    np.testing.assert_array_equal(c[:k],calendar(k))
    # Source spreadsheet and the previous independently serialized numbers can differ in decimal rounding.
    with np.load(oldpath,allow_pickle=False) as old:
        np.testing.assert_array_equal(GRID[:k],old['time'])
        np.testing.assert_array_equal(night[:k],old['mask'])
        np.testing.assert_allclose(alt[:k],old['alt'],atol=1e-10,rtol=0)
        prev=old['values']
        pdelta=np.abs(power[:k]-prev[:,:3]).max(0)
        wdelta=np.abs(w[:k]-prev[:,3:11]).max(0)
        np.testing.assert_allclose(power[:k],prev[:,:3],atol=1e-8,rtol=1e-10)
        np.testing.assert_allclose(w[:k],prev[:,3:11],atol=1e-8,rtol=1e-10)
        power[:k]=prev[:,:3];w[:k]=prev[:,3:11];alt[:k]=old['alt']
    with (HERE/NPZ).open('xb') as f:
        np.savez_compressed(f,time=GRID,power=power,weather=w,calendar=c,night=night,alt=alt,day=day)
    idx=np.arange(k,END)
    edge=np.flatnonzero(night[1:]!=night[:-1])+1
    out=[]
    for i in idx:
        out.append(dict(time=str(GRID[i]),partition=r[i//96]['partition'],pre=raw[i],post=power[i,1],
            night=bool(night[i]),day=bool(day[i]),guard=float(alt[i]),delta=power[i,1]-raw[i],
            raw_ramp=raw[i]-raw[i-1],target_ramp=power[i,1]-power[i-1,1],
            within_hour_of_night_transition=bool(np.min(np.abs(edge-i))<=4)))
    dump('PV_EXTENSION_AUDIT.csv',out)
    stats=[]
    for key in dig:
        z=np.array([x['partition']==key for x in r[:353]]).repeat(96)
        ext=z&(np.arange(END)>=k)
        stats.append(dict(role=key,extension_points=int(ext.sum()),strict_night=int((ext&night).sum()),
            positive_night_zero=int((ext&night&(raw>0)).sum()),negative_non_night_zero=int((ext&~night&(raw<0)).sum()),
            nonnight_positive_preserved=int((ext&~night&(raw>0)).sum())))
    dump('PV_EXTENSION_PARTITIONS.csv',stats)
    info=dict(source=str(path),sheet=cfg['sheet'],rows=END,last=str(GRID[-1]),old_asset_sha=expected,partitions=actual,
              development_sha=digest(HERE/NPZ),old_power_max_abs=pdelta.tolist(),old_weather_max_abs=wdelta.tolist(),
              power_weather_tolerance={'atol':1e-8,'rtol':1e-10},final_test_decoded_rows=0)
    (HERE/'DEVELOPMENT_ASSET_MANIFEST.json').write_text(json.dumps(info,indent=2),encoding='utf8')
    print(json.dumps(info,ensure_ascii=False),flush=True)
if __name__=='__main__':derive()
