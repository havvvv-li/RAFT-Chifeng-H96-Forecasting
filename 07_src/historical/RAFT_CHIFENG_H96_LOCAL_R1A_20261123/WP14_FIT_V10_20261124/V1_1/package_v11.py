"""Collate measured results and release only after all preparation gates pass."""
import csv,json,re
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from core import HERE,ROOT,PRE,digest,sha256
from assets import csv_out,write
import runner
RESEARCH='历史功率—未来Oracle天气条件化检索与多源时序上下文编码的目标专属多尺度RAFT预测框架'

def read(name):return runner.read(HERE/name)
def rows(name):return runner.rows(HERE/name)
def doc(name,text):(HERE/name).write_text(text+'\n',encoding='utf-8')
def main():
    dry=read('REAL_DATA_DRY_RUN_RECEIPT.json')
    assert dry['cases']==9 and all(dry[k]==0 for k in ('real_backward','optimizer_updates','checkpoint_saved',
                                                       'cold_forecast_export','final_test_access'))
    audit=read('ORDINARY_REEVALUATION_RECEIPT.json')
    assert [audit[k] for k in ('days','cold_evaluations','baseline_fits')]==[68,0,12]
    assert all(float(r['parent_prediction_max_abs_delta'])==0 for r in rows('WP11_BASELINE_REPLAY.csv'))
    assert read('PHYS_VERSION_BINDING.json')['point_changes']==[0,9,0]
    assert digest(HERE/'PHYS_V1_1_PVDAY0_DEVELOPMENT.npz')==read('PHYS_VERSION_BINDING.json')['sha256']
    log=(HERE/'V11_UNIT_TESTS.log').read_text(encoding='utf-8-sig')
    assert 'Ran 12 tests' in log and re.search(r'(?m)^OK$',log)
    assert 'second-process writer rejected' in (HERE/'WINDOWS_LOCK_IPC_TEST.log').read_text(encoding='utf-8-sig')
    assert not (HERE/'manual_formal_runs_v11').exists()
    c,registry=runner.configuration()
    assert len(registry)==9 and c['epochs']==20 and c['batch']==32
    assert all(r['status']=='PASS' for n in ('SCALE_WEIGHT_TESTS.csv','ORDINARY_NONINFERIORITY_TESTS.csv') for r in rows(n))
    past=runner.rows(PRE/'WP14_LAYER_A/RETRIEVAL_VIEW_RESULTS.csv')
    current=rows('ORDINARY_V11_LAYER_A_SUMMARY.csv')
    tab=['| 组 | Wind 原 / 新 | PV 白天原 / 新 | Load 原 / 新 |','|---|---:|---:|---:|']
    rank={}
    for k in range(8):
        g=f'D{k}'
        values=[]
        for t in ('Wind','PV','Load'):
            seg='daylight' if t=='PV' else 'all'
            sel=lambda table:next(r for r in table if r['domain']=='Ordinary Val' and r['target']==t
                                 and r['group']==g and r['k']=='20' and r['segment']==seg)
            a,b=[float(sel(table)['rmse']) for table in (past,current)]
            values.append(f'{a:.2f} / {b:.2f}')
            rank.setdefault(t,[]).append((b,g))
        tab.append('| '+' | '.join([g,*values])+' |')
    winners=[min(rank[t])[1] for t in ('Wind','PV','Load')]
    assert winners==['D4','D4','D0'],winners
    prior_wind=next(r for r in past if r['domain']=='Cold-Val' and r['target']=='Wind' and r['group']=='D4' and r['k']=='20')
    doc('LAYER_A_V1_1_ORDINARY_REEVALUATION.md',
        '# Ordinary 原版与派生目标比较\n\n68天逐 Query 重算 D0–D7、支持度、负对照及 lag96，原历史文件未覆盖。表为K20 RMSE，单位为原生功率。\n\n'
        +'\n'.join(tab)+'\n\n胜出仍是 Wind/PV 的 D4 和 Load 的 D0。Cold 无新排名；原唯一低温过程的 Wind D4 日内/差分相关分别为 '
        +f"{float(prior_wind['intraday_corr']):.3f} / {float(prior_wind['diff_corr']):.3f}。"
        +' V10无训练等权 MS 的 PV 白天 Ramp MAE 17.81→24.97（+40.16%）保留。V1.1按研究者决策以训练后双域评价和含白天 Ramp 的 Ordinary 1.05 门槛处理。')
    res=read('SYNTHETIC_RESOURCE.json')
    rs=rows('SYNTHETIC_RUNTIME.csv')
    assert res['synthetic_steps']==30 and res['real_steps']==0
    assert all(int(r['steps'])==10 and int(r['parameters'])==28416 for r in rs)
    assert res['bank_candidates']==24433
    steps=764*20
    middle=[float(r['median_seconds']) for r in rs]
    high=[float(r['max_seconds']) for r in rs]
    cache=768*res['cache_median_seconds_32']+res['bank_seconds']
    training=3*steps*sum(middle)
    val=3*88*sum(middle)
    t0=(training+val+cache+198*.1)/3600
    t1=(training+val+cache+198*.5)/3600
    t2=(3*(steps+88)*sum(high)+cache+198*.5)/3600
    tab=['| arm | 秒/步中位 | 20轮单Fit分钟 | allocated / reserved MiB |','|---|---:|---:|---:|']
    for r,t in zip(rs,middle):
        tab.append(f"| {r['arm']} | {t:.4f} | {t*steps/60:.2f} | {int(r['allocated_peak'])/2**20:.0f} / {int(r['reserved_peak'])/2**20:.0f} |")
    doc('RESOURCE_AND_RUNTIME_V1_1.md',f'''# RTX 3050 资源实测

RTX3050，Batch32，24,433 条合成候选，三组各10个完整前反向、梯度裁剪及 AdamW 步；前2步剔除。B0测量时检索库驻留，仅作显存保守代理。进程工作集峰值 {res['cpu_peak']/2**30:.2f} GiB。

'''+ '\n'.join(tab)+f'''

每轮764步（尾批17），每Fit15,280步，9项137,520步。九项训练中位外推 {training/3600:.2f} 小时。实际合成缓存测量 {res['cache_median_seconds_32']:.3f} 秒／32 Query，全开发一份共享缓存一次外推 {cache/60:.1f} 分钟；数组 {res['encoded_cache_bytes']/2**20:.1f} MiB，不计文件头和原始索引小量开销。真实代表性只读 Dry-run 本次为 {dry['total_seconds']:.1f} 秒，不等同训练。

每Fit验证共88个前向 Batch（逐轮双域+O/C交叉）。借合成训练步作保守的量级代理，全批约 {val:.0f} 秒，未专门实测真实双域全量耗时。180次LAST及18次O/C，I/O情景0.1–0.5秒/次（合计20–99秒）另计，CSV、预测压缩、重启及温控另留余量。

无有效缓存时正常代理 {t0:.2f}–{t1:.2f} 小时，使用探针较慢步的情景约 {t2:.2f} 小时；有效缓存复用减一次 {cache/60:.1f} 分钟。断点最多重放一个未提交Epoch，缓存中断未提交则需重新计算一次。''')
    doc('UNIT_TEST_REPORT.md','''# V1.1 新版测试

12项全量合成测试通过，见 V11_UNIT_TESTS.log。包含 V1.0 7项从新源码重跑、V1.1 的尺度/梯度/原版D4/完整Ordinary约束/缓存故障和 Checkpoint 增量测试。另由独立第二进程验证 Windows 实际缓存锁。GPU 合成三组各10个 AdamW 更新。真实开发9个组×域的代表性批次通过 inference_mode 审计。原 WP11 官方源码保留旧警告原件。''')
    tests=[
        ('WP14.1','Layer A历史身份和上下文范围','LAYER_A_DECISION_REVIEW.md; CURRENT_B0_B1_B2_INFORMATION_PATH.csv'),
        ('WP14.2','零初始等价和目标独立','SCALE_WEIGHT_TESTS.csv; TARGET_SPECIFIC_SCALE_FUSION_AUDIT.md'),
        ('WP14.3','派生数据、Ordinary D0-D7、lag96、WP11基线','PHYS_VERSION_BINDING.json; ORDINARY_REEVALUATION_RECEIPT.json'),
        ('WP14.4','真实只读、缓存事务与依赖','REAL_DATA_DRY_RUN_RECEIPT.json; DEPENDENCY_FINGERPRINTS.json; WINDOWS_LOCK_IPC_TEST.log'),
        ('WP14.5','Checkpoint及严格普通非劣化','ORDINARY_NONINFERIORITY_TESTS.csv; V11_UNIT_TESTS.log'),
        ('WP14.6','完整测试及GPU合成资源','UNIT_TEST_REPORT.md; SYNTHETIC_RUNTIME.csv'),
        ('WP14.7','9项固定手动运行与封存','B0_B1_B2_TASK_REGISTRY.csv; NO_FITTING_ATTESTATION.md; RUN_COMMANDS.ps1')]
    csv_out(HERE/'WP14_1_TO_7_COMPLETION_MATRIX.csv',[dict(workstream=i,requirement=r,evidence=e,status='PASS') for i,r,e in tests])
    state='WP14-FIT V1.1 ENGINEERING READY / 9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED'
    doc('FINAL_ENGINEERING_READINESS.md','# 最终状态\n\n'+RESEARCH+'\n\n'+state+
        '\n\n门禁与审计绑定相同发布文件。本轮未启动真实拟合。真实 Dry-run 验证开发加载、检索、前向、loss 和逆变换；未测真实收敛。PV 物理语义与历史 MS Ramp 风险保留。正式运行由研究者审阅后操作。')
    src=HERE/'input_workpackage'
    for n in ('02_WP14_FIT_PROTOCOL_V1.1.md','03_CODEX_TASKBOOK_WP14_FIT_V1.1.md'):
        name=n[3:] if n.startswith('02_') else 'WP14_FIT_TASKBOOK_V1.1.md'
        (HERE/name).write_text('# '+ RESEARCH +'\n\n'+(src/n).read_text(encoding='utf-8-sig')+'\n\n优先生效范围见 METHOD_SCOPE_AND_NAMING.md、CURRENT_INFORMATION_PATHS.csv 和 LOW_TEMPERATURE_STATE_BOUNDARY.md。\n',encoding='utf-8')
    doc('START_HERE.md','# WP14-FIT V1.1\n\n'+RESEARCH+'\n\n'+state+
        '\n\n先读协议、WP14_1_TO_7_COMPLETION_MATRIX.csv 和最终工程报告。报告中的数据为独立开发派生资料。RUN_COMMANDS.ps1 记录唯一正式入口，研究者审阅后手动运行。')
    cmd=f"""$p = 'D:\\ProgramData\\anaconda\\envs\\pytorch'
$env:PATH = "$p;$p\\Library\\bin;$p\\Scripts;$env:PATH"
& "$p\\python.exe" -B '{HERE/'runner.py'}' --researcher-launch {runner.SCOPE}
exit $LASTEXITCODE"""
    doc('RUN_COMMANDS.ps1',cmd)
    write(HERE/'FINAL_ACCEPTANCE.json',dict(status='ENGINEERING_READY',real_updates=0,task_count=9,
                                           works=[i for i,_,_ in tests]))
    names=['DEPENDENCY_FINGERPRINTS.json','FINAL_ACCEPTANCE.json','B0_B1_B2_CONFIG.yaml','B0_B1_B2_TASK_REGISTRY.csv',
           'core.py','multiscale.py','runner.py','cache.py','identity.py','official_adapter.py','official_reference/Retrieval.py',
           'PHYS_VERSION_BINDING.json','PHYS_V1_1_PVDAY0_DEVELOPMENT.npz','DEVELOPMENT_QUERY_HASHES.csv',
           'ORDINARY_REEVALUATION_RECEIPT.json','REAL_DATA_DRY_RUN_RECEIPT.json','WP14_FIT_PROTOCOL_V1.1.md',
           'SCALE_WEIGHT_TESTS.csv','ORDINARY_NONINFERIORITY_TESTS.csv',*[f'BASELINE_Multi_{s}.npz' for s in range(3)]]
    write(HERE/'RELEASE_INPUTS_SHA256.json',{n:digest(HERE/n) for n in names})
    # Only validate the gate function; do not call main() or manual_run().
    runner.verify_launch(runner.SCOPE)
    assert not (HERE/'manual_formal_runs_v11').exists()
    doc('MANUAL_ENTRY_PREFLIGHT.log','PASS identity-only verify_launch; no formal runner called or output created')
    files=sorted(p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and
                 p.name not in ('SHA256_MANIFEST.txt','patch_runner_stage.py','CODEX_TASKBOOK_WP14_FIT_V1.1.md'))
    doc('SHA256_MANIFEST.txt','\n'.join(f'{digest(p)}  {p.relative_to(HERE).as_posix()}' for p in files))
    dest=ROOT/'RAFT_CHIFENG_WP14_FIT_V1.1_ENGINEERING_AUDIT_20261124.zip'
    tmp=dest.with_suffix('.zip.partial')
    with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=5) as z:
        for p in files+[HERE/'SHA256_MANIFEST.txt']:z.write(p,p.relative_to(HERE).as_posix())
    with ZipFile(tmp) as z:
        assert z.testzip() is None
        for ln in z.read('SHA256_MANIFEST.txt').decode().splitlines():
            h,n=ln.split('  ',1)
            assert sha256(z.read(n)).hexdigest()==h
    tmp.replace(dest)
    print(dest,len(files)+1,digest(dest),'estimate',t0,t1,t2)
if __name__=='__main__':main()

