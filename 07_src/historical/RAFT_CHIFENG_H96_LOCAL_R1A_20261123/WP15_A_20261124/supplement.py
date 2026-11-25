import hashlib, time
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
import torch
import psutil
from wp15_diagnose import (ROOT,SRC,OUT,ARMS,TARGETS,PERIODS,DOMS,L,H,read,save,digest,development,solar,
                      ready_model,configuration,model_state,metrics_rows,corr,rms,physical,pieces,decode)
from cache import query_indices, pack_windows
from multiscale import train_scale,pool

def stats(z):
    z=np.asarray(z,dtype=np.float64)
    return dict(shape='x'.join(map(str,z.shape)),mean=float(z.mean()),std=float(z.std()),
                rms=rms(z),temporal_rms=rms(np.diff(z,axis=-2)) if z.ndim>=2 and z.shape[-2]>1 else np.nan,
                finite=bool(np.isfinite(z).all()),
                corr_wind_pv=corr(z[...,0],z[...,1]) if z.shape[-1]==3 else np.nan,
                corr_wind_load=corr(z[...,0],z[...,2]) if z.shape[-1]==3 else np.nan,
                corr_pv_load=corr(z[...,1],z[...,2]) if z.shape[-1]==3 else np.nan)

@torch.inference_mode()
def main():
    started=time.perf_counter()
    dep=read(SRC/'DEPENDENCY_FINGERPRINTS.json')
    save('VERIFIED_DEPENDENCIES',[dict(file=k,expected=v,actual=digest(ROOT/k)) for k,v in dep['hashes'].items()])
    assert all(digest(ROOT/k)==v for k,v in dep['hashes'].items())
    cfg,_=configuration()
    data=development('formal-development')
    pm,ps=train_scale(data.power[:data.train_rows])
    wm,ws=train_scale(data.weather[:data.train_rows]); wm[5:7]=0;ws[5:7]=1
    torch.set_num_threads(2)
    def ten(a):return torch.as_tensor(a,device='cuda',dtype=torch.float32)
    def cpu(a):return a.detach().cpu().numpy()
    histories,links,records=[],[],[]
    seen=[]
    source={}
    p_npz=SRC/'FROZEN_RETRIEVAL_B1_B2/arrays.npz'
    with np.load(p_npz,allow_pickle=False) as z:
        for dom in DOMS: source[dom]={k:z[dom+'/'+k] for k in ('raw','ids','weights')}
    with np.load(OUT/'DEVELOPMENT_FIGURE_SOURCE.npz',allow_pickle=False) as z:
        figures=dict(z)
    arms={}
    for s in range(3):
        model=[ready_model(s,cfg,'cuda').eval() for _ in ARMS]
        sig=[hashlib.sha256(b''.join(cpu(v).tobytes() for k,v in m.state_dict().items()
                       if not k.startswith('retrieval.'))).hexdigest() for m in model]
        assert len(set(sig))==1
        for arm,m in zip(ARMS,model):
            reg=sum(p.numel() for p in m.parameters())
            no_ret=sum(p.numel() for k,p in m.named_parameters() if not k.startswith('retrieval.'))
            seen.append(dict(seed=s,arm=arm,common_initial_tensor_digest=sig[0],registered_parameters=reg,
                             structurally_active_parameters=no_ret if arm=='B0' else reg,
                             epoch1_raw_order_sha256=hashlib.sha256(np.random.default_rng(s*100000+1).
                                 permutation(24433).astype('<i8').tobytes()).hexdigest()))
            arms[arm,s]=m
    save('FAIRNESS_INITIALIZATION',seen)
    selection=read(SRC/'manual_formal_runs_v112'/'SELECTION.json')
    for dom,case in source.items():
        q=case['raw']; targets=q[:,None]+L+np.arange(H); dates=figures[dom+'/dates']
        p,w,u,c=pack_windows(data,q)
        for t,target in enumerate(TARGETS):
            y=figures[dom+'/truth'][:,:,t]
            for field,z in [('temperature',u[:,:,0]),('wind_speed',u[:,:,4]),('diffuse',u[:,:,7]),
                            ('wind_dir_sin',u[:,:,5]),('wind_dir_cos',u[:,:,6])]:
                for d,i in [('ALL',slice(None))]+[(date,slice(k,k+1)) for k,date in enumerate(dates)]:
                    de=lambda a:a[i]-a[i].mean(1,keepdims=True)
                    histories.append(dict(domain=dom,date=d,target=target,field=field,level_corr=corr(y[i].mean(1),z[i].mean(1)),
                                          shape_corr=corr(de(y),de(z)),ramp_corr=corr(np.diff(y[i]),np.diff(z[i]))))
        for entry in selection['results']:
            f=entry['fit']; arm=entry['arm']; seed=entry['seed'];m=arms[arm,seed]
            d0=SRC/'manual_formal_runs_v112'/f
            ident=read(d0/'COMPLETE.json')['identity']
            for slot in ('O','C'):
                m.load_state_dict(model_state(d0/(slot+'.pt'),ident)['weights'])
                bundle=defaultdict(list)
                names=('Power','HistoryWeather','Oracle','Calendar')
                for i in range(0,len(q),16):
                    pos=np.arange(i,min(i+16,len(q)))
                    x=(ten((p[pos]-pm)/ps),ten((w[pos]-wm)/ws),ten((u[pos]-wm)/ws),ten(c[pos]))
                    ctx=pieces(m,x)
                    last,a,b,fu,cal=ctx
                    last_avg=(a[:,:,-1],a.mean(-1),b[:,:,-1],b.mean(-1))
                    gs=m.global_mix(torch.cat(last_avg,dim=1))
                    idslist=[]; wlist=[]; cov=[]
                    def stage(name,v,**attrs):
                        links.append(dict(fit=f,slot=slot,domain=dom,batch=i,layer=name,**attrs,**stats(v)))
                    if arm!='B0':
                        aidx=ARMS.index(arm)-1
                        for gi,g in enumerate(PERIODS):
                            ids,ww,v,_,_=physical(data,pos,case,aidx,gi,ps)
                            pv=pool(v,g); norm=(pv-pm)/ps
                            off=norm-norm[...,-1:,:]
                            agg=np.einsum('btk,btkhc->bthc',ww,off)
                            idslist.append(ids); wlist.append(ww); cov.append(ten(agg))
                            proj=m.retrieval.projections[gi](cov[-1].transpose(-1,-2)).transpose(-1,-2)
                            for trg,t in enumerate(TARGETS):
                                for name,arr in [('RawValue',v),('PooledValue',pv),('NormalizedValue',norm),
                                                 ('OffsetValue',off),('AggregatedValue',agg),('ProjectedValue',cpu(proj))]:
                                    stage(name,arr[:,trg],period=g,target=t)
                        j=m.retrieval(cov)
                        stage('FusedValue',cpu(j))
                    else:
                        j=x[0].new_zeros((len(pos),3,H,3))
                        for key,arr in zip(names,x): stage(key+'_input',cpu(arr))
                        for key,arr in zip(names,ctx[1:]):stage(key+'_encoded',cpu(arr.transpose(1,2)))
                        for key,arr in zip(('PowerLast','PowerMean','WeatherLast','WeatherMean'),last_avg):stage(key,cpu(arr))
                        stage('GlobalHistory',cpu(gs))
                    for k,t in enumerate(TARGETS):
                        loc=m.local[k](a[:,:,-1])[:,:,None].expand(-1,-1,H)
                        combined=torch.cat((gs[:,:,None].expand(-1,-1,H),fu,cal,loc,j[:,k].transpose(1,2)),dim=1)
                        if arm=='B0':stage('LocalHistory',cpu(loc.transpose(1,2)),target=t)
                        stage('DecoderInput',cpu(combined.transpose(1,2)),target=t)
                    base=decode(m,ctx,j)
                    stage('NormalizedForecast',cpu(base))
                    stage('BeforeAddQueryOffset',cpu(base-last))
                    bundle['matched'].append(cpu(base)*ps+pm)
                    if arm!='B0':
                        for name,zz in [('retrieval_plus_1pct',decode(m,ctx,j*1.01)),
                                        ('oracle_rep_plus_1pct',decode(m,(last,a,b,fu*1.01,cal),j))]:
                            bundle[name].append(cpu(zz)*ps+pm)
                        for rs in (4202,4203):
                            mismatched=[]
                            for g,(ix,wg,period) in enumerate(zip(idslist,wlist,PERIODS)):
                                moved=ix.copy()
                                for k,raw in enumerate(q[pos]):
                                    stop=min(data.train_rows-L-H+1,int(raw)-H)
                                    for t in range(3):
                                        gen=np.random.default_rng([rs,int(raw),g,t])
                                        moved[k,t]=(moved[k,t]+int(gen.integers(1,stop)))%stop
                                v=data.power[moved[...,None]+L+np.arange(H)]
                                v=pool((v-pm)/ps,period)
                                mismatched.append(ten(np.einsum('btk,btkhc->bthc',wg,v-v[...,-1:,:])))
                            bundle[f'I3_mismatch_{rs}'].append(cpu(decode(m,ctx,m.retrieval(mismatched)))*ps+pm)
                    else:
                        alt=(pos+1)%len(q)
                        for ix,name in ((0,'power'),(1,'history_weather')):
                            datax=p if ix==0 else w
                            mu,sd=(pm,ps) if ix==0 else (wm,ws)
                            for h in (6,24,72):
                                v=x[ix].clone()
                                v[:,:-4*h]=ten((datax[alt,:-4*h]-mu)/sd)
                                xx=tuple(v if k==ix else tt for k,tt in enumerate(x))
                                bundle[f'{name}_replace_before_last_{h}h'].append(cpu(decode(m,pieces(m,xx),j))*ps+pm)
                matched=np.concatenate(bundle.pop('matched'))
                original=figures[f'{dom}/{f}/{slot}']
                np.testing.assert_allclose(matched,original,rtol=1e-5,atol=.0005)
                for name,arrays in bundle.items():
                    z=np.concatenate(arrays)
                    for row in metrics_rows(figures[dom+'/truth'],z,ps,
                      dict(fit=f,arm=arm,seed=seed,slot=slot,domain=dom,variant=name),dates,daily=True):
                        t=TARGETS.index(row['target'])
                        ind=slice(None) if row['date']=='ALL' else list(dates).index(row['date'])
                        row['prediction_delta_rmse']=rms((z-original)[ind,...,t])
                        records.append(row)
    save('TRUE_WEATHER_POWER_ASSOCIATIONS',histories)
    save('CHECKPOINT_LAYER_TRACE',links)
    save('SUPPLEMENTAL_FROZEN_INTERVENTIONS',records)
    print(f'Supplement completed in {time.perf_counter()-started:.2f}s; max GPU {torch.cuda.max_memory_allocated()} bytes; current RSS {psutil.Process().memory_info().rss}',flush=True)

if __name__=='__main__':main()
