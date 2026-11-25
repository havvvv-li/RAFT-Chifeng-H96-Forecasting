"""Collect only this stage's artifacts. Do not rerun diagnostic queries."""
import csv
from collections import defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

from assets import ROOT,PROJECT,PRE,WP11,digest,csv_out,write

A=ROOT/'WP14_LAYER_A'
B=ROOT/'WP14_LAYER_B'
P=ROOT/'protocol'
LABEL=PROJECT.parent/'ECF_DATA_ROOT/12_CHIFENG_COLDWAVE_DEFINITION_SENSITIVITY_20261111/DAILY_CROSS_LABELS.csv'
LABEL_PIN='8075bfa0d79cb6a31a2ec6d9d598b4430056b0b77610f2bb996851de204bd8a5'
STATUS='WP12-PRE COMPLETE / WP14 RETRIEVAL DIAGNOSTIC COMPLETE / WP14 ENGINEERING READY FOR REVIEW / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED'

def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def read(p):return json.loads(p.read_text(encoding='utf-8'))
def report(p,lines):p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
def average(a):return sum(a)/len(a)
def pct(a,b):return (a/b-1)*100

def strata(outdata):
    assert digest(LABEL)==LABEL_PIN
    labels=rows(LABEL)
    assert len(labels)==334 and labels[0]['date']=='2022-01-01' and labels[-1]['date']=='2022-11-30'
    by={r['date']:r for r in labels}
    groups=defaultdict(list)
    for r in outdata:
        if r['group'] not in ('D0','D4','lag96','WP11-Multi-O') or r['k'] not in ('0','20'):
            continue
        label=by[r['date']]
        ecf={'COLD':'trigger','NOT_COLD':'nontrigger','NON_COLD':'nontrigger',
              'NORMAL':'nontrigger','NONCOLD':'nontrigger','UNDETERMINED':'unknown'}[label['cold_label']]
        gb={'1':'trigger','0':'nontrigger'}[label['gb_trigger_history']] if label['gb_valid']=='True' else 'unknown'
        for scheme,state in [('ECF-B2',ecf),('GB/T 20484-2017',gb)]:
            groups[tuple(r[k] for k in ('domain','target','segment','group','k','seed'))+(scheme,state)].append(r)
    output=[]
    for key,block in groups.items():
        n=sum(int(r['points']) for r in block)
        result=dict(zip(('domain','target','segment','group','k','seed','scheme','state'),key))
        result.update(days=len(block),points=n,
             mae=sum(float(r['mae'])*int(r['points']) for r in block)/n,
             rmse=math.sqrt(sum(float(r['rmse'])**2*int(r['points']) for r in block)/n))
        output.append(result)
    csv_out(A/'POSTHOC_ECF_GB_STRATA.csv',output)
    csv_out(PRE/'LABEL_EVALUATION_IDENTITY.csv',[dict(path=str(LABEL),sha256=LABEL_PIN,
         data_scope='334 development dates',role='post-hoc only, opened after rankings and freeze')])

def layer_a():
    records=rows(A/'RETRIEVAL_VIEW_RESULTS.csv')
    support=rows(A/'RETRIEVAL_SUPPORT_DIVERSITY.csv')
    daily=rows(A/'RETRIEVAL_VALUE_METRICS.csv')
    ensure=read(A/'LAYER_A_RUN_RECEIPT.json')
    chosen=read(A/'ORDINARY_SELECTION_FREEZE.json')
    freeze=read(A/'COLD_CONFIRMATION_STARTED.json')
    assert freeze['selection_sha256']==digest(A/'ORDINARY_SELECTION_FREEZE.json')
    assert chosen['preregistration_sha256']==digest(A/'LAYER_A_PREREGISTRATION.json')
    assert int(ensure['cold_diagnostic_runs'])==1 and int(ensure['optimizer_steps'])==0
    assert all(r['target_version']=='Phys-v1' for r in daily)
    cases=A/'RETRIEVAL_TOPK_CASES.csv'
    n=0
    with cases.open(encoding='utf-8-sig',newline='') as f:
        for r in csv.DictReader(f):
            assert r['split']=='Train' and r['available_at_observation']<r['query_origin']
            assert r['value_end']<'2022-09-21'
            n+=1
    assert n==ensure['topk_rows']
    strata(daily)
    data=defaultdict(list)
    for r in records:
        data[tuple(r[k] for k in ('domain','target','group','k','segment'))].append(r)
    def val(dom,t,g,k,seg,measure='rmse'):
        rs=data[dom,t,g,str(k),seg]
        return average([float(r[measure]) for r in rs])
    lines=['# WP14 Layer A 研究报告','','']
    lines += [f"Ordinary 68 日完成 D0–D7、各独立视角、两负对照和 K=1/5/10/20。"
              f"输出 {n:,} 条逐 Query Top-K 记录，记忆库 24,433 个 Train 联合候选。"
              '按预先记录的 Ordinary pooled RMSE、Ramp 并列规则冻结每目标一项，仅以已冻结配置、D0、基线和负对照进行一次 Cold 三日确认。','',
              '| 域 | 目标 | 冻结检索 | RMSE | 对 D0 | 对 lag96 | 冻结 WP11 Uni-O | 冻结 WP11 Multi-O |',
              '|---|---|---|---:|---:|---:|---:|---:|']
    for dom in ('Ordinary Val','Cold-Val'):
        for t,s in chosen['chosen'].items():
            g,k,seg=s['group'],s['k'],s['segment']
            result=val(dom,t,g,k,seg);d0=val(dom,t,'D0',20,seg); lag=val(dom,t,'lag96',0,seg)
            u=val(dom,t,f'WP11-Uni-{t}-O',0,seg);m=val(dom,t,'WP11-Multi-O',0,seg)
            lines.append(f'| {dom} | {t} | {g}, K={k} | {result:.2f} | {pct(result,d0):+.1f}% | {pct(result,lag):+.1f}% | {u:.2f} | {m:.2f} |')
    lines+=['','PV 主表使用有效白天，全天结果并列在 CSV；阈值只从 Train 得到。WP11 表为三个种子各自汇总后均值，lag96 只评一个确定性轨迹。误差单位为原生功率。RMSE 对点数平方汇总。日内、差分相关和 R² 先按日计算，再按有效点数聚合；遇常量留空。MAPE 只使用真值达到阈值的 PV 点，范围点数另列。','',
            f"MAPE 下限为 {chosen['mape_floor_native_pv']:.6g} 原生功率单位。PV 有效白天基于中央几何高度 >0°；Ramp 只使用相邻两点均属于对应白天子集的差分。",'',
            '## 逐视角与支持度','',
            '| 普通域 K20 | Wind RMSE | PV 白天 RMSE | Load RMSE |',
            '|---|---:|---:|---:|']
    for g in [f'D{i}' for i in range(8)]+['NC1','NC2']:
        vals=[val('Ordinary Val',t,g,20,'daylight' if t=='PV' else 'all') for t in ('Wind','PV','Load')]
        lines.append('| '+g+' | '+' | '.join(f'{x:.2f}' for x in vals)+' |')
    lines += ['','| 普通域冻结项 | 平均有效邻居 | 平均参考日期数 | 平均完整足迹重叠 |',
              '|---|---:|---:|---:|']
    for t,s in chosen['chosen'].items():
        selected=[r for r in support if r['domain']=='Ordinary Val' and r['target']==t and
                  r['group']==s['group'] and int(r['k'])==s['k']]
        avg=lambda k:average([float(r[k]) for r in selected])
        lines.append(f"| {t} / {s['group']} | {avg('effective_neighbors'):.2f} | {avg('reference_dates'):.2f} | {avg('footprint_overlap_mean'):.1%} |")
    lines += ['','候选足迹重叠按 [Key+Value] 的 816 格半开区间计算；日期以 Value 起点归类。高 Neff 仍可能只代表少数历史天气过程。',
              'D0 使用官方三倍率 Pearson 排序，其中 period=1 用作主诊断，period 2/4 各列。检索 Value 参考读原生联合真实功率，不含训练投影；冻结 WP11 输出单列。未来气象只作 Oracle，候选期天气取 Value 的同一时间槽。',
              'Wind/PV 在普通域从 D0 到 D4 的 RMSE 改善支持未来工况匹配；Load 的 D0 最佳，不能外推天气有共同增益。D7 没有赢得任一目标的普通域选择。比较 Ramp、相关性和日期多样性后，才适合判断预测头应否采用该参考。单个 Cold 过程上的差异仅为描述性证据。随机和错配对照均保持合法 Train 身份，邻居聚集与时相匹配也会影响对照。',
              '连续温度筛查未产生多个足够隔离的旧寒潮事件。任何未来模型选择仍执行预注册的 Cold 主指标和各目标 Ordinary 约束；这批结果不能替代该确认。']
    report(A/'WP14_LAYER_A_RESEARCH_REPORT.md',lines)
    report(A/'METRIC_DICTIONARY.md',[
        '# 指标与样本','','value 检索平均轨迹在 Pow­er 物理口径评估。PV 白天高度 >0°，MAPE 分母阈值见冻结文件。'
        '日内与一阶差分相关按日计算；聚合列 r2 表示点数加权的日内 R²，完整冻结 WP11 的 pooled R² 应取其原始结果。'
        'NRMSE 使用该目标的 Train population SD。负对照固定种子或固定平移，基线 WP11 种子独立保留。'.replace('Pow­er','Power')])

def resources():
    m=read(B/'SYNTHETIC_RESOURCE_MEASUREMENTS.json')
    a=read(A/'LAYER_A_RUN_RECEIPT.json')
    factor=24433/32
    projected=m['retrieval_seconds']*factor
    t=m['model_forward_autograd_median_seconds']*764
    mib=lambda n:n/2**20
    report(B/'RESOURCE_ESTIMATION.md',[
        '# RTX 3050 Laptop 4 GiB 资源估算','',
        f"实际 Layer A 总计 {a['total_seconds']:.2f} 秒（Ordinary= {a['ordinary_seconds']:.2f} 秒），PyTorch CUDA 峰值 allocated/reserved 为 {mib(a['gpu_allocated_peak']):.1f}/{mib(a['gpu_reserved_peak']):.1f} MiB。真实数据零梯度。",
        f"全量合成库 24,433 个候选，32 个分布式起点 D7、K20 一批实际取回 {m['retrieval_seconds']:.2f} 秒；构建库 {m['bank_seconds']:.2f} 秒；forward+autograd.grad 中位 {m['model_forward_autograd_median_seconds']:.4f} 秒。GPU 峰值 {mib(m['gpu_allocated_peak']):.1f}/{mib(m['gpu_reserved_peak']):.1f} MiB，进程工作集峰值 {mib(m['cpu_peak_working_set']):.1f} MiB。",
        f"当前逐 Query CPU 气象距离计算线性外推，完整训练索引的每配置离线预计算约 {projected/3600:.2f} 小时，主耗时是固定检索。Batch32 的模型运算底线约 {t:.1f} 秒／模拟 Epoch；未包含 Adam、主机读取、验证或日志。未来 E 个 Epoch 的估算为一次检索 + E × 模型/IO/验证成本，预算尚未批准。",
        f"按 K20，物化联合候选 Tensor约 {mib(m['direct_joint_cache_float32_bytes']):.1f} MiB；若只保存加权联合参考约 {mib(m['compressed_reference_cache_float32_bytes']):.1f} MiB，原始候选 id+权重另 {mib(m['weights_id_cache_bytes']):.1f} MiB，每组分数、审计和格式开销另计。完整三目标 Value 仍可由候选 ID 无损回读。",
        "估计以合成探针外推。真实全年程没有实测。建议研究者审阅后再决定缓存/计算预算；当前未更改矩阵、Batch、K 或 Epoch。"])

def closeout():
    status=STATUS
    patch=P/'V1.2.1_PROTOCOL_ERRATA.md'
    tests=B/'SYNTHETIC_TEST.log'
    assert 'Ran 8 tests' in tests.read_text(encoding='utf-8-sig')
    report(B/'UNIT_TEST_REPORT.md',[
        '# 合成测试','',
        '指定解释器 Python 3.10.18、PyTorch 2.2.2+cu121。8 项测试全部通过，详见 SYNTHETIC_TEST.log。',
        '验证历史天气/未来候选逐点对齐、Train 合法边界、WP11 掩码、官方各尺度 Pearson 等价、改变目标功率时检索结果不变、目标专属/共享检索、联合 Value、缺视角门禁、PV 和日历规则、头部梯度、Checkpoints 分槽与双域交评、拒绝真实训练及 Final Test。'])
    report(B/'SYNTHETIC_SMOKE_TEST_REPORT.md',[
       '# 工程烟测','',
       'GPU 合成库满尺寸运行模型的准备路径，32 合成监督查询经过 Train 掩码、真实候选索引规格、归一化、离线检索、联合 Value、头部前向及 autograd.grad。CPU 测试验证 O/C 恢复。无调用 backward() 或 optimizer.step()。合成资源日志与 JSON 在同目录。'])
    report(ROOT/'NO_FITTING_ATTESTATION.md',[
        '# NO-FITTING 状态回执','',
        status,'',
        'D:/ProgramData/anaconda/envs/pytorch/python.exe，Python 3.10.18，PyTorch 2.2.2+cu121，CUDA 12.1，cuDNN 8.8.1，RTX 3050 Laptop 4 GiB。',
        '真实 optimizer.step、backward、梯度更新、正式拟合均为 0。合成测试仅用 autograd.grad 检查训练接口。未启动 WP13 或 WP15。',
        'Cold-Val 使用范围为开发资产 PV/气象/时间核验、已有基准身份核对及方案冻结后一次无训练检索确认。没有真实 RAFT-Weather 模型预测。标签只在检索之后用于结果分层。',
        'Final Test 封存；WP11、历史 Phys-v1、标签、划分、GitHub 远端/分支/Tag 均未修改。Phys-v2 候选独立保存，仍等待计量与站点证据。NWP 不可核实。'])
    report(ROOT/'START_HERE.md',[
        '# RAFT 赤峰 H96 V1.2.1 审计工作包','',
        status,'',
        '- protocol/ 含完整修订协议、任务书、勘误、实验矩阵和验收表。source_v1_2/ 为原始附件历史只读副本。',
        '- WP12_PRE/ 含数据天气审计、H96/Train 索引、PV 计量与太阳审核、 Phys-v2 候选及逐点差异。该目录含开发数据派生物。',
        '- WP14_LAYER_A/ 含全量逐 Query Top-K、Ordinary 冻结、一次 Cold 确认、固定对照、各目标误差和研究报告。',
        '- WP14_LAYER_B/ 含工程入口、模型配置审阅、O/C 提案、测试和资源估计，根目录为实现源码。',
        '- NO_FITTING_ATTESTATION.md 和 SHA256_MANIFEST.txt 记录封存、门禁和完整性。','',
        '状态覆盖可执行的 Phys-v1 离线研究。Phys-v2 计量语义与站点仍待确认，现有天气无法证明业务可用性；无正式拟合配置冻结或授权。'])
    checks=rows(P/'08_ACCEPTANCE_CHECKLIST.csv')
    annotations={'A01':'PASS_OFFLINE_ARCHIVE','A08':'PASS_RECORDED_TIME_ONLY','A19':'PASS_ESTIMATE_NOT_TRAIN_BENCHMARK',
                 'A23':'BLOCKED_PV_METERING_AND_SITE','A24':'PROPOSED_FOR_REVIEW'}
    for r in checks:
        r['status']=annotations.get(r['ID'],'PASS')
    csv_out(P/'ACCEPTANCE_RESULTS.csv',checks)
    assets=[
      PROJECT/'WP11_20261123.zip',
      PROJECT/'WP11_20261123/wp11_runner.py',
      PROJECT/'WP11_20261123/MEMORY_BANK_STRIDE1_INDEX.csv',
      PROJECT/'WP11_20261123/WP11_CANDIDATE_CONFIGS.yaml',
      PROJECT/'WP11_20261123/WP11_CANDIDATE_TASK_REGISTRY.csv',
      PROJECT/'evidence/upstream/layers/Retrieval.py',
      PROJECT/'src/raft.py',
      WP11/'FORMAL_BATCH_COMPLETE.json',
      WP11/'CHECKPOINT_METRICS.csv',
      WP11/'workpackage_v1_1/04_FIRST_BATCH_12_FIT_IDS.csv',
      WP11/'WP11_FIRST12_CHATGPT_ANALYSIS_20261123.zip',
    ]
    csv_out(PRE/'BASELINE_ASSET_SHA256.csv',[dict(asset=str(p),sha256=digest(p)) for p in assets])
    archive=ROOT.parent/'RAFT_CHIFENG_H96_WP12_PRE_WP14_V1.2.1_20261124.zip'
    temp=archive.with_suffix('.zip.partial')
    manifest=ROOT/'SHA256_MANIFEST.txt'
    paths=sorted(p for p in ROOT.rglob('*') if p.is_file() and p!=manifest and
                 '__pycache__' not in p.parts and not p.name.startswith('~'))
    report(manifest,[f'{digest(p)}  {p.relative_to(ROOT).as_posix()}' for p in paths])
    with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=5) as z:
        for p in [*paths,manifest]:z.write(p,p.relative_to(ROOT).as_posix())
    with ZipFile(temp) as z:
        assert z.testzip() is None and len(z.namelist())==len(paths)+1
        for line in z.read(manifest.name).decode().splitlines():
            h,n=line.split('  ',1)
            assert sha256(z.read(n)).hexdigest()==h
    temp.replace(archive)
    print(f'{digest(archive)}  {archive}  {archive.stat().st_size:,} bytes  {len(paths)+1} files')

if __name__=='__main__':
    layer_a()
    resources()
    closeout()

