"""Mechanism arrays to compact, independently recomputable summaries."""
import numpy as np

def summarize(evidence):
    result={}
    for slot in ('C','V'):
        for k in range(3):
            prefix=f'{slot}/{k}/';key=prefix+'attention'
            if key not in evidence:continue
            a=evidence[key];valid=np.maximum(a,1e-30)
            result[prefix+'attention_entropy']=float(-(a*np.log(valid)).sum(-1).mean())
            result[prefix+'scale_contribution']=[float(a[:,:,:,:180].sum(-1).mean()),float(a[:,:,:,180:225].sum(-1).mean()),float(a[:,:,:,225:].sum(-1).mean())]
            centers=np.concatenate([np.array([(i+min(i+p,720)-1)/2-719 for i in range(0,720,p)]) for p in (4,16,96)])
            result[prefix+'expected_history_lag_slots']=(-np.einsum('bhqt,t->bhq',a,centers)).mean((0,1)).tolist()
            for name in ('context','delta','query','base_hidden','final_hidden','q_condition','gamma','beta'):
                if prefix+name in evidence:
                    x=evidence[prefix+name];result[prefix+name]=dict(mean=float(x.mean()),sd=float(x.std()),l2=float(np.linalg.norm(x)),nonzero_fraction=float((x!=0).mean()),min=float(x.min()),max=float(x.max()))
            if 'severity' in evidence:
                sv=evidence['severity']
                for name,mask in [('S0',sv==0),('Sbetween',(sv>0)&(sv<1)),('S1',sv==1)]:
                    v=a.transpose(0,2,1,3)[mask]
                    result[prefix+'severity_'+name]=dict(points=int(mask.sum()),scale_contribution=[float(v[:,:,:180].sum(-1).mean()),float(v[:,:,180:225].sum(-1).mean()),float(v[:,:,225:].sum(-1).mean())] if len(v) else None)
    for key,x in evidence.items():
        if key.startswith('sensitivity/'):
            result[key]=dict(mean=float(x.mean()),sd=float(x.std()),interpretation='model dependence only; no weather-causal claim')
    if 'probe_val_estimates' in evidence:
        target=evidence['physical_state'].reshape(-1,8);pred=evidence['probe_val_estimates'].reshape(-1,8)
        result['train_only_probe_on_val']=[dict(channel=k,mse=float(np.mean((target[:,k]-pred[:,k])**2)),correlation=float(np.corrcoef(target[:,k],pred[:,k])[0,1]) if target[:,k].std()>0 and pred[:,k].std()>0 else None) for k in range(8)]
    return result
