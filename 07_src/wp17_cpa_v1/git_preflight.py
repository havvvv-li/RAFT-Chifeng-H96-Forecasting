"""Windows Git discovery and fail-closed release ancestry validation (stdlib only)."""
import os
from pathlib import Path
import shutil
import subprocess

def git_candidates():
    return [Path(os.environ.get('ProgramFiles', 'C:/Program Files'))/'Git/cmd/git.exe',
            Path(os.environ.get('ProgramFiles', 'C:/Program Files'))/'Git/bin/git.exe',
            Path(os.environ.get('ProgramFiles(x86)', 'C:/Program Files (x86)'))/'Git/cmd/git.exe',
            Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'AppData/Local')))/'Programs/Git/cmd/git.exe',
            Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe']

def find_git():
    located=shutil.which('git')
    for candidate in ([Path(located)] if located else []) + git_candidates():
        if candidate.is_file():return str(candidate.resolve())
    raise RuntimeError('GIT_EXECUTABLE_MISSING: Git not found on PATH or in supported Windows installation locations.')

def verify_git_ancestry(root,input_commit):
    root=Path(root)
    if not root.is_dir():raise RuntimeError('INVALID_ROOT: repository working directory does not exist or is not a directory: '+str(root))
    root=root.resolve();executable=find_git()
    def run(*arguments):
        try:return subprocess.run([executable,*arguments],cwd=str(root),capture_output=True,text=True,encoding='utf-8',errors='replace')
        except OSError as exc:raise RuntimeError('GIT_PROCESS_START_FAILED: executable='+executable+'; cwd='+str(root)+'; '+str(exc)) from exc
    top=run('rev-parse','--show-toplevel')
    if top.returncode!=0:raise RuntimeError('INVALID_WORKTREE: ROOT is not a valid Git working tree: '+str(root)+'; '+top.stderr.strip())
    if Path(top.stdout.strip()).resolve()!=root:raise RuntimeError('WRONG_WORKTREE_ROOT: ROOT must be the expected repository top-level directory: '+str(root))
    result=run('merge-base','--is-ancestor',input_commit,'HEAD')
    if result.returncode==1:raise RuntimeError('INPUT_NOT_ANCESTOR: release input commit is not an ancestor of HEAD.')
    if result.returncode!=0:raise RuntimeError('GIT_ANCESTRY_CHECK_FAILED: Git returned '+str(result.returncode)+'; '+result.stderr.strip())
    return dict(git_executable=executable,root=str(root),input_commit=input_commit,ancestry='PASS')

