"""Publish blocked engineering audit. No model execution."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import json
import core
import runner
from assets import csv_out,write

HERE=core.HERE
P=core.PARENT_V11
def doc(n,s):(HERE/n).write_text(s+'\n',encoding='utf-8')
def main():
    test=(HERE/'UNIT_TESTS_V111.log').read_text(encoding='utf-8-sig')
    assert 'Ran 9 tests' in test and '\nOK' in test
    rec=runner.read(HERE/'PARENT_ONLY_DRY_RUN_RECEIPT.json')
    assert rec['cases']==6 and rec['cold_model_predictions']==rec['real_backward']==rec['optimizer_updates']==rec['final_test_access']==0
    assert not (HERE/'manual_formal_runs_v111').exists()
    a,b=[p.read_text(encoding='utf-8') for p in (P/'core.py',HERE/'core.py')]
    assert a[a.index('class Residual'):]==b[b.index('class Residual'):]
    parent=runner.read(P/'B0_B1_B2_CONFIG.yaml')
    child,matrix=runner.configuration()
    assert {k:(parent[k],v) for k,v in child.items() if parent[k]!=v}=={'target':('Phys-v1.1-PVday0','Phys-v1.1-PVnonneg')}
    assert core.digest(HERE/'B0_B1_B2_TASK_REGISTRY.csv')==core.digest(P/'B0_B1_B2_TASK_REGISTRY.csv')
    assert len(matrix)==9
    try:runner.verify_launch(runner.SCOPE)
    except PermissionError as ex:
        assert 'solar provenance unresolved' in str(ex)
        doc('MANUAL_GATE_TEST.log',str(ex)+'; rejected before data or output')
    else:raise AssertionError('Blocked release permitted launch')
    stats=runner.rows(HERE/'PV_CANDIDATE_PARTITION_AUDIT.csv')
    assert sum(int(r['central_positive_night_zeroed']) for r in stats)==497
    history=runner.rows(HERE/'PV_CANDIDATE_QUERY_DIFF.csv')
    n=lambda domain,key:sum(q[f'parent_{key}_sha256']!=q[f'candidate_{key}_sha256'] for q in history if q['split']==domain)
    m=runner.read(HERE/'PV_CANDIDATE_MANIFEST.json')
    doc('START_HERE.md',f'''# WP14-FIT V1.1.1 工程审计

WP14-FIT V1.1.1 CHECKPOINT METRIC ALIGNED / PV TARGET FREEZE BLOCKED / 9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED

正式 Phys-v1.1-PVnonneg 数据版本未冻结。候选为中央代理−6°敏感性资产，SHA256 {m['sha256']}。候选 Ordinary 历史 Query 变化 {n('Ordinary Val','query')} 天，目标变化 {n('Ordinary Val','truth')} 天；Cold 历史变化 {n('Cold-Val','query')} 天、目标变化 {n('Cold-Val','truth')} 天。须补场站或聚合几何认证后才能复核新版本依赖资产。

Normalized MSE 已联动 O/C 与组间规则。9项合成测试通过，冻结父目标 Train/Ordinary 三臂 6 项代表性真实前向通过。没有把父版本端到端结果登记成新目标通过。禁止用 V1.1 历史命令替代本版；本版无正式放行命令。''')
    doc('UNIT_TEST_REPORT.md','''# 测试结果

九项测试通过。包括 MSE 与最差目标 RMSE 排序相反、同时与 MAE/lag96 和 Ramp MAE/lag96 排序相反、等权与完整尾点、独立 O/C/同分、三 seed 闸门、PV 掩码及曙暮光、Ordinary 1.05、合成中断恢复和完成项跳过、启动/封存阻断。第一轮续训用例因测试前尚未生成发布指纹清单而失败，补齐真正受阻发布的清单后全量重跑通过。初次日志保留。''')
    doc('PARENT_ONLY_DRY_RUN_REPORT.md',f'''# 只读 Dry-run

被核准的历史父版本 Phys-v1.1-PVday0，仅 Train 与 Ordinary 解码。24,433个 Train 候选，三组各取两域代表 Batch，无梯度，并复核规范化值。共6项，耗时 {rec['total_seconds']:.2f} 秒，显存 allocated/reserved {rec['peak_allocated']/2**20:.1f}/{rec['peak_reserved']/2**20:.1f} MiB。Cold 无模型预测，未保存权重。最终目标 Dry-run 因目标未冻结而待验。''')
    csv_out(HERE/'WP14_COMPLETION_MATRIX.csv',[dict(step=a,status=b,evidence=c) for a,b,c in [
        ('WP14.1','BLOCKED','source and separate candidate complete; actual PV site not certified'),
        ('WP14.2','BLOCKED','candidate scaler sensitivity created; final target-dependent bank, cache, baseline, D0-D7 pending'),
        ('WP14.3','COMPLETE','normalized_mse and O/C pair validation'),
        ('WP14.4','COMPLETE','three-seed eligibility, aggregate normalized MSE, existing ties'),
        ('WP14.5','PARTIAL','9 tests passed; parent Train/Ordinary only; final version not frozen'),
        ('Release','BLOCKED','explicit gate denied prior to data/output')]])
    source=Path('D:/codex code/ECF_GITHUB_REPOSITORY/repository/runs/STAGED_OPT_READY_20261113')
    sources=[source/'pv_phys.py',source/'PV_MASK_EVIDENCE.md',core.PRE/'WP12_PRE/PV_PHYS_V1_V2_COMPARISON.md',
           core.ROOT/'protocol/05_CHECKPOINT_AND_DUAL_SELECTION_POLICY.md',
           core.ROOT/'RAFT_CHIFENG_WP14_FIT_V1.1_ENGINEERING_AUDIT_20261124.zip']
    write(HERE/'PROVENANCE_SOURCE_SHA256.json',{str(x):core.digest(x) for x in sources})
    write(HERE/'DEPENDENCY_FINGERPRINTS.json',rec['env'])
    names=list(runner.read(HERE/'RELEASE_INPUTS_SHA256.json'))+[
        'FINAL_ACCEPTANCE.json','DEPENDENCY_FINGERPRINTS.json','CHECKPOINT_SELECTION_PROTOCOL_V1.1.1.md',
        'PV_SOLAR_PROVENANCE_AND_CANDIDATE_AUDIT.md','PROVENANCE_SOURCE_SHA256.json','WP14_COMPLETION_MATRIX.csv']
    write(HERE/'RELEASE_INPUTS_SHA256.json',{n:core.digest(HERE/n) for n in names})
    files=sorted(p for p in HERE.rglob('*') if p.is_file() and p.name!='SHA256_MANIFEST.txt' and '__pycache__' not in p.parts)
    manifest=HERE/'SHA256_MANIFEST.txt'
    doc(manifest.name,'\n'.join(f'{core.digest(p)}  {p.relative_to(HERE).as_posix()}' for p in files))
    dest=core.ROOT/'RAFT_CHIFENG_WP14_FIT_V1.1.1_BLOCKED_AUDIT_20261124.zip'
    tmp=dest.with_suffix('.zip.partial')
    with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=6) as z:
        for p in files+[manifest]:z.write(p,p.relative_to(HERE).as_posix())
    with ZipFile(tmp) as z:
        assert z.testzip() is None
        for line in z.read(manifest.name).decode().splitlines():
            h,n=line.split('  ',1)
            assert sha256(z.read(n)).hexdigest()==h
    tmp.replace(dest)
    print(dest,len(files)+1,core.digest(dest))
if __name__=='__main__':main()

