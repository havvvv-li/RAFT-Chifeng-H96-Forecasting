"""WP17 manual-only six-fit runner. No training occurs on import or status."""
from pathlib import Path
import argparse,csv,json,sys,time,math,random,os
from collections import defaultdict
import numpy as np
import torch
from cpa import create,tensor_hashes,weighted_loss,FROZEN
from process import fit_statistics,state_window
from transactions import atomic,snapshot,capture,restore,lock,better,sha
from evaluation import metrics,protection,write_long,severity_rows
ROOT=Path(__file__).resolve().parents[2]
PACKAGE=ROOT/'06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128'
RELEASE=ROOT/'08_configs/wp17_cpa_v1/RELEASE_MANIFEST.json'
OUT=ROOT/'10_experiments/WP17-CPA/V1.0/SPLIT_V3.1'

def registry():
    rows=list(csv.DictReader((PACKAGE/'FIT_REGISTRY_V1.0.csv').open(encoding='utf-8-sig')))
    assert [(r['fit_id'],r['arm'],int(r['seed'])) for r in rows]==[(f'WP17CPA-V1-{tag}-S{s}',arm,s) for arm,tag in [('D','D'),('D+S','DS'),('W','W')] for s in (42,3407)]
    return rows

def verify_release(expected):
    if not RELEASE.exists() or sha(RELEASE)!=expected:raise ValueError('Release SHA mismatch')
    r=json.loads(RELEASE.read_text(encoding='utf-8-sig'))
    if r['status']!='ENGINEERING_READY':raise PermissionError('Engineering acceptance incomplete')
    for name,digest in r['files'].items():
        if sha(ROOT/name)!=digest:raise ValueError('Release file changed: '+name)
    for name,digest in r['frozen_files'].items():
        if sha(FROZEN/name)!=digest:raise ValueError('Frozen input changed: '+name)
    if str(torch.__version__)!=r['environment']['torch'] or str(Path(sys.executable).resolve())!=r['environment']['executable'] or sys.version!=r['environment']['python'] or torch.version.cuda!=r['environment']['cuda']:raise ValueError('Environment fingerprint mismatch')
    if not torch.cuda.is_available() or torch.cuda.get_device_name()!=r['environment']['gpu']:raise ValueError('GPU mismatch')
    import subprocess
    subprocess.run(['git','merge-base','--is-ancestor',r['input_commit'],'HEAD'],cwd=ROOT,check=True,capture_output=True)
    registry();return r

class Development:
    def __init__(self,device):
        # This class is only instantiated by a human launch or explicit index-only audit.
        with np.load(FROZEN/'PHYS_V31_DEVELOPMENT.npz',allow_pickle=False) as z:
            self.t,self.p,self.w,self.c,self.day,self.night=[z[k] for k in ('time','power','weather','calendar','day','night')]
        if self.p.shape!=(33888,3) or self.t[-1]!=np.datetime64('2022-12-19T23:45'):raise PermissionError('Development-only container required')
        self.pm,self.ps=self.p[:33024].mean(0),self.p[:33024].std(0)
        self.wm,self.ws=self.w[:33024].mean(0),self.w[:33024].std(0);self.wm[5:7]=0;self.ws[5:7]=1
        self.states,self.severity,self.stats=fit_statistics(self.w[:,0]);self.device=device
        self.val=np.arange(346,353)*96-720;self.idx=self.val[:,None]+720+np.arange(96);self.dates=self.t[self.idx[:,0]].astype('datetime64[D]').astype(str)
    def tensor(self,x):return torch.as_tensor(x,dtype=torch.float32,device=self.device)
    def inputs(self,starts,train=False):
        starts=np.asarray(starts,dtype=np.int64)
        if (starts<0).any() or (starts+816> (33024 if train else 33888)).any():raise PermissionError('Full authorized footprint required')
        hi=starts[:,None]+np.arange(720);fi=starts[:,None]+720+np.arange(96)
        inputs=tuple(self.tensor(a) for a in ((self.p[hi]-self.pm)/self.ps,(self.w[hi]-self.wm)/self.ws,(self.w[fi]-self.wm)/self.ws,self.c[fi]))
        state=self.tensor(np.stack([state_window(self.states,int(q),train) for q in starts]))
        return inputs,state,fi
    def train_batch(self,starts):
        x,s,fi=self.inputs(starts,True);y=self.tensor((self.p[fi]-self.pm)/self.ps)
        weights=self.tensor((1+2*self.severity[fi])/self.stats['weight_normalizer'])
        return x,s,y,weights,fi

def flatten(value,prefix=''):
    out={}
    for k,v in value.items():
        key=f'{prefix}/{k}' if prefix else k
        if isinstance(v,dict):out.update(flatten(v,key))
        elif torch.is_tensor(v):out[key]=v.detach().cpu().numpy()
    return out

@torch.inference_mode()
def predict(model,d):
    model.eval();x,s,fi=d.inputs(d.val);y,e=model(*x,state=s,diagnostics=True)
    return y.cpu().numpy(),flatten(e)

def update(model,opt,x,state,truth,weights=None):
    opt.zero_grad(set_to_none=True)
    pred,ev=model(*x,state=state,diagnostics=True)
    loss=weighted_loss(pred,truth,weights)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
    opt.step()
    return pred,ev,loss

def run_fit(row,d,release_id):
    arm,seed=row['arm'],int(row['seed']);directory=OUT/row['fit_id'];directory.mkdir(parents=True,exist_ok=True)
    baseline=FROZEN/f'manual_runs_v12_v31_seed42_3407/WP15B-V12-E0-S{seed}'
    rec=json.loads((baseline/'COMPLETE.json').read_text())
    if any(sha(baseline/k)!=v for k,v in rec['outputs'].items()):raise ValueError('E0 asset changed')
    identity=dict(fit=row,release_sha256=release_id,e0_receipt_sha256=sha(baseline/'COMPLETE.json'),data_sha256=sha(FROZEN/'PHYS_V31_DEVELOPMENT.npz'))
    complete=directory/'COMPLETE.json'
    if complete.exists():
        done=json.loads(complete.read_text())
        if done['identity']!=identity or any(sha(directory/k)!=v for k,v in done['outputs'].items()) or any(sha(ROOT/k)!=v for k,v in done.get('figure_outputs',{}).items()):raise ValueError('Completed Fit integrity failure')
        return done['selection']
    torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    m=create(arm,seed,'cuda',d.stats);opt=torch.optim.AdamW(m.parameters(),lr=3e-4,weight_decay=1e-4)
    initial=tensor_hashes(m);manifest=dict(identity=identity,initial_tensor_sha256=initial,initialization_streams=dict(B0=seed,D=seed+170000,S=seed+270000),parameters=sum(p.numel() for p in m.parameters()),train_statistics=d.stats)
    manifest_path=directory/'RUN_MANIFEST.json'
    if manifest_path.exists():
        if json.loads(manifest_path.read_text())!=manifest:raise ValueError('Initialization manifest changed')
    else:atomic(manifest_path,manifest,'json')
    last=directory/'LAST.pt'
    if not last.exists():atomic(last,capture(m,opt,identity,0,{},[]))
    saved=restore(last,m,opt,identity,'cuda');start=saved['epoch']+1;slots=saved['slots'];log=saved['log']
    if len(log)!=start-1 or not 1<=start<=21:raise ValueError('Invalid committed epoch state')
    for epoch in range(start,21):
        started=time.perf_counter();m.train();lr=3e-5+(3e-4-3e-5)*(.5+.5*math.cos(math.pi*(epoch-1)/19));opt.param_groups[0]['lr']=lr
        order=np.random.default_rng(seed*100000+epoch).permutation(32209);totals=defaultdict(float);steps=0
        probe_xx=np.zeros((13,13));probe_xy=np.zeros((13,8));bins=np.zeros((3,3))
        for j in range(0,32209,32):
            pos=order[j:j+32];x,s,y,ww,fi=d.train_batch(pos)
            pred,ev,loss=update(m,opt,x,s,y,ww if arm=='W' else None);steps+=1;totals['loss']+=float(loss.detach())*len(pos)
            with torch.no_grad():
                err=(pred-y).square().mean(-1);sv=d.severity[fi];weighted=(err*(ww if arm=='W' else 1)).detach().cpu().numpy()
                for bi,mask in enumerate((sv==0,(sv>0)&(sv<1),sv==1)):
                    bins[bi]+=[mask.sum(),float(weighted[mask].sum()),float(err.detach().cpu().numpy()[mask].sum())]
                if arm=='D+S' and epoch==20:
                    z=ev['Z'].detach().cpu().numpy().reshape(-1,12);v=s[:,-96:].detach().cpu().numpy().reshape(-1,8);xx=np.column_stack((np.ones(len(z)),z));probe_xx+=xx.T@xx;probe_xy+=xx.T@v
        if steps!=1007 or len(pos)!=17:raise ValueError('Update budget changed')
        n,_=predict(m,d);physical=n*d.ps+d.pm;truth=d.p[d.idx];v=float(np.mean(((physical-truth)/d.ps)**2));c=float(np.mean(((physical[:5]-truth[:5])/d.ps)**2));better(slots,m,epoch,v,c)
        log.append(dict(epoch=epoch,updates=steps,lr=lr,loss=totals['loss']/32209,V_normalized_mse=v,C_normalized_mse=c,seconds=time.perf_counter()-started,severity_bin_contribution=bins.tolist()))
        extra=dict(probe_xx=probe_xx,probe_xy=probe_xy) if arm=='D+S' and epoch==20 else None
        atomic(last,capture(m,opt,identity,epoch,slots,log,extra))
        print(row['fit_id'],epoch,flush=True)
    saved=torch.load(last,map_location='cpu',weights_only=False)
    with np.load(baseline/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as z:
        e0=z['C/Val/raw'];assert np.array_equal(z['C/Val/truth'],d.p[d.idx])
    arrays={'baseline/E0':e0};rows=[];evidence={};guards=[]
    for slot,selected in slots.items():
        m.load_state_dict(selected['weights']);atomic(directory/(slot+'.pt'),dict(identity=identity,**selected))
        n,ev=predict(m,d);p=n*d.ps+d.pm;a,rr=metrics(d,n,p);arrays.update({f'{slot}/{k}':v for k,v in a.items()});rows.extend(dict(slot=slot,arm=arm,seed=seed,**r) for r in rr);evidence.update({f'{slot}/{k}':v for k,v in ev.items()})
        if slot=='C':
            guards=protection(d.p[d.idx],p,e0,d.day[d.idx])
            for domain,sl in [('Val',slice(None)),('Cold-Val',slice(0,5)),('Val-Aux',slice(5,7))]:
                rows.extend(dict(arm=arm,seed=seed,**r) for r in severity_rows(d.p[d.idx][sl],p[sl],d.ps,d.severity[d.idx][sl],d.states[d.idx][sl],d.dates[sl],domain))
            if arm=='D+S':
                with torch.inference_mode():
                    x,s,_=d.inputs(d.val)
                    for route in ('query','film'):
                        for intervention in ('zero','shuffle'):
                            kw={route+'_mode':intervention};alt=m(*x,state=s,**kw).cpu().numpy()*d.ps+d.pm
                            evidence[f'sensitivity/{route}/{intervention}/prediction']=alt
            # Two descriptive baselines require only observations available at origin.
            for name,base in [('previous_day',d.p[d.idx-96]),('last_observation',np.repeat(d.p[d.val+719,None,:],96,axis=1))]:
                arrays[f'baseline/{name}']=base
                _,br=metrics(d,(base-d.pm)/d.ps,base);rows.extend(dict(slot='C',arm=name,seed=seed,**r) for r in br)
    evidence.update(physical_state=d.states[d.idx],severity=d.severity[d.idx],dates=d.dates,weights=(1+2*d.severity[d.idx])/d.stats['weight_normalizer'])
    occurrence=np.convolve(np.ones(32209,dtype=np.int64),np.ones(96,dtype=np.int64))
    hist,edges=np.histogram((1+2*d.severity[720:33024])/d.stats['weight_normalizer'],bins=32,weights=occurrence)
    evidence['train_weight_hist_count']=hist;evidence['train_weight_hist_edges']=edges
    if arm=='D+S':
        extra=saved['extra'];coeff=np.linalg.pinv(extra['probe_xx'])@extra['probe_xy'];evidence['probe_train_ols_coefficients']=coeff
        evidence['probe_val_estimates']=np.concatenate((np.ones((7,96,1)),evidence['C/Z']),-1)@coeff
    atomic(directory/'DEVELOPMENT_PREDICTIONS.npz',arrays,'npz');atomic(directory/'MECHANISM_EVIDENCE.npz',evidence,'npz');atomic(directory/'EPOCH_LOG.json',log,'json');atomic(directory/'VALIDATION_METRICS.json',rows,'json');write_long(directory/'METRICS_LONG.csv',rows)
    atomic(directory/'PROTECTION.json',guards,'json')
    from diagnostics import summarize
    atomic(directory/'MECHANISM_SUMMARY.json',summarize(evidence),'json')
    from figures import render
    render(directory)
    selection=dict(arm=arm,seed=seed,eligible=all(g['passed'] for g in guards),gate=guards,cold_normalized_mse=slots['C']['normalized_mse'],c_epoch=slots['C']['epoch'],v_epoch=slots['V']['epoch'])
    outputs={p.name:sha(p) for p in directory.iterdir() if p.is_file() and p.name not in ('COMPLETE.json','SHA256_MANIFEST.txt') and not p.name.endswith('.pending')}
    manifest=list(csv.DictReader((directory/'FIGURE_MANIFEST.csv').open(encoding='utf-8-sig')))
    figures={r['output_paths']:sha(ROOT/r['output_paths']) for r in manifest}
    (directory/'SHA256_MANIFEST.txt').write_text(''.join(v+'  '+k+'\n' for k,v in sorted(outputs.items())),encoding='utf8');outputs['SHA256_MANIFEST.txt']=sha(directory/'SHA256_MANIFEST.txt')
    atomic(complete,dict(identity=identity,outputs=outputs,figure_outputs=figures,selection=selection),'json');return selection

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--mode',choices=['status','formal','resume'],default='status');parser.add_argument('--human-launch',action='store_true');parser.add_argument('--release-sha256');args=parser.parse_args()
    if args.mode=='status':
        status={}
        for r in registry():
            directory=OUT/r['fit_id'];done=directory/'COMPLETE.json';last=directory/'LAST.pt'
            info={'state':'NOT_STARTED'}
            if done.exists():
                receipt=json.loads(done.read_text());valid=all((directory/k).exists() and sha(directory/k)==v for k,v in receipt['outputs'].items()) and all((ROOT/k).exists() and sha(ROOT/k)==v for k,v in receipt.get('figure_outputs',{}).items());info={'state':'COMPLETE_VERIFIED' if valid else 'INTEGRITY_FAILED','selection':receipt['selection']}
            elif last.exists():
                state=torch.load(last,map_location='cpu',weights_only=False);info={'state':'INCOMPLETE','committed_epoch':state['epoch'],'committed_updates':sum(x['updates'] for x in state['log'])}
            status[r['fit_id']]=info
        lock_held=False
        if (OUT/'CAMPAIGN.lock').exists():
            try:
                with lock(OUT/'CAMPAIGN.lock'):pass
            except OSError:lock_held=True
        print(json.dumps(dict(fits=status,lock_held=lock_held,owner=json.loads((OUT/'OWNER.json').read_text()) if (OUT/'OWNER.json').exists() else None,formal_launch='HUMAN_ONLY',final_test='SEALED'),indent=2));return
    if not args.human_launch:parser.error('Researcher manual --human-launch required')
    release=verify_release(args.release_sha256);torch.set_num_threads(2);OUT.mkdir(parents=True,exist_ok=True)
    with lock(OUT/'CAMPAIGN.lock'):
        atomic(OUT/'OWNER.json',dict(pid=os.getpid(),started=time.time(),release=args.release_sha256),'json')
        d=Development('cuda');results=[run_fit(r,d,args.release_sha256) for r in registry()]
        summary=[]
        for arm,ref in [('D','E0'),('D+S','D'),('W','E0')]:
            delta=[]
            for seed in (42,3407):
                candidate=next(r for r in results if r['arm']==arm and r['seed']==seed)
                if ref=='E0':base=json.loads((FROZEN/f'manual_runs_v12_v31_seed42_3407/WP15B-V12-E0-S{seed}/COMPLETE.json').read_text())['selection']['cold_normalized_mse']
                else:base=next(r for r in results if r['arm']==ref and r['seed']==seed)['cold_normalized_mse']
                delta.append(candidate['cold_normalized_mse']-base)
            summary.append(dict(arm=arm,reference=ref,per_seed_delta=delta,direction='IMPROVED' if all(x<0 for x in delta) else 'WORSE' if all(x>=0 for x in delta) else 'MIXED',mean_delta=float(np.mean(delta)),sample_sd=float(np.std(delta,ddof=1)),combination='RESEARCHER_REVIEW_REQUIRED; never auto-launch'))
        atomic(OUT/'PAIRED_SUMMARY.json',dict(results=results,comparisons=summary),'json')
        from paired import pair_tables
        pair_tables(OUT,results,d)
        from figures import render_batch
        render_batch(OUT,dict(results=results,comparisons=summary))
if __name__=='__main__':main()
