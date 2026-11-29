"""Only synthetic Git repositories; no model/data imports or execution."""
from pathlib import Path
import tempfile,sys,subprocess,json,os
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'07_src/wp17_cpa_v1'))
import git_preflight as gp
exe=gp.find_git();results=[]
def invoke(cwd,*args):return subprocess.check_output([exe,*args],cwd=cwd,stderr=subprocess.STDOUT).decode().strip()
def blocked(name,root,commit,code):
    try:gp.verify_git_ancestry(root,commit)
    except RuntimeError as e:assert code in str(e);results.append(dict(test=name,status='PASS',error=str(e)))
    else:raise AssertionError(name+' incorrectly accepted')
with tempfile.TemporaryDirectory(prefix='wp17_synthetic_git_',dir=ROOT/'13_reports/wp17_cpa_v1/GIT_PREFLIGHT_FIX_20261129') as temp:
    root=Path(temp);repo=root/'repo';repo.mkdir();invoke(repo,'init');invoke(repo,'-c','user.name=Synthetic','-c','user.email=synthetic@example.invalid','commit','--allow-empty','-m','base');base=invoke(repo,'rev-parse','HEAD')
    gp.verify_git_ancestry(repo,base);results.append(dict(test='Git on PATH',status='PASS'))
    # Empty PATH forces the fallback to a real absolute executable; no persistent environment change.
    previous_path=os.environ.get('PATH','')
    try:
        os.environ['PATH']=''
        with patch.object(gp,'git_candidates',return_value=[Path(exe)]):
            assert gp.verify_git_ancestry(repo,base)['git_executable']==exe;results.append(dict(test='empty PATH absolute fallback',status='PASS'))
    finally:os.environ['PATH']=previous_path
    with patch.object(gp.shutil,'which',return_value=None),patch.object(gp,'git_candidates',return_value=[root/'absent.exe']):blocked('Git absent',repo,base,'GIT_EXECUTABLE_MISSING')
    blocked('invalid ROOT',root/'missing',base,'INVALID_ROOT')
    with patch.dict({},{}):
        bare=root/'bare.git';invoke(root,'init','--bare',str(bare));blocked('not a Git worktree',bare,base,'INVALID_WORKTREE')
    sub=repo/'sub';sub.mkdir();blocked('wrong repository top-level',sub,base,'WRONG_WORKTREE_ROOT')
    invoke(repo,'checkout','--orphan','unrelated');invoke(repo,'-c','user.name=Synthetic','-c','user.email=synthetic@example.invalid','commit','--allow-empty','-m','unrelated')
    blocked('non-ancestor input',repo,base,'INPUT_NOT_ANCESTOR')
# Read-only real ROOT check: Git metadata only, not model or payload access.
actual=gp.verify_git_ancestry(ROOT,'c3760b8ad75aeebd709a2ea09db14681c1ef5f5e')
report=dict(status='PASS',tests=results,actual_root_diagnostic=actual,python=sys.executable,git_version=invoke(ROOT,'--version'),real_model_forward=0,backward=0,optimizer_updates=0,formal_or_resume_launches=0,test_payload_reads=0)
(ROOT/'13_reports/wp17_cpa_v1/GIT_PREFLIGHT_FIX_20261129/WINDOWS_SYNTHETIC_TESTS.json').write_text(json.dumps(report,indent=2),encoding='utf8');print(json.dumps(report,indent=2))

