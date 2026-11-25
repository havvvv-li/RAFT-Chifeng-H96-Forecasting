"""Resume separately from already verified frozen-model output, without replaying the fits."""
from pathlib import Path
import json, time
import numpy as np
import torch
import pandas as pd
from wp15_diagnose import (OUT,SRC,DOMS,ARMS,L,H,MultiScale,development,query_indices,
                          _load_committed,binding,read,digest)
from retrieval_diagnostics import audit_retrieval

def main():
    start=time.perf_counter()
    torch.set_num_threads(2)
    r=pd.read_csv(OUT/'WP14_PREDICTION_REPLAY.csv')
    assert len(r)==54 and r.max_abs.fillna(0).max()<.002
    manifest=read(SRC/'RELEASE_INPUTS_SHA256.json')
    assert all(digest(SRC/n)==v for n,v in manifest.items())
    data=development('formal-development')
    ds={d:query_indices(d) for d in ('Train',*DOMS)}
    bank=MultiScale(data,'cuda')
    cache=_load_committed(SRC/'FROZEN_RETRIEVAL_B1_B2',binding(),bank,ds)
    pm,sd=bank.ps
    targets={d:ds[d][:,None]+L+np.arange(H) for d in DOMS}
    threshold=float(np.quantile(data.weather[:data.train_rows,0].reshape(-1,H).mean(1),.1))
    with np.load(OUT/'DEVELOPMENT_FIGURE_SOURCE.npz',allow_pickle=False) as z:
        dates={d:z[d+'/dates'] for d in DOMS}
        truth={d:z[d+'/truth'] for d in DOMS}
        lag={d:z[d+'/lag96/fixed'] for d in DOMS}
        preds={(f,slot,d):z[f'{d}/{f}/{slot}'] for d in DOMS for a in ARMS for s in range(3)
               for f in [f'{a}-s{s}'] for slot in ('O','C','LAST')}
    audit_retrieval(data,bank,cache,dates,truth,lag,preds,targets,sd,threshold)
    for t in pd.read_csv(OUT/'VERIFIED_SOURCE_FIT_HASHES.csv').itertuples():
        assert digest(SRC/'manual_formal_runs_v112'/t.fit/t.file)==t.sha256
    begin=(OUT/'VERIFIED_SOURCE_FIT_HASHES.csv').stat().st_mtime
    end=(OUT/'DEVELOPMENT_FIGURE_SOURCE.npz').stat().st_mtime
    t=pd.read_csv(OUT/'TRAIN_IN_SAMPLE_PHASE_METRICS.csv')
    log=dict(torch=str(torch.__version__),cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(),
             cudnn=torch.backends.cudnn.version(),peak_allocated=torch.cuda.max_memory_allocated(),
             peak_reserved=torch.cuda.max_memory_reserved(),seconds=float(end-begin+time.perf_counter()-start),
             model_replay_seconds=float(end-begin),retrieval_seconds=time.perf_counter()-start,
             memory_scope='retrieval stage; model replay statistics not persisted before module import recovery',
             train_query_count=len(ds['Train']),train_in_sample_count=len(t)//18,
             train_unique_sample_count=t.raw.nunique(),checkpoint_count=27,replayed_cross_eval=len(r),
             weights_unchanged=True,formal_fit_count=0,optimizer_updates=0,backward_count=0,final_test='SEALED')
    (OUT/'EXECUTION_RECEIPT.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
    print('WP15-A retrieval diagnostic pass complete',flush=True)

if __name__=='__main__':main()
