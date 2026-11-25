from pathlib import Path
import csv

root=Path(__file__).resolve().parent
source=root/'source_v1_2'
dest=root/'protocol'

def read(name):
    return (source/name).read_text(encoding='utf-8-sig')
def write(name,text):
    (dest/name).write_text(text,encoding='utf-8')

amendment='''# V1.2.1 研究者勘误

## 生效范围
本补充覆盖 V1.2 中与目标口径或选择制度相抵触的条款。执行 WP12-PRE、WP14 A/B，WP13 已取消。Final Test SEALED。正式拟合权限为零。

## PV
审计三分区原始 PV 正负值、日间负值幅度和连续长度、对应太阳高度、原有夜间掩码、地理坐标及时间/算法来源。必须核实正向发电计量语义，厂用电净计量不能被默认当作错误。Phys-v1 为既有冻结档；候选 Phys-v2 夜间几何高度 ≤0° 置零，昼间负值置零，保留昼间正值及 Wind/Load。独立派生、逐点比对、图、清单及 SHA256。如语义或站点未经证实，暂停 v2 正式采用，保留候选敏感性资产。任何 WP14 同组的历史功率、Value、Train scaler、基线与评价共用版本。历史 WP11/R1-A 为 v1。PV 报告全天和有效白天评价；仅对达到已声明正阈值的分母算 MAPE。

## 开发选择与 Checkpoint
Layer A 保留 Ordinary 开发、冻结后 Cold 一次有限确认；不得从该次 Cold 反馈调视角、K、融合或尺度。此纪律未被后续正式模型选择条款改变。
未来正式模型配置及有限预注册超参数以 Cold-Val 为主，Ordinary 为辅助与各目标非劣化约束。C 同域指标是选择性开发证据。C/O 依据各自域独立保存及恢复，并进行两域交叉评价。预算、调度、检查点间隔与候选矩阵预先登记。Ordinary 不得单独决定寒潮最终轮次或配置。Cold 三天仅一个连续事件；基于 Train 连续气温检查事件级替代验证可行性，不用 ECF/GB 构造状态或候选过滤。选择规则为待研究者审阅的可复现提案，尚无正式拟合配置或指令。

## 交付
增加 PV_PHYS_V1_V2_COMPARISON.md、PV_SOLAR_ALTITUDE_AUDIT.csv、PV_NEGATIVE_VALUE_AUDIT.csv、PHYS_V2_DATA_MANIFEST.csv、COLD_PRIMARY_SELECTION_PROTOCOL.md、CHECKPOINT_O_C_SELECTION_RULES.md、COLD_EVENT_CV_FEASIBILITY.md 和本勘误。各子模块按证据标记准备度。真实数据无 backward、optimizer step 和拟合。既有标签、WP11、GitHub 不改动。
'''
write('V1.2.1_PROTOCOL_ERRATA.md',amendment)
p=read('01_PROTOCOL_V1.2.md').replace('V1.2','V1.2.1')
p=p.replace('目标功率沿用WP8.1核验的Phys口径。不得重新处理夜间PV，不得删除保留的白天负PV点，不得更换Native/label_phys口径。','历史 Phys-v1 按 WP8.1 冻结；Phys-v2 允许独立审计派生，物理语义核验通过方可正式采用。详见附录。')
p=p.replace('不修改数据划分、Phys目标口径、夜间PV处理；','不修改数据划分、既有 Phys-v1 与历史 PV 口径；独立候选 Phys-v2 依附录审计；')
p=p.replace('统一模型配置、任务注册表、Checkpoint、日志、恢复、评价和预测导出；','统一模型配置、任务注册表、独立 O/C Checkpoint、日志、恢复、双域交叉评价和预测导出；正式配置用 Cold 主选、Ordinary 非劣化，详见附录；')
p=p.replace('最终状态必须为：','下列状态仅在所列模块全部通过时使用；否则明确列出阻塞：')
write('01_PROTOCOL_V1.2.1.md',p+'\n---\n\n'+amendment)
t=read('02_CODEX_TASKBOOK_WP12_PRE_WP14.md').replace('V1.2','V1.2.1')
t=t.replace('沿用WP8.1核验的Phys目标口径，夜间PV处理不变；不得重新生成或清洗标签。','冻结历史 Phys-v1；按附录核验并独立派生 v2，禁止正式采用未经核实的负值物理解释；不得重新生成标签。')
t=t.replace('最终状态必须为：','仅在所列模块均通过时使用下列状态：')
write('02_CODEX_TASKBOOK_WP12_PRE_WP14_V1.2.1.md',t+'\n---\n\n'+amendment)
d=read('04_DATA_AND_TIME_CONTRACT.md')
d=d.replace('沿用WP8.1核验的Phys目标。不得改变PV夜间处理、不得删除既有白天负PV点、不得改用另一版目标。任何资产哈希不一致都先报告，不得静默替换。','Phys-v1 历史档冻结。Phys-v2 为 V1.2.1 独立物理候选；仅在语义与站点通过后才可正式采用。任何单组的 Key/Value/scaler/lag96/评价使用同版本；历史基准不可重标。')
write('04_DATA_AND_TIME_CONTRACT.md',d)
for name in ['05_WP14_RETRIEVAL_DIAGNOSTIC_SPEC.md','06_WP14_MODEL_INTERFACE_SPEC.md']:
    write(name,read(name)+'\n## V1.2.1 生效口径\n\n同组使用单一目标版本。Layer A 的 Cold 仅在冻结后确认一次；未来正式模型选择为 Cold 主选、Ordinary 非劣化，见 V1.2.1_PROTOCOL_ERRATA.md。O/C 独立并交叉评价。正式拟合 NO-GO。\n')
write('07_EXPERIMENT_MATRIX.csv',read('07_EXPERIMENT_MATRIX.csv').rstrip()+
      '\nWP12-PRE,P3,Phys-v1/v2 audit,Raw PV and geometric solar altitude,Independent candidate only when unresolved,Read-only and derivative,Allowed\n'
      'WP14-B,S,Cold-primary selection specification,Independent O/C and per-target Ordinary constraints,Researcher review,Code and proposal only,Allowed\n')
write('08_ACCEPTANCE_CHECKLIST.csv',read('08_ACCEPTANCE_CHECKLIST.csv').rstrip()+
      '\nA23,Phys-v2 adoption,Telemetry semantics and geometry provenance,Adopt only with evidence,Yes\n'
      'A24,Cold-primary proposed rules,Pre-registration and independent O/C,Review required before any fit,Yes\n')
write('09_DECISION_LOG_V1.2.1.md',read('09_DECISION_LOG_V1.2.md')+'\n\n以上为 V1.2 历史沿革。现行条款见 V1.2.1_PROTOCOL_ERRATA.md，新增独立 PV 候选和 Cold-primary 正式选择制度。\n')

