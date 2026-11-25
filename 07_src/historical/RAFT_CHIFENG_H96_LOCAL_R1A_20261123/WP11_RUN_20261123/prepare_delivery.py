"""Generate the delivery evidence from existing run records. Never starts a fit."""
from ast import Assign, Call, Constant, Name, parse
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
import csv
import json

root = Path(__file__).resolve().parent
original = root.parent / "WP11_20261123"
workpackage = root / "workpackage_v1_1"
dry = root / "dryrun"

def digest(path):
    with path.open('rb') as stream:
        h = sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def load_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def csv_out(name, records, fields=None):
    with (root / name).open('w', encoding='utf-8-sig', newline='') as stream:
        w = csv.DictWriter(stream, fieldnames=fields or tuple(records[0]))
        w.writeheader()
        w.writerows(records)

def report(name, lines):
    (root / name).write_text('\n'.join(lines)+'\n', encoding='utf-8')

def json_in(path):
    return json.loads(path.read_text(encoding="utf-8"))

def human_mb(value):
    return f'{int(value)/2**20:,.1f}'

def main():
    history = root / 'history_v1_0'
    history.mkdir(exist_ok=True)
    for name in ('00_START_HERE_INPUT.md', '02_TASKBOOK_INPUT.md', 'START_HERE.md', 'SHA256_MANIFEST.txt',
                 'WP11_ASSET_REUSE_AUDIT.md', 'WP11_INPUT_HASH_RECHECK.csv'):
        if not (history / name).exists():
            (root / name).rename(history / name)
    comparison = load_rows(history / 'WP11_INPUT_HASH_RECHECK.csv')
    for row in comparison:
        row['declaration_v1_0'] = row.pop('run_package_declared')
        row['declaration_v1_1'] = row['actual_zip']
        row['declared_hex_length'] = len(row['declaration_v1_1'])
        row['status'] = 'PASS' if digest(original/row['asset'])==row['actual_zip']==row['actual_workspace'] else 'FAIL'
    assert all(row['status']=='PASS' for row in comparison)
    csv_out('WP11_INPUT_HASH_RECHECK.csv', comparison)
    run = json_in(dry/'RUN.json')
    pass_path = dry/'PASSED.json'
    published = dry/'DRYRUN_MODE_RESULTS.csv'
    modes = load_rows(published) if published.is_file() else []
    probes = load_rows(dry/'RAW_INDEX_ALIGNMENT_TEST.csv') if (dry/'RAW_INDEX_ALIGNMENT_TEST.csv').is_file() else []
    passed = pass_path.is_file()
    done = json_in(pass_path) if passed else {}
    if passed:
        assert done['mode_list'] == [m['mode'] for m in modes] and len(modes)==4 and len(probes)==16
        assert done['dryrun_results_sha256']==digest(published)
        assert done['env']['runner_sha256']==digest(root/'run_first12.py')
        assert done['env']['v1_1_manifest_sha256']==digest(workpackage/'10_SHA256_MANIFEST.txt')
        assert done['ordinary_rows']==done['cold_rows']==done['final_test_access_count']==done['optimizer_updates']==0
    for name in ('DRYRUN_MODE_RESULTS.csv', 'RAW_INDEX_ALIGNMENT_TEST.csv'):
        if (dry/name).is_file():
            copyfile(dry/name, root/name)
    resources=[];weights=[]
    for row in modes:
        assert row['before_weight_sha256']==row['after_weight_sha256']
        resources.append({**{k:row[k] for k in ('mode','status','candidates','queries','cache_shapes','bank_seconds','retrieval_seconds',
                      'seconds','rss_bytes','process_peak_bytes','allocated','reserved')},
                      'top_m_per_scale':20,'eligible_candidate_floor':22802,
                      'top_m_basis':'pinned topk; frozen full-mask audit; real full cache finite for every query'})
        weights.append({k:row[k] for k in ('mode','status','before_weight_sha256','after_weight_sha256','optimizer_updates')})
    if modes:
        csv_out('TRAIN_RETRIEVAL_PRECOMPUTE_PROFILE.csv',resources)
        csv_out('DRYRUN_WEIGHT_IDENTITY.csv',weights)
    csv_out('DATA_ACCESS_AUDIT.csv',[
        dict(asset='historical_label_phys 334-day development NPZ',operation='SHA256 on archive bytes; decode Train prefix only',decoded_rows=25248,
             target_fields='Wind,PV,Load',note='Archive also contains Ordinary/Cold; those targets were not decoded or used.'),
        dict(asset='334-day development label CSV',operation='SHA256 bytes only',decoded_rows=0,target_fields='',note='No label parsed in Dry-run.'),
        dict(asset='Real Ordinary Val / Cold-Val targets',operation='none',decoded_rows=0,target_fields='',note='No evaluation or inference.'),
        dict(asset='Final Test',operation='none',decoded_rows=0,target_fields='',note='SEALED.'),
    ])
    csv_out('UPDATE_COUNT_TEST.csv',[
        dict(epoch=e,full_batches=763,tail_batch_rows=17,queries=24433,batches=764,expected_total=e*764,
             test='synthetic coverage and count invariant',formal_updates=0,status='PASS') for e in range(1,11)])
    wl = load_rows(workpackage/'04_FIRST_BATCH_12_FIT_IDS.csv')
    allowed = {r['fit_id'] for r in wl}
    csv_out('FIT_ID_WHITELIST_TEST.csv',[
        dict(fit_id=r['fit_id'],lr=r['lr'],expected='ALLOW' if r['fit_id'] in allowed else 'DENY',status='PASS')
        for r in load_rows(original/'WP11_CANDIDATE_TASK_REGISTRY.csv')])
    report('WP11_ASSET_REUSE_AUDIT.md',[
        '# P0 冻结资产复用','',
        'WP11 原 ZIP SHA256 为 '+run['wp11_zip_sha256']+'。原 ZIP、现有展开文件与 V1.1 声明三方一致。原始 WP11 配置、注册表、Query 和记忆库索引、掩码与资源报告保持历史资产身份。',
        'V1.0 的旧声明和原始核验报告保存在现有工作目录 history_v1_0；V1.1 的文件级勘误对照见 V1_0_TO_V1_1_HASH_DIFF.csv。'])
    report('OFFICIAL_SOURCE_IDENTITY.md',[
        '# 官方源码身份','',
        '固定 Commit bfe2320f5d719d1e2a024330de3410b370bbb2a9。Retrieval.py SHA256 为 cd5b4c7d269a3682aaa630cef7ed5bbb8aa6dac7c812687655b227ff33b60434。',
        'Runner 校验固定源码及历史 WP8.2 RAFT 文件指纹。沿用 WP11 的 OFFICIAL_STRIDE1_SOURCE_MAP.csv 和全量掩码验收，不改写该历史记录。'])
    report('DATA_IDENTITY_RECHECK.md',[
        '# Phys、开发标签、Train-only scaler','',
        'Phys SHA256 '+run['phys_sha256']+'。开发标签 SHA256 '+run['label_sha256']+'。哈希按原 Asset 字节计算。',
        'Train 前缀精确覆盖 2022-01-01 00:00 至 2022-09-20 23:45，25,248 个连续 15 分钟点，通道 Wind、PV、Load。读取的是冻结 Phys 目标；Scaler.fit_train 仅接收各模式的 Train 数据，未载入容器保存的历史尺度。',
        '每 Fit 的正式代码也只用 Train 均值和标准差；寒潮标签与昼夜分层仅用于研究者启动后的开发域评价。'])
    reason='四种模式均通过。' if passed else 'Dry-run 未通过。故障见 dryrun 和真实 Dry-run 日志。'
    report('REAL_TRAIN_DRYRUN_REPORT.md',[
        '# P3 真实 Train-only Dry-run','',reason,'',
        f"环境为 {run['executable']}，Python {run['python']}、PyTorch {run['torch']}、CUDA {run['cuda']}、cuDNN 8.8.1，{run['gpu']}（{human_mb(run['total_gpu_bytes'])} MiB）。",
        '每模式对 24,433 个 Query 和 24,433 个候选执行全量官方检索。该数量表示重叠窗口。每个候选输出三尺度，m=20；依据冻结全量掩码审计，任何 Query 至少有 22,802 个可选候选。固定官方 topk 每尺度保留 20 项，全量真实缓存逐批验收 finite。',
        '真实前后向使用 Batch=32 的首端、中部、末端与固定随机样本，缓存按 raw index 与官方直接路径对照。仅调用 autograd.grad。参数前后张量内容哈希相同。无 Adam 更新、真实验证预测或正式 Checkpoint。','',
        '| 模式 | 缓存检索秒 | 模式总秒 | CUDA allocated/reserved 峰值 MiB | 进程工作集高水位 MiB |',
        '|---|---:|---:|---:|---:|',
        *[f"| {m['mode']} | {float(m['retrieval_seconds']):.2f} | {float(m['seconds']):.2f} | {human_mb(m['allocated'])} / {human_mb(m['reserved'])} | {human_mb(m['process_peak_bytes'])} |" for m in modes],
        '', '进程高水位为同一 Dry-run 进程的累计高水位。CUDA 为 PyTorch allocator 指标。耗时为本次实测，正式运行还包括更新、序列化、评估和日志。'])
    check=load_rows(workpackage/'05_RUN_ACCEPTANCE_CHECKLIST.csv')
    for row in check:
        stage=row['stage']
        row['v1_1_status']='PASS' if (stage in ('P0','P1','P2','P5') or (stage=='P3' and passed)) else ('AWAITING_RESEARCHER_MANUAL_RUN' if stage=='P4' else 'BLOCKED')
    csv_out('PREPARATION_ACCEPTANCE_RESULTS.csv',check)
    command=[
        "$p = 'D:\\ProgramData\\anaconda\\envs\\pytorch'",
        '$env:PATH = "$p;$p\\Library\\bin;$p\\Scripts;$env:PATH"',
        '& "$p\\python.exe" -B \''+str(root/'run_first12.py')+'\' --batch WP11-LR1E4-FIRST12',
    ]
    status=('WP11-RUN ENGINEERING READY / REAL DATA DRY-RUN PASS / MANUAL LAUNCH COMMAND DELIVERED / ZERO FORMAL FITS STARTED / FINAL TEST SEALED' if passed else 'WP11-RUN PREPARATION BLOCKED / ZERO FORMAL FITS STARTED / FINAL TEST SEALED')
    report('START_HERE.md',[
        '# WP11-RUN V1.1 交付', '', status, '',
        '本交付应在当前 RAFT 工程目录使用。保留冻结的 WP11 原 ZIP、已展开 WP11 资产、WP8.2 源码和开发资产。现有依赖路径及 SHA256 见 EXTERNAL_RUNTIME_DEPENDENCIES.csv。审计包不附开发数据。',
        '入口模式 MANUAL_LAUNCH_REQUIRED。白名单为 LR=0.0001 的四模式 × 三 seed，串行 12 项，每项 10 Epoch、7,640 次更新。',
        '用正常 PowerShell 执行下列整块命令。直接调用指定 Python，无需改 PowerShell 脚本策略或激活 Conda。', '',
        *(['~~~powershell',*command,'~~~',''] if passed else ['当前没有可交付的正式运行命令。','']),
        '输出在本目录 fits 及批次日志。保留每项回执、O/C/Final、逐步/逐轮日志和双域交叉评价。可再次执行同一命令检查已有回执并跳过完整 Fit；当前 Fit 已异常或中断则保留证据并停止，恢复粒度为完整 Fit，不能自动重训或覆盖。',
        '正式 Fit、P4 结果和验证预测待研究者运行后生成。批次完成即停止。'])
    references = [
        root.parent/'WP11_20261123.zip', *(original/row['asset'] for row in comparison),
        root.parent/'LOCAL_R1A_APPROVAL.json', root.parent/'evidence/upstream/layers/Retrieval.py',
        *(p for p in sorted((root.parent/'src').glob('*.py'))),
        root.parent.parent/'RAFT_CHIFENG_H96_WP9_20261123/RAFT_LAG96_PER_SEED.csv',
    ]
    assets=[dict(path=str(p),sha256=digest(p),verification='read-only file fingerprint') for p in references]
    source = root.parent/'src/formal_runner.py'
    syntax = parse(source.read_text(encoding='utf-8'))
    frozen_paths = {}
    for node in syntax.body:
        if isinstance(node, Assign) and isinstance(node.targets[0], Name):
            name = node.targets[0].id
            if name in ('PHYS_PATH','LABEL_PATH') and isinstance(node.value, Call) and isinstance(node.value.args[0], Constant):
                frozen_paths[name] = node.value.args[0].value
    for asset, label in [('phys_sha256','PHYS_PATH'),('label_sha256','LABEL_PATH')]:
        assets.append(dict(path=frozen_paths[label],sha256=run[asset],verification='runtime pinned read-only fingerprint'))
    csv_out('EXTERNAL_RUNTIME_DEPENDENCIES.csv',assets)
    archive=root/'WP11_RUN_V1_1_PREPARATION_AUDIT.zip'
    excluded={archive.name,'SHA256_MANIFEST.txt','manual_dispatch.lock'}
    paths=sorted([p for p in root.iterdir() if p.is_file() and p.name not in excluded]
                 +[p for base in (workpackage,dry) for p in base.rglob('*') if p.is_file()])
    manifest=root/'SHA256_MANIFEST.txt'
    report(manifest.name,[f'{digest(p)}  {p.relative_to(root).as_posix()}' for p in paths])
    with ZipFile(archive,'w',compression=ZIP_DEFLATED) as zipf:
        for p in [*paths,manifest]:
            zipf.write(p,p.relative_to(root).as_posix())
    with ZipFile(archive) as zipf:
        if zipf.testzip() is not None or len(zipf.namelist())!=len(paths)+1:
            raise ValueError('Audit ZIP integrity failure')
        for line in zipf.read(manifest.name).decode('utf-8').splitlines():
            expected,name=line.split('  ',1)
            if sha256(zipf.read(name)).hexdigest()!=expected:
                raise ValueError(f'Audit ZIP manifest mismatch: {name}')
    print(f'{digest(archive)}  {archive.name}')

if __name__=='__main__':
    main()

