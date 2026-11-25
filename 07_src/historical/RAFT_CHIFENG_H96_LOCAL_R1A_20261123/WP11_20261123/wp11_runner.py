"""WP11 stride-one preparation APIs. No optimizer or fitting route."""
from pathlib import Path
import sys
from importlib.util import spec_from_file_location,module_from_spec
import torch

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.data import DOMAINS, H, windows

L=720
N=263*96
SIZE=N-L-H+1
COMMIT='bfe2320f5d719d1e2a024330de3410b370bbb2a9'
BATCH=32

class StrideWindows(torch.utils.data.Dataset):
    def __init__(self,train,length=L,horizon=H):
        if train.ndim!=2 or train.shape[1] not in (1,3) or len(train)<length+horizon:
            raise ValueError('Train-only [N,C] required')
        self.train,self.length,self.horizon=train,length,horizon
    def __len__(self): return len(self.train)-self.length-self.horizon+1
    def __getitem__(self,i):
        if not 0<=i<len(self): raise IndexError(i)
        p=i+self.length
        return i,self.train[i:p],self.train[p:p+self.horizon]

def training_loader(windows,seed):
    return torch.utils.data.DataLoader(windows,batch_size=BATCH,shuffle=True,drop_last=False,
                                       generator=torch.Generator().manual_seed(seed))

def evaluation_index(domain):
    if domain not in ('Ordinary Val','Cold-Val'):
        raise PermissionError('Only development evaluation indices supported')
    return windows(L,domain)

def official_mask(query,n,length=L,horizon=H):
    """Verbatim mask operations from the pinned source, without period expansion."""
    span=2*(length+horizon)-1
    index=torch.arange(span,device=query.device).unsqueeze(0).repeat(len(query),1)
    index=index+(query-length-horizon+1).unsqueeze(1)
    index=torch.where(index>=0,index,0)
    index=torch.where(index<n,index,n-1)
    return torch.zeros((len(query),n),device=query.device).scatter_(1,index,1.).bool()

def interval_mask(query,candidates,length=L,horizon=H):
    return (query[:,None]<candidates[None,:]+length+horizon)&(candidates[None,:]<query[:,None]+length+horizon)

def pinned_class():
    from hashlib import sha256
    p=ROOT/'evidence/upstream/layers/Retrieval.py'
    if sha256(p.read_bytes()).hexdigest()!='cd5b4c7d269a3682aaa630cef7ed5bbb8aa6dac7c812687655b227ff33b60434':
        raise ValueError('Pinned Retrieval.py hash differs')
    spec=spec_from_file_location('wp11_pinned_raft_retrieval',p)
    module=module_from_spec(spec);spec.loader.exec_module(module)
    return module.RetrievalTool

def exact_bank(train,length=L,horizon=H):
    """Use raw contiguous window views and pinned retrieval, without ANN or cache reuse across fits."""
    cls=pinned_class()
    n=len(StrideWindows(train,length,horizon)); c=train.shape[1]
    bank=cls(seq_len=length,pred_len=horizon,channels=c,n_period=3,topm=20)
    bank.train_data_all=train.unfold(0,length,1)[:n].transpose(1,2)
    bank.y_data_all=train[length:].unfold(0,horizon,1).transpose(1,2)
    bank.n_train=n
    # Per-row decomposition performs no arithmetic across rows; chunked allocation
    # avoids materializing an extra complete temporary tensor.
    def materialize(windows):
        out=torch.empty((3,*windows.shape),dtype=windows.dtype)
        for i in range(0,len(windows),512):
            chunk=windows[i:i+512].contiguous()
            out[:,i:i+len(chunk)]=bank.decompose_mg(chunk)[0]
        return out
    bank.train_data_all_mg=materialize(bank.train_data_all)
    bank.y_data_all_mg=materialize(bank.y_data_all)
    return bank

def candidates():
    from itertools import product
    from src.data import MODES
    return tuple((f'WP11__{mode}__L720__m20__lr{lr}__s{seed}',mode,lr,seed)
                 for mode,lr,seed in product(MODES,('0.0001','0.001','0.01'),range(3)))

if __name__=='__main__':
    raise SystemExit('PREPARATION_ONLY: a separately issued WP11 Grant and enablement are required; no data or outputs accessed')

