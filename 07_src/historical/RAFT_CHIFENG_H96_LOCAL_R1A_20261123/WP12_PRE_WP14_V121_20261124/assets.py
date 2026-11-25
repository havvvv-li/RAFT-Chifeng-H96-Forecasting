"""Read only the pinned, independent development assets; never the yearly source."""
import csv
from datetime import date
from hashlib import sha256
import io
import json
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
RUNS=PROJECT.parent/'ECF_GITHUB_REPOSITORY/repository/runs'
PILOT=RUNS/'CHIFENG_H96_DAYAHEAD_PILOT_PRODUCTION_READY/data'
WP11=PROJECT/'WP11_RUN_20261123'
PRE=ROOT/'WP12_PRE'
L,H=720,96
N=263*H
ORDINARY_END=331*H
END=334*H
STEP=np.timedelta64(15,'m')
GRID=np.datetime64('2022-01-01T00:00','m')+np.arange(END)*STEP
DOMAINS={'Ordinary Val':(N,ORDINARY_END),'Cold-Val':(ORDINARY_END,END)}
FIELDS=('temperature','humidity','pressure','precipitation','ground_wind','direction_sin','direction_cos','diffuse_radiation')
UNITS=('degC','%','hPa','mm/h','m/s','1','1','W/m2')
PHYS='7dce433e2634cfb5a9c3a27fd71970f78f4c17cda83bd7cc720005dd44d3668c'
PINS={
    PILOT/'REAL_PV_PHYS_DEVELOPMENT.npz':PHYS,
    PILOT/'CHIFENG_TRAIN_ORDINARY_VAL_NATIVE.npz':'558b790a2bcd55ccc7151719022048b9a2f9c1f88ed1f4483d55f29b76b674fe',
    RUNS/'STAGED_VC_COLDVAL_E0_20261113/coldval_output/POINTWISE.csv':'70ca480fc465a7165a8a8b396e1a98f73beabfbd771cb3e09d662bca006f60c3',
}
def digest(path):
    h=sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):h.update(block)
    return h.hexdigest()

def pinned(path):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=PINS[path]:raise ValueError(f'Asset identity changed: {path.name}')
    return data

def csv_out(path,rows):
    if not rows:raise ValueError(f'No rows for {path.name}')
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=tuple(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def calendar(n=END):
    g=GRID[:n]
    days=g.astype('datetime64[D]')
    phase=np.arange(n)%96*2*np.pi/96
    year=(days-np.datetime64('2022-01-01')).astype(float)*2*np.pi/365
    weekdays=(days.astype(np.int64)+3)%7
    holidays=np.zeros(n,dtype=bool)
    holiday_ranges=[('01-01','01-03'),('01-31','02-06'),('04-03','04-05'),('04-30','05-04'),
                    ('06-03','06-05'),('09-10','09-12'),('10-01','10-07')]
    for first,last in holiday_ranges:
        holidays|=(days>=np.datetime64('2022-'+first))&(days<=np.datetime64('2022-'+last))
    makeups=np.isin(days,np.array(['2022-'+d for d in
        ['01-29','01-30','04-02','04-24','05-07','10-08','10-09']],dtype='datetime64[D]'))
    work=((weekdays<5)&~holidays)|makeups
    return np.column_stack((np.eye(7)[weekdays],holidays,work,np.sin(year),np.cos(year),np.sin(phase),np.cos(phase)))

def solar(grid,lat=42.19,lon=119.00833333333334):
    days=grid.astype('datetime64[D]')
    hour=(grid-days).astype('timedelta64[m]').astype(float)/60
    dy=(days-np.datetime64('2022-01-01')).astype(float)
    g=2*np.pi/365*(dy+(hour-12)/24)
    eq=229.18*(.000075+.001868*np.cos(g)-.032077*np.sin(g)-.014615*np.cos(2*g)-.040849*np.sin(2*g))
    dec=.006918-.399912*np.cos(g)+.070257*np.sin(g)-.006758*np.cos(2*g)+.000907*np.sin(2*g)-.002697*np.cos(3*g)+.00148*np.sin(3*g)
    h=np.deg2rad((60*hour+eq+4*lon-480)/4-180)
    p=np.deg2rad(lat)
    return np.rad2deg(np.arcsin(np.clip(np.sin(p)*np.sin(dec)+np.cos(p)*np.cos(dec)*np.cos(h),-1,1)))

def pv_candidate(phys,rawpv,alt):
    if phys.shape!=(len(rawpv),3) or np.shape(alt)!=np.shape(rawpv):raise ValueError('PV axes differ')
    v=phys.copy()
    v[:,1]=np.where(alt<=0,0,np.maximum(rawpv,0))
    return v

def load_assets():
    p,n,c=PINS.keys()
    with np.load(io.BytesIO(pinned(p)),allow_pickle=False) as z:
        index=z['time']
        full=z['values']
        mask=z['mask']
        alt=z['alt']
    assert np.array_equal(index,GRID) and full.shape==(END,17)
    assert np.isfinite(full).all() and np.isfinite(alt).all()
    assert np.array_equal(mask,alt<=-3) and np.all(full[mask,1]==0)
    with np.load(io.BytesIO(pinned(n)),allow_pickle=False) as z:
        assert np.array_equal(z['power_times'].astype('datetime64[m]').ravel(),GRID[:ORDINARY_END])
        assert np.array_equal(z['weather_times'].astype('datetime64[m]').ravel(),GRID[:ORDINARY_END:4])
        assert np.array_equal(z['split'],np.repeat(['Train','Validation'],[263,68]))
        raw=z['power_15min'].reshape(-1,3)
        np.testing.assert_allclose(z['weather_hourly'].reshape(-1,8),full[:ORDINARY_END:4,3:11],rtol=1e-10,atol=1e-10)
    native=list(csv.DictReader(io.StringIO(pinned(c).decode('utf-8-sig'))))
    cohort=[r for r in native if r['arm']=='A_LongReal' and r['prediction_seed']=='42' and r['view']=='Raw']
    assert np.array_equal(np.asarray([r['target_time'] for r in cohort],dtype='datetime64[m]'),GRID[ORDINARY_END:])
    cold=np.array([[float(r[k]) for k in ('true_wind','true_pv','true_load')] for r in cohort])
    raw=np.concatenate((raw,cold))
    v1=full[:,:3].copy()
    expected=raw.copy()
    expected[mask,1]=0
    np.testing.assert_allclose(v1,expected,rtol=1e-11,atol=1e-9)
    weather=full[:,3:11].copy()
    assert np.all(weather.reshape(-1,4,8)==weather[::4,None,:])
    np.testing.assert_allclose(np.linalg.norm(weather[:,5:7],axis=1),1,atol=1e-10)
    return v1,raw,mask,alt,weather

def audit():
    v1,raw,mask,alt,weather=load_assets()
    proxy=solar(GRID)
    corners=[(42.19,119.00833333333334),*((a,b) for a in (41+17/60+10/3600,45+24/60+15/3600)
                for b in (116+21/60+7/3600,120+58/60+52/3600))]
    guard=np.maximum.reduce([solar(GRID+np.timedelta64(dt,'m'),a,b) for a,b in corners for dt in (-15,0,15)])
    np.testing.assert_allclose(alt,guard,atol=1e-10,rtol=0)
    v2=pv_candidate(v1,raw[:,1],proxy)
    assert np.array_equal(v1[:,[0,2]],v2[:,[0,2]])
    assert np.array_equal(v2[(proxy>0)&(raw[:,1]>0),1],raw[(proxy>0)&(raw[:,1]>0),1])
    asset=PRE/'PHYS_V2_PROVISIONAL_DEVELOPMENT.npz'
    np.savez_compressed(asset,time=GRID,power=v2,solar_proxy_deg=proxy,night=proxy<=0)
    csv_out(PRE/'PHYS_V2_DATA_MANIFEST.csv',[dict(file=asset.name,sha256=digest(asset),
        source_phys_v1_sha256=PHYS,source_native_shas=';'.join(tuple(PINS.values())[1:]),
        start=str(GRID[0]),end=str(GRID[-1]),rows=END,status='PROVISIONAL_SENSITIVITY_ONLY')])
    partition=np.repeat(['Train','Ordinary Val','Cold-Val'],[N,ORDINARY_END-N,END-ORDINARY_END])
    csv_out(PRE/'PV_PHYS_V1_V2_POINTWISE_DIFF.csv',[dict(time_beijing=str(t),split=s,phys_v1=x,phys_v2=y,
        delta=y-x,night_v1=int(old),night_proxy_v2=int(new)) for t,s,x,y,old,new in
        zip(GRID,partition,v1[:,1],v2[:,1],mask,proxy<=0)])
    solar_rows=[]
    neg=[]
    for name in ('Train',*DOMAINS):
        sel=partition==name
        pv=raw[sel,1]; sun=proxy[sel]; old=mask[sel]
        dn=(sun>0)&(pv<0)
        idx=np.flatnonzero(dn)
        chunks=np.split(idx,np.flatnonzero(np.diff(idx)>1)+1) if len(idx) else []
        solar_rows.append(dict(split=name,n=len(pv),old_night=int(old.sum()),proxy_night_0=int((sun<=0).sum()),
             mask_mismatch=int((old!=(sun<=0)).sum()),max_reconstructed_guard_error=float(abs(guard[sel]-alt[sel]).max()),
             proxy_min=float(sun.min()),proxy_p05=float(np.quantile(sun,.05)),proxy_median=float(np.median(sun)),
             proxy_p95=float(np.quantile(sun,.95)),proxy_max=float(sun.max()),
             guard_min=float(alt[sel].min()),guard_max=float(alt[sel].max()),
             phys_changes=int((v1[sel,1]!=v2[sel,1]).sum()),max_phys_delta=float(abs(v1[sel,1]-v2[sel,1]).max())))
        neg.append(dict(split=name,n=len(pv),neg=int((pv<0).sum()),zero=int((pv==0).sum()),positive=int((pv>0).sum()),
            raw_min=float(pv.min()),raw_max=float(pv.max()),daytime_points=int((sun>0).sum()),daytime_negative=len(idx),
            daytime_negative_fraction=len(idx)/int((sun>0).sum()),negative_daytime_min=float(pv[dn].min()) if len(idx) else '',
            negative_daytime_abs_p95=float(np.quantile(-pv[dn],.95)) if len(idx) else '',
            negative_daytime_alt_min=float(sun[dn].min()) if len(idx) else '',
            negative_daytime_alt_max=float(sun[dn].max()) if len(idx) else '',
            daytime_negative_runs=len(chunks),max_run_points=max(map(len,chunks),default=0)))
    csv_out(PRE/'PV_SOLAR_ALTITUDE_AUDIT.csv',solar_rows)
    csv_out(PRE/'PV_NEGATIVE_VALUE_AUDIT.csv',neg)
    csv_out(PRE/'WEATHER_DEVELOPMENT_ONLY_MANIFEST.csv',[dict(path=str(p),sha256=h,
        start=str(GRID[ORDINARY_END] if i==2 else GRID[0]),
        end=str(GRID[ORDINARY_END-1] if i==1 else GRID[-1]),role=r) for i,((p,h),r) in
        enumerate(zip(PINS.items(),['Phys and recorded hourly weather on 15min index','native overlap replay','Cold raw power audit']))])
    csv_out(PRE/'WEATHER_FIELD_TIME_AUDIT.csv',[dict(field_name=f,unit=u,source='pinned Phys columns 3:11; Native overlap verified',
        native_frequency='60min; repeated to 15min',timestamp_semantics='hour label HH:00 repeated forward; source ingestion delay unverified',
        timezone='Asia/Shanghai',coverage_start=str(GRID[0]),coverage_end=str(GRID[-1]),
        missing_count=int((~np.isfinite(weather[:,j])).sum()),duplicate_count=0,
        available_from='recorded hour by historical offline convention; vendor receipt unknown',
        usable_as_history='offline only',usable_as_future_oracle=True,usable_as_historical_candidate_future=True,
        nwp_issue_time_available=False,nwp_lead_time_available=False,nwp_valid_time_available=False,
        hourly_min=float(weather[::4,j].min()),hourly_max=float(weather[::4,j].max())) for j,(f,u) in enumerate(zip(FIELDS,UNITS))])
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(3,1,figsize=(10,7),layout='constrained')
    for ax,name in zip(axes,('Train',*DOMAINS)):
        days=np.unique(np.flatnonzero(partition==name)//H)
        changed=(v1[:,1]!=v2[:,1]).reshape(-1,H).sum(1)
        d=int(days[np.argmax(changed[days])])
        ix=slice(d*H,(d+1)*H)
        for p,tag in [(raw,'Raw'),(v1,'Phys-v1'),(v2,'Phys-v2 candidate')]:
            ax.plot(np.arange(H)/4,p[ix,1],label=tag,linewidth=1.0)
        ax.set_title(f'{name} / {str(GRID[d*H])[:10]} (most changed points)')
        ax.set_ylabel('native power')
    axes[0].legend()
    axes[-1].set_xlabel('Local hour')
    fig.savefig(PRE/'PV_PHYS_V1_V2_EXAMPLES.png',dpi=140)
    plt.close(fig)

if __name__=='__main__':audit()

