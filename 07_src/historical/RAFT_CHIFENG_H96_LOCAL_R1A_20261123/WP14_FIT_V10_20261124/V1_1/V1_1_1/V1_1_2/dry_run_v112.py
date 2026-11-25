"""Check final frozen target, cache replay and forward path. No Cold model calls."""
from time import perf_counter
from unittest.mock import patch
import numpy as np
import torch
import core,runner
from assets import csv_out,write
from cache import query_indices,get_cache,pack_windows
from multiscale import MultiScale

@torch.inference_mode()
def main():
    t=perf_counter()
    torch.set_num_threads(2)
    torch.cuda.reset_peak_memory_stats()
    all_domains={k:query_indices(k) for k in ('Train','Ordinary Val','Cold-Val')}
    data=core.development('ordinary-diagnostic')
    bank=MultiScale(data)
    # Committed cache contains only IDs and weights; no Cold target is decoded here.
    with patch.object(bank,'retrieve',side_effect=AssertionError('Expected disk cache, reranking forbidden')):
        block=get_cache(core.HERE/'FROZEN_RETRIEVAL_B1_B2',data,bank,all_domains)
    # Same 32-query boundaries as the original construction, independently
    # rerank one sample batch per allowed domain to validate recorded bytes.
    replay=[]
    for domain,offset in [('Train',32),('Ordinary Val',0)]:
        positions=np.arange(offset,offset+32)
        ix=all_domains[domain][positions]
        power,_,oracle,_=pack_windows(data,ix)
        ref=bank.retrieve(power,oracle,ix,train=domain=='Train')
        for g,arms in enumerate(ref):
            for n,(ids,weights) in enumerate(arms):
                np.testing.assert_array_equal(ids,block[domain]['ids'][n,positions,g])
                np.testing.assert_allclose(weights,block[domain]['weights'][n,positions,g],rtol=1e-7,atol=0)
        replay.append(dict(domain=domain,offset=offset,query_count=len(ix),ids_exact=True,weights_verified=True))
    csv_out(core.HERE/'FROZEN_CACHE_SAMPLE_REPLAY.csv',replay)
    c,_=runner.configuration()
    checks=[]
    for arm in core.ARMS:
        model=runner.ready_model(0,c,'cuda').eval()
        for d in ('Train','Ordinary Val'):
            q=all_domains[d]
            positions=np.unique([0,len(q)//2,len(q)-1])
            starts=q[positions]
            x,retrieved=runner.normalized_batch(data,starts,bank.ps,bank.ws,arm,bank,block,d,positions,'cuda')
            pred=model(*x,arm=arm,scales=retrieved)
            assert pred.shape==(len(starts),core.H,3) and not pred.requires_grad
            assert all(p.grad is None for p in model.parameters())
            y=data.power[starts[:,None]+core.L+np.arange(core.H)]
            p=pred.cpu().numpy()*bank.ps[1]+bank.ps[0]
            val=runner.normalized_mse(y,p,bank.ps[1])
            assert np.isfinite(val)
            checks.append(dict(arm=arm,domain=d,query_count=len(starts),starts='|'.join(map(str,starts)),
                 output=str(tuple(pred.shape)),finite_normalized_mse=True,target=runner.TARGET))
    csv_out(core.HERE/'REAL_DATA_DRY_RUN_CASES.csv',checks)
    write(core.HERE/'REAL_DATA_DRY_RUN_RECEIPT.json',dict(cases=len(checks),time_seconds=perf_counter()-t,
        data=runner.target_freeze(),cache_commit_sha256=core.digest(core.HERE/'FROZEN_RETRIEVAL_B1_B2/COMPLETE.json'),
        cuda_allocated=torch.cuda.max_memory_allocated(),cuda_reserved=torch.cuda.max_memory_reserved(),
        cold_model_calls=0,real_backward=0,optimizer_updates=0,formal_fits=0,final_test_access=0))
    print('PASS cached real Train and Ordinary forward; no old/new Cold model call')
if __name__=='__main__':main()

