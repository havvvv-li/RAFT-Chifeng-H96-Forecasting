import sys,json,csv
import numpy as np
import torch
import core
from assets import csv_out,write
from diagnose import domain_results,aggregate
from retrieval import Bank
from multiscale import MultiScale
sys.path.insert(0,str(core.WP11))
import run_first12 as wp

TARGET='Phys-v1.1-PVday0'

@torch.no_grad()
def main():
    torch.set_num_threads(2)
    old=core.development('ordinary-diagnostic',parent=True)
    new=core.development('ordinary-diagnostic')
    dates=[str(t)[:10] for t in new.times[core.N::96]]
    assert len(dates)==68
    baseline={}
    receipt=[]
    for mode in wp.MODES:
        power=[wp.channel_values(x.power,mode) for x in (old,new)]
        train=power[0][:core.N]
        assert np.array_equal(train,power[1][:core.N])
        sc=wp.Scaler.fit_train(train)
        blocks=[wp.dev_windows(torch.from_numpy(sc.transform(x)), 'Ordinary Val') for x in power]
        bank=wp.exact_bank(torch.from_numpy(sc.transform(train)))
        parts=[(*b,wp.valid_cache(b[0],bank)) for b in blocks]
        for seed in range(3):
            fid=f'WP11__{mode}__L720__m20__lr0.0001__s{seed}'
            d=core.WP11/'fits'/fid
            rec=json.loads((d/'FIT_RECEIPT.json').read_text(encoding='utf-8'))
            cp=d/'checkpoint/O.pt'
            pred=d/'DEVELOPMENT_PREDICTIONS.npz'
            assert core.digest(cp)==rec['outputs_sha256']['checkpoint/O.pt']
            assert core.digest(pred)==rec['outputs_sha256'][pred.name]
            state=torch.load(cp,weights_only=True,map_location='cpu')
            assert state['scaler_mean']==sc.mean.tolist() and state['scaler_scale']==sc.scale.tolist()
            model=wp.seed_model(mode,seed).eval()
            model.load_state_dict(state['model'])
            p0,p1=[sc.inverse(wp.predict(model,b)[0].numpy()) for b in parts]
            with np.load(pred,allow_pickle=False) as z:
                assert dates==list(z['ordinary_dates'])
                np.testing.assert_allclose(p0,z['O_ordinary_pred'],rtol=1e-5,atol=5e-4)
                delta=float(abs(p0-z['O_ordinary_pred']).max())
            channels=tuple(range(3)) if mode=='Multi' else (core.TARGETS.index(mode[4:]),)
            for j,c in enumerate(channels):
                for i,dt in enumerate(dates):
                    baseline['Ordinary Val',dt,c,mode,seed]=(p1[i,:,j],power[1].reshape(-1,96,len(channels))[263+i,:,j])
            np.savez_compressed(core.HERE/f'BASELINE_{mode}_{seed}.npz',prediction=p1,dates=dates,
                               target_version=TARGET,sha256=core.digest(cp))
            receipt.append(dict(mode=mode,seed=seed,checkpoint_sha256=core.digest(cp),parent_prediction_max_abs_delta=delta))
        del parts,bank
    csv_out(core.HERE/'WP11_BASELINE_REPLAY.csv',receipt)
    bank=Bank(new.power[:core.N],new.weather[:core.N],new.cal[:core.N],device='cuda')
    alt=core.solar(new.times)
    floor=.01*float(np.quantile(new.power[:core.N,1][(alt[:core.N]>0)&(new.power[:core.N,1]>0)],.95))
    top,metrics,support=domain_results(bank,new.power,new.weather,new.cal,alt,baseline,floor,'Ordinary Val')
    for r in metrics:r['target_version']=TARGET
    result=aggregate(metrics)
    for r in result:r['target_version']=TARGET
    csv_out(core.HERE/'ORDINARY_V11_LAYER_A_METRICS.csv',metrics)
    csv_out(core.HERE/'ORDINARY_V11_LAYER_A_SUMMARY.csv',result)
    csv_out(core.HERE/'ORDINARY_V11_LAYER_A_TOPK.csv',top)
    csv_out(core.HERE/'ORDINARY_V11_LAYER_A_SUPPORT.csv',support)
    write(core.HERE/'ORDINARY_REEVALUATION_RECEIPT.json',dict(target=TARGET,days=68,cold_evaluations=0,
        baseline_fits=len(receipt),ranking_rows=len(top),optimizer_updates=0))
    print('WP11 12 O slots and Layer A Ordinary reevaluated',flush=True)

if __name__=='__main__': main()

