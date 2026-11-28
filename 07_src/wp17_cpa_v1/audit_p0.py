import json,hashlib,subprocess,sys,csv,platform
from pathlib import Path
import numpy as np
import torch
R=Path(__file__).resolve().parents[2]
F=Path('D:/codex code/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP15_B_PREP_V12_SPLIT_V31_20261125')
O=R/'13_reports/wp17_cpa_v1/P0_20261128'; O.mkdir(parents=True,exist_ok=True)
N=33024; END=33888
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def dump(n,x): (O/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf8')
def table(n,rows):
    with (O/n).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,list(dict.fromkeys(k for r in rows for k in r)));w.writeheader();w.writerows(rows)
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=R,text=True).strip()
checks=[]
def check(section,name,ok,detail):checks.append(dict(section=section,check=name,status='PASS' if ok else 'BLOCKED',detail=str(detail)))
# No frozen project modules are imported; no model is instantiated or called.
binding=json.loads((F/'RELEASE_BINDING.json').read_text())
ident=[]
for rel,expected in binding['files'].items():
    p=F/rel; actual=sha(p) if p.exists() else 'MISSING'
    ident.append(dict(path=str(p),sha256=actual,expected=expected))
check('A','frozen release hashes',all(x['sha256']==x['expected'] for x in ident),ident)
pkg=R/'06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128'
package=[]
for p in sorted(pkg.iterdir()):
    if p.is_file():
        rel=p.relative_to(R).as_posix(); blob=subprocess.check_output(['git','show','d2a06c87:'+rel],cwd=R)
        ok=p.read_bytes().replace(b'\r\n',b'\n')==blob.replace(b'\r\n',b'\n')
        package.append(dict(path=rel,sha256=sha(p),remote_git_blob_sha256=hashlib.sha256(blob).hexdigest(),text_equal=ok))
check('A','WP17 remote package',len(package)==8 and all(x['text_equal'] for x in package),package)
with np.load(F/'PHYS_V31_DEVELOPMENT.npz',allow_pickle=False) as z:
    t,p,w,c,day,night=[z[k] for k in ('time','power','weather','calendar','day','night')]
check('B','shape',p.shape==(END,3) and w.shape==(END,8) and c.shape==(END,13),[p.shape,w.shape,c.shape])
check('B','finite',all(np.isfinite(a).all() for a in (p,w,c)), 'development only')
check('B','global timeline',np.array_equal(t,np.datetime64('2022-01-01','m')+np.arange(END)*np.timedelta64(15,'m')),str(t[-1]))
check('B','hour repetition',np.array_equal(w[:N].reshape(-1,4,8),np.repeat(w[:N:4,None,:],4,axis=1)), 'all 8256 Train hours, global midnight anchor')
T=w[:,0]; hour=T[:N:4]; q10,q20=np.quantile(hour,[.1,.2]); mu=hour.mean(); sd=hour.std()
check('C','temperature scales',q20>q10 and sd>0,[q10,q20,mu,sd])
# Full past rolling windows are undefined before their warmup. Do not invent January prehistory.
def states(T):
    n=len(T); I=np.maximum(q10-T,0)/sd; gate=np.clip((q20-T)/(q20-q10),0,1)
    def lag(x,d):return np.r_[np.full(d,np.nan),x[:-d]]
    def roll(x,d):
        cs=np.r_[0,np.cumsum(x)];return np.r_[np.full(d-1,np.nan),(cs[d:]-cs[:-d])/d]
    C24=gate*np.maximum(lag(T,96)-T,0)/sd; C48=gate*np.maximum(lag(T,192)-T,0)/sd
    R24=roll(I,96);R72=roll(I,288)
    D=np.zeros(n); count=0
    for i,low in enumerate(T<q10): count=min(count+1,288) if low else 0;D[i]=count/288
    U=lag(R72,1)*np.maximum(T-lag(T,96),0)/sd
    return np.column_stack(((T-mu)/sd,I,C24,C48,R24,R72,D,U))
s=states(T); names=['Tstar','I','C24','C48','R24','R72','D','U'];stats=[]
for k,n in enumerate(names):
    v=s[:N,k];v=v[np.isfinite(v)]
    stats.append(dict(variable=n,count=len(v),positive=int((v>0).sum()),zero_fraction=float((v==0).mean()),min=float(v.min()),mean=float(v.mean()),sd=float(v.std()),max=float(v.max()),p90_positive=float(np.quantile(v[v>0],.9)) if (v>0).any() else None))
scales=np.array([np.quantile(s[:N,k][np.isfinite(s[:N,k])&(s[:N,k]>0)],.9) for k in (1,2,3,5)])
check('C','P90 positive scales',np.isfinite(scales).all() and (scales>0).all(),scales.tolist())
check('C','state nondegeneracy',all(x['sd']>0 for x in stats),stats)
for ti in (288,336,719,720,815,33023):
    assert np.isclose(s[ti,2],np.clip((q20-T[ti])/(q20-q10),0,1)*max(T[ti-96]-T[ti],0)/sd)
    assert np.isclose(s[ti,3],np.clip((q20-T[ti])/(q20-q10),0,1)*max(T[ti-192]-T[ti],0)/sd)
    assert np.isclose(s[ti,4],s[ti-95:ti+1,1].mean())
    assert np.isclose(s[ti,5],s[ti-287:ti+1,1].mean())
    assert np.isclose(s[ti,7],s[ti-288:ti,1].mean()*max(T[ti]-T[ti-96],0)/sd)
assert (s[T>=q10,6]==0).all() and (s[:,6]<=1).all()
check('C','explicit lag rolling duration recovery boundaries',True,'direct formulas at first/last/phase boundaries; D reset/cap all slots')
check('C','causal state perturbation',np.allclose(states(np.r_[T[:1200],T[1200:]+20])[:1200],s[:1200],equal_nan=True),'future perturbation after slot1199')
# State encoder earliest history = start+336; earliest dependency=start+48 (U requires 288 previous slots).
starts=np.arange(32209);align=[]
for phase in range(96):
    a=starts[(starts+719)%96==phase]
    align.append(dict(phase=phase,windows=len(a),first_start=int(a[0]),last_start=int(a[-1]),earliest_state=int(a[0]+336),earliest_warmup=int(a[0]+48),last_target=int(a[-1]+815),valid=bool((a+48>=a).all() and (a+815<N).all())))
check('C','all state indices',all(x['valid'] for x in align) and np.isfinite(s[336:N]).all(),'384 history +96 future; warmup288; total672 <=720')
check('B','96 phases 32209 windows',sum(x['windows'] for x in align)==32209 and len(align)==96, 'phase=(start+719)%96')
sev=np.max(np.clip(s[:,[1,2,3,5]]/scales,0,1),axis=1)
# Supervision starts at slot720: no undefined warmup participates.
counts=np.convolve(np.ones(32209,dtype=np.int64),np.ones(96,dtype=np.int64)); occurrences=np.zeros(N,dtype=np.int64);occurrences[720:]=counts
raw=1+2*sev[:N]; valid=occurrences>0; denom=np.average(raw[valid],weights=occurrences[valid]);weight=raw[valid]/denom; occ=occurrences[valid]
M=int(occ.sum());ess=float((occ@weight)**2/(occ@(weight**2)))
expanded=np.repeat(weight,occ)
weightstats=dict(normalizer=float(denom),min=float(weight.min()),mean=float(np.average(weight,weights=occ)),max=float(weight.max()),ESS=ess,ESS_over_N=ess/M,N=M,**{f'P{v}':float(np.percentile(expanded,v)) for v in (50,90,95,99)})
check('D','weight occurrences',M==32209*96 and abs(weightstats['mean']-1)<1e-12,weightstats)
check('D','severity support',np.isfinite(weight).all() and (sev[720:N]>0).any(), 'alpha2; full severity and bounded weights reported; no new concentration cutoff invented')
ledger=list(csv.DictReader((F/'SOURCE_SPLIT_V3_1/DAILY_ECF_B2_ASSIGNMENT.csv').open(encoding='utf-8-sig')))
contributions=[]
for i,row in enumerate(ledger[:344]):
    ix=np.arange(i*96,(i+1)*96); good=occurrences[ix]>0
    contributions.append(dict(date=row['date'],label=row['ecf_b2_frozen'],occurrences=int(occurrences[ix].sum()),weighted_contribution=float(np.sum(occurrences[ix[good]]*raw[ix[good]]/denom))))
# Independent token coverage and partial-patch masks; no model forward.
tokens=[]
for patch in (4,16,96):
    ranges=[(a,min(a+patch,720)) for a in range(0,720,patch)]
    check('E',f'patch {patch}',sum(b-a for a,b in ranges)==720 and ranges[-1][1]==720,[len(ranges),ranges[-1]])
    tokens.extend(dict(patch=patch,start=a,end=b,valid_length=b-a,center=(a+b-1)/2-719) for a,b in ranges)
check('E','233 tokens',len(tokens)==233 and tokens[-1]['valid_length']==48,'all valid lengths; mean excludes padding; fixed positions from actual centers')
e0=[]
for seed,ce,ve in ((42,15,2),(3407,6,7)):
    d=F/f'manual_runs_v12_v31_seed42_3407/WP15B-V12-E0-S{seed}';rec=json.loads((d/'COMPLETE.json').read_text());log=json.loads((d/'EPOCH_LOG.json').read_text())
    for rel,expected in rec['outputs'].items():
        actual=sha(d/rel);e0.append(dict(seed=seed,asset=str(d/rel),sha256=actual,expected=expected,passed=actual==expected,c_epoch=rec['selection']['c_epoch'],v_epoch=rec['selection']['v_epoch']))
    assert sum(row['updates'] for row in log)==20140
    check('F',f'E0 {seed} slots',rec['selection']['c_epoch']==ce and rec['selection']['v_epoch']==ve and len(log)==20,dict(selection=rec['selection'],last_log=log[-1]))
    with np.load(d/'DEVELOPMENT_PREDICTIONS.npz',allow_pickle=False) as z:
        idx=np.arange(346*96,353*96).reshape(7,96)
        paired=all(np.array_equal(z[f'C/Val/{key}'],v) for key,v in dict(truth=p[idx],dates=t[idx[:,0]].astype('datetime64[D]').astype(str),train_sd=p[:N].std(0),day=day[idx],night=night[idx]).items())
        check('F',f'E0 {seed} data pairing',paired,'C/Val truth dates sd day night match frozen development')
check('F','E0 all output SHA',all(x['passed'] for x in e0),len(e0))
cfg=json.loads((F/'RUN_CONFIG.json').read_text())
check('G','training configuration',all(cfg[k]==v for k,v in dict(batch=32,epochs=20,width=12,dropout=.05,optimizer='AdamW',learning_rate=.0003,minimum_learning_rate=.00003,weight_decay=.0001,gradient_clip_l2=1.,schedule='epochwise cosine').items()),cfg)
env=dict(python=sys.version,executable=sys.executable,torch=torch.__version__,cuda=torch.version.cuda,cuda_available=torch.cuda.is_available(),gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,platform=platform.platform())
# Attention map float32: B32 * targets3 * heads3 * H96 * tokens233.
env['attention_map_bytes']=32*3*3*96*233*4
dump('P0_ENVIRONMENT.json',env);table('P0_WINDOW_ALIGNMENT_AUDIT.csv',align);table('P0_E0_BASELINE_BINDING.csv',e0);table('P0_DATA_SUPPORT.csv',stats);table('P0_WEIGHT_DATE_CONTRIBUTION.csv',contributions);table('P0_TOKEN_INDEX.csv',tokens)
dump('P0_STATISTICS.json',dict(q10=q10,q20=q20,temperature_mean=mu,temperature_sd=sd,positive_p90=scales.tolist(),state_mean=np.mean(s[288:N],axis=0).tolist(),state_sd=np.std(s[288:N],axis=0).tolist(),correlation=np.corrcoef(s[288:N].T).tolist(),weights=weightstats,validation_support={name:dict(severity_mean=float(np.mean(sev[a:b])),severity_positive=int((sev[a:b]>0).sum())) for name,a,b in [('Cold-Val',346*96,351*96),('Val-Aux',351*96,353*96)]}))
dump('P0_CHECKS.json',checks);dump('P0_SOURCE_IDENTITIES.json',ident);dump('WP17_PACKAGE_VERIFICATION.json',package)
dump('P0_RECEIPT.json',dict(input_commit=head,remote_input_commit='d2a06c87b42b0cb497f3aca63e87237083c42861',checks=checks,forward=0,backward=0,optimizer_updates=0,test_payload_reads=0,formal_fits=0))
print(json.dumps(dict(head=head,checks=[{k:v for k,v in x.items() if k!='detail'} for x in checks],weights=weightstats,environment=env),indent=2))

