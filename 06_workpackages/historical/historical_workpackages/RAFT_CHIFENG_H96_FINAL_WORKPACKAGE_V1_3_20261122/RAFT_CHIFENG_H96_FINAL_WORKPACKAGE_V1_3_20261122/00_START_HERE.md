# RAFT赤峰H96科研工作包 V1.3

**状态：FINAL ENGINEERING PREPARATION PACKAGE / FORMAL TRAINING NO-GO**  
**唯一研究方向：RAFT完整高保真迁移与核心消融**  
**适用对象：全新Codex工作窗口**

## 本包用途

本包将此前RAFT研究窗口已经形成的决策统一为一套工程执行依据。它不是新研究方向，也不授权正式训练。

本版本以用户提供的V1.2协议、WP0—WP7任务书和R1/R2配置清单为基础，恢复并明确两项此前已讨论的安排：

1. Top-m候选恢复为 `{1, 5, 10, 20}`，以Ordinary Val进行有限选择。
2. 同时保存普通验证最优Checkpoint-O和寒潮验证最优Checkpoint-C。

## 文件目录

| 文件 | 用途 |
|---|---|
| `01_PROTOCOL_V1.3.md` | 唯一科研协议 |
| `02_CODEX_TASKBOOK_WP0_WP7_V1.2.md` | WP0—WP7工程任务书 |
| `03_CONFIG_MANIFEST.yaml` | 机器可读配置与授权状态 |
| `04_R1_R2_EXPERIMENT_MATRIX.csv` | R1/R2实验矩阵及拟合数量 |
| `05_CHECKPOINT_AND_SELECTION_POLICY.md` | Top-m、历史长度、Checkpoint-O/C选择规则 |
| `06_DECISION_LOG_AND_CHANGELOG.md` | 决策继承与V1.2→V1.3变更记录 |
| `07_CODEX_NEW_WINDOW_START_PROMPT.txt` | 可直接复制给全新Codex窗口的完整指令 |
| `08_ENGINEERING_ACCEPTANCE_CHECKLIST.csv` | WP0—WP7验收清单 |
| `09_PACKAGE_MANIFEST_SHA256.txt` | 文件哈希清单 |

## 核心实验安排

### R1两阶段设计

- R1-A：4种模式 × 4种历史长度，固定 `m=20`，3个种子，共48次拟合。
- R1-B：每种模式先根据R1-A的Ordinary Val结果确定自己的参考历史长度，再比较 `m={1,5,10,20}`。`m=20`复用R1-A对应模型，`m=1/5/10`各自重新训练，共新增36次拟合。
- R1合计计划84次唯一拟合。该数字是工程预算，不是训练授权。

此设计不是完整的 `4 L × 4 m` 全因子搜索。若未来要研究L与m的交互，需要另行批准全因子实验。

### 双Checkpoint

- Checkpoint-O：Ordinary Val MSE最优。
- Checkpoint-C：Cold-Val MSE最优。
- 两者同时保存，不互相覆盖。
- Ordinary Val负责历史长度和Top-m配置选择。
- Cold-Val只负责预注册的Checkpoint-C保存，不用于反复调整架构、L、m或其他超参数。
- Checkpoint-C在Cold-Val上的成绩属于验证集选择后的结果，不能作为独立测试成绩。

## 必须先解决的阻断项

H96任务时间索引必须与现有正式H96接口核对：起报时刻为前一日23:45时，Query是否包含23:45这一条观测，还是最后一条可用观测为23:30。Codex不得猜测。必须从现有任务合同、数据时间戳语义和既有H96主预测器接口找到证据；无法确认时暂停数据窗口实现并向研究者提问。

## 授权状态

- WP0—WP7：允许工程准备。
- 真实赤峰数据拟合：禁止。
- R1/R2正式训练：NO-GO。
- Cold-Val正式预测评价：当前阶段禁止。
- 2022年12月Final Test：SEALED，不得读取。
- GitHub远端仓库、分支和Tag：不得修改。

**交付目标：`ENGINEERING PREPARATION COMPLETE / FORMAL TRAINING NOT AUTHORIZED`。**
