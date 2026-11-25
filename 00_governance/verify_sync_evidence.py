from pathlib import Path
from hashlib import sha256
import csv, subprocess, json
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parent.parent
ENGINE=ROOT.parent/'RAFT_CHIFENG_H96_LOCAL_R1A_20261123'
BASE='b15eea4003fcef9dca3794ec17a62f4be691077d'
FIRST='03f2f1cc3d40863ea8d4e50a8c0d7b1ce6b18e7f'
HEAD='183d3f0b7f8e68127c22406737ca573637073c2a'
G=ROOT/'00_governance'
def git(*args):return subprocess.check_output(['git','-C',str(ROOT),*args])
def hash_bytes(data):return sha256(data).hexdigest()
def read_csv(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save_csv(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)

def main():
    assert git('rev-parse',f'{FIRST}^').decode().strip()==BASE
    assert git('rev-parse',f'{HEAD}^').decode().strip()==FIRST
    names=git('diff','--name-only',BASE,HEAD).decode().splitlines()
    assert len(names)==39
    blobs=[]
    for name in names:
        b=git('show',f'{HEAD}:{name}')
        assert b.replace(bytes((13,10)),bytes((10,)))==(ROOT/name).read_bytes().replace(bytes((13,10)),bytes((10,))),name
        blobs.append(dict(path=name,bytes=len(b),sha256=hash_bytes(b)))
    save_csv(G/'CHATGPT_SYNC_INPUT_BLOBS.csv',blobs)
    for n,h in [
      ('00_governance/CHATGPT_ARCHIVE_MEMBER_INDEX.csv','2b1ff745463d362ac62d7c2485096b66fd99b88dcd9ee10dd34e23acf9024f9c'),
      ('99_archive/chatgpt-init-20261125/ORIGINAL_SHA256_MANIFEST.txt','82a8db5fa0060362f7cf80ba28429aca3e12625e0733bf9dfcaaf907571ad0b1')]:
        assert hash_bytes(git('show',f'{HEAD}:{n}'))==h
    containers={
      'DUAL_DIRECTION_RESEARCH_HANDOFF_20261122(1).zip':Path('C:/Users/fudih/Downloads/DUAL_DIRECTION_RESEARCH_HANDOFF_20261122.zip'),
      'WP11_FIRST12_CHATGPT_ANALYSIS_20261123.zip':ENGINE/'WP11_RUN_20261123/WP11_FIRST12_CHATGPT_ANALYSIS_20261123.zip',
      'WP14_FIT_V112_CHATGPT_ANALYSIS_20261124.zip':ENGINE/'WP14_FIT_V10_20261124/V1_1/V1_1_1/V1_1_2/WP14_FIT_V112_CHATGPT_ANALYSIS_20261124.zip'}
    x=read_csv(G/'CHATGPT_REMOTE_EVIDENCE_CROSSWALK.csv')
    for row in x:
        p=row['remote_paths']; expected=row['source_sha256']
        row['verified_local_source']='';row['verified_bytes']=''
        if p:
            b=git('show',f'{HEAD}:{p}')
            assert hash_bytes(b)==expected,(p,'mapped bytes differ')
            row['status']='EXACT_EXISTING';row['verified_bytes']=len(b)
        else:
            local=containers[row['archive']]
            row['verified_local_source']=str(local)+'!'+row['member']
            if not local.is_file():
                row['status']='PENDING_SOURCE_MISSING';continue
            with ZipFile(local) as z:
                names=z.namelist()
                n=row['member']
                if n not in names:
                    row['status']='PENDING_MEMBER_MISSING';continue
                b=z.read(n)
            row['verified_bytes']=len(b)
            if hash_bytes(b)!=expected:
                row['status']='PENDING_SHA_MISMATCH';continue
            print(row['index'],n,hash_bytes(b),flush=True)
            # This allowlist covers the five text or aggregated result members only.
            assert int(row['index']) in {0,18,30,31,32}
            dest=Path('99_archive/sync_exact_sources')/Path(row['archive']).stem/n
            (ROOT/dest).parent.mkdir(parents=True,exist_ok=True)
            (ROOT/dest).write_bytes(b)
            row['remote_paths']=dest.as_posix();row['status']='EXACT_RECOVERED'
    save_csv(G/'SYNC_EVIDENCE_CROSSWALK.csv',x)
    from collections import Counter
    print(dict(Counter(r['status'] for r in x)))
if __name__=='__main__':main()

