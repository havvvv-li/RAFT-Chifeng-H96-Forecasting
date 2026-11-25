"""Nonnegative PV sensitivity audit. Solar input is explicit; no production freeze is made."""
import io
import numpy as np
import core
from assets import csv_out,write

def transform(values,alt,threshold=-6.):
    values=np.asarray(values)
    alt=np.asarray(alt)
    if values.ndim!=2 or values.shape[1]<3 or alt.shape!=(len(values),):
        raise ValueError('Solar coordinates/time axis do not align')
    if not np.isfinite(alt).all() or not np.isfinite(values).all():
        raise ValueError('Nonfinite source')
    night=alt<=threshold
    y=values.copy()
    y[:,1]=np.where(night,0,np.maximum(values[:,1],0))
    return y,night

def main():
    r=core.HERE
    base=core.PARENT_V11/'PHYS_V1_1_PVDAY0_DEVELOPMENT.npz'
    base_id='11cc2bbac0ae86f027a9734f2f32896d395a86dfcee3a4c0d2898f580b159de7'
    phys=core.PILOT/'REAL_PV_PHYS_DEVELOPMENT.npz'
    assert core.digest(base)==base_id and core.digest(phys)==core.PHYS
    with np.load(base,allow_pickle=False) as z,np.load(phys,allow_pickle=False) as parent:
        time,values,old_night,guard=z['time'],z['values'],z['mask'],z['alt']
        assert np.array_equal(time,core.GRID) and np.array_equal(time,parent['time'])
        assert np.array_equal(guard,parent['alt']) and np.array_equal(old_night,parent['mask'])
        assert np.array_equal(old_night,guard<=-3) and not values[old_night,1].any()
        assert np.array_equal(values[:,[0,*range(2,17)]],parent['values'][:,[0,*range(2,17)]])
    central=core.solar(time)
    v2=core.PRE/'WP12_PRE/PHYS_V2_PROVISIONAL_DEVELOPMENT.npz'
    assert core.digest(v2)=='7ca0459e671142dc0e3e8a91684feebd20acd823b4ecbe75dc019d26dc691671'
    with np.load(v2,allow_pickle=False) as z:
        assert np.array_equal(z['time'],time)
        np.testing.assert_allclose(z['solar_proxy_deg'],central,rtol=0,atol=1e-10)
    corners=[(42.19,119.00833333333334),*((a,b) for a in (41+17/60+10/3600,45+24/60+15/3600)
             for b in (116+21/60+7/3600,120+58/60+52/3600))]
    replay=np.maximum.reduce([core.solar(time+np.timedelta64(dt,'m'),a,b)
                              for a,b in corners for dt in (-15,0,15)])
    np.testing.assert_allclose(replay,guard,atol=1e-10,rtol=0)
    out,night=transform(values,central)
    alt_out,alt_night=transform(values,guard)
    assert np.all(out[:,1]>=0) and np.all(out[:,1][night]==0)
    twilight=(central>-6)&(central<=0)&(values[:,1]>0)
    assert np.array_equal(out[twilight,1],values[twilight,1])
    assert np.array_equal(out[:,[0,*range(2,17)]],values[:,[0,*range(2,17)]])
    f=r/'PVNONNEG_CENTRAL_PROXY_MINUS6_CANDIDATE_ONLY.npz'
    if f.exists():raise FileExistsError(f)
    np.savez_compressed(f,time=time,values=out,candidate_night=night,central_altitude_deg=central,
        target_status='CANDIDATE_ONLY_NOT_FROZEN',timezone='Asia/Shanghai')
    starts=np.arange(len(time))
    split=np.select([starts<core.N,starts<core.ORDINARY_END],['Train','Ordinary Val'],default='Cold-Val')
    changes=out[:,1]!=values[:,1]
    # Guard is a separate sensitivity calculation, never used to create the central asset.
    csv_out(r/'PV_CANDIDATE_POINTWISE_DIFF.csv',[dict(time_beijing=str(t),split=s,pv_parent=float(v),
        central_deg=float(c),historical_guard_deg=float(g),historical_night=bool(o),central_night=bool(n),
        guard_sensitivity_night=bool(gn),central_candidate=float(cv),guard_sensitivity_candidate=float(gv),
        delta_central=float(cv-v),delta_guard_sensitivity=float(gv-v))
        for t,s,v,c,g,o,n,gn,cv,gv in zip(time,split,values[:,1],central,guard,old_night,night,alt_night,out[:,1],alt_out[:,1])])
    rows=[]
    for name in ('Train','Ordinary Val','Cold-Val'):
        a=split==name
        pv=values[:,1]
        rows.append(dict(split=name,rows=int(a.sum()),parent_negative=int((a&(pv<0)).sum()),
            central_night=int((a&night).sum()),central_positive_night_zeroed=int((a&night&(pv>0)).sum()),
            central_twilight_positive_preserved=int((a&twilight).sum()),central_changed=int((a&changes).sum()),
            guard_night_sensitivity=int((a&alt_night).sum()),
            guard_positive_night_zeroed_sensitivity=int((a&alt_night&(pv>0)).sum()),
            night_mask_disagreement=int((a&(night!=alt_night)).sum()),
            candidate_output_disagreement=int((a&(out[:,1]!=alt_out[:,1])).sum()),
            candidate_negative=int((a&(out[:,1]<0)).sum())))
    csv_out(r/'PV_CANDIDATE_PARTITION_AUDIT.csv',rows)
    records=[]
    for t in range(core.N,core.END,core.H):
        d=lambda a:core.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
        records.append(dict(split=split[t],date=str(time[t])[:10],parent_query_sha256=d(values[t-core.L:t,:3]),
            candidate_query_sha256=d(out[t-core.L:t,:3]),parent_truth_sha256=d(values[t:t+core.H,:3]),
            candidate_truth_sha256=d(out[t:t+core.H,:3])))
    csv_out(r/'PV_CANDIDATE_QUERY_DIFF.csv',records)
    train=[values[:core.N,:3],out[:core.N,:3]]
    csv_out(r/'PV_CANDIDATE_TRAIN_SCALER_SENSITIVITY.csv',
        [dict(target=k,parent_mean=float(train[0][:,i].mean()),candidate_mean=float(train[1][:,i].mean()),
          parent_sd=float(train[0][:,i].std()),candidate_sd=float(train[1][:,i].std()))
          for i,k in enumerate(core.TARGETS)])
    write(r/'PV_CANDIDATE_MANIFEST.json',dict(status='CANDIDATE_ONLY',filename=f.name,sha256=core.digest(f),
        parent_sha256=base_id,phys_v1_sha256=core.PHYS,phys_v2_provisional_sha256=core.digest(v2),
        clock='Asia/Shanghai UTC+08:00',coordinate=[42.19,119.00833333333334],coordinate_role='Hongshan city proxy, not PV plant',
        threshold_deg=-6,central_replay_verified=True,guard_replay_max_abs=float(abs(replay-guard).max())))
    write(r/'PHYS_TARGET_FREEZE.json',dict(version='Phys-v1.1-PVnonneg',status='BLOCKED',
        reason='PV plant coordinates and spatial measurement representation were not certified',
        candidate_sha256=core.digest(f)))
    print(rows,flush=True)

if __name__=='__main__':main()

