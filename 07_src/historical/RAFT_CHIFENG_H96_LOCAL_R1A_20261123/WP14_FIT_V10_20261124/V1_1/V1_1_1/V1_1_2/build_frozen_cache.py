"""Build one real rank/weight cache under inference_mode. Never calls the training runner."""
from time import perf_counter
import numpy as np
import torch
import core
from identity import dependencies
from multiscale import MultiScale
from cache import query_indices,get_cache
from assets import csv_out,write

@torch.inference_mode()
def main():
    env=dependencies()
    write(core.HERE/'DEPENDENCY_FINGERPRINTS.json',env)
    torch.set_num_threads(2)
    start=perf_counter()
    data=core.development('formal-development')
    torch.cuda.reset_peak_memory_stats()
    bank=MultiScale(data)
    rows=[dict(raw_start=i,key_start=str(data.times[i]),key_end=str(data.times[i+core.L-1]),
               value_start=str(data.times[i+core.L]),value_end=str(data.times[i+core.L+core.H-1]))
          for i in range(bank.size)]
    assert bank.size==24433 and rows[-1]['value_end']==str(data.times[core.N-1])
    csv_out(core.HERE/'TRAIN_KV_24433_INDEX.csv',rows)
    domains={d:query_indices(d) for d in ('Train','Ordinary Val','Cold-Val')}
    print('START_CACHE',flush=True)
    path=core.HERE/'FROZEN_RETRIEVAL_B1_B2'
    cache=get_cache(path,data,bank,domains)
    details=[]
    for d,block in cache.items():
        query=block['raw']
        ids=block['ids']
        if d=='Train':
            assert np.all(abs(ids-query[None,:,None,None,None])>=core.L+core.H)
        else:
            assert np.all(ids+core.L+core.H-1<query[None,:,None,None,None]+core.L-1)
        assert np.array_equal(ids[0,:,:,2],ids[1,:,:,2])
        assert np.array_equal(block['weights'][0,:,:,2],block['weights'][1,:,:,2])
        assert np.all(np.diff(np.sort(ids,axis=-1),axis=-1)>0)
        details.append(dict(domain=d,queries=len(query),array_shape=str(ids.shape),all_ids_legal=True))
    csv_out(core.HERE/'FROZEN_RETRIEVAL_AUDIT.csv',details)
    write(core.HERE/'FROZEN_CACHE_RECEIPT.json',dict(sha256=core.digest(path/'arrays.npz'),
       commit_sha256=core.digest(path/'COMPLETE.json'),queries={d:len(v) for d,v in domains.items()},
       bank=bank.size,seconds=perf_counter()-start,bytes=(path/'arrays.npz').stat().st_size,
       cuda_allocated=torch.cuda.max_memory_allocated(),cuda_reserved=torch.cuda.max_memory_reserved(),
       real_backward=0,optimizer_updates=0,final_test_access=0))
    print('PASS committed cache and full per-Query candidate audit',flush=True)
if __name__=='__main__':main()

