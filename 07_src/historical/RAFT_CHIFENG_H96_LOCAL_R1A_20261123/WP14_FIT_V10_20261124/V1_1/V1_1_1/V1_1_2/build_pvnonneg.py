"""PVday0 target conversion. Solar geometry is used only to label audit rows."""
import numpy as np
import core
from multiscale import train_scale
from assets import csv_out,write

def arr_sha(x):return core.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()

def main():
    r=core.HERE
    p=core.PARENT_V11/'PHYS_V1_1_PVDAY0_DEVELOPMENT.npz'
    oldsha=core.digest(p)
    assert oldsha=='11cc2bbac0ae86f027a9734f2f32896d395a86dfcee3a4c0d2898f580b159de7'
    with np.load(p,allow_pickle=False) as z:
        source={k:z[k] for k in z.files}
    time,mask,base=source['time'],source['mask'],source['values']
    assert np.array_equal(time,core.GRID) and np.array_equal(mask,source['alt']<=-3)
    assert np.isfinite(base).all() and (base[mask,1]==0).all()
    update=base[:,1]<0
    out=base.copy()
    out[update,1]=0
    assert update.sum()==140 and (out[:,1]>=0).all()
    assert np.array_equal(base[:,[0,*range(2,17)]],out[:,[0,*range(2,17)]])
    assert np.array_equal(base[~update],out[~update]) and np.array_equal(base[mask],out[mask])
    asset=r/'PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz'
    if asset.exists():raise FileExistsError(asset)
    np.savez_compressed(asset,**{**source,'values':out})
    with np.load(asset,allow_pickle=False) as z:
        for k,x in source.items():assert np.array_equal(z[k],out if k=='values' else x)
    assert core.digest(p)==oldsha
    i=np.arange(len(time))
    splits=np.select([i<core.N,i<core.ORDINARY_END],['Train','Ordinary Val'],default='Cold-Val')
    central=core.solar(time)
    edge=np.flatnonzero(np.diff(central>0))+1
    left=np.clip(np.searchsorted(edge,i)-1,0,len(edge)-1)
    right=np.clip(left+1,0,len(edge)-1)
    nearest=np.where(abs(i-edge[left])<=abs(i-edge[right]),edge[left],edge[right])
    pv=base[:,1]
    y=out[:,1]
    report=[dict(time=str(time[j]),split=splits[j],raw_index=int(j),pv_old=float(pv[j]),pv_new=0,
                 pv_delta=float(-pv[j]),guard_night=bool(mask[j]),proxy_deg=float(central[j]),
                 nearest_proxy_zero_crossing=str(time[nearest[j]]),offset_minutes=int(j-nearest[j])*15)
            for j in np.flatnonzero(update)]
    csv_out(r/'PV_POINTWISE_140_CHANGES.csv',report)
    affected=np.flatnonzero(np.diff(y)!=np.diff(pv))+1
    ramp=[]
    for j in affected:
        near=abs(j-nearest[j])<=4
        d0=float(pv[j]-pv[j-1])
        d1=float(y[j]-y[j-1])
        ramp.append(dict(previous=str(time[j-1]),current=str(time[j]),split=splits[j],
             near_proxy_sunrise_or_sunset=bool(near),proxy_event='sunrise' if central[nearest[j]]>0 else 'sunset',
             minutes_from_proxy_crossing=int(j-nearest[j])*15,ramp_before=d0,ramp_after=d1,
             signed_ramp_change=d1-d0,absolute_ramp_change=abs(d1)-abs(d0)))
    csv_out(r/'PV_LOCAL_RAMP_DIFF.csv',ramp)
    summary=[]
    for d in ('Train','Ordinary Val','Cold-Val'):
        s=splits==d
        rows=[row for row in ramp if row['split']==d]
        near=[row for row in rows if row['near_proxy_sunrise_or_sunset']]
        summary.append(dict(split=d,rows=int(s.sum()),changed=int((update&s).sum()),positive_preserved=int(((pv>0)&s).sum()),
            night_mask_slots=int((mask&s).sum()),night_mask_changes=0,positive_removed=0,negative_remaining=0,
            changed_ramp_pairs=len(rows),changed_ramp_pairs_within_1h_proxy_crossing=len(near),
            max_abs_near_crossing_change=max((abs(row['signed_ramp_change']) for row in near),default=0)))
    assert [r0['changed'] for r0 in summary]==[11,129,0]
    csv_out(r/'PV_PARTITION_AUDIT.csv',summary)
    q=[]
    for t in range(core.N,core.END,core.H):
        q.append(dict(date=str(time[t])[:10],split=splits[t],raw_start=t-core.L,origin=str(time[t-1]),
             old_history_sha256=arr_sha(base[t-core.L:t,:3]),history_sha256=arr_sha(out[t-core.L:t,:3]),
             old_target_sha256=arr_sha(base[t:t+core.H,:3]),target_sha256=arr_sha(out[t:t+core.H,:3])))
    csv_out(r/'DEVELOPMENT_QUERY_HASHES.csv',q)
    m,s=train_scale(out[:core.N,:3])
    old_m,old_s=train_scale(base[:core.N,:3])
    csv_out(r/'TRAIN_SCALER_AUDIT.csv',[dict(target=k,mean=float(m[j]),sd=float(s[j]),
          old_mean=float(old_m[j]),old_sd=float(old_s[j]),rows=core.N) for j,k in enumerate(core.TARGETS)])
    write(r/'PHYS_TARGET_FREEZE.json',dict(status='FROZEN',version='Phys-v1.1-PVnonneg',sha256=core.digest(asset),
          parent_sha256=oldsha,policy='clip strictly negative parent PV only; no new solar mask',
          changed=[11,129,0],night_mask_sha256=arr_sha(mask),queries_sha256=core.digest(r/'DEVELOPMENT_QUERY_HASHES.csv'),
          train_rows=core.N,train_power_sha256=arr_sha(out[:core.N,:3])))
    print(summary)
if __name__=='__main__':main()

