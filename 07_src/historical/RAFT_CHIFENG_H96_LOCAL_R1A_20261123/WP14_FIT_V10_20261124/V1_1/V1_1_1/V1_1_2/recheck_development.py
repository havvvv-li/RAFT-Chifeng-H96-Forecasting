"""Freeze the Ordinary result before the single Cold retrieval-only confirmation."""
import sys,json
import numpy as np
import torch
import core
from assets import csv_out,write
from diagnose import domain_results,aggregate,value_metrics
from retrieval import Bank,Query,ranking
sys.path.insert(0,str(core.WP11))
import run_first12 as wp

TARGET='Phys-v1.1-PVnonneg'

@torch.inference_mode()
def baselines(old,new):
    dates=[str(t)[:10] for t in new.times[core.N::96]]
    assert len(dates)==68
    baseline={}
    receipt=[]
    for mode in wp.MODES:
        power=[wp.channel_values(x.power,mode) for x in (old,new)]
        # The learned WP11 checkpoints keep their original standardizer. The new WP14
        # diagnostics and fits use the newly fitted Train-only scaler instead.
        if mode.startswith('Uni-'):
            indices=(core.TARGETS.index(mode[4:]),)
        else:indices=tuple(range(3))
        for seed in range(3):
            fid=f'WP11__{mode}__L720__m20__lr0.0001__s{seed}'
            d=core.WP11/'fits'/fid
            rec=json.loads((d/'FIT_RECEIPT.json').read_text(encoding='utf-8'))
            cp=d/'checkpoint/O.pt'
            assert core.digest(cp)==rec['outputs_sha256']['checkpoint/O.pt']
            state=torch.load(cp,weights_only=True,map_location='cpu')
            sc=wp.Scaler(np.array(state['scaler_mean']),np.array(state['scaler_scale']))
            if seed==0:
                scaler=(tuple(sc.mean),tuple(sc.scale))
                parts=[]
                for values in power:
                    t=torch.from_numpy(sc.transform(values))
                    windows=wp.dev_windows(t,'Ordinary Val')
                    bank=wp.exact_bank(t[:core.N])
                    parts.append((*windows,wp.valid_cache(windows[0],bank)))
                    del bank
            assert (tuple(sc.mean),tuple(sc.scale))==scaler
            model=wp.seed_model(mode,seed).eval()
            model.load_state_dict(state['model'])
            p0,p1=[sc.inverse(wp.predict(model,b)[0].numpy()) for b in parts]
            p=core.PARENT_V11/f'BASELINE_{mode}_{seed}.npz'
            with np.load(p,allow_pickle=False) as z:
                assert dates==list(z['dates'])
                np.testing.assert_allclose(p0,z['prediction'],rtol=1e-5,atol=5e-4)
                delta=float(abs(p0-z['prediction']).max())
            for j,c in enumerate(indices):
                for i,dt in enumerate(dates):
                    baseline['Ordinary Val',dt,c,mode,seed]=(p1[i,:,j],power[1].reshape(-1,96,len(indices))[263+i,:,j])
            np.savez_compressed(core.HERE/f'BASELINE_{mode}_{seed}.npz',prediction=p1,dates=dates,
                               target_version=TARGET,sha256=core.digest(cp))
            receipt.append(dict(mode=mode,seed=seed,checkpoint_sha256=core.digest(cp),
                           parent_prediction_max_abs_delta=delta,normalizer='frozen WP11 checkpoint Train-only scaler'))
        del parts
    csv_out(core.HERE/'WP11_BASELINE_REPLAY.csv',receipt)
    return baseline

@torch.inference_mode()
def main():
    path=core.HERE
    marker=path/'COLD_CONFIRMATION_STARTED.json'
    if marker.exists():raise PermissionError('Cold confirmation already started')
    torch.set_num_threads(2)
    old=core.development('ordinary-diagnostic',audit_parent=True)
    new=core.development('ordinary-diagnostic')
    reference=baselines(old,new)
    bank=Bank(new.power[:core.N],new.weather[:core.N],new.cal[:core.N],device='cuda')
    altitude=core.solar(new.times)
    pv_floor=.01*float(np.quantile(new.power[:core.N,1][(altitude[:core.N]>0)&(new.power[:core.N,1]>0)],.95))
    top,metric,support=domain_results(bank,new.power,new.weather,new.cal,altitude,reference,pv_floor,'Ordinary Val')
    for r in metric:r['target_version']=TARGET
    result=aggregate(metric)
    for r in result:r['target_version']=TARGET
    csv_out(path/'ORDINARY_LAYER_A_METRICS.csv',metric)
    csv_out(path/'ORDINARY_LAYER_A_SUMMARY.csv',result)
    csv_out(path/'ORDINARY_LAYER_A_TOPK.csv',top)
    csv_out(path/'ORDINARY_LAYER_A_SUPPORT.csv',support)
    chosen={}
    for t in core.TARGETS:
        region='daylight' if t=='PV' else 'all'
        available=[r for r in result if r['target']==t and r['group'] in {f'D{i}' for i in range(8)} and r['segment']==region]
        best=min(available,key=lambda r:(r['rmse'],r['ramp_mae'],r['group'],r['k']))
        chosen[t]={k:best[k] for k in ('group','k','rmse','segment')}
    write(path/'ORDINARY_RECONFIRMATION.json',dict(target_version=TARGET,chosen=chosen,ordinary_days=68,
              ranking_rows=len(top),cold_model_predictions=0,optimizer_updates=0))
    expect={'Wind':'D4','PV':'D4','Load':'D0'}
    if any(v['group']!=expect[t] or v['k']!=20 for t,v in chosen.items()):
        raise ValueError(f'Frozen routing or K differs, Cold confirmation blocked: {chosen}')
    with marker.open('x',encoding='utf-8') as f:
        json.dump(dict(ordinary_sha256=core.digest(path/'ORDINARY_RECONFIRMATION.json'),config=chosen),f)
    full=core.development('formal-development')
    sun=core.solar(full.times)
    raw_metric=[]
    for t in range(core.ORDINARY_END,core.END,96):
        q=Query(t-core.L,full.power[t-core.L:t],full.weather[t-core.L:t],full.weather[t:t+96],full.cal[t:t+96])
        comp=bank.components(q)
        for j,name in enumerate(core.TARGETS):
            rule=chosen[name]
            chosen_rank=ranking(bank,q,rule['group'],j,components=comp)
            d0=ranking(bank,q,'D0',j,components=comp)
            def p(rank):return np.einsum('k,khc->hc',rank.weights(20),bank.joint(rank.value_ids))[:,j]
            for tag,pred in [(rule['group'],p(chosen_rank)),*([('D0',p(d0))] if rule['group']!='D0' else []),
                             ('lag96',full.power[t-96:t,j])]:
                for seg in (['all','daylight'] if j==1 else ['all']):
                    mask=sun[t:t+96]>0 if seg=='daylight' else np.ones(96,bool)
                    r=value_metrics(pred,full.power[t:t+96,j],mask,bank.pscale[j],pv_floor if j==1 else None)
                    raw_metric.append(dict(date=str(full.times[t])[:10],target=name,group=tag,segment=seg,**r))
    csv_out(path/'COLD_FROZEN_RETRIEVAL_CONFIRMATION.csv',raw_metric)
    write(path/'DEVELOPMENT_RECHECK_RECEIPT.json',dict(ordinary_days=68,cold_days=3,cold_events=1,cold_passes=1,
          target=TARGET,chosen=chosen,cold_model_predictions=0,optimizer_updates=0,lag96_recomputed=True))
    print('PASS WP11 O baseline, Ordinary D0-D7, one selected Cold retrieval pass',chosen,flush=True)

if __name__=='__main__':main()

