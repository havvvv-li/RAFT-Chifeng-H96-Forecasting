from pathlib import Path
p=Path('runner.py')
x=p.read_text(encoding='utf-8')
def swap(old,new):
 global x
 assert old in x,old
 x=x.replace(old,new,1)
swap("import math","import math,os\nfrom uuid import uuid4\nfrom zipfile import ZipFile,ZIP_STORED")
swap("from assets import csv_out,write","from assets import csv_out,write\nfrom identity import dependencies\nfrom hashlib import sha256")
swap("HERE.parent.parent/'ECF_DATA_ROOT","HERE.parent.parent.parent/'ECF_DATA_ROOT")
swap("SCOPE='WP14-FIT-B012-S0-S2'","SCOPE='WP14-FIT-V11-B012-S0-S2'\nTARGET='Phys-v1.1-PVday0'")
swap("c['target']!='Phys-v1'","c['target']!=TARGET")
a=x.index("    receipt=read(HERE/'D4_DIAGNOSTIC_RECEIPT.json')")
b=x.index("def ready_model",a)
x=x[:a]+'''    evidence=read(HERE/'FINAL_ACCEPTANCE.json')
    if evidence.get('status')!='ENGINEERING_READY' or evidence.get('real_updates')!=0:
        raise PermissionError('PREPARATION_ONLY: release has not passed engineering acceptance')
    if dependencies()!=read(HERE/'DEPENDENCY_FINGERPRINTS.json'):
        raise PermissionError('Dependency fingerprints differ')

'''+x[b:]
a=x.index('def atomic_save(');b=x.index('def snapshot(',a)
x=x[:a]+'''def atomic_save(p,data):
    tmp=p.with_name(p.name+'.stage.'+uuid4().hex)
    try:
        with tmp.open('xb') as f:
            if p.name=='LAST.pt':
                buf=io.BytesIO()
                torch.save(data,buf)
                payload=buf.getvalue()
                with ZipFile(f,'w',compression=ZIP_STORED) as z:
                    z.writestr('state.pt',payload)
                    z.writestr('SHA256',sha256(payload).hexdigest())
            else:
                torch.save(data,f)
            f.flush()
            os.fsync(f.fileno())
        tmp.replace(p)
    except BaseException:
        if tmp.exists():
            tmp.rename(tmp.with_name(tmp.name+'.quarantine'))
        raise

def isolate_checkpoint_staging(d):
    for path in d.glob('*.stage.*'):
        if not path.name.endswith('.quarantine'):
            path.rename(path.with_name(path.name+'.quarantine'))

'''+x[b:]
swap("    current=torch.load(p,weights_only=True,map_location='cpu')","""    with ZipFile(p) as z:
        data=z.read('state.pt')
        if sha256(data).hexdigest()!=z.read('SHA256').decode():
            raise ValueError('Checkpoint payload fingerprint differs')
    current=torch.load(io.BytesIO(data),weights_only=True,map_location='cpu')""")
swap("pv_day_rmse=float(np.sqrt((err[:,:,1][daylight]**2).mean())))","""pv_day_rmse=float(np.sqrt((err[:,:,1][daylight]**2).mean())),
                pv_day_ramp_mae=float(np.abs(np.diff(err[:,:,1],axis=1))[daylight[:,1:]&daylight[:,:-1]].mean()))""")
a=x.index('def ordinary_reference');b=x.index('def run_fit(',a)
x=x[:a]+'''def ordinary_reference(seed,info):
    y,day,_,dates=info['Ordinary Val']
    path=HERE/f'BASELINE_Multi_{seed}.npz'
    with np.load(path,allow_pickle=False) as z:
        if str(z['target_version'])!=TARGET or list(z['dates'])!=list(dates):
            raise ValueError('Baseline validation identity differs')
        if z['prediction'].shape!=y.shape or not np.isfinite(z['prediction']).all():
            raise ValueError('Baseline predictions invalid')
        return errors(y,z['prediction'],day)

def ordinary_pass(candidate,baseline,*,candidate_target,baseline_target,candidate_dates,baseline_dates):
    a_dates=list(candidate_dates)
    if (candidate_target!=TARGET or baseline_target!=TARGET or not a_dates
        or a_dates!=list(baseline_dates) or len(a_dates)!=len(set(a_dates))):
        return False
    metrics={'mae':(3,),'rmse':(3,),'ramp_mae':(3,),
             'pv_day_mae':(),'pv_day_rmse':(),'pv_day_ramp_mae':()}
    for key,shape in metrics.items():
        if key not in candidate or key not in baseline:return False
        a,b=np.asarray(candidate[key],dtype=float),np.asarray(baseline[key],dtype=float)
        if (a.shape!=shape or b.shape!=shape or not np.isfinite(a).all() or not np.isfinite(b).all()
            or np.any(a<0) or np.any(b<0) or np.any(a>1.05*b)):
            return False
    return True

'''+x[b:]
swap("scope=SCOPE,target='Phys-v1'","scope=SCOPE,target=TARGET")
swap("    d.mkdir(exist_ok=True)\n    model=","    d.mkdir(exist_ok=True)\n    isolate_checkpoint_staging(d)\n    model=")
swap("    elif any(d.iterdir()):","    elif any(not p.name.endswith('.quarantine') for p in d.iterdir()):")
swap("        grad_max=0.0","        grad_max=0.0\n        scale_grad=None")
swap("            loss.backward()","            loss.backward()\n            sg=model.retrieval.scale_logits.grad\n            scale_grad=sg.detach().cpu().tolist() if sg is not None else None")
swap("lr=rate(c,epoch),train_mse=sq/count,grad_max=grad_max)","lr=rate(c,epoch),train_mse=sq/count,grad_max=grad_max,\n                    last_batch_scale_gradient=scale_grad)")
swap("slots[slot]=dict(epoch=epoch,key=list(key),weights=snapshot(model))","slots[slot]=dict(epoch=epoch,key=list(key),weights=snapshot(model),last_batch_scale_gradient=scale_grad)")
swap("    estimates,arr,cross={}, {}, []","    estimates,arr,cross,scale_audit={}, {}, [], []")
swap("        atomic_save(d/f'{slot}.pt',dict(identity=reference,**selected))","""        atomic_save(d/f'{slot}.pt',dict(identity=reference,**selected))
        alpha=model.retrieval.scale_weights().detach().cpu().numpy() if arm!='B0' else None
        if alpha is not None and (not np.isfinite(alpha).all() or not np.allclose(alpha.sum(1),3)):
            raise ValueError('Scale weights invalid')
        scale_audit.append(dict(fit=row['fit_id'],seed=seed,slot=slot,epoch=selected['epoch'],
                         targets=['Wind','PV','Load'],periods=['P4','P2','P1'],
                         alpha=None if alpha is None else alpha.tolist(),
                         sum=None if alpha is None else alpha.sum(1).tolist(),
                         finite=None if alpha is None else bool(np.isfinite(alpha).all()),
                         last_batch_gradient=selected['last_batch_scale_gradient']))
""")
swap("    write(d/'CHECKPOINT_CROSS_EVALUATION.json',cross)","    write(d/'CHECKPOINT_CROSS_EVALUATION.json',cross)\n    write(d/'SCALE_WEIGHTS_O_C.json',scale_audit)")
a=x.index("    z={k:(np.asarray(comp[k])");b=x.index("    selection=dict",a)
x=x[:a]+'''    dates=info['Ordinary Val'][3]
    eligible=ordinary_pass(comp,ref,candidate_target=TARGET,baseline_target=TARGET,
                           candidate_dates=dates,baseline_dates=dates)
'''+x[b:]
swap("ordinary_reference='WP11 Multi Checkpoint-O matched seed'","ordinary_reference='Reevaluated WP11 Multi Checkpoint-O matched seed and derived target'")
swap("if p.is_file()}\n    write(done","if p.is_file() and not p.name.endswith('.quarantine')}\n    write(done")
swap("out=HERE/'manual_formal_runs'","out=HERE/'manual_formal_runs_v11'")
swap("p=out/'RETRIEVAL_B1_B2.npz'","p=out/'RETRIEVAL_B1_B2'")
swap("cache_hash=digest(p)","cache_hash=digest(p/'COMPLETE.json')")
p.write_text(x,encoding='utf-8')
p=Path('B0_B1_B2_CONFIG.yaml')
s=p.read_text(encoding='utf-8').replace('"target": "Phys-v1"','"target": "Phys-v1.1-PVday0"')
p.write_text(s,encoding='utf-8')

