"""Fingerprint the pinned local runtime and inherited scientific dependencies."""
import importlib.metadata as md
import subprocess
import sys
from pathlib import Path
import torch
from core import HERE,ROOT,PRE,digest

def dependencies():
    exe=Path(sys.executable).resolve()
    target=Path(r'D:\ProgramData\anaconda\envs\pytorch\python.exe').resolve()
    if exe!=target or sys.version_info[:3]!=(3,10,18) or str(torch.__version__)!='2.2.2+cu121':
        raise ValueError('Pinned environment mismatch')
    if not torch.cuda.is_available() or torch.version.cuda!='12.1':raise ValueError('CUDA mismatch')
    gpu=torch.cuda.get_device_properties(0)
    if 'RTX 3050 Laptop' not in gpu.name or not 3900*2**20<=gpu.total_memory<=4200*2**20:
        raise ValueError('Expected RTX 3050 Laptop 4GiB')
    smi=subprocess.check_output(['nvidia-smi','--query-gpu=name,driver_version','--format=csv,noheader'],
                                text=True).strip()
    files=[PRE/'assets.py',PRE/'retrieval.py',PRE/'diagnose.py',ROOT/'WP11_20261123/wp11_runner.py',
           ROOT/'WP11_20261123/MEMORY_BANK_STRIDE1_INDEX.csv',ROOT/'WP11_20261123/TRAIN_QUERY_STRIDE1_INDEX_L720.csv',
           ROOT/'evidence/upstream/layers/Retrieval.py',ROOT/'src/raft.py',ROOT/'src/data.py',
           ROOT/'WP11_RUN_20261123/run_first12.py',HERE/'official_reference/Retrieval.py',ROOT/'WP14_FIT_V10_20261124/V1_1/PHYS_VERSION_BINDING.json',
           *(HERE/n for n in ('core.py','cache.py','official_adapter.py','multiscale.py','runner.py',
             'identity.py','build_pvnonneg.py','B0_B1_B2_CONFIG.yaml',
             'B0_B1_B2_TASK_REGISTRY.csv','PHYS_TARGET_FREEZE.json','DEVELOPMENT_QUERY_HASHES.csv','TRAIN_SCALER_AUDIT.csv'))]
    return dict(python=sys.version.split()[0],executable=str(exe),executable_sha=digest(exe),
                packages={n:md.version(n) for n in ('torch','numpy','scipy','psutil')},cuda=torch.version.cuda,
                cudnn=torch.backends.cudnn.version(),driver=smi,gpu=gpu.name,gpu_total_bytes=gpu.total_memory,
                hashes={str(p.relative_to(ROOT)):digest(p) for p in files})

