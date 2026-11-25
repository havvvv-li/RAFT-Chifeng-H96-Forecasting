"""Synthetic-only RTX/resource Dry-run of pinned exact full-candidate retrieval."""
from pathlib import Path
from hashlib import sha256
from time import perf_counter
from statistics import median
from tempfile import TemporaryDirectory
import argparse,csv,json
import psutil
import torch

from wp11_runner import L,H,N,SIZE,BATCH,StrideWindows,exact_bank
from src.raft import RAFT

def measure(c):
    p=psutil.Process()
    if not torch.cuda.is_available() or torch.version.cuda!='12.1' or not torch.__version__.startswith('2.2.2'):
        raise RuntimeError('Required RTX/PyTorch path unavailable')
    dev=torch.cuda.get_device_properties(0)
    if '3050 Laptop' not in dev.name:
        raise RuntimeError('Required RTX 3050 Laptop not active')
    torch.set_num_threads(2)
    def wset():return p.memory_info().rss
    def peak():return p.memory_info().peak_wset
    def timed(fn):
        torch.cuda.synchronize()
        t=perf_counter();v=fn();torch.cuda.synchronize()
        return v,perf_counter()-t
    def model_hash(m):
        return sha256(b''.join(v.detach().cpu().numpy().tobytes() for v in m.state_dict().values())).hexdigest()
    before=wset();torch.cuda.reset_peak_memory_stats()
    gen=torch.Generator().manual_seed(51+c)
    train=torch.randn(N,c,generator=gen)
    ds,t_index=timed(lambda:StrideWindows(train))
    bank,t_bank=timed(lambda:exact_bank(train))
    wset_bank=wset(); peak_bank=max(wset_bank,peak())
    model=RAFT(L,c,20).cuda().eval()
    h=model_hash(model)
    def batch(ids):
        rows=[ds[i] for i in ids]
        return torch.stack([r[1] for r in rows]).cuda(),torch.stack([r[2] for r in rows]).cuda()
    def retrieve(x,index,train=True):
        with torch.no_grad():
            z=bank.retrieve(x,index,train=train)
        return tuple(z[i,:,::g] for i,g in enumerate(bank.period_num))
    ind=torch.arange(32);x,y=batch(ind.tolist())
    _=retrieve(x,ind)
    timings=[]
    for start in (0,810,2000,9000,16000,SIZE-32):
        i=torch.arange(start,start+32)
        xx,yy=batch(i.tolist())
        _,s=timed(lambda:retrieve(xx,i))
        timings.append(s)
    vals=retrieve(x,ind)
    def forward():
        with torch.no_grad(): return model(x,vals)
    _,tf=timed(forward)
    params=tuple(model.parameters())
    def backward():
        output=model(x,vals); assert output.shape==y.shape
        return torch.autograd.grad((output-y).square().mean(),params)
    grads,t_fb=timed(backward)
    assert all(g.isfinite().all().item() for g in grads)
    assert model_hash(model)==h
    # Generated independent synthetic query groups stand in for held-out shapes.
    def evaluate(count):
        q=torch.randn(count,L,c,generator=gen)
        y=torch.randn(count,H,c,generator=gen)
        with torch.no_grad():
            s=0.0
            for start in range(0,count,BATCH):
                xx=q[start:start+BATCH].cuda()
                z=retrieve(xx,torch.zeros(len(xx),dtype=torch.long),False)
                error=model(xx,z)-y[start:start+BATCH].cuda()
                s+=error.square().sum().item()
        return s
    _,t_val=timed(lambda:evaluate(68))
    _,t_cold=timed(lambda:evaluate(3))
    # Buffered synthetic byte I/O of approximate parameter/Adam tensor volume only.
    size=12*sum(t.numel() for t in params)
    with TemporaryDirectory(dir=Path(__file__).parent) as d:
        f=Path(d)/'dummy_io.bin';payload=bytes(size); t=perf_counter()
        for _ in range(3): f.write_bytes(payload); assert len(f.read_bytes())==size
        io=perf_counter()-t
    result=dict(channels=c,gpu=dev.name,gpu_total=dev.total_memory,torch=torch.__version__,
      query_count=len(ds),candidates=bank.n_train,construction_index_seconds=t_index,bank_seconds=t_bank,
      raw_KV_logical_bytes=4*SIZE*(L+H)*c,raw_KV_shared_storage_bytes=train.numel()*4,
      multiscale_key_bytes=bank.train_data_all_mg.numel()*4,multiscale_value_bytes=bank.y_data_all_mg.numel()*4,
      process_rss_before=before,rss_after_bank=wset_bank,peak_working_set_after_bank=peak_bank,
      process_peak_working_set=peak(),cuda_peak_allocated=torch.cuda.max_memory_allocated(),
      cuda_peak_reserved=torch.cuda.max_memory_reserved(),train_batch_retrieval_seconds=timings,
      retrieval_median=median(timings),retrieval_max=max(timings),model_forward_seconds=tf,model_forward_backward_seconds=t_fb,
      synthetic_ordinary68_seconds=t_val,synthetic_cold3_seconds=t_cold,dummy_three_slot_io_seconds=io,dummy_bytes_per_slot=size,
      weight_hash_before_after=h)
    return result

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('channels',type=int,choices=[1,3]);c=a.parse_args().channels
    data=measure(c)
    Path(f'benchmark_c{c}.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data),flush=True)

