"""Synthetic integration and model batch/evaluation contracts for a later approved runner."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import numpy as np
import torch

from retrieval import L,H,states
from weather_model import Config,gather,supervised_loss

def prepare_batch(bank,queries,config:Config,*,train,device='cpu',cached=None):
    if cached is None:
        value,weight,trace=gather(bank,queries,config,train=train)
    else:
        value,weight,trace=cached
    def tensor(a):
        return torch.as_tensor(a,dtype=torch.float32,device=device)
    def standard(name):
        u=np.stack([getattr(q,name) for q in queries])
        return tensor((u-bank.wmean)/bank.wscale)
    p=tensor((np.stack([q.power_history for q in queries])-bank.pmean)/bank.pscale)
    features=dict(value=tensor(value),weight=tensor(weight))
    if config.historical_weather:features['w_hist']=standard('weather_history')
    if config.oracle:features['w_oracle']=standard('weather_future_oracle')
    if config.calendar:features['calendar']=tensor(np.stack([q.calendar_future for q in queries]))
    if config.cold_state:
        descriptor=np.stack([states(np.r_[q.weather_history[:,0],q.weather_future_oracle[:,0]],
                                    np.array([0]),bank.threshold)[0] for q in queries])
        features['cold_state']=tensor((descriptor-bank.cmean)/bank.cscale)
    return p,features,trace

def training_loss(bank,model,queries,raw_labels,*,device='cpu',cached=None):
    p,features,trace=prepare_batch(bank,queries,model.cfg,train=True,device=device,cached=cached)
    y=torch.as_tensor((raw_labels-bank.pmean)/bank.pscale,dtype=torch.float32,device=device)
    return supervised_loss(model(p,**features),y),trace

@torch.no_grad()
def evaluate_development(bank,model,queries,domain,*,device='cpu',cached=None):
    if domain not in ('Ordinary Val','Cold-Val'):
        raise PermissionError('Only development domains supported')
    p,features,trace=prepare_batch(bank,queries,model.cfg,train=False,device=device,cached=cached)
    out=model(p,**features)
    return dict(domain=domain,time_contract='H96; daily 23:45',target_version=model.cfg.target_version,
                weather_future='Oracle' if model.cfg.oracle else 'disabled',
                prediction=out['estimate'].cpu().numpy()*bank.pscale+bank.pmean,
                context_only=out['context_only'].cpu().numpy()*bank.pscale+bank.pmean,
                retrieved_joint=out['joint_reference'].cpu().numpy()*bank.pscale+bank.pmean,
                retrieval_audit=trace)



def checkpoint_score(truth,prediction,train_sd):
    """Proposed minimax score, applied independently in each development domain."""
    if (truth.shape!=prediction.shape or truth.ndim!=3 or truth.shape[1:]!=(H,3)
        or not np.isfinite(truth).all() or not np.isfinite(prediction).all()
        or np.shape(train_sd)!=(3,) or not np.isfinite(train_sd).all() or np.any(train_sd<=0)):
        raise ValueError('Checkpoint metrics require finite and aligned target axes')
    e=prediction-truth
    mae=np.abs(e).mean((0,1))
    rmse=np.sqrt((e**2).mean((0,1)))
    ramp=np.abs(np.diff(e,axis=1)).mean((0,1))
    return dict(primary=float((rmse/train_sd).max()),mae=mae.tolist(),rmse=rmse.tolist(),
                ramp_mae=ramp.tolist(),normalized_rmse=(rmse/train_sd).tolist())
