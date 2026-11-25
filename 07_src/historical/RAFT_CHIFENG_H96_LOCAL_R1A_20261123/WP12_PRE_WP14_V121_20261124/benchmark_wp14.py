"""Full-index synthetic residency and batch-32 latency. No optimizer and no real assets."""
import gc
import json
from time import perf_counter
import numpy as np
import psutil
import torch
from assets import ROOT,N,calendar,write,csv_out
from retrieval import Bank
from weather_model import Config,RAFTWeather,WindowDataset,exact_mask,supervised_loss
from WP14_LAYER_B.engineering_runner import prepare_batch

def now():
    torch.cuda.synchronize()
    return perf_counter()

def main():
    torch.set_num_threads(2)
    device='cuda'
    rng=np.random.default_rng(181)
    power=rng.normal(size=(N+96,3))
    weather=rng.normal(size=(N+96,8))
    cal=calendar(N+96)
    torch.cuda.reset_peak_memory_stats()
    started=now()
    bank=Bank(power[:N],weather[:N],cal[:N],device=device,mask=exact_mask())
    ds=WindowDataset(power,weather,cal,N)
    built=now()
    cfg=Config('D7',20,cold_state=True)
    model=RAFTWeather(cfg).cuda()
    q,y=zip(*(ds[i] for i in np.linspace(0,len(ds)-1,32,dtype=int)))
    p,x,trace=prepare_batch(bank,q,cfg,train=True,device=device)
    ready=now()
    target=torch.as_tensor(np.stack(y),dtype=torch.float32,device=device)
    samples=[]
    for _ in range(8):
        begin=now()
        loss=supervised_loss(model(p,**x),target)
        grad=torch.autograd.grad(loss,tuple(model.parameters()))
        samples.append(now()-begin)
    assert all(torch.isfinite(t).all() for t in grad)
    out=ROOT/'WP14_LAYER_B'
    modes=[('D1 / power only',Config('D1',20,oracle=False,historical_weather=False,calendar=False)),
           ('D4 / standard context',Config('D4',20)),('D7 / all views',cfg)]
    csv_out(out/'MODEL_PARAMETER_AUDIT.csv',[
        dict(config=name,capacity=c.capacity,target_heads=3,parameters=sum(p.numel() for p in RAFTWeather(c).parameters()))
        for name,c in modes])
    m=psutil.Process().memory_info()
    props=torch.cuda.get_device_properties(0)
    write(out/'SYNTHETIC_RESOURCE_MEASUREMENTS.json',dict(gpu=props.name,gpu_bytes=props.total_memory,
        train_candidates=len(bank.ids),query_count=32,batch=32,bank_seconds=built-started,retrieval_seconds=ready-built,
        model_forward_autograd_median_seconds=float(np.median(samples)),gpu_allocated_peak=torch.cuda.max_memory_allocated(),
        gpu_reserved_peak=torch.cuda.max_memory_reserved(),cpu_peak_working_set=m.peak_wset,
        cpu_rss_now=m.rss,optimizer_steps=0,real_data_access=0,
        direct_joint_cache_float32_bytes=len(bank.ids)*3*20*96*3*4,
        compressed_reference_cache_float32_bytes=len(bank.ids)*3*96*3*4,
        weights_id_cache_bytes=len(bank.ids)*3*20*(8+4)))
    print('Full-index synthetic resource benchmark passed')

if __name__=='__main__':main()

