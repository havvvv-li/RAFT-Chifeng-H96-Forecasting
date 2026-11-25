"""Assemble only after the evidence files exist. Does not run any model."""
import hashlib
import json
import csv
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

p=Path(__file__).resolve().parent
def rd(n):return json.loads((p/n).read_text(encoding='utf-8-sig'))
def put(n,s):(p/n).write_text(s.rstrip()+'\n',encoding='utf8')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()

def main():
    a=rd('ASSET_AUDIT.json')
    d=rd('REAL_READ_ONLY_RECEIPT.json')
    bench=rd('SYNTHETIC_AND_RESOURCE_RECEIPT.json')
    assert set(bench['measurements'])==set(d['smoke'])=={'E1','E2','E3','E4'}
    assert not any(d[k] for k in ('backward','optimizer_step','formal_fits','retrieval_cache_builds'))
    assert d['final_test']=='SEALED' and len(d['archived_b0_replay'])==12
    assert (p/'NO_ARGUMENT_GATE.log').exists() and (p/'TRANSACTION_FAULT_PROBE.log').exists()
    assert not (p/'manual_runs_v11').exists()
    launch="$wp15bPy = 'D:\\ProgramData\\anaconda\\envs\\pytorch'; $env:PATH = \"$wp15bPy;$wp15bPy\\Library\\bin;$wp15bPy\\Scripts;$env:PATH\"; & \"$wp15bPy\\python.exe\" -B '"+str(p/'campaign.py')+"' --researcher-launch-wp15b-v11"
    put('FORMAL_RUN_COMMAND.md',f"""# 唯一正式运行命令

研究者审阅后在普通 Windows PowerShell 手动复制执行。工程准备阶段没有运行这条命令。

```powershell
{launch}
```

输出为本 WP15-B 目录下 manual_runs_v11。收到中断时，同一命令核验已完成 Fit 并继续未完成 Fit 的最近已提交 Epoch。本轮内发生的更新在恢复时从上次提交状态整轮重放。存在临时写入残留或 SHA256 差异时，批次停止并保留证据。保留目录，先核对 LAST 与事务文件。脚本只调度固定 12 项，不自动进行 Final Test 或 Cold-Test 评价。
""")
    binding={n:sha(p/n) for n in ('model.py','campaign.py','FIT_REGISTRY.csv','01_WP15_B_RESEARCH_PROTOCOL_V1.1.md',
                                     '02_CODEX_TASKBOOK_WP15_B_PREP_V1.1.md')}
    put('RELEASE_BINDING.json',json.dumps(dict(files=binding,external=a['bound']),indent=2))
    rows=[]
    total=0
    for name,m in bench['measurements'].items():
        f=(764*m['step_seconds']+m['validation_71_seconds']+m['checkpoint_io_seconds'])*20
        total+=f*3
        rows.append(f"| {name} | {m['parameters']:,} / {m['active_parameters']:,} | {m['step_seconds']:.3f} | {m['allocated']/2**30:.2f} / {m['reserved']/2**30:.2f} | {m['validation_71_seconds']:.3f} | {m['checkpoint_io_seconds']:.3f} | {f/60:.1f} | {3*f/60:.1f} |")
    put('RESOURCE_BUDGET.md',f"""# 满尺寸资源测量与预算

{bench['gpu']}，Torch {bench['torch']}，CUDA {bench['cuda']}，cuDNN {bench['cudnn']}。每组两步预热、十步计时。Batch 32、L720、H96，合成输入，含完整前向、损失、反向、梯度裁剪和 AdamW。验证代理为 68+3 个样本的纯前向各一轮。Checkpoint I/O 使用含 O/C 与优化器/RNG 的事务。缓存构建预算为零。

| 实验 | 注册 / 结构活跃参数 | 秒/步 | 显存 allocated / reserved GiB | 71 样本验证秒 | 每轮保存秒 | 单 Fit 分钟 | 三 Fit 分钟 |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(rows)}

每轮 ceil(24,433/32)=764 步，每 Fit 15,280 步，12 Fit 总计 183,360 步。代理总预算 **{total/3600:.2f} 小时**。给每步主机索引传输、实际验证指标、热降频和长跑抖动预留 50%，再留 10 分钟作启动与报告，则保守预算 **{(total*1.5+600)/3600:.2f} 小时**。该预算基于短烟测复合外推。模型参数活跃数扣除未使用检索模块，B0 和 E1 decoder 的恒零输入列仍计入结构参数。
""")
    matrix=[
       ('P0','B0 发行/目标/源码/三个 Seed O/C 回放','ASSET_AUDIT.json; REAL_READ_ONLY_RECEIPT.json'),
       ('P1','R1-A 255 个固定相位窗口与 WP11 的 255 条精确匹配','PHASE_EVIDENCE.md; HARD_PHASE_R1A_L720_METRICS.csv'),
       ('P2','E1 平滑水平、零均值零初始化动态、独立三头预算','model.py; synthetic.log'),
       ('P3','E2 目标等权、Train 差分标准化和 PV 过渡','model.py; validate.py; synthetic.log'),
       ('P4','E3 目标等权、PV 日间振幅','model.py; validate.py; synthetic.log'),
       ('P5','E4 全相位软损失加权','REAL_READ_ONLY_RECEIPT.json; synthetic.log'),
       ('P6','12 Fit、O/C、原子事务、恢复、哈希、Windows 双进程锁','campaign.py; SYNTHETIC_AND_RESOURCE_RECEIPT.json; synthetic.log'),
       ('P7','PV raw/nonnegative/night 投影，正向过渡保留','campaign.py; validate.py; dry.log'),
       ('P8','Cold 主选、Ordinary 1.05 门槛、分区评价','ENGINEERING_AUDIT.md; REAL_READ_ONLY_RECEIPT.json'),
       ('P9','RTX 合成资源烟测和真实只读测试','RESOURCE_BUDGET.md; dry.log'),
       ('P10','审计包、绑定、唯一 PowerShell 入口','FORMAL_RUN_COMMAND.md; SHA256_MANIFEST.txt; RELEASE_BINDING.json')]
    with (p/'COMPLETION_MATRIX.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['workstream','status','criterion','evidence'])
        for k,v,e in matrix:w.writerow([k,'COMPLETE',v,e])
    put('NO_FITTING_ATTESTATION.md',"""# 运行范围

真实开发集的输入构造、预测和评价全程处于 torch.inference_mode，并注入禁止调用 backward 和 AdamW.step 的哨兵。真实 backward=0、optimizer.step=0、正式 Fit=0。GPU 更新及中断恢复用合成数据和独立临时目录测试。开发 Phys 以冻结 334 日资产严格校验，读取范围截止 2022-11-30。未读取 Final Test、未构建检索缓存，既有正式结果及研究分支未修改。

首次合成恢复采用权重逐位严格比较，观测到最大 9.32e-10 的差异，超出零容差。之后保留 CPU 和 CUDA RNG 逐位精确恢复的要求，GPU 权重按 abs 2e-8 / rel 2e-6 的浮点容差验收。历史诊断保留在 SYNTHETIC_INITIAL_REPLAY.log。环境预检首次失败源于本轮新代码内的 Windows 字符串构造漏掉了路径分隔符。已改用正斜杠形式的同一个绝对路径，未更换运行环境。
""")
    put('START_HERE.md',"""# WP15-B V1.1 工程准备

阅读 ENGINEERING_AUDIT.md、COMPLETION_MATRIX.csv、RESOURCE_BUDGET.md。原工作包内的同名入口说明为原始发布材料（00_START_HERE.md）。工程就绪后由研究者手动使用 FORMAL_RUN_COMMAND.md 中的唯一命令。全部真实训练和最终评价等待研究者审阅。

WP15-B-PREP COMPLETE / E0 B0 VERIFIED / E1-E4 IMPLEMENTED / 12 FITS FROZEN / COLD-PRIORITY SELECTION FROZEN / REAL DATA UPDATES 0 / FINAL TEST SEALED / FORMAL FITTING NOT AUTHORIZED
""")
    files=sorted(f for f in p.iterdir() if f.is_file() and f.name!='SHA256_MANIFEST.txt')
    manifest={f.name:sha(f) for f in files}
    put('SHA256_MANIFEST.txt','\n'.join(f'{h}  {n}' for n,h in manifest.items()))
    full=p.parent/'RAFT_CHIFENG_WP15_B_PREP_V1.1_AUDIT_20261125.zip'
    staging=full.with_suffix('.part')
    with ZipFile(staging,'w',compression=ZIP_DEFLATED) as z:
        for f in files+[p/'SHA256_MANIFEST.txt']:z.write(f,f.name)
    with ZipFile(staging) as z:
        assert z.testzip() is None and len(z.namelist())==len(manifest)+1
        for n,h in manifest.items():assert hashlib.sha256(z.read(n)).hexdigest()==h
    staging.replace(full)
    print(str(full),sha(full),launch,sep='\n')

if __name__=='__main__':main()
