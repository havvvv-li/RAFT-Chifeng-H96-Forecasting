"""Read-only historical inventory and checked copies. Never run archived scripts."""
from pathlib import Path
import csv
import hashlib
import re
import shutil
from zipfile import ZipFile

ARC=Path(__file__).resolve().parent.parent
BASE=ARC.parent
DL=Path('C:/Users/fudih/Downloads')
G=ARC/'00_governance'
ENGINE=BASE/'RAFT_CHIFENG_H96_LOCAL_R1A_20261123'
SKIP={'.git','__pycache__','.pytest_cache','.idea','.vscode','.venv','node_modules'}
CODE={'.py','.ps1','.sh','.bat','.cmd','.toml','.ini','.yml','.yaml','.ipynb','.cfg','.r'}
TEXT={'.md','.txt','.csv','.tsv','.json','.jsonl','.log','.xml'}
WEIGHTS={'.pt','.pth','.ckpt','.safetensors'}
FIGS={'.png','.jpg','.jpeg','.svg','.pdf'}
SEALED=re.compile(r'(final[ _.-]?test|cold[ _.-]?test|(^|[_. /-])test[_. -]?(payload|power|prediction|weather)|full[_. -]?year|annual)',re.I)
SAFEGEOM=re.compile(r'(index|contract|manifest|window.*audit|partition.*audit|checklist|policy|protocol|time_axis|role)',re.I)
SECRET=re.compile(r'(^|[/_.-])(private[_-]?key|secret[s]?|credentials?|token|\.env|id_(rsa|ed25519)|grant[_-]|scope_approval|local_r1a_approval)([/_.-]|$)',re.I)
SECRET_CONTENT=re.compile(rb'(-----BEGIN (?:OPENSSH |RSA |EC |ENCRYPTED )?PRIVATE KEY-----|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,}|AKIA[A-Z0-9]{16})')
MIXED=re.compile(r'(prediction_outputs|predictions?[/_.-]|figure_source|[_.-]truth|value_trajector|pointwise.*changes|pointwise.*diff|pv_extension_audit|pv_local_ramp_diff|actual_power|real_pv_|raw_power|raw_weather|power_series|forecast_curve|cold_curve|temperature_events|candidate_absolute_distances|retrieval_context_profiles|cold.*raw.*point|dev.*forecast)',re.I)
METADATA=re.compile(r'(metric|score|rmse|mse|mae|checkpoint|config|receipt|policy|identity|rules|protocol|audit|report|readme|log|summary|matrix|registry|shape|hash|counts|manifest|scaler|budget|README|^license)',re.I)
out=[];seen={};fig=[]

def hash_file(p):
    x=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):x.update(b)
    return x.hexdigest()

def category(rel):
    names=[s.lower() for s in rel.parts]; n=rel.name.lower()
    if rel.suffix.lower() in FIGS:return '12_figures'
    if 'test' in names or 'tests' in names or n.startswith('test_'):return '09_tests'
    if 'protocol' in names or 'protocol' in n or 'errata' in n:return '03_protocols'
    if 'decision' in n:return '05_decisions'
    if rel.suffix.lower() in CODE:
        return '08_configs' if rel.suffix.lower() in {'.yaml','.yml','.toml','.cfg','.ini'} else '07_src'
    if ('fits' in names or any('runs' in m for m in names) or rel.suffix.lower() in WEIGHTS or
        re.search(r'epoch|step_log|checkpoint|receipt|metric|predict|frozen_retrieval',n)):return '10_experiments'
    if 'workpackage' in str(rel).lower() or 'taskbook' in n or 'execution_prompt' in n:return '06_workpackages'
    if ('review' in n or 'acceptance' in n):return '11_reviews'
    if re.search(r'scaler|window|label|asset|data',n):return '02_data'
    return '13_reports'

def label_phase(rel):
    u=str(rel)
    m=re.search(r'WP(?:1[0452]|11|9|8(?:_[12])?|0)(?:[_A-Z]*?)?(?=[_/\\.]|$)',u,re.I)
    if 'WP15_B_PREP_V12' in u:return 'WP15-B V1.2 / V3.1'
    if 'WP15_B_PREP_V11' in u:return 'WP15-B V1.1 / archived'
    if 'WP15_A' in u:return 'WP15-A'
    if 'WP14_FIT' in u:return 'WP14-FIT'
    if 'WP11' in u:return 'WP11'
    if 'R1A' in u and not m:return 'R1-A / WP0-WP8.2'
    return m[0] if m else 'WP0–WP8.2 historical'

def fate(rel):
    n=rel.name; s=rel.suffix.lower(); u=rel.as_posix()
    if re.search(r'(daily_ecf_b2_assignment|daily_cross_labels|cold_val_labels|trusted-deployment-v1|signed[_-].*grant)',n,re.I):
        return 'LOCAL_LABEL_OR_DEPLOYMENT','Frozen detailed label ledger or deployed authorization remains under source permissions'
    if SECRET.search(u) or s in {'.pem','.key','.pfx','.p12','.jwk'}:
        return 'LOCAL_SECRET_OR_AUTH','Credential or authorization material; no content read'
    if SEALED.search(u) and (SEALED.search(rel.parent.as_posix()) or (s not in {'.md','.py','.txt'} and not SAFEGEOM.search(n))):
        return 'SEALED_NO_READ','Sealed values are excluded from hashing and upload'
    if s in {'.zip','.7z','.rar','.tar','.gz'}:
        return 'LOCAL_CONTAINER','Existing archive; constituent files individually classified where verified; container may mix permissions'
    if s in {'.xlsx','.xls','.parquet','.pkl','.npy','.npz','.feather','.h5','.mat','.db','.sqlite','.bin','.joblib'}:
        return 'LOCAL_DATA','Array payload may expose observations, predictions, or cache; source owner access only'
    if MIXED.search(u) and s not in CODE and not (s=='.md' and METADATA.search(n)):
        return 'LOCAL_MIXED','Potential pointwise observations or observation-derived figure; separate transmission review'
    if s in FIGS:
        if s!='.pdf' and re.search(r'(ablation|convergence|validation_by_length|intervention|rmse_vs|seed_summary|runtime|resource|selection|latency)',n,re.I):
            return 'CANDIDATE','Aggregated scientific figure'
        return 'LOCAL_FIGURE_REVIEW','Figure could expose underlying time series, or third-party original needs license review'
    if s in WEIGHTS:
        if re.search(r'checkpoint|/fits/|manual_formal_runs|recovery',u,re.I) or re.fullmatch(r'(O|V|C|LAST|final)\.pt',n,re.I):
            return 'CANDIDATE','Checkpoint/optimizer evidence; Git LFS'
        return 'LOCAL_WEIGHTS_REVIEW','Unidentified weight format or origin'
    if s in CODE or s in TEXT or n in ('LICENSE','COPYING','requirements'):
        return 'CANDIDATE','Engineering or research text'
    if s=='.docx' and re.search(r'protocol|taskbook',n,re.I):return 'CANDIDATE','Researcher protocol'
    return 'LOCAL_FORMAT_REVIEW','Unsupported or unidentified asset'

def add(rel, source, sz, read_data, write_copy=None, container=False):
    s,reason=fate(rel); h=''
    if s=='CANDIDATE':
        if rel.suffix.lower() in TEXT|CODE:
            raw=read_data()
            if SECRET_CONTENT.search(raw):
                s,reason='LOCAL_SECRET_OR_AUTH','Secret signature detected; excluded'
            elif rel.suffix.lower() in {'.csv','.tsv'}:
                head=raw.split(b'\n',1)[0]
                cols={x.strip(b'"\xef\xbb\xbf ').lower() for x in re.split(rb'[,;\t]',head)}
                physical=any(re.search(rb'(^|_)(truth|actual|native|observed|prediction|predict|forecast|raw_pv|source_power)(_|$)',x)
                    and not re.search(rb'(sha|hash|count|shape|idx|index|method|role|scope|verified|file|point_count)',x) for x in cols)
                instant=any(re.search(rb'(timestamp|point_index|target_time|^time$|^slot$|^t$|^lead$)',x) for x in cols)
                if physical and instant or ({b'wind',b'pv',b'load'}<=cols and instant):
                    s,reason='LOCAL_MIXED','CSV header indicates a pointwise data payload'
        if s=='CANDIDATE':
            h=hashlib.sha256(raw).hexdigest() if rel.suffix.lower() in TEXT|CODE else read_data(hash_mode=True)
    if s in ('LOCAL_DATA','LOCAL_MIXED','LOCAL_FIGURE_REVIEW','LOCAL_WEIGHTS_REVIEW','LOCAL_FORMAT_REVIEW'):
        # Only checksum sources identifiable as development evidence; unknown annual arrays never opened.
        known=bool(re.search(r'(DEVELOPMENT_PREDICTIONS|FIGURE_SOURCE|PHYS_V[0-9_].*DEVELOPMENT|FROZEN_RETRIEVAL|BASELINE_(MULTI|UNI)|WP15_A_2026|PV_EXTENSION_AUDIT)',rel.as_posix(),re.I))
        if known and not container and not SEALED.search(str(rel)):
            h=hash_file(Path(source))
    dest=''
    if s=='CANDIDATE':
        kind=category(rel)
        if h not in seen:
            repo=Path(kind)/'historical'/rel
            dest=repo.as_posix()
            p=ARC/repo;p.parent.mkdir(parents=True,exist_ok=True)
            if write_copy is not None:write_copy(p)
            else:shutil.copyfile(source,p)
            seen[h]=dest
            s='STAGED_LFS' if rel.suffix.lower() in WEIGHTS or sz>10*2**20 else 'STAGED_GIT'
            if kind=='12_figures':fig.append(dict(figure_id=h[:14],protocol='Historical',split='See evidence',stage=label_phase(rel),
                batch_id='',experiment_ids='',seed='',checkpoint='',domain='',date_range='',target='',figure_type='historical aggregate',
                source_result_paths='',source_commit='',script_path='',config_path='',output_paths=dest,status='ARCHIVED_ORIGINAL',
                notes='Original figure. Exact plotting input identity may be unavailable; see historical index.'))
        else:
            dest=seen[h];s='DEDUPLICATED_ALIAS'
    if not h and s not in ('LOCAL_SECRET_OR_AUTH','SEALED_NO_READ'):
        reason += '; checksum pending when payload cannot be safely read'
    phase=label_phase(rel)
    split_id='V3.1' if 'V3.1' in phase else ('historical development / see source' if phase else '')
    sm=re.search(r'(?:-s|__s|_S)(\d+)',str(rel),re.I)
    out.append(dict(source_path=str(source),repository_path=dest,phase=phase,protocol=phase,split=split_id,seed=sm[1] if sm else '',
        run_id=rel.parent.name,size_bytes=sz,sha256=h,status=s,notes=reason,
        retrieval='Use repository path or git lfs pull' if dest else 'Use original path only with applicable research and data permissions'))

def emit(p,rs):
    with p.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)

def main():
    dirs=sorted(p for p in BASE.glob('RAFT_*') if p.is_dir() and not p.is_symlink())
    for root in dirs:
        for p in sorted(root.rglob('*')):
            rel=p.relative_to(BASE)
            if any(x in SKIP for x in rel.parts) or p.is_symlink() or not p.is_file():continue
            def reader(hash_mode=False,p=p):return hash_file(p) if hash_mode else p.read_bytes()
            add(rel,p,p.stat().st_size,reader)
    for p in sorted(BASE.glob('RAFT_*.zip')):
        add(Path(p.name),p,p.stat().st_size,None)
    for p in sorted(DL.glob('*.zip')):
        if not re.match(r'RAFT_CHIFENG|WP11_RUN_CODEX|WP15_B_PREP',p.name,re.I):continue
        add(Path('downloads')/p.name,p,p.stat().st_size,None)
        with ZipFile(p) as z:
            for e in sorted(z.infolist(),key=lambda e:e.filename):
                path=Path(e.filename)
                if e.is_dir() or path.is_absolute() or '..' in path.parts:continue
                rel=Path('historical_workpackages')/p.stem/path
                # Selected researcher-authored workpackage members only; avoid binary data.
                if path.suffix.lower() not in TEXT|CODE|{'.docx'} or e.file_size>8*2**20:continue
                def zread(hash_mode=False): 
                    b=z.read(e);return hashlib.sha256(b).hexdigest() if hash_mode else b
                add(rel,str(p)+'!'+e.filename,e.file_size,zread,lambda f:f.write_bytes(zread()),container=True)
    emit(G/'HISTORICAL_ASSET_INVENTORY.csv',out)
    emit(G/'MIGRATION_MANIFEST.csv',out)
    emit(G/'LOCAL_TO_REPOSITORY_PATH_MAPPING.csv',[{k:r[k] for k in ('source_path','repository_path','sha256','status','notes')} for r in out])
    unique=[r for r in out if r['status'] in ('STAGED_GIT','STAGED_LFS')]
    emit(G/'HISTORICAL_EVIDENCE_INDEX.csv',[{k:r[k] for k in ('phase','protocol','split','seed','run_id','repository_path','source_path','sha256','status')} for r in unique])
    if fig:emit(ARC/'12_figures/FIGURE_MANIFEST.csv',fig)
    from collections import Counter
    print(Counter(r['status'] for r in out),sum(r['size_bytes'] for r in unique),flush=True)
if __name__=='__main__':main()

