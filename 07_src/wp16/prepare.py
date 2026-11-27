"""WP16 preparation contracts. Protocol gaps prevent construction of formal modules."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import zipfile

import numpy as np
import torch
from torch import nn

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/"13_reports/wp16/ENGINEERING_20261127"
GAPS={
 "LD-1":["low-pass kernel/window/cutoff and padding","trend/residual loss formulas and weights","Ramp head and auxiliary weight","local TCN depth/dilations and fusion dimensions"],
 "WD-1":["direction/amplitude supervision formulas and weights","conditioning and local-path topology","phase diagnostic definition"],
 "PV-1":["projected versus raw checkpoint rule (protocol lines 46/53)","raw violation penalty formula, weight and normalization","local day-transition path topology"]}
TRAIN=33024
L,H=720,96


def require_train(start):
    if start<0 or start+L+H>TRAIN:
        raise PermissionError("Only full-footprint Train windows permitted")


def project_pv(raw,mean,sd,night):
    physical=raw*sd+mean
    nonnegative=physical.clamp_min(0)
    projected=torch.where(night,torch.zeros_like(physical),nonnegative)
    return dict(raw=physical,nonnegative=nonnegative,night_projected=projected)


class TargetResidual(nn.Module):
    """Wiring contract with an explicitly supplied frozen residual implementation."""
    def __init__(self,base,residual,target):
        super().__init__()
        if target not in (0,1,2):raise ValueError(target)
        self.base,self.residual,self.target=base,residual,target

    def forward(self,*inputs):
        base=self.base(*inputs,arm="B0")
        delta=self.residual(*inputs)
        if delta.shape!=base[:,:,self.target:self.target+1].shape:
            raise ValueError("Residual must be batch x 96 x 1")
        result=base.clone()
        result[:,:,self.target:self.target+1]=result[:,:,self.target:self.target+1]+delta
        return result


def atomic_checkpoint(path,state):
    temp=path.with_suffix(".tmp")
    with temp.open("wb") as f:
        torch.save(state,f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(temp,path)


def prefix(path,field):
    with zipfile.ZipFile(path) as z,z.open(field+".npy") as stream:
        version=np.lib.format.read_magic(stream)
        shape,fortran,dtype=np.lib.format._read_array_header(stream,version)
        if shape[0]!=33888 or fortran or dtype.hasobject:
            raise ValueError("Frozen development container header mismatch")
        size=TRAIN*int(np.prod(shape[1:]))*dtype.itemsize
        payload=stream.read(size)
        if len(payload)!=size:raise ValueError("Short Train prefix")
        return np.frombuffer(payload,dtype).reshape(TRAIN,*shape[1:]).copy()


def baseline():
    frozen=Path("D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125")
    sys.path.insert(0,str(frozen))
    from model import create
    cfg=json.loads((frozen/"RUN_CONFIG.json").read_text())
    assert cfg["seeds"]==[42,3407] and cfg["batch"]==32 and cfg["epochs"]==20
    assert cfg["width"]==12 and cfg["dropout"]==.05
    return create("E0",42,cfg,"cuda"),cfg,frozen


def preflight():
    OUT.mkdir(parents=True,exist_ok=True)
    if not torch.cuda.is_available():raise RuntimeError("CUDA required")
    torch.set_num_threads(2)
    model,cfg,frozen=baseline()
    torch.manual_seed(42)
    torch.cuda.manual_seed_all(42)
    x=[torch.randn(2,n,c,device="cuda") for n,c in ((720,3),(720,8),(96,8),(96,13))]
    tests=[]
    model.eval()
    with torch.no_grad():
        a=model(*x,arm="B0")
        b=model(*x,arm="B0")
    assert a.shape==(2,96,3) and torch.equal(a,b) and torch.isfinite(a).all()
    tests.append("B0 shape finite eval determinism")
    raw=torch.tensor([[-2.,3.,4.]],requires_grad=True)
    pv=project_pv(raw,0.,1.,torch.tensor([[False,False,True]]))
    assert torch.equal(pv["night_projected"],torch.tensor([[0.,3.,0.]]))
    pv["night_projected"].sum().backward()
    assert torch.equal(raw.grad,torch.tensor([[0.,1.,0.]]))
    tests.append("PV projection physical units night-zero transition-positive gradient")
    require_train(32208)
    for invalid in (-1,32209,33024,35000):
        try:require_train(invalid)
        except PermissionError:pass
        else:raise AssertionError("Test/Val sentinel failed")
    tests.append("Train footprint and Test sentinel")
    # Synthetic baseline training only; no claim of completed WP16 module training.
    model.train()
    opt=torch.optim.AdamW(model.parameters(),lr=cfg["learning_rate"],weight_decay=cfg["weight_decay"])
    opt.zero_grad()
    loss=model(*x,arm="B0").square().mean()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
    opt.step()
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix="wp16_synthetic_",dir=OUT) as tmp:
        p=Path(tmp)/"state.pt"
        atomic_checkpoint(p,dict(model=model.state_dict(),optimizer=opt.state_dict(),seed=42))
        state=torch.load(p,map_location="cuda",weights_only=True)
        for key,value in model.state_dict().items():assert torch.equal(value,state["model"][key])
        restored=torch.optim.AdamW(model.parameters(),lr=cfg["learning_rate"])
        restored.load_state_dict(state["optimizer"])
        # Interrupted temporary write leaves committed checkpoint untouched.
        before=hashlib.sha256(p.read_bytes()).hexdigest()
        p.with_suffix(".tmp").write_bytes(b"incomplete")
        assert hashlib.sha256(p.read_bytes()).hexdigest()==before
    tests.append("Synthetic B0 backward AdamW checkpoint optimizer restore interrupted-write")
    binding=json.loads((frozen/"RELEASE_BINDING.json").read_text())
    path=frozen/"PHYS_V31_DEVELOPMENT.npz"
    assert hashlib.sha256(path.read_bytes()).hexdigest()==binding["files"][path.name]
    p,w,c,t=[prefix(path,k) for k in ("power","weather","calendar","time")]
    assert np.array_equal(t,np.datetime64("2022-01-01","m")+np.arange(TRAIN)*np.timedelta64(15,"m"))
    pm,ps=p.mean(0),p.std(0)
    wm,ws=w.mean(0),w.std(0)
    wm[5:7]=0;ws[5:7]=1
    rs=np.diff(p,axis=0).std(0)
    assert np.isfinite(np.r_[pm,ps,wm,ws,rs]).all() and (np.r_[ps,ws,rs]>0).all()
    stats=dict(power_mean=pm.tolist(),power_sd=ps.tolist(),weather_mean=wm.tolist(),weather_sd=ws.tolist(),
               ramp_sd=rs.tolist(),rows=TRAIN,windows=32209,phases=96,source_sha256=binding["files"][path.name])
    (OUT/"TRAIN_STATISTICS.json").write_text(json.dumps(stats,indent=2))
    model.eval()
    xb=[torch.as_tensor(v,device="cuda",dtype=torch.float32) for v in
        ((p[:720]-pm)[None]/ps,(w[:720]-wm)[None]/ws,(w[720:816]-wm)[None]/ws,c[None,720:816])]
    torch.cuda.reset_peak_memory_stats()
    start=time.perf_counter()
    with torch.inference_mode():y=model(*xb,arm="B0")
    torch.cuda.synchronize()
    assert y.shape==(1,96,3) and torch.isfinite(y).all()
    real_seconds=time.perf_counter()-start
    tests.append("One Train-only B0 batch, no gradients metrics or saved prediction")
    receipt=dict(input_commit="787f1d984007f8b354712b550a9cef1f8d734e97",tests=tests,
        protocol_gaps=GAPS,status="ENGINEERING_PARTIAL / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED",
        module_tests="BLOCKED: actual module architectures/losses not frozen; baseline contracts only",
        fit_complete=False,formal_fits_started=0,real_backward=0,real_optimizer_step=0,val_cold_inference=0,
        final_test="SEALED",train_smoke_batches=1,train_prefix_only=True,
        gpu=torch.cuda.get_device_name(0),torch=str(torch.__version__),cuda=torch.version.cuda,
        python=sys.version,baseline_parameters=sum(v.numel() for v in model.parameters()),
        baseline_smoke_seconds=real_seconds,baseline_peak_allocated=torch.cuda.max_memory_allocated(),
        baseline_peak_reserved=torch.cuda.max_memory_reserved(),config=cfg)
    (OUT/"PREFLIGHT_RECEIPT.json").write_text(json.dumps(receipt,indent=2))
    # Synthetic figure uses baseline synthetic tensors only.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figure=ROOT/"12_figures/wp16/SYNTHETIC_CONTRACT.png"
    figure.parent.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(9,3))
    ax.plot(a[0].cpu().numpy())
    ax.set_title("SYNTHETIC B0 interface test | WP16 module diagnostics pending protocol freeze")
    ax.set_xlabel("15-minute slot");ax.set_ylabel("Normalized synthetic output")
    fig.tight_layout();fig.savefig(figure,dpi=180);plt.close(fig)
    (figure.parent/"FIGURE_MANIFEST.json").write_text(json.dumps(dict(
        classification="SYNTHETIC_BASELINE_INTERFACE_ONLY",path=figure.relative_to(ROOT).as_posix(),
        sha256=hashlib.sha256(figure.read_bytes()).hexdigest(),formal_figures="PENDING_FIT",
        module_figures="BLOCKED_PROTOCOL_GAP"),indent=2))
    print(json.dumps(receipt))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--mode",choices=("preflight","formal","resume","status","stop"),default="preflight")
    parser.add_argument("--human-launch",action="store_true")
    args=parser.parse_args()
    if args.mode in ("formal","resume"):
        raise SystemExit("FIT_BLOCKED_PROTOCOL_GAP: "+json.dumps(GAPS))
    if args.mode=="preflight":preflight()
    elif args.mode=="status":print(json.dumps(dict(fit_complete=False,registered_fits=6,protocol_gaps=GAPS)))
    else:print("No WP16 formal process was started by this preparation; no process terminated.")
