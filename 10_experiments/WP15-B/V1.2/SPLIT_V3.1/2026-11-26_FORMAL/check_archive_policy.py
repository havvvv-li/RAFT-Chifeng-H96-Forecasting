"""Check the aggregate-only archive's machine-readable records before committing."""
from pathlib import Path
import csv,json,re
from preflight import HERE,ROOT
FIG=ROOT/'12_figures/wp15b_v12/REAL_RESULTS_20261126'
SECRET=re.compile(r'-----BEGIN (?:.* )?PRIVATE KEY-----|ghp_[A-Za-z0-9]{25,}|gho_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{30,}')
ABS=re.compile(r'[A-Za-z]:[\\/](?:[\\/])?(?:Users|ProgramData|codex code)',re.I)
def scalar_fields(v):
    if not isinstance(v,dict):raise AssertionError('Unexpected aggregate row')
    for k,x in v.items():
        if isinstance(x,str):
            assert not SECRET.search(x) and not ABS.search(x),k
        elif isinstance(x,list):
            assert len(x)<=40 and all(not isinstance(i,(list,dict)) or isinstance(i,dict) for i in x),k
            for y in x:
                if isinstance(y,dict):scalar_fields(y)
                if isinstance(y,str):assert not SECRET.search(y) and not ABS.search(y),k
        elif isinstance(x,dict):
            scalar_fields(x)
def main():
    count=0
    for where in (HERE,FIG):
        if not where.exists():continue
        for p in where.rglob('*'):
            if not p.is_file() or '__pycache__' in p.parts:continue
            assert p.suffix in {'.csv','.json','.md','.py','.log'},p
            if p.suffix=='.json':
                o=json.loads(p.read_text('utf-8-sig'))
                if isinstance(o,list):
                    for x in o:scalar_fields(x)
                else:scalar_fields(o)
                count+=1
            elif p.suffix in ('.csv','.log','.md'):
                s=p.read_text('utf-8-sig')
                assert not SECRET.search(s),p
                assert not ABS.search(s),p
                if p.suffix=='.csv':
                    r=csv.DictReader(s.splitlines())
                    assert r.fieldnames
                    assert not ({'truth','prediction','weather','power','target_values'}&set(r.fieldnames)),p
                count+=1
    print(f'PASS aggregate/data/credential scan: {count} metadata, report and log files; no mixed payloads',flush=True)
if __name__=='__main__':main()

