"""RTX3050 smoke measurement: full synthetic bank, FP32 backward and AdamW."""
import gc
from time import perf_counter
import numpy as np
import psutil
import torch
from core import N,H,L,ARMS,Model,macs,HERE
from cache import build
from multiscale import MultiScale
from runner import configuration,normalized_batch,ready_model
from test_fit import fake
from assets import write,csv_out

def now():
    torch.cuda.synchronize()
    return perf_counter()

def main():
    c,_=configuration()
    torch.set_num_threads(2)
    d=fake(N,N+H)
    positions=np.arange(32)
    q=np.linspace(0,N-L-H-2,32,dtype=int)
    times=[]
    train={}
    torch.cuda.reset_peak_memory_stats()
    start=now()
    bank=MultiScale(d)
    bank_seconds=now()-start
    for j in range(3):
        t=now()
        train=build(d,bank,{'Train':q+j})
        times.append(now()-t)
    pm,ps=bank.ps
    truth=torch.tensor((d.power[(q+2)[:,None]+L+np.arange(H)]-pm)/ps,device='cuda',dtype=torch.float32)
    retrieval_peak=torch.cuda.max_memory_allocated()
    counters=[]
    for arm in ARMS:
        torch.cuda.reset_peak_memory_stats()
        model=ready_model(0,c,'cuda')
        opt=torch.optim.AdamW(model.parameters(),lr=c['learning_rate'],weight_decay=c['weight_decay'])
        speeds=[]
        initial=None
        for i in range(10):
            t=now()
            x,v=normalized_batch(d,q+2,bank.ps,bank.ws,arm,bank,train,'Train',positions,'cuda')
            if initial is None:initial=model.heads[0].weight.detach().clone()
            opt.zero_grad(set_to_none=True)
            loss=(model(*x,arm=arm,scales=v)-truth).square().mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1,error_if_nonfinite=True)
            opt.step()
            dt=now()-t
            if i>=2:speeds.append(dt)
        if torch.equal(initial,model.heads[0].weight):raise ValueError('AdamW did not update synthetic weights')
        counters.append(dict(arm=arm,batch=32,steps=10,median_seconds=float(np.median(speeds)),
            max_seconds=max(speeds),allocated_peak=torch.cuda.max_memory_allocated(),
            reserved_peak=torch.cuda.max_memory_reserved(),parameters=sum(v.numel() for v in model.parameters())))
        del model,opt,loss,x,v
        gc.collect()
    csv_out(HERE/'SYNTHETIC_RUNTIME.csv',counters)
    props=torch.cuda.get_device_properties(0)
    write(HERE/'SYNTHETIC_RESOURCE.json',dict(device=props.name,gpu_bytes=props.total_memory,
        torch=str(torch.__version__),cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),
        cpu_peak=psutil.Process().memory_info().peak_wset,bank_candidates=bank.size,
        bank_seconds=bank_seconds,cache_median_seconds_32=float(np.median(times)),
        retrieval_allocated_peak=retrieval_peak,synthetic_steps=30,real_steps=0,
        encoded_cache_bytes=2*(24433+71)*3*3*20*8,macs=macs(c['width'])))
    print(counters)

if __name__=='__main__': main()

