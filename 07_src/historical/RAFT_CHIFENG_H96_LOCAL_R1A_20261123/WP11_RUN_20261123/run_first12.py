"""WP11-RUN V1.1: separate preflight and researcher-only formal dispatch."""
from pathlib import Path
from datetime import datetime,timezone
from hashlib import sha256
from io import BytesIO
from itertools import product
from time import perf_counter
from zipfile import ZipFile
import argparse,csv,gc,json,math,sys
import numpy as np
import psutil
import torch

OUT=Path(__file__).resolve().parent
ROOT=OUT.parent
PREP=ROOT/'WP11_20261123'
PACK=OUT/'workpackage_v1_1'
BATCH_NAME='WP11-LR1E4-FIRST12'
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(PREP))
from wp11_runner import L,H,N,SIZE,COMMIT,StrideWindows,training_loader,exact_bank,evaluation_index
from src.data import MODES, Scaler,channel_values
from src.raft import RAFT
from src.phys import PHYS_SHA,LABEL_SHA,decode_phys
from src.runner import Checkpoints,metrics,type1_after_epoch
from src.evaluation import stratified_metrics
from src.plan import Fit
from src.formal_runner import PHYS_PATH,LABEL_PATH,check_labels,development_strata,write_record,file_digest

STEPS=764
EPOCHS=10
LR=.0001
TOTAL=7640
ENV=Path(r'D:\ProgramData\anaconda\envs\pytorch\python.exe')
FROZEN={'WP11_CANDIDATE_CONFIGS.yaml':'6a4a97880cf46eccc3c933dbe810f6fbe16d7bc838e5585629e7084485289c31',
 'WP11_CANDIDATE_TASK_REGISTRY.csv':'b5fddb07937aefaf15ed64e378bdc9a7834ecb3dc38e0844e96bed6704369d0e',
 'TRAIN_QUERY_STRIDE1_INDEX_L720.csv':'a6ed5b5118eab61175e56e84a8bbf0935c6df311a8b1732e7af8358bf1d39f22',
 'MEMORY_BANK_STRIDE1_INDEX.csv':'882669ad769e7a911cef7aba5489940d4173ddf2db96d371e1789325adc448ce',
 'wp11_runner.py':'38be7b954673cffd0e3d40ab3e2b32c1c7aebb9a1448bbd2c48b982a20960bd0'}

def now(): return datetime.now(timezone.utc).isoformat()
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def emit(p,data,columns=None):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=columns or list(data[0]))
        w.writeheader();w.writerows(data)
def locked(p):
    if p.resolve()!=p:raise PermissionError('Redirected path forbidden')
    return p

def whitelist(data,reg):
    want=[f'WP11__{m}__L720__m20__lr0.0001__s{s}' for m,s in product(MODES,range(3))]
    if [x['fit_id'] for x in data]!=want:raise PermissionError('Exact first-12 whitelist mismatch')
    by={x['fit_id']:x for x in reg}
    if len(by)!=36:raise PermissionError('Frozen registry count differs')
    for x in data:
        y=by[x['fit_id']]
        for k in ['mode','lr','seed','L','H']:
            assert x[k]==y[k]
        assert (x['lr'],x['train_query_count'],x['batch_size'],x['batches_per_epoch'],x['epochs'],x['updates_per_fit'])==('0.0001','24433','32','764','10','7640')
    return data

def preflight():
    if Path(sys.executable).resolve()!=ENV.resolve() or sys.version_info[:3]!=(3,10,18):
        raise RuntimeError('The pinned Python 3.10.18 is required')
    if torch.__version__!='2.2.2+cu121' or torch.version.cuda!='12.1' or not torch.cuda.is_available():
        raise RuntimeError('Pinned CUDA environment unavailable')
    gpu=torch.cuda.get_device_properties(0)
    if gpu.name!='NVIDIA GeForce RTX 3050 Laptop GPU' or not (3900*2**20<=gpu.total_memory<=4200*2**20):
        raise RuntimeError('Unexpected GPU')
    torch.set_num_threads(2)
    for line in (PACK/'10_SHA256_MANIFEST.txt').read_text(encoding='utf-8').splitlines():
        checksum,name=line.split('  ',1)
        assert file_digest(locked(PACK/name))==checksum
    zipfile=PREP.with_suffix('.zip')
    zh=file_digest(zipfile)
    assert zh=='ecf9c87e396ae30db2c881c8d3658109605e9d91e7f9e57a9d234f2598ab1786'
    with ZipFile(zipfile) as archive:
        for name,h in FROZEN.items():
            assert file_digest(locked(PREP/name))==sha256(archive.read(name)).hexdigest()==h
    assert file_digest(locked(ROOT/'evidence/upstream/layers/Retrieval.py'))=='cd5b4c7d269a3682aaa630cef7ed5bbb8aa6dac7c812687655b227ff33b60434'
    assert file_digest(locked(ROOT/'src/raft.py'))==read(ROOT/'LOCAL_R1A_APPROVAL.json')['artifacts']['src/raft.py']
    assert file_digest(locked(LABEL_PATH))==LABEL_SHA
    data=whitelist(rows(PACK/'04_FIRST_BATCH_12_FIT_IDS.csv'),rows(PREP/'WP11_CANDIDATE_TASK_REGISTRY.csv'))
    return data,dict(python=sys.version.split()[0],executable=sys.executable,torch=str(torch.__version__),
        cuda=torch.version.cuda,cudnn=torch.backends.cudnn.version(),gpu=gpu.name,total_gpu_bytes=gpu.total_memory,
        runner_sha256=file_digest(Path(__file__).resolve()),wp11_zip_sha256=zh,phys_sha256=PHYS_SHA,label_sha256=LABEL_SHA,
        v1_1_manifest_sha256=file_digest(PACK/'10_SHA256_MANIFEST.txt'))

def asset_bytes():
    p=locked(PHYS_PATH)
    payload=p.read_bytes()
    if sha256(payload).hexdigest()!=PHYS_SHA:raise ValueError('Frozen Phys hash mismatch')
    return payload

def prefix_array(z,name,dims,dtype,count):
    with z.open(name+'.npy') as f:
        version=np.lib.format.read_magic(f)
        shape,fortran,actual=np.lib.format._read_array_header(f,version)
        if shape!=dims or fortran or actual!=np.dtype(dtype):
            raise ValueError(f'Invalid {name} header')
        size=count*math.prod(dims[1:])*actual.itemsize
        raw=f.read(size)
        if len(raw)!=size:raise ValueError(f'Truncated Train {name}')
        return np.frombuffer(raw,dtype=actual).reshape((count,*dims[1:]))

def train_prefix(payload,n=N):
    with ZipFile(BytesIO(payload)) as z:
        values=prefix_array(z,'values',(334*96,17),'float64',n)[:,:3].copy()
        dates=prefix_array(z,'time',(334*96,),'datetime64[m]',n)
    assert np.array_equal(dates,np.datetime64('2022-01-01T00:00')+np.arange(n)*np.timedelta64(15,'m'))
    assert np.isfinite(values).all()
    return values

def seed_model(mode,seed):
    torch.manual_seed(seed)
    return RAFT(L,3 if mode=='Multi' else 1,20).cuda()

def dev_windows(values,domain):
    ws=evaluation_index(domain)
    x=torch.stack([values[w.start:w.target] for w in ws])
    y=torch.stack([values[w.target:w.end] for w in ws])
    dates=[(w.target,w.end) for w in ws]
    return x,y,dates

@torch.no_grad()
def train_cache(ds,bank):
    buf=tuple(torch.empty(len(ds),96//g,ds.train.shape[1]) for g in bank.period_num)
    seen=torch.zeros(len(ds),dtype=torch.bool)
    for i in range(0,len(ds),32):
        j=min(i+32,len(ds))
        ix=torch.arange(i,j)
        x=torch.stack([ds[k][1] for k in range(i,j)]).cuda()
        z=bank.retrieve(x,ix,train=True)
        assert z.shape==(3,j-i,96,ds.train.shape[1]) and z.isfinite().all().item()
        for k,g in enumerate(bank.period_num):buf[k][ix]=z[k,:,::g].cpu()
        seen[ix]=True
    assert seen.all()
    return buf

@torch.no_grad()
def valid_cache(x,bank):
    parts=[[] for _ in bank.period_num]
    for b in x.split(32):
        z=bank.retrieve(b.cuda(),torch.zeros(len(b),dtype=torch.long),train=False)
        assert z.isfinite().all().item()
        for k,g in enumerate(bank.period_num):parts[k].append(z[k,:,::g].cpu())
    return tuple(torch.cat(a) for a in parts)

def pick(cache,ix):
    return tuple(x[ix].cuda() for x in cache)

def digest_state(model):
    return sha256(b''.join(x.detach().cpu().contiguous().numpy().tobytes() for x in model.state_dict().values())).hexdigest()

def memory():
    d=psutil.Process().memory_info()
    return dict(rss_bytes=d.rss,process_peak_bytes=d.peak_wset,allocated=torch.cuda.max_memory_allocated(),reserved=torch.cuda.max_memory_reserved())

def finite(t):
    if not bool(torch.isfinite(t).all()):raise FloatingPointError('NaN/Inf detected')
def grad_norm(grads):
    z=torch.stack([g.detach().square().sum() for g in grads]).sum().sqrt()
    finite(z);return z.item()

def time_sync():
    torch.cuda.synchronize()
    return perf_counter()

def dry_one(mode,raw):
    vals=channel_values(raw,mode)
    s=Scaler.fit_train(vals)
    t=torch.from_numpy(s.transform(vals)); assert len(t)==N
    ds=StrideWindows(t);assert len(ds)==SIZE
    torch.cuda.reset_peak_memory_stats();begin=time_sync()
    bank=exact_bank(t);tbank=time_sync()-begin
    t0=time_sync();cache=train_cache(ds,bank);tcache=time_sync()-t0
    paths=[]
    rng=np.random.default_rng(20261123)
    check=[np.arange(32),np.arange(SIZE//2,SIZE//2+32),np.arange(SIZE-32,SIZE),rng.choice(SIZE,32,replace=False)]
    model=seed_model(mode,0);before=digest_state(model)
    for label,indices in zip(('first','middle','last','random'),check):
        ix=torch.as_tensor(indices)
        batches=[ds[int(i)] for i in ix]
        x=torch.stack([r[1] for r in batches]).cuda();y=torch.stack([r[2] for r in batches]).cuda()
        v=pick(cache,ix)
        with torch.no_grad():
            direct=bank.retrieve(x,ix,train=True)
            # Different batch membership may change FP32 GEMM last bits.
            for slot,g in enumerate(bank.period_num):torch.testing.assert_close(v[slot],direct[slot,:,::g],rtol=2e-5,atol=1e-5)
        t0=time_sync()
        p=model(x,v);assert p.shape==y.shape
        loss=(p-y).square().mean();finite(loss)
        g=torch.autograd.grad(loss,tuple(model.parameters()))
        norm=grad_norm(g)
        if norm<=0:raise ArithmeticError('Zero gradient')
        seconds=time_sync()-t0
        paths.append(dict(mode=mode,batch=label,raw_count=len(ix),gradient_norm=norm,batch_forward_backward_seconds=seconds,status='PASS'))
    after=digest_state(model);assert after==before
    return dict(mode=mode,status='PASS',candidates=bank.n_train,queries=len(ds),cache_shapes=[list(x.shape) for x in cache],
               bank_seconds=tbank,retrieval_seconds=tcache,seconds=time_sync()-begin,**memory(),
               before_weight_sha256=before,after_weight_sha256=after,optimizer_updates=0),paths

def dry(env):
    path=OUT/'dryrun';path.mkdir(exist_ok=False)
    write_record(path/'RUN.json',dict(command=sys.argv,started=now(),**env))
    raw=train_prefix(asset_bytes())
    done=[];checks=[]
    try:
        for mode in MODES:
            print(now(),'DRYRUN_START',mode,flush=True)
            line,sub=dry_one(mode,raw)
            done.append(line);checks.extend(sub)
            emit(path/'DRYRUN_MODE_RESULTS.csv',done);emit(path/'RAW_INDEX_ALIGNMENT_TEST.csv',checks)
            print(now(),'DRYRUN_PASS',mode,line['retrieval_seconds'],flush=True)
            gc.collect();torch.cuda.empty_cache()
    except Exception as exc:
        write_record(path/'FAILED.json',dict(time=now(),type=type(exc).__name__,reason=str(exc),formal_fits_started=0))
        raise
    write_record(path/'PASSED.json',dict(time=now(),mode_list=list(MODES),env=env,optimizer_updates=0,
                  train_target_rows=N,ordinary_rows=0,cold_rows=0,final_test_access_count=0,
                  dryrun_results_sha256=file_digest(path/'DRYRUN_MODE_RESULTS.csv')))

@torch.no_grad()
def predict(model,block):
    x,y,_,cache=block
    pred=torch.cat([model(x[i:i+32].cuda(),pick(cache,slice(i,i+32))).cpu() for i in range(0,len(x),32)])
    finite(pred)
    return pred,y

def finish_report(d,spec,ck,model,scaler,dev,labels,night):
    a=[]; daily=[];groups=[];chunks={};extra=[]
    names=['Wind','PV','Load'] if spec.mode=='Multi' else [spec.mode.split('-')[1]]
    for slot in ('O','C','final'):
        state=ck.restore(slot,model)
        for domain,block in dev.items():
            p,y=predict(model,block)
            pp=torch.from_numpy(scaler.inverse(p.numpy()))
            yy=torch.from_numpy(scaler.inverse(y.numpy()))
            score=metrics(pp,yy)
            spans=block[2]; date=[str(np.datetime64('2022-01-01')+np.timedelta64(i//96,'D')) for i,j in spans]
            for j,name in enumerate(names):
                id=dict(checkpoint=slot,epoch=state['epoch'],domain=domain,target=name)
                err=pp[:,:,j]-yy[:,:,j]
                ramp=err.diff(dim=1)
                a.append(dict(**id,**{k:score[k][j] for k in ('mae','rmse','mse','r2','ramp_mae')},
                              ramp_rmse=ramp.square().mean().sqrt().item(),normalized_mse=(p-y).square().mean().item()))
                for i,dt in enumerate(date):
                    e=err[i];daily.append(dict(**id,date=dt,mae=e.abs().mean().item(),rmse=e.square().mean().sqrt().item()))
                if name=='PV':
                    mask=np.stack([night[i:j] for i,j in spans])
                    for segment,b in [('day',~mask),('night',mask)]:
                        e=err.numpy()[b]
                        extra.append(dict(**id,segment=segment,points=len(e),mae=np.abs(e).mean() if len(e) else None,
                                          rmse=np.sqrt((e**2).mean()) if len(e) else None))
            short='ordinary' if domain=='Ordinary Val' else 'cold'
            for scheme,by in stratified_metrics(pp,yy,short,labels[short]).items():
                for group,r in by.items():
                    for j,name in enumerate(names):
                        groups.append(dict(checkpoint=slot,domain=domain,scheme=scheme,group=group,days=r['days'],target=name,
                            **{k:r['metrics'][k][j] if r['metrics'] else None for k in ('mae','rmse','mse','r2','ramp_mae')}))
            chunks[f'{slot}_{short}_pred']=pp.numpy()
            chunks[f'{slot}_{short}_true']=yy.numpy()
            chunks[f'{short}_dates']=np.array(date)
    emit(d/'CHECKPOINT_METRICS.csv',a);emit(d/'DAILY_METRICS.csv',daily);emit(d/'ECF_GB_STRATIFIED_RESULTS.csv',groups)
    if extra:emit(d/'PV_DAY_NIGHT.csv',extra)
    np.savez_compressed(d/'DEVELOPMENT_PREDICTIONS.npz',**chunks)

def check_epoch(ids,updates,epoch):
    if ids.numel()!=SIZE or not torch.equal(ids.sort().values,torch.arange(SIZE)) or updates!=epoch*STEPS:
        raise ValueError('Epoch raw index coverage or update count differs')

def onefit(d,row,power,mask,labels,binding):
    spec=Fit(row['mode'],720,20,int(row['seed']))
    started=time_sync();torch.cuda.reset_peak_memory_stats()
    raw=channel_values(power,spec.mode)
    scaler=Scaler.fit_train(raw[:N]);values=torch.from_numpy(scaler.transform(raw))
    ds=StrideWindows(values[:N]);bank=exact_bank(values[:N])
    t0=time_sync();cache=train_cache(ds,bank);tc=time_sync()-t0
    dev={}
    for domain in ('Ordinary Val','Cold-Val'):
        x,y,dates=dev_windows(values,domain)
        dev[domain]=(x,y,dates,valid_cache(x,bank))
    del bank
    model=seed_model(spec.mode,spec.seed)
    opt=torch.optim.Adam(model.parameters(),lr=LR)
    ck=Checkpoints(d/'checkpoint',spec,binding)
    loader=training_loader(ds,spec.seed)
    assert len(loader)==STEPS
    epoch_rows=[];updates=0; oep=cep=0
    schema=(PACK/'07_EPOCH_LOG_SCHEMA.csv').read_text(encoding='utf-8-sig').splitlines()[0].split(',')
    fid=dict(fit_id=row['fit_id'],mode=spec.mode,lr=LR,seed=spec.seed)
    with (d/'step_log.csv').open('w',encoding='utf-8',newline='') as f:
        sw=csv.DictWriter(f,fieldnames=schema);sw.writeheader()
        for e in range(1,EPOCHS+1):
            start=time_sync()
            torch.cuda.reset_peak_memory_stats();model.train();count=0;sse=0.;used=opt.param_groups[0]['lr']; seen=[]
            for j,(ix,x,y) in enumerate(loader,1):
                t0=perf_counter()
                assert len(ix)==(17 if j==STEPS else 32)
                seen.append(ix)
                opt.zero_grad(set_to_none=True);y=y.cuda();p=model(x.cuda(),pick(cache,ix))
                assert p.shape==y.shape
                loss=(p-y).square().mean();finite(loss);loss.backward()
                norm=grad_norm(tuple(v.grad for v in model.parameters()))
                opt.step();updates+=1; count+=y.numel(); v=loss.item();sse+=v*y.numel()
                sw.writerow(dict(**fid,epoch=e,step=j,raw_query_index='|'.join(map(str,ix.tolist())),batch_size=len(ix),
                           batch_train_mse=v,lr_used_this_epoch=used,optimizer_update_count=updates,
                           global_gradient_norm=norm,batch_seconds=time_sync()-t0,finite_loss=True,finite_gradients=True))
            check_epoch(torch.cat(seen),updates,e)
            model.eval()
            scores={}
            for k,dom in [('O','Ordinary Val'),('C','Cold-Val')]:
                p,y=predict(model,dev[dom]);loss=(p-y).square().mean();finite(loss);scores[k]=loss.item()
            o=scores['O']<ck.best['O'];c=scores['C']<ck.best['C']
            for slot,yes in [('O',o),('C',c)]:
                if yes: ck._save(slot,e,model,opt,scores,scaler);ck.best[slot]=scores[slot]
            if o:oep=e
            if c:cep=e
            if e==EPOCHS:ck._save('final',e,model,opt,scores,scaler)
            after=type1_after_epoch(e)
            for g in opt.param_groups:g['lr']=after
            mem=memory()
            epoch_rows.append(dict(**fid,epoch=e,step=STEPS,batch_size=32,epoch_train_mse=sse/count,
                ordinary_val_normalized_mse=scores['O'],cold_val_normalized_mse=scores['C'],lr_used_this_epoch=used,
                lr_after_scheduler=after,optimizer_update_count=updates,epoch_seconds=time_sync()-start,
                cuda_allocated_peak_mb=mem['allocated']/2**20,cuda_reserved_peak_mb=mem['reserved']/2**20,
                cpu_rss_mb=mem['rss_bytes']/2**20,checkpoint_o_updated=o,checkpoint_o_epoch=oep,
                checkpoint_c_updated=c,checkpoint_c_epoch=cep,final_checkpoint_epoch=10 if e==10 else '',
                finite_loss=True,finite_gradients=True))
            emit(d/'epoch_log.csv',epoch_rows,schema);f.flush()
            print(now(),row['fit_id'],f'epoch {e}/10 loss={sse/count:.6g}',flush=True)
    assert updates==TOTAL
    assert {int(v['step']) for v in opt.state.values()}=={TOTAL}
    finish_report(d,spec,ck,model,scaler,dev,labels,mask)
    checkpoint_rows=[]
    for slot in ('O','C','final'):
        path=d/'checkpoint'/f'{slot}.pt'
        state=ck.restore(slot,model)
        checkpoint_rows.append(dict(slot=slot,epoch=state['epoch'],file_sha256=file_digest(path),
                                    weight_sha256=digest_state(model),ordinary_mse=state['scores']['O'],
                                    cold_mse=state['scores']['C']))
    emit(d/'CHECKPOINT_SHA256.csv',checkpoint_rows)
    return dict(**fid,epochs=EPOCHS,updates=updates,O_epoch=oep,C_epoch=cep,train_search_seconds=tc,
                fit_seconds=time_sync()-started,**memory())

def verify_completed(d,row,binding):
    r=read(d/'FIT_RECEIPT.json')
    if r.get('status')!='complete' or r.get('fit_id')!=row['fit_id'] or r.get('binding')!=binding:
        raise RuntimeError('Existing task failed, reserved or mismatched; no retry')
    if r['summary']['updates']!=TOTAL or r['summary']['epochs']!=EPOCHS:
        raise RuntimeError('Completion counts mismatch')
    required={'checkpoint/O.pt','checkpoint/C.pt','checkpoint/final.pt','CHECKPOINT_SHA256.csv','epoch_log.csv','step_log.csv','CHECKPOINT_METRICS.csv','DAILY_METRICS.csv','ECF_GB_STRATIFIED_RESULTS.csv','DEVELOPMENT_PREDICTIONS.npz'}
    if not required<=set(r['outputs_sha256']):raise ValueError('Missing completion outputs')
    for name,h in r['outputs_sha256'].items():
        if file_digest(locked(d/name))!=h:raise ValueError('Existing output digest mismatch')
    return r['summary']

def formal(listing,env):
    gate=OUT/'dryrun/PASSED.json'
    receipt=read(gate)
    if (receipt.get('mode_list')!=list(MODES) or receipt.get('env')!=env or receipt.get('optimizer_updates')!=0
        or receipt.get('dryrun_results_sha256')!=file_digest(gate.parent/'DRYRUN_MODE_RESULTS.csv')):
        raise PermissionError('Four-mode dry-run gate missing or no longer matches')
    if (OUT/'FORMAL_BATCH_FAILED.json').exists():raise PermissionError('Prior failed formal batch requires review')
    listing=whitelist(listing,rows(PREP/'WP11_CANDIDATE_TASK_REGISTRY.csv'))
    payload=asset_bytes()
    power,mask,_=decode_phys(payload,PHYS_SHA)
    labels=development_strata(check_labels(locked(LABEL_PATH).read_bytes()))
    run=locked(OUT/'fits');run.mkdir(exist_ok=True)
    binding=dict(**env,manual_batch=BATCH_NAME,dryrun_receipt_sha256=file_digest(gate),frozen_hashes=FROZEN)
    results=[]
    with (OUT/'DISPATCH_AUDIT.jsonl').open('a',encoding='utf-8') as events:
        def log(**record):
            events.write(json.dumps(dict(time=now(),**record),ensure_ascii=True)+'\n');events.flush()
        log(command=[sys.executable,*sys.argv],phase='manual_dispatch',scope=BATCH_NAME)
        for row in listing:
            fid=row['fit_id'];d=locked(run/fid)
            try:
                if d.exists():
                    s=verify_completed(d,row,binding);log(fit_id=fid,status='verified_skip')
                else:
                    d.mkdir(exist_ok=False)
                    write_record(d/'FIT_RECEIPT.json',dict(status='reserved',fit_id=fid,binding=binding))
                    log(fit_id=fid,status='start')
                    s=onefit(d,row,power,mask,labels,binding)
                    digests={p.relative_to(d).as_posix():file_digest(p) for p in d.rglob('*') if p.is_file() and p.name!='FIT_RECEIPT.json'}
                    write_record(d/'FIT_RECEIPT.json',dict(status='complete',fit_id=fid,binding=binding,summary=s,outputs_sha256=digests))
                    log(fit_id=fid,status='complete',receipt_sha256=file_digest(d/'FIT_RECEIPT.json'))
                results.append(s)
                emit(OUT/'WP11_FIRST_BATCH_12_FIT_RESULTS.csv',results)
            except Exception as exc:
                log(fit_id=fid,status='STOP',error=str(exc))
                write_record(OUT/'FORMAL_BATCH_FAILED.json',dict(fit_id=fid,time=now(),error=str(exc),completed=len(results)))
                raise
            finally:
                gc.collect();torch.cuda.empty_cache()
                log(fit_id=fid,status='released',rss=psutil.Process().memory_info().rss,allocated=torch.cuda.memory_allocated())
    assert len(results)==12
    from finalize_results import summarize
    summarize(OUT,listing)
    write_record(OUT/'FORMAL_BATCH_COMPLETE.json',dict(completed=12,updates=sum(x['updates'] for x in results),finished=now(),
                  status='WP11-RUN FIRST BATCH COMPLETE / 12 OF 12 FITS / SECOND AND THIRD LR BATCHES NOT AUTHORIZED / FINAL TEST SEALED'))

if __name__=='__main__':
    parser=argparse.ArgumentParser(allow_abbrev=False)
    p=parser.add_mutually_exclusive_group(required=True)
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--batch',choices=[BATCH_NAME])
    args=parser.parse_args()
    sys.modules["run_first12"]=sys.modules[__name__]
    listing,env=preflight()
    if args.dry_run: dry(env)
    else:
        import msvcrt
        with (OUT/"manual_dispatch.lock").open("a+b") as lock:
            lock.seek(0)
            try: msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
            except OSError as exc: raise RuntimeError("Another manual batch is active") from exc
            try: formal(listing,env)
            finally:
                lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)

