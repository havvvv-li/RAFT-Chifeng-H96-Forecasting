"""Publish the ready package only when cache, frozen routing, and read-only checks pass."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import csv
import core,runner
from assets import csv_out,write

P=core.HERE
def doc(name,value):(P/name).write_text(value+'\n',encoding='utf-8')
def get(name):return runner.read(P/name)
def main():
    d=runner.target_freeze()
    assert d['status']=='FROZEN' and d['changed']==[11,129,0]
    c,registry=runner.configuration()
    assert len(registry)==9 and c['batch']==32 and c['epochs']==20
    src=P.parent
    assert core.digest(P/'B0_B1_B2_TASK_REGISTRY.csv')==core.digest(src/'B0_B1_B2_TASK_REGISTRY.csv')
    assert runner.read(src/'B0_B1_B2_CONFIG.yaml')==c
    a,b=[(f/'core.py').read_text(encoding='utf-8') for f in (P,src)]
    assert a[a.index('class Residual'):]==b[b.index('class Residual'):]
    a,b=[(f/'runner.py').read_text(encoding='utf-8') for f in (P,src)]
    for m,n in [('def normalized_mse','def normalized_batch'),('def ordinary_pass','def run_fit')]:
        assert a[a.index(m):a.index(n)]==b[b.index(m):b.index(n)]
    tests=(P/'RECOVERY_REGRESSION.log').read_text(encoding='utf-8-sig')
    assert 'Ran 8 tests' in tests and '\nOK' in tests
    cand=get('FROZEN_CACHE_RECEIPT.json')
    assert cand['queries']=={'Train':24433,'Ordinary Val':68,'Cold-Val':3}
    assert cand['sha256']==core.digest(P/'FROZEN_RETRIEVAL_B1_B2/arrays.npz')
    diag=get('DEVELOPMENT_RECHECK_RECEIPT.json')
    dr=get('REAL_DATA_DRY_RUN_RECEIPT.json')
    assert len(runner.rows(P/'FROZEN_CACHE_SAMPLE_REPLAY.csv'))==2
    assert dr['cases']==6 and dr['cache_commit_sha256']==cand['commit_sha256']
    assert dr['cold_model_calls']==diag['cold_model_predictions']==diag['optimizer_updates']==dr['real_backward']==dr['optimizer_updates']==dr['final_test_access']==0
    assert diag['cold_passes']==diag['cold_events']==1
    assert not (P/'manual_formal_runs_v112').exists()
    assert diag['chosen']['Wind']['group']==diag['chosen']['PV']['group']=='D4' and diag['chosen']['Load']['group']=='D0'
    assert all(x['k']==20 for x in diag['chosen'].values())
    doc('PV_NONNEG_DATA_AUDIT.md',f"""# Phys-v1.1-PVnonneg

父本是冻结 PVday0，派生资产 SHA256 {d['sha256']}。仅截负值 140 个，Train/Ordinary/Cold 分别为11/129/0，未移动夜间边界，原掩码与所有正值逐点完全保留。历史太阳几何仅用于差分报告的日出日落标签。中央代理零度穿越前后一小时的局部差分有 Train 15、Ordinary 179、Cold 0 个改动；最大带符号 Ramp 变化绝对值分别 1.528913、2.280882、0。194 个变化差分的绝对幅度全部下降，其中 Train/Ordinary 日出侧 11/92，日落侧 4/87。最大差异发生在 2022-09-29 18:15→18:30，差分由 2.280882 变为 0。代理穿越不代表单站实测日出时刻。历史均值/尺度列留档；实际训练重新估计 Train-only scaler。""")
    chosen=diag['chosen']
    doc('DEVELOPMENT_RECHECK_REPORT.md',f"""# 冻结口径复核

Ordinary 68天 D0–D7、lag96 和冻结 WP11 O 对照重新计算。WP11 12 个 O 权重与原标准化参数保持冻结，改变 Query 和 Train Value 后重新计算检索和预测。真正的新 WP14 scaler 只用新目标 Train。归档旧输入重放用于交叉校验。

| 目标 | 冻结路由 | Ordinary RMSE |
|---|---|---:|
| Wind | {chosen['Wind']['group']} / K20 | {chosen['Wind']['rmse']:.4f} |
| PV 白天 | {chosen['PV']['group']} / K20 | {chosen['PV']['rmse']:.4f} |
| Load | {chosen['Load']['group']} / K20 | {chosen['Load']['rmse']:.4f} |

Cold三日仅一次冻结原生Value诊断及lag96，同一连续过程。没有正式 Cold 模型预测，也没有据此更改路由或预算。""")
    doc('CACHE_RUNNER_VALIDATION.md',f"""# 缓存、恢复及只读 Dry-run

一次正式可复用 B1/B2 排名缓存已提交，覆盖24,433/68/3个Train/Ordinary/Cold Query、三个尺度、20邻居，完成全覆盖候选合法性与 B2 Load 共享核验。目标、Query、依赖、缓存数据与提交文件分别绑定。Dry-run 从磁盘读取已提交文件，并显式禁止调用 retrieve，三组 Train/Ordinary 六项既有张量契约和 normalized MSE 都通过。另按原始 Batch 边界各抽查一个 Train/Ordinary 批次，独立重排与缓存一致。真实 Dry-run {dr['time_seconds']:.1f}秒，未创建优化器、无 Cold 模型调用。

8项定点合成回归验证 normalized MSE、三目标等权、O/C分离、同分、1.05各项门槛、中断恢复及跳过已完成项。没有重修 Checkpoint。正式 Runner 复用本目录已提交缓存；只读检查不调用正式入口。""")
    doc('RESOURCE_AND_RUNTIME_V112.md',f"""# 资源预算

本次一次共享实际缓存耗时 {cand['seconds']/60:.2f} 分钟（含数据/库构建、提交和合法性检查），数组 {cand['bytes']/2**20:.2f} MiB，PyTorch 峰值 allocated/reserved {cand['cuda_allocated']/2**20:.1f}/{cand['cuda_reserved']/2**20:.1f} MiB。已完成并打包，可复用。首次正式入口仅重建内存 Value 视图和校验缓存，不再次检索。

沿用 V1.1 RTX3050 合成的实际 forward/backward/AdamW 步速。764步/轮、15,280步/Fit、137,520步/9项，预计约3.68–3.70小时（含验证及Checkpoint代理），较慢情景约4.73小时。模型训练耗时是外推，磁盘与温控会影响耗时。当前已完成的共享预计算不重复计入正式拟合时间。""")
    doc('NO_FITTING_ATTESTATION.md','''# NO-FITTING

真实 backward、optimizer.step、正式拟合、Cold-Val真实模型预测、Final Test访问均为0。冻结权重历史基线只在Ordinary重放。Cold只用于固定检索与lag96确认，三日视为一个连续过程。真实缓存计算和真实前向均用 inference_mode，正式 PowerShell 命令未调用。合成独立回归不接收真实数据。''')
    csv_out(P/'COMPLETION_MATRIX.csv',[dict(item=k,status='PASS',evidence=e) for k,e in [
        ('PV冻结与Ramp审计','PV_PARTITION_AUDIT.csv; PV_LOCAL_RAMP_DIFF.csv'),
        ('Train scaler与候选库、缓存','TRAIN_SCALER_AUDIT.csv; TRAIN_KV_24433_INDEX.csv; FROZEN_CACHE_RECEIPT.json'),
        ('Layer A与lag96','DEVELOPMENT_RECHECK_RECEIPT.json; COLD_FROZEN_RETRIEVAL_CONFIRMATION.csv'),
        ('缓存复用、Dry-run与恢复','REAL_DATA_DRY_RUN_RECEIPT.json; RECOVERY_REGRESSION.log'),
        ('九项冻结与仅手动入口','B0_B1_B2_TASK_REGISTRY.csv; NO_FITTING_ATTESTATION.md')]])
    state='WP14-FIT V1.1.2 ENGINEERING READY / 9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED'
    doc('START_HERE.md','# V1.1.2 审计与手动入口\n\n'+state+
        '\n\n只对父PVday0负点归零，原正值/掩码与历史档全部保留。Checkpoint沿用V1.1.1。'
        ' 先看 COMPLETION_MATRIX.csv 和 DEVELOPMENT_RECHECK_REPORT.md。缓存已提交。RUN_COMMANDS.ps1 是本轮唯一正式命令，研究者审阅后手动执行。')
    command=f"""$p = 'D:\\ProgramData\\anaconda\\envs\\pytorch'
$env:PATH = "$p;$p\\Library\\bin;$p\\Scripts;$env:PATH"
& "$p\\python.exe" -B '{P/'runner.py'}' --researcher-launch {runner.SCOPE}
exit $LASTEXITCODE"""
    doc('RUN_COMMANDS.ps1',command)
    write(P/'FINAL_ACCEPTANCE.json',dict(status='ENGINEERING_READY',real_updates=0,task_count=9))
    names=['core.py','cache.py','multiscale.py','identity.py','runner.py','official_adapter.py','B0_B1_B2_TASK_REGISTRY.csv',
           'B0_B1_B2_CONFIG.yaml','DEPENDENCY_FINGERPRINTS.json','FINAL_ACCEPTANCE.json','PHYS_TARGET_FREEZE.json',
           'PHYS_V1_1_PVNONNEG_DEVELOPMENT.npz','DEVELOPMENT_QUERY_HASHES.csv','TRAIN_SCALER_AUDIT.csv',
           'DEVELOPMENT_RECHECK_RECEIPT.json','REAL_DATA_DRY_RUN_RECEIPT.json','FROZEN_CACHE_RECEIPT.json',
           'FROZEN_RETRIEVAL_B1_B2/arrays.npz','FROZEN_RETRIEVAL_B1_B2/COMPLETE.json',
           *[f'BASELINE_Multi_{s}.npz' for s in range(3)]]
    write(P/'RELEASE_INPUTS_SHA256.json',{n:core.digest(P/n) for n in names})
    runner.verify_launch(runner.SCOPE)
    assert not (P/'manual_formal_runs_v112').exists()
    doc('MANUAL_PREFLIGHT.log','PASS verify_launch only, no manual_run and no formal output.')
    files=sorted(p for p in P.rglob('*') if p.is_file() and p.name not in ('SHA256_MANIFEST.txt','test_v111.py') and
             '__pycache__' not in p.parts and not p.name.endswith('.lock') and
             not any('.stage.' in k or '.quarantine.' in k for k in p.parts))
    manifest=P/'SHA256_MANIFEST.txt'
    doc(manifest.name,'\n'.join(f'{core.digest(p)}  {p.relative_to(P).as_posix()}' for p in files))
    dest=core.ROOT/'RAFT_CHIFENG_WP14_FIT_V1.1.2_ENGINEERING_AUDIT_20261124.zip'
    stage=dest.with_suffix('.zip.partial')
    with ZipFile(stage,'w',ZIP_DEFLATED,compresslevel=4) as z:
        for p in files+[manifest]:z.write(p,p.relative_to(P).as_posix())
    with ZipFile(stage) as z:
        assert z.testzip() is None
        for row in z.read(manifest.name).decode().splitlines():
            h,n=row.split('  ',1)
            assert sha256(z.read(n)).hexdigest()==h
    stage.replace(dest)
    print(dest,core.digest(dest),len(files)+1,flush=True)
if __name__=='__main__':main()

