"""One shared atomic retrieval cache, keyed by raw starts and dataset/code identity."""
import json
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
    refs=[HERE/'B0_B1_B2_CONFIG.yaml',HERE/'core.py',HERE/'multiscale.py',HERE/'cache.py',HERE/'official_adapter.py',HERE/'official_reference/Retrieval.py',
          ROOT/'WP11_20261123/wp11_runner.py',ROOT/'WP11_20261123/MEMORY_BANK_STRIDE1_INDEX.csv',
          ROOT/'WP11_20261123/TRAIN_QUERY_STRIDE1_INDEX_L720.csv',
          ROOT/'evidence/upstream/layers/Retrieval.py']
    return {'phys_sha256':PHYS,'target_view':'Phys-v1','arms':['B1','B2'],'periods':list(PERIODS),
            'k':K,'source_sha256':{str(x.relative_to(ROOT)):digest(x) for x in refs}}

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
        cache[domain]=dict(raw=ids.copy(),ids=a,weights=w)
    return cache

def get_cache(path,data,bank,domains):
    identity=binding()
    receipt=path.with_suffix('.json')
    if path.exists() or receipt.exists():
        if not (path.is_file() and receipt.is_file()):raise ValueError('Incomplete cache artifacts')
        expected=json.loads(receipt.read_text(encoding='utf-8'))
        if expected!=dict(identity=identity,sha256=digest(path)):
            raise ValueError('Cache identity or SHA256 differs')
    else:
        fresh=build(data,bank,domains)
        temp=path.with_suffix('.tmp')
        with temp.open('xb') as stream:
            np.savez(stream,**{f'{d}/{k}':v for d,block in fresh.items() for k,v in block.items()})
        temp.replace(path)
        temp=receipt.with_suffix('.tmp')
        with temp.open('x',encoding='utf-8') as f:
            json.dump(dict(identity=identity,sha256=digest(path)),f,indent=2)
        temp.replace(receipt)
    with np.load(path,allow_pickle=False) as z:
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

def trajectories(arm,bank,cache,domain,positions):
    if arm=='B0':return None
    owner=0 if arm=='B1' else 1
    block=cache[domain]
    return tuple(bank.aggregate(i,block['ids'][owner,positions,i],
                                block['weights'][owner,positions,i]) for i in range(3))

