"""Assemble verified V3.1 release. This module never invokes fitting."""
import csv
import hashlib
import json
from pathlib import Path
import sys
from zipfile import ZipFile,ZIP_DEFLATED
from derive import HERE,ROOT,OLD,NPZ,verify_manifest,split,digest
from campaign_base import LOCK_SCOPE

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def put(name,value):(HERE/name).write_text(value.strip()+'\n',encoding='utf8')
def main():
    old=ROOT/'WP15_B_PREP_V11_20261125'
    previous=read(old/'RELEASE_BINDING.json')
    for n,h in previous['files'].items():assert digest(old/n)==h
    dep=read(OLD/'DEPENDENCY_FINGERPRINTS.json')['hashes']
    external={}
    for name in ('assets.py','core.py','runner.py','cache.py','multiscale.py','identity.py','official_adapter.py',
                 'retrieval.py','wp11_runner.py','B0_B1_B2_CONFIG.yaml','B0_B1_B2_TASK_REGISTRY.csv'):
        n,h=next((n,h) for n,h in dep.items() if Path(n).name==name)
        path=ROOT/n
        assert digest(path)==h
        external['../'+path.relative_to(ROOT).as_posix()]=h
    verify_manifest(HERE/'PACKAGE_SHA256.txt')
    verify_manifest(HERE/'SOURCE_SPLIT_V3_1/SHA256_MANIFEST.txt')
    meta=split()
    assert sum(r['cold_group']=='Cold-Test' for r in meta)==3
    b=read(HERE/'SYNTHETIC_REGRESSION_RECEIPT.json')
    d=read(HERE/'REAL_READ_ONLY_RECEIPT.json')
    a=read(HERE/'DEVELOPMENT_ASSET_MANIFEST.json')
    assert b['fit_count']==10 and b['seeds']==[42,3407] and d['train_windows']==32209
    assert d['formal_fits']==d['real_backward']==d['real_optimizer_step']==d['final_test_access']==d['retrieval_builds']==0
    assert a['final_test_decoded_rows']==0 and a['development_sha']==digest(HERE/NPZ)
    assert not (HERE/'manual_runs_v12_v31_seed42_3407').exists()
    assert 'PREPARATION_ONLY' in (HERE/'NO_ARGUMENT_GATE.log').read_text(encoding='utf-8-sig')
    t=0.; rows=[]
    for arm,z in b['arms'].items():
        f=20*(1006*z['full_step_seconds']+z['tail_step_seconds']+z['validation_seconds']+z['io_seconds']+1007*d['pack_host_transfer_seconds'])
        t+=2*f
        rows.append(f"| {arm} | {z['full_step_seconds']:.4f} | {z['tail_step_seconds']:.4f} | {z['validation_seconds']:.4f} | {z['io_seconds']:.4f} | {z['allocated']/2**30:.2f}/{z['reserved']/2**30:.2f} | {f/60:.1f} |")
    put('RESOURCE_BUDGET.md',f"""
# RTX 3050 资源预算

先合成热身，再计 8 次满尺寸完整前向、反向、裁剪和 AdamW。尾批 17 独立测量；Val 7 天验证仅前向做代理；I/O 写入含双槽、优化器及随机数的原子事务。另在 inference mode 测量真实开发 Batch 只读打包和主机至 GPU 传输，均值 {d['pack_host_transfer_seconds']:.4f} 秒/批。

| 组 | 满批秒/步 | 尾批秒 | Val 秒 | I/O 秒 | 显存 allocated/reserved GiB | 单 Fit 分钟 |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

201,400 次更新，200 Epoch，10 Fit。合计估计 **{t/3600:.2f} 小时**；保守按短测外推增加 50% 并预留十分钟报告/启动开销，**{(1.5*t+600)/3600:.2f} 小时**。随机打包的内存局部性、散热、电源状态及长跑 I/O 会影响实际耗时。未构建检索库或缓存。
""")
    notes=[
      ('P0','冻结共同 Manifest、V1.1 源码与历史归档','PACKAGE_SHA256.txt; SOURCE_SPLIT_V3_1/SHA256_MANIFEST.txt; RELEASE_BINDING.json'),
      ('P1','33888 行开发前缀、三摘要、原 32064 功率/天气/日历完全一致','DEVELOPMENT_ASSET_MANIFEST.json; DERIVATION.log; PV_EXTENSION_AUDIT.csv'),
      ('P2','32209 个训练窗口、336 固定起报、96 相位及 Train-only stats','WINDOW_INDEX_AUDIT.csv; TRAIN_SCALER_AUDIT.csv; REAL_READ_ONLY_RECEIPT.json'),
      ('P3','仅 E0–E4 × 42/3407，E0 从头，E1–E4 数值回归','FIT_REGISTRY.csv; SYNTHETIC_REGRESSION_RECEIPT.json'),
      ('P4','双槽、同 Seed E0-C 保护、冷主选和回退','campaign.py; SELECTION_CONTRACT.md; SYNTHETIC_REGRESSION_RECEIPT.json'),
      ('P5','RTX 满批/尾批、恢复/进程锁、只读开发回归','RESOURCE_BUDGET.md; dry.log; synthetic.log'),
      ('P6','发行哈希、NO-FITTING 和手动入口','FORMAL_RUN_COMMAND.md; RELEASE_BINDING.json; NO_FITTING_ATTESTATION.md')]
    with (HERE/'COMPLETION_MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['stage','status','criterion','evidence'])
        w.writerows((k,'COMPLETE',v,e) for k,v,e in notes)
    put('V12_CHANGE_MATRIX.md',"""
# V1.1 → V1.2 双 Seed 变更

| 接口 | 旧 | 当前 |
|---|---|---|
| 数据 | 334 日，11 月底截断 | V3.1，353 日开发前缀，12 月 19 日截止 |
| 训练窗口 | 24,433 | 32,209，全部相位、尾批 17 |
| E0 | WP14 B0 复用 | 同骨干全新两 Seed |
| E1–E4 | 四个单因素 | 同实现，仅适配统计、权重归一化和角色 |
| Slot | O/C | V/C，单次 Val 前向取全七天及冷五天 |
| 保护 | 历史 WP11 | 当前 E0 同 Seed C 槽、同七天 raw |
| 调度 | 历史 12 Fit；原上传提案 15 | E0–E4 × 42/3407 = 10 Fit |
| 测试 | 旧 12 月全封存 | V3.1 封存 12 月 20–31，当前只处理时间几何 |

补充条款覆盖原工作包三 Seed 和 15 项的文本，旧包原文件仍可核验。V1.1 运行命令停用，历史资产保留。
""")
    put('SELECTION_CONTRACT.md',"""
# V/C 冷主选及同 Seed E0 保护

每轮 raw Val 推理只需一次。V 取 7 日全域、C 取其中前 5 日，均按新 Train SD 的等权 normalized MSE 取最早严格最低点。两槽、LAST、优化器、CPU 和 CUDA RNG 均随原子事务保存。最终各槽交叉评价 Val、Cold-Val、Val-Aux。

两项 E0 必须先完成并验证 C 预测、真值、日期、掩码和尺度。候选的 7 日 raw C 与同 Seed E0 逐一比较，三目标 MAE、RMSE、Ramp MAE 共九项，PV 白天三项，共十二项。E0 参考为零直接按等式门槛处理。两个 Seed 都全通过才有资格。合格者按 C 槽五日 raw normalized MSE 的双 Seed 均值升序；同分 E0 优先，再按组名。E0 无效时阻断选择。双 Seed 样本标准差、原始值、逐日配对、门槛、物理投影、机制方向和 Cold 曲线随实际 Fit 生成。

五天只构成连续留出日期，Ordinary 长期样本外性能及 Cold-Test 事件独立性仍未经验证。Val-Aux 按冻结台账排除 ECF 分层。
""")
    put('ENGINEERING_AUDIT.md',f"""
# V3.1 资产与工程证据

冻结的母本工作簿 Sheet1 采用与原 V3.1 一致的时间戳加十个小端 float64 分区摘要校验，工作簿只读解码到 33888 行数据。旧 32064 点功率及天气最大差为 0，旧日历和 mask 完全相同。保守夜间 guard alt 容差 1e-10，与中央白天代理分开。新增 1824 点中历史 guard 夜间正功率归零 1028 点，非夜间正值 796 点保留。新增三个分区摘要与原 V3.1 一致。派生资产 SHA256 {a['development_sha']}。

源工作簿无重哈希。首次派生修正了 Python 3.10 对紧凑 YYYYMMDD 的解析兼容和日期数组 dtype，使日历逐点回放达到原契约。旧资产及已冻结标签无改写。旧 V1.1 训练没有执行；只继承源机制及优化配置。新两个 Seed 的 E0 从头初始化。记录的 Train 阶段归一化、差分尺度及监督窗口均排除 Context 目标及 Val。

发行将依赖代码、配置、共同 Manifest、派生文件、统计及注册表绑定。新运行器只读取派生文件，日历和气象维持原历史接口。最终只能在单独授权后的正式评价中接触 Cold-Test 和 Final Test。
""")
    put('NO_FITTING_ATTESTATION.md',"""
# 只读准备回执

正式 Fit=0；真实 backward=0；真实 optimizer.step=0；Final Test 实际载荷读取=0；检索记忆库及缓存构建=0。合成测试在临时目录测量优化器、恢复与锁。真实开发 dry-run 使用 inference_mode，backward 和 AdamW.step 设为禁止调用。封存窗口只生成几何元数据。未执行正式启动命令。
""")
    cmd=r"""$pyV31 = 'D:\ProgramData\anaconda\envs\pytorch'; $env:PATH = "$pyV31;$pyV31\Library\bin;$pyV31\Scripts;$env:PATH"; & "$pyV31\python.exe" -B '"""+str(HERE/'campaign.py')+"' --researcher-launch-wp15b-v12-v31"
    put('FORMAL_RUN_COMMAND.md','# 唯一正式命令\n\n研究者审阅后在普通 Windows PowerShell 手动启动。以前的 V1.1 命令停用。\n\n'+chr(96)*3+'powershell\n'+cmd+'\n'+chr(96)*3+'''
 
中断后用同一命令恢复。已完成 Fit 按哈希核验后跳过。最近已提交 Epoch 之后的未完成更新作为整轮从提交状态重放。遇到残留事务或身份冲突时停止并保留现状。
''')
    put('START_HERE.md',"""
# WP15-B-PREP V1.2 SPLIT V3.1

先读 V1.2_DUAL_SEED_ADDENDUM.md、COMPLETION_MATRIX.csv、SELECTION_CONTRACT.md 和 RESOURCE_BUDGET.md。ZIP 包含协议、代码、审计和哈希；正式命令在当前工作区使用本地已冻结的开发 NPZ，审计 ZIP 仅携带其指纹及证据。V1.1 启动命令停用。

WP15-B-PREP V1.2 READY / SPLIT V3.1 PINNED / 10 FITS FROZEN / NEW E0 FROM SCRATCH / COLD-PRIORITY V/C / REAL DATA UPDATES 0 / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED
""")
    terms=('campaign.py','campaign_base.py','development_v31.py','derive.py','model.py','plot_cold.py','FIT_REGISTRY.csv',
           'RUN_CONFIG.json','TRAIN_SCALER_AUDIT.csv','WINDOW_INDEX_AUDIT.csv','V1.2_DUAL_SEED_ADDENDUM.md',
           'SOURCE_SPLIT_V3_1/COMMON_SPLIT_MANIFEST.csv','SOURCE_SPLIT_V3_1/DAILY_ECF_B2_ASSIGNMENT.csv',
           '01_WP15_B_PROTOCOL_V1.2.md','DEVELOPMENT_ASSET_MANIFEST.json',NPZ)
    put('RELEASE_BINDING.json',json.dumps(dict(scope=LOCK_SCOPE,files={**{n:digest(HERE/n) for n in terms},**external}),indent=2))
    files=sorted(p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts and
      p.name!=NPZ and p!=HERE/'SHA256_MANIFEST.txt')
    hashes={p.relative_to(HERE).as_posix():digest(p) for p in files}
    put('SHA256_MANIFEST.txt','\n'.join(f'{h}  {n}' for n,h in hashes.items()))
    target=ROOT/'RAFT_CHIFENG_WP15_B_PREP_V1.2_V3.1_DUAL_SEED_AUDIT_20261125.zip'
    temp=target.with_suffix('.part')
    with ZipFile(temp,'w',compression=ZIP_DEFLATED) as z:
        for f in files+[HERE/'SHA256_MANIFEST.txt']:z.write(f,f.relative_to(HERE).as_posix())
    with ZipFile(temp) as z:
        assert z.testzip() is None
        for n,h in hashes.items():assert hashlib.sha256(z.read(n)).hexdigest()==h
    temp.replace(target)
    print(target,digest(target),cmd,sep='\n')

if __name__=='__main__':main()
