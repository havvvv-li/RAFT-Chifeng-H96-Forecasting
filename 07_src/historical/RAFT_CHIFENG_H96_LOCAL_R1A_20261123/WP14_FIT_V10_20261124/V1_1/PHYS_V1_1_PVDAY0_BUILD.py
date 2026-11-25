"""Derive only from the pinned 334-day development Phys-v1."""
import io
import numpy as np
import core
from assets import csv_out,write

def main():
    root=core.HERE
    parent=core.PILOT/'REAL_PV_PHYS_DEVELOPMENT.npz'
    old=parent.read_bytes()
    assert core.sha256(old).hexdigest()==core.PHYS
    with np.load(io.BytesIO(old),allow_pickle=False) as z:
        original={k:z[k] for k in ('time','values','mask','alt','mean','scale')}
    grid=original['time']
    base=original['values']
    night=original['mask']
    assert np.array_equal(grid,core.GRID)
    assert np.array_equal(night,original['alt']<=-3) and np.all(base[night,1]==0)
    solar=core.solar(grid)
    changed=(solar>0)&(base[:,1]<0)
    counts=[int(changed[a:b].sum()) for a,b in [(0,core.N),(core.N,core.ORDINARY_END),(core.ORDINARY_END,core.END)]]
    assert counts==[0,9,0],counts
    values=base.copy()
    values[changed,1]=0
    assert np.array_equal(values[np.arange(len(grid))>=core.ORDINARY_END-core.L],base[core.ORDINARY_END-core.L:])
    assert np.array_equal(values[:core.N],base[:core.N])
    assert np.array_equal(values[:,[0,*range(2,17)]],base[:,[0,*range(2,17)]])
    assert np.array_equal(values[~changed],base[~changed])
    assert np.array_equal(values[night],base[night])
    v2=core.PRE/'WP12_PRE/PHYS_V2_PROVISIONAL_DEVELOPMENT.npz'
    parent_v2=core.digest(v2)
    record=__import__('csv').DictReader((core.PRE/'WP12_PRE/PHYS_V2_DATA_MANIFEST.csv').open(encoding='utf-8-sig'))
    assert next(record)['sha256']==parent_v2
    output=root/'PHYS_V1_1_PVDAY0_DEVELOPMENT.npz'
    if output.exists():raise FileExistsError(output)
    np.savez_compressed(output,**{**original,'values':values})
    hashes=[]
    for target in range(core.N,core.END,96):
        first=target-core.L
        src=base[first:target,:3]
        dst=values[first:target,:3]
        hasharr=lambda a:core.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
        hashes.append(dict(domain='Ordinary Val' if target<core.ORDINARY_END else 'Cold-Val',date=str(grid[target])[:10],
             origin=str(grid[target-1]),old_query=hasharr(src),new_query=hasharr(dst),
             old_target=hasharr(base[target:target+96,:3]),new_target=hasharr(values[target:target+96,:3])))
    assert all(r['old_query']==r['new_query'] and r['old_target']==r['new_target'] for r in hashes[-3:])
    csv_out(root/'DEVELOPMENT_QUERY_HASHES.csv',hashes)
    csv_out(root/'PHYS_V1_1_PVDAY0_POINTWISE_DIFF.csv',[dict(timestamp=str(t),split=s,central_solar_altitude=float(a),
       original_pv=float(v),derived_pv=float(w),delta=float(w-v),night_guard=bool(n)) for i,(t,a,v,w,n) in
       enumerate(zip(grid,solar,base[:,1],values[:,1],night)) for s in
       ['Train' if i<core.N else ('Ordinary Val' if i<core.ORDINARY_END else 'Cold-Val')]])
    identity=dict(version='Phys-v1.1-PVday0',sha256=core.digest(output),parent_phys_v1_sha256=core.PHYS,
        preserved_provisional_v2_sha256=parent_v2,point_changes=counts,query_manifest_sha256=core.digest(root/'DEVELOPMENT_QUERY_HASHES.csv'))
    csv_out(root/'PHYS_V1_1_PVDAY0_MANIFEST.csv',[dict(asset=output.name,**identity)])
    write(root/'PHYS_VERSION_BINDING.json',identity)
    print(identity)
if __name__=='__main__':main()

