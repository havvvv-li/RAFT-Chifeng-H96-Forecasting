"""Independent filtered-Git remote readback; never requests a Test payload path."""
import hashlib,io,json,subprocess,tarfile
from pathlib import Path
ROOT=Path('D:/codex code/RAFT-Chifeng-H96-Forecasting')
MIRROR=Path('D:/codex code/tmp/WP17_REMOTE_READBACK_20261128_V1')
REPORT=ROOT/'13_reports/wp17_cpa_v1/P1_20261128/REMOTE_VERIFICATION.json'
def git(where,*args):return subprocess.check_output(['git','-c','http.proxy=http://127.0.0.1:7897','-c','core.autocrlf=false','-c','core.eol=lf',*args],cwd=where)
if __name__=='__main__':
    local=git(ROOT,'rev-parse','HEAD').decode().strip();remote=git(MIRROR,'rev-parse','HEAD').decode().strip()
    if local!=remote:raise ValueError('Remote and local heads differ; inspect before proceeding')
    paths=['HANDOFF.md','RESEARCH_STATUS.md','PROJECT_BINDINGS.md','CHANGELOG.md','00_governance/CURRENT_RUN_STATUS.md','04_journal/2026/11/2026-11-28/Codex','06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128','07_src/wp17_cpa_v1','08_configs/wp17_cpa_v1','09_tests/wp17_cpa_v1','12_figures/wp17_cpa_v1','13_reports/wp17_cpa_v1']
    expected=git(ROOT,'ls-tree','-r','--name-only',local,'--',*paths).decode().splitlines()
    archive=git(MIRROR,'archive','--format=tar',remote,'--',*expected)
    rows=[]
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        members={m.name:m for m in tar.getmembers() if m.isfile()}
        if set(members)!=set(expected):raise ValueError('Remote archive file set mismatch')
        for name in expected:
            raw=tar.extractfile(members[name]).read();blob=git(ROOT,'show',local+':'+name)
            if raw!=blob:raise ValueError('Remote bytes differ: '+name)
            rows.append(dict(path=name,remote_git_blob_sha256=hashlib.sha256(raw).hexdigest(),local_git_blob_sha256=hashlib.sha256(blob).hexdigest(),local_filesystem_sha256=hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),status='PASS'))
    result=dict(status='PASS',verified_output_commit=local,remote_readback_commit=remote,independent_filtered_repository=str(MIRROR),files_verified=len(rows),verification='Remote Git archive from independently cloned promisor repository; local Git canonical bytes compared exactly. Filesystem CRLF identities recorded separately.',test_payload_paths_requested=0,formal_fit_started=0,original_failure_report_preserved=True,rows=rows)
    REPORT.write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps({k:v for k,v in result.items() if k!='rows'},indent=2))
