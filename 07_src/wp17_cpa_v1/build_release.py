"""Build a release only from completed synthetic acceptance, never start experiments."""
from pathlib import Path
import csv,json,hashlib,sys
import torch
from cpa import create,tensor_hashes,FROZEN
from transactions import sha
from campaign_wp17 import registry
ROOT=Path(__file__).resolve().parents[2];O=ROOT/'13_reports/wp17_cpa_v1/P1_20261128';C=ROOT/'08_configs/wp17_cpa_v1';C.mkdir(exist_ok=True,parents=True)
if __name__=='__main__':
    tests=json.loads((O/'TEST_MATRIX.json').read_text());assert all(r['status']=='PASS' for r in tests)
    assert json.loads((O/'RUNNER_INTEGRATION.json').read_text())['status']=='PASS'
    assert json.loads((O/'DEVELOPMENT_INDEX_AUDIT.json').read_text())['status']=='PASS'
    stats=json.loads((ROOT/'13_reports/wp17_cpa_v1/P0_20261128/P0_STATISTICS.json').read_text());initial=[]
    for row in registry():
        model=create(row['arm'],int(row['seed']),stats=stats);initial.append(dict(fit_id=row['fit_id'],arm=row['arm'],seed=int(row['seed']),initialization_streams=dict(B0=int(row['seed']),D=int(row['seed'])+170000,S=int(row['seed'])+270000),tensor_sha256=tensor_hashes(model),parameters=sum(p.numel() for p in model.parameters())))
    (C/'INITIALIZATION_IDENTITIES.json').write_text(json.dumps(initial,indent=2),encoding='utf8')
    for seed in (42,3407):
        a=[r for r in initial if r['seed']==seed]
        for k,v in a[0]['tensor_sha256'].items():
            if k.startswith('base.'):assert all(r['tensor_sha256'][k]==v for r in a)
            if k.startswith('dynamic.'):assert a[1]['tensor_sha256'][k]==v
    cfg=dict(arms=['D','D+S','W'],seeds=[42,3407],history=720,horizon=96,width=12,dropout=.05,batch=32,epochs=20,optimizer='AdamW',learning_rate=.0003,minimum_learning_rate=.00003,weight_decay=.0001,gradient_clip_l2=1.,schedule='epochwise cosine',train_windows=32209,steps_per_epoch=1007,updates_per_fit=20140,alpha=2,token_patches=[4,16,96],attention_heads=3,head_dimension=4,formal_launch='HUMAN_ONLY',final_test='SEALED',p0_commit='9658216940e516d80bb280f69a066b7ca7446659')
    (C/'RUN_CONFIG.json').write_text(json.dumps(cfg,indent=2),encoding='utf8')
    env=json.loads((ROOT/'13_reports/wp17_cpa_v1/P0_20261128/P0_ENVIRONMENT.json').read_text())
    files={}
    for folder in (ROOT/'07_src/wp17_cpa_v1',ROOT/'09_tests/wp17_cpa_v1',C):
        for path in sorted(folder.iterdir()):
            if path.is_file() and path.name!='RELEASE_MANIFEST.json':files[path.relative_to(ROOT).as_posix()]=sha(path)
    for path in (ROOT/'06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128').iterdir():
        if path.is_file():files[path.relative_to(ROOT).as_posix()]=sha(path)
    frozen=json.loads((FROZEN/'RELEASE_BINDING.json').read_text())['files']
    frozen['RELEASE_BINDING.json']=sha(FROZEN/'RELEASE_BINDING.json')
    for seed in (42,3407):
        rel=f'manual_runs_v12_v31_seed42_3407/WP15B-V12-E0-S{seed}';rec=json.loads((FROZEN/rel/'COMPLETE.json').read_text())
        frozen.update({rel+'/'+k:v for k,v in rec['outputs'].items()});frozen[rel+'/COMPLETE.json']=sha(FROZEN/rel/'COMPLETE.json')
    manifest=dict(status='ENGINEERING_READY',human_run_required=True,fit_complete=False,input_commit='9658216940e516d80bb280f69a066b7ca7446659',remote_recovery_input='d2a06c87b42b0cb497f3aca63e87237083c42861',files=files,frozen_files=frozen,environment=env,acceptance_tests=tests,formal_fits_started=0,real_model_forward=0,real_backward=0,real_optimizer_updates=0,test_payload_reads=0)
    (C/'RELEASE_MANIFEST.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    release=sha(C/'RELEASE_MANIFEST.json')
    prefix='powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\\codex code\\RAFT-Chifeng-H96-Forecasting\\07_src\\wp17_cpa_v1\\Run-WP17.ps1"'
    (O/'RUN_COMMANDS.md').write_text('# WP17 manual commands\n\nRelease SHA256: '+release+'\n\nOnly the researcher runs formal/resume; Codex has not run either.\n\nFormal, exactly six fits in registry order:\n\n```powershell\n'+prefix+' -Mode formal -HumanLaunch -ReleaseSha256 '+release+'\n```\n\nRead-only status (checks output hashes, committed epoch and exclusive lock):\n\n```powershell\n'+prefix+' -Mode status\n```\n\nResume the same six identities; verified complete fits skipped, incomplete fit resumes the last atomic epoch including RNG/optimizer:\n\n```powershell\n'+prefix+' -Mode resume -HumanLaunch -ReleaseSha256 '+release+'\n```\n\nStop in the owning terminal with Ctrl+C. An interrupted epoch replays from the previous committed LAST. Do not delete locks, checkpoints or partial evidence, and do not kill unrelated Python processes. Status shows recorded owner PID separately from the live exclusive lock. Keep ~8 hours available and at least 2 GiB free host memory; host peak RAM is an estimate, not a measured training peak. Synthetic GPU peaks and timing are in SYNTHETIC_BENCHMARK.json. Validation/diagnostic/probe/checkpoint and figures add overhead to the training-only estimate.\n',encoding='utf8')
    print(release)
