"""Independent inference-only check on frozen PVday0, Train and Ordinary only."""
from time import perf_counter
import numpy as np
import torch
import core
import runner as r
from cache import query_indices, build
from multiscale import MultiScale
from assets import csv_out,write
from identity import dependencies

@torch.inference_mode()
def main():
    begin=perf_counter()
    env=dependencies()
    data=core.development('ordinary-diagnostic',audit_parent=True)
    assert len(data.times)==core.ORDINARY_END
    torch.set_num_threads(2)
    torch.cuda.reset_peak_memory_stats()
    bank=MultiScale(data)
    q={k:query_indices(k)[[0,-1]] for k in ('Train','Ordinary Val')}
    block=build(data,bank,q)
    c,_=r.configuration()
    report=[]
    for arm in core.ARMS:
        model=r.ready_model(0,c,'cuda').eval()
        for domain,ix in q.items():
            x,v=r.normalized_batch(data,ix,bank.ps,bank.ws,arm,bank,block,domain,np.arange(len(ix)),'cuda')
            pred=model(*x,arm=arm,scales=v)
            assert pred.shape==(len(ix),96,3) and not pred.requires_grad
            assert all(w.grad is None for w in model.parameters())
            p=pred.cpu().numpy()*bank.ps[1]+bank.ps[0]
            y=data.power[ix[:,None]+core.L+np.arange(core.H)]
            mse=r.normalized_mse(y,p,bank.ps[1])
            report.append(dict(arm=arm,domain=domain,finite_normalized_mse=np.isfinite(mse),
               indices='|'.join(map(str,ix)),data='Phys-v1.1-PVday0'))
    csv_out(core.HERE/'PARENT_ONLY_DRY_RUN.csv',report)
    write(core.HERE/'PARENT_ONLY_DRY_RUN_RECEIPT.json',dict(data='Phys-v1.1-PVday0',cases=len(report),
         env=env,parent_sha256=core.digest(core.PARENT_V11/'PHYS_V1_1_PVDAY0_DEVELOPMENT.npz'),
         cold_decoded_rows=0,cold_model_predictions=0,real_backward=0,optimizer_updates=0,formal_fits=0,
         peak_allocated=torch.cuda.max_memory_allocated(),peak_reserved=torch.cuda.max_memory_reserved(),
         total_seconds=perf_counter()-begin,final_test_access=0))
    print('PASS parent-only Train/Ordinary inference and normalized MSE')
if __name__=='__main__':main()

