"""Atomic epoch transactions and exact RNG restoration, shared with synthetic tests."""
import contextlib,hashlib,json,os,random
from pathlib import Path
import numpy as np
import torch
import msvcrt

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def atomic(path,value,kind='torch'):
    path=Path(path);tmp=path.with_name(path.name+'.pending')
    with tmp.open('wb') as f:
        if kind=='torch':torch.save(value,f)
        elif kind=='json':f.write(json.dumps(value,indent=2,allow_nan=False).encode('utf8'))
        else:np.savez_compressed(f,**value)
        f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)

def snapshot(model):return {k:v.detach().cpu().clone() for k,v in model.state_dict().items()}
def capture(model,opt,identity,epoch,slots,log,extra=None):
    return dict(identity=identity,epoch=epoch,model=snapshot(model),optimizer=opt.state_dict(),slots=slots,log=log,extra=extra,
                torch_rng=torch.get_rng_state(),cuda_rng=torch.cuda.get_rng_state_all() if torch.cuda.is_available() else [],numpy_rng=np.random.get_state(),python_rng=random.getstate())
def restore(path,model,opt,identity,device):
    s=torch.load(path,map_location='cpu',weights_only=False)
    if s['identity']!=identity:raise ValueError('Resume identity mismatch')
    model.load_state_dict(s['model']);opt.load_state_dict(s['optimizer'])
    for state in opt.state.values():
        for k,v in state.items():
            if torch.is_tensor(v) and k!='step':state[k]=v.to(device)
    torch.set_rng_state(s['torch_rng']);np.random.set_state(s['numpy_rng']);random.setstate(s['python_rng'])
    if s['cuda_rng']:torch.cuda.set_rng_state_all(s['cuda_rng'])
    return s

@contextlib.contextmanager
def lock(path):
    f=Path(path).open('a+b')
    try:
        f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        try:yield
        finally:f.seek(0);msvcrt.locking(f.fileno(),msvcrt.LK_UNLCK,1)
    finally:f.close()

def better(slots,model,epoch,v,c):
    if not np.isfinite([v,c]).all():raise FloatingPointError('Nonfinite checkpoint score')
    for name,value in [('V',v),('C',c)]:
        if name not in slots or value<slots[name]['normalized_mse']:slots[name]=dict(epoch=epoch,normalized_mse=float(value),weights=snapshot(model))
