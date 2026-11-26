"""Validate the frozen renderer's real outputs without copying mixed PDF payloads."""
from preflight import HERE,ROOT,RUN,f,table,dump
from pathlib import Path
from collections import Counter
import argparse,csv,hashlib,re,shutil,json

FIG=ROOT/'12_figures/wp15b_v12/REAL_RESULTS_20261126'
def readcsv(path):
    with path.open(encoding='utf-8-sig',newline='') as k:return list(csv.DictReader(k))
def save(path,rows):
    with path.open('w',encoding='utf8',newline='') as k:
        writer=csv.DictWriter(k,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main(folder):
    rec=f.read(folder/'FIGURE_RECEIPT.json')
    assert rec==dict(synthetic=False,failures={},figures=196,fit_count=10,forecasts_generated=0,final_test_access=0),rec
    m=readcsv(folder/'FIGURE_MANIFEST.csv')
    expected={r['figure_id']:r for r in f.planned()}
    assert len(m)==len(expected)==198 and {r['figure_id'] for r in m}==set(expected)
    stats=Counter(); restricted=[]; rows=[]
    for r in m:
        tag=r['figure_id']; want=expected[tag]
        assert all(r[k]==str(v) for k,v in want.items() if k not in ('notes','status')),(tag,'manifest identity')
        kind=r['figure_type'];stats[kind]+=1
        if not r['output_paths']:
            assert kind=='E1_branch_trajectories' and r['status']=='PENDING_FIELD_NOT_SAVED'
            continue
        p=folder/r['output_paths']
        assert p.parent==folder and p.suffix=='.pdf' and not p.is_symlink()
        b=p.read_bytes();h=hashlib.sha256(b).hexdigest()
        assert b.startswith(b'%PDF-') and b.rstrip().endswith(b'%%EOF') and r['notes'].endswith(h)
        pages=len(re.findall(rb'/Type /Page\b',b))
        # Exact page count from the frozen producer; e.g. all forecast reports have nine pages.
        assert pages=={'forecast_dynamics':9,'convergence':3,'E1_level_dynamic_logs':3,
                       'mechanism':25 if tag.startswith('E4-vs-E0') else 24}[kind],(tag,pages)
        assert r['status']=='READY_LOCAL_RESTRICTED'
        source_hashes={}
        for source in r['source_result_paths'].split(';'):
            rel=Path(source)
            assert rel.parts[0]==RUN.name and '..' not in rel.parts
            source_hashes[source]=f.sha(RUN.joinpath(*rel.parts[1:]))
        rows.append(dict(figure_id=tag,output_paths=p.name,classification='REAL_RESTRICTED_LOCAL',pages=pages,
                        bytes=len(b),sha256=h,source_sha256=json.dumps(source_hashes,sort_keys=True)))
        restricted.append(dict(role='real_figures',relative_path=p.name,bytes=len(b),sha256=h,
                               reason='real figure may contain observed or predicted series',transfer_permission='none'))
    assert stats==dict(forecast_dynamics=180,convergence=10,E1_level_dynamic_logs=2,E1_branch_trajectories=2,mechanism=4)
    assert {p.name for p in folder.glob('*.pdf')}=={r['output_paths'] for r in rows}
    FIG.mkdir(parents=True,exist_ok=True)
    for n in ('FIGURE_MANIFEST.csv','FIGURE_RECEIPT.json'):shutil.copyfile(folder/n,FIG/n)
    save(FIG/'FIGURE_SHA256_AUDIT.csv',rows)
    keep=readcsv(HERE/'LOCAL_ONLY_RUN_ASSETS.csv')+restricted
    save(HERE/'RESTRICTED_ASSET_ACCESS_REGISTER.csv',keep)
    (folder/'LOCAL_ACCESS.json').write_text(json.dumps(dict(formal_run=str(RUN),real_figures=str(folder),
       permission='Restricted. Seek researcher permission for external transfer.'),indent=2),encoding='utf8')
    dump('FIGURE_VALIDATION.json',dict(types=dict(stats),validated_actual_pdfs=len(rows),
             pdf_pages=sum(r['pages'] for r in rows),forecast_figures=180,restricted_files=len(keep),
             release=f.RELEASE,renderer='07_src/wp15b_v12_figures/render.py',renderer_sha256=f.sha(ROOT/f.SCRIPT),
             retained_original_formal_run_assets=50,test_reads=0,new_forecasts=0))
    print('PASS 180/180 forecast records, 196 PDFs, 2 expected unsaved E1 trajectories',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('figures',type=Path)
    main(p.parse_args().figures.resolve())

