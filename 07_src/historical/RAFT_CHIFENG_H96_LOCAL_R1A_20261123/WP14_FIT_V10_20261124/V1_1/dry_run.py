"""Real-data representative forward under inference mode. No optimizer is created."""
from time import perf_counter
import numpy as np
import psutil
import torch
import core
import runner
from assets import write,csv_out
from identity import dependencies
from cache import build,query_indices
from multiscale import MultiScale,train_scale

@torch.inference_mode()
def main():
    init=perf_counter()
    env=dependencies()
    assert env==runner.read(core.HERE/'DEPENDENCY_FINGERPRINTS.json')
    data=core.development('formal-development')
    old=core.development('formal-development',parent=True)
    assert np.array_equal(data.power[:core.N],old.power[:core.N])
    assert np.array_equal(data.weather,old.weather) and np.array_equal(data.cal,old.cal)
    assert np.array_equal(data.power[core.ORDINARY_END-core.L:],old.power[core.ORDINARY_END-core.L:])
    torch.set_num_threads(2)
    torch.cuda.reset_peak_memory_stats()
    bank=MultiScale(data)
    domains={d:query_indices(d) for d in ('Train','Ordinary Val','Cold-Val')}
    assert tuple(map(len,domains.values()))==(24433,68,3)
    # Inspect both Train edge positions, and first/last development dates.
    subset={d:ids[np.unique([0,len(ids)//2,len(ids)-1])] for d,ids in domains.items()}
    c,_=runner.configuration()
    samples=build(data,bank,subset)
    tests=[]
    for arm in core.ARMS:
        m=runner.ready_model(0,c,'cuda').eval()
        for split,q in subset.items():
            start=perf_counter()
            args,sc=runner.normalized_batch(data,q,bank.ps,bank.ws,arm,bank,samples,split,np.arange(len(q)),'cuda')
            offsets=q[:,None]+core.L+np.arange(core.H)
            y=data.power[offsets]
            pm,ps=bank.ps
            truth=torch.tensor((y-pm)/ps,device='cuda',dtype=torch.float32)
            pred=m(*args,arm=arm,scales=sc)
            assert pred.shape==truth.shape==(len(q),96,3)
            assert not pred.requires_grad and all(p.grad is None for p in m.parameters())
            assert torch.isfinite(pred).all() and torch.isfinite((pred-truth).square().mean())
            physical=pred.cpu().numpy()*ps+pm
            assert np.isfinite(physical).all()
            np.testing.assert_allclose(truth.cpu().numpy()*ps+pm,y,rtol=1e-5,atol=5e-4)
            torch.cuda.synchronize()
            tests.append(dict(arm=arm,domain=split,raw_starts='|'.join(map(str,q)),
               forecast='|'.join(map(str,data.times[offsets[:,0]])),batch=len(q),output_shape=str(tuple(pred.shape)),
               finite_forward_loss=True,finite_inverse=True,seconds=perf_counter()-start))
    csv_out(core.HERE/'REAL_DATA_DRY_RUN_CASES.csv',tests)
    write(core.HERE/'REAL_DATA_DRY_RUN_RECEIPT.json',dict(data=runner.read(core.HERE/'PHYS_VERSION_BINDING.json'),
        dataset_sha256=core.digest(core.HERE/'PHYS_V1_1_PVDAY0_DEVELOPMENT.npz'),env=env,cases=len(tests),
        allocated_peak=torch.cuda.max_memory_allocated(),reserved_peak=torch.cuda.max_memory_reserved(),
        process_peak=psutil.Process().memory_info().peak_wset,total_seconds=perf_counter()-init,
        real_backward=0,optimizer_updates=0,checkpoint_saved=0,cold_forecast_export=0,final_test_access=0))
    print('PASS real inference-only forward/loss, 9 arm/domain combinations')
if __name__=='__main__':main()

