"""One shared atomic retrieval cache, keyed by raw starts and dataset/code identity."""
import json,os,msvcrt
from uuid import uuid4
from pathlib import Path

import numpy as np

from core import HERE,ROOT,PHYS,N,ORDINARY_END,END,L,H,K,PERIODS,digest
from multiscale import MultiScale

def query_indices(domain,train_rows=N):
    bounds={'Train':(L,train_rows,1),'Ordinary Val':(train_rows,ORDINARY_END,96),
            'Cold-Val':(ORDINARY_END,END,96)}
    if domain not in bounds:raise PermissionError('Only development partitions')
    first,stop,stride=bounds[domain]
    if domain=='Train':stop-=H-1
    return np.arange(first,stop,stride,dtype=np.int64)-L

def pack_windows(data,ids):
    history=ids[:,None]+np.arange(L)
    future=ids[:,None]+L+np.arange(H)
    return data.power[history],data.weather[history],data.weather[future],data.cal[future]

def binding():
    return dict(target=json.loads((HERE/'PHYS_TARGET_FREEZE.json').read_text(encoding='utf-8')),
                dependencies=json.loads((HERE/'DEPENDENCY_FINGERPRINTS.json').read_text(encoding='utf-8')),
                periods=list(PERIODS),k=K,arms=['B1','B2'])

def build(data,bank,domains,chunk=32):
    cache={}
    for domain,ids in domains.items():
        a=np.empty((2,len(ids),3,3,K),dtype=np.int32)
        w=np.empty_like(a,dtype=np.float32)
        for i in range(0,len(ids),chunk):
            x=slice(i,i+chunk)
            p,_,u,_=pack_windows(data,ids[x])
            result=bank.retrieve(p,u,ids[x],train=domain=='Train')
            for j,period in enumerate(result):
                for arm,(idx,weights) in enumerate(period):
                    a[arm,x,j]=idx
                    w[arm,x,j]=weights
            if len(ids)>100 and (i//chunk+1)%32==0:
                print(f'CACHE {domain} {min(i+chunk,len(ids))}/{len(ids)}',flush=True)
        cache[domain]=dict(raw=ids.copy(),ids=a,weights=w)
    return cache

def _quarantine(path):
    q=path.with_name(path.name+'.quarantine.'+uuid4().hex)
    path.rename(q)
    return q

def _load_committed(path,identity,bank,domains):
    receipt=json.loads((path/'COMPLETE.json').read_text(encoding='utf-8'))
    datafile=path/'arrays.npz'
    if receipt!=dict(identity=identity,sha256=digest(datafile)):
        raise ValueError('Cache identity or SHA256 differs')
    with np.load(datafile,allow_pickle=False) as z:
        cache={}
        for domain,ids in domains.items():
            case={k:z[f'{domain}/{k}'] for k in ('raw','ids','weights')}
            if not np.array_equal(case['raw'],ids):raise ValueError('Cache raw query IDs differ')
            expected=(2,len(ids),3,3,K)
            if case['ids'].shape!=expected or case['weights'].shape!=expected:
                raise ValueError('Cache shape differs')
            if (np.any(case['ids']<0) or np.any(case['ids']>=bank.size) or
                not np.isfinite(case['weights']).all() or np.any(case['weights']<0) or
                not np.allclose(case['weights'].sum(-1),1)):
                raise ValueError('Cache candidate and weight identity differs')
            cache[domain]=case
    return cache

def get_cache(path,data,bank,domains):
    identity=binding()
    with path.with_name(path.name+'.lock').open('a+b') as lock:
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:
            for orphan in path.parent.glob(path.name+'.stage.*'):
                if '.quarantine.' not in orphan.name:_quarantine(orphan)
            if path.exists():
                try:
                    return _load_committed(path,identity,bank,domains)
                except (ValueError,OSError,KeyError):
                    evidence=_quarantine(path)
                    raise ValueError(f'Invalid committed cache quarantined at {evidence}')
            stage=path.with_name(path.name+'.stage.'+uuid4().hex)
            stage.mkdir()
            try:
                fresh=build(data,bank,domains)
                fpath=stage/'arrays.npz'
                with fpath.open('xb') as f:
                    np.savez(f,**{f'{d}/{k}':v for d,block in fresh.items() for k,v in block.items()})
                    f.flush()
                    os.fsync(f.fileno())
                with (stage/'COMPLETE.json').open('x',encoding='utf-8') as f:
                    json.dump(dict(identity=identity,sha256=digest(fpath)),f,indent=2)
                    f.flush()
                    os.fsync(f.fileno())
                cache=_load_committed(stage,identity,bank,domains)
                stage.rename(path)
                return cache
            except BaseException:
                if stage.exists():_quarantine(stage)
                raise
        finally:
            lock.seek(0)
            msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

def trajectories(arm,bank,cache,domain,positions):
    if arm=='B0':return None
    owner=0 if arm=='B1' else 1
    block=cache[domain]
    return tuple(bank.aggregate(i,block['ids'][owner,positions,i],
                                block['weights'][owner,positions,i]) for i in range(3))

