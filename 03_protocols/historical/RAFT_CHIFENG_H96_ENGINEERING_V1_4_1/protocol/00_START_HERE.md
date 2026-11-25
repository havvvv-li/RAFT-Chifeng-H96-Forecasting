# RAFT赤峰H96最终科研工作包 V1.4.1

**版本：V1.4.1**  
**研究主题：面向极端低温稀缺工况的检索增强风光荷日前预测与可信知识迁移**  
**状态：FINAL ENGINEERING PREPARATION / FORMAL TRAINING NO-GO**

## 本版勘误

V1.4.1 修订时间索引示例和 R1-B 拟合计数。详见 V1.4.1_PROTOCOL_ERRATA.md、R1B_UNIQUE_FIT_LEDGER.csv 和 CONDA_PYTORCH_ENVIRONMENT_AUDIT.md。

## V1.4 继承的正式决策

V1.4继承此前RAFT研究窗口的研究目标、完整RAFT架构、赤峰2022数据划分、Uni/Multi模式、L96/L192/L336/L720、Train全库记忆规则、R1/R2核心消融、ECF主评价和GB辅助评价。仅正式修订：

1. **双目标配置选择**：普通工况O路线和寒潮专项C路线分别选择历史长度L及Top-m。
2. **双Checkpoint用途**：Checkpoint-O由Ordinary Val MSE选择；Checkpoint-C由Cold-Val MSE选择。各自用于对应O/C路线的配置比较。
3. **H96时间索引冻结**：预测起报时刻为目标日前一日23:45；时间戳23:45代表23:45时刻的瞬时观测，且按研究者确认在该起报时刻可用，因此Query包含23:45观测；预测目标从次日00:00开始，输出至23:45，共96点。

## 文件清单

| 文件 | 内容 |
|---|---|
| `01_PROTOCOL_V1.4.1.md` | 唯一科研协议 |
| `02_CODEX_TASKBOOK_WP0_WP7_V1.3.1.md` | WP0—WP7工程准备任务书 |
| `03_CONFIG_MANIFEST.yaml` | 机器可读配置与授权状态 |
| `04_R1_R2_EXPERIMENT_MATRIX.csv` | R1/R2实验矩阵、拟合数量与复用规则 |
| `05_CHECKPOINT_AND_DUAL_SELECTION_POLICY.md` | 双目标配置选择及Checkpoint规则 |
| `06_DECISION_LOG_AND_CHANGELOG.md` | 决策继承和V1.3→V1.4变更 |
| `07_CODEX_NEW_WINDOW_START_PROMPT.txt` | 可直接交给全新Codex窗口的完整指令 |
| `08_ENGINEERING_ACCEPTANCE_CHECKLIST.csv` | 工程验收清单 |
| `09_PACKAGE_MANIFEST_SHA256.txt` | 文件哈希清单 |

## R1两阶段方案

### R1-A：历史长度比较
- 四种模式：Uni-Wind、Uni-PV、Uni-Load、Multi。
- 四种L：96、192、336、720。
- 固定m=20。
- 每配置3个seed（0、1、2）。
- 共48次拟合。
- 每次拟合保存Checkpoint-O和Checkpoint-C。
- 每种模式分别得到L_O和L_C；若相同则后续去重。

### R1-B：Top-m比较
- 对每种模式，在其L_O和L_C的去重并集上比较m={1,5,10,20}。
- m=20复用R1-A同L的模型。
- m=1、5、10分别独立训练。
- O路线依据Checkpoint-O的Ordinary Val MSE选择m_O。
- C路线依据Checkpoint-C的Cold-Val MSE选择m_C。
- 如果某模式L_O=L_C，只需在该L上拟合新增m；如果不同，则两个L均需比较。
- 新增拟合的路线覆盖量分别为 O 路线 36、C 路线 36（每路线 4 模式 × 1 个所选 L × 3 个新增 m × 3 个 seed）。仅当 (模式, L, m, seed) 完全相同时共享一次拟合。设 k 为 L_O=L_C 的模式数（0–4），共享新增拟合数为 9k，唯一实际新增拟合数为 72−9k（36—72）。m=20 在每条路线覆盖 12 个 R1-A 复用引用，不计入新增拟合。路线覆盖量保持各 36，共享拟合单独记录。
- R1-A 48次；R1-B新增拟合36—72次；R1总计84—120次唯一拟合。

这是一种预注册的顺序搜索，不是完整L×m全因子实验。

## R2方案

对每种模式分别保留O配置和C配置。若两条路线的(L,m)相同，则合并为一个配置，不重复拟合。

- R2-A完整RAFT：复用R1，不重复拟合。
- R2-B去检索；
- R2-C纯检索参考；
- R2-D单尺度{1}；
- R2-F Offset关闭；
- R2-H原版预测头：复用R1；
- R2-I简单加和预测头。
- 随机检索、Key-Value错配只准备接口，不自动训练。

需要训练的四类消融（B、D、F、I）在O/C去重后的参考配置上分别执行，每配置三个seed。R2新增拟合48—96次。R1+R2总计划132—216次拟合。该数量为工程预算，不是训练许可。

## 23:45时间合同

对目标日d：
- 起报时刻：d-1日23:45；
- Query最后一个观测：d-1日23:45，包含该时刻瞬时观测；
- Query长度：L个连续15分钟观测点；
- Query首点：起报时刻向前(L-1)×15分钟；
- 预测目标：d日00:00至23:45，共96点。

例如L96的Query首点为前一日00:00，末点为前一日23:45。Codex必须将该合同落实到切片代码并用合成时间索引单元测试验证，不得再把Query末点改成23:30。

## 关键统计解释

Cold-Val三天属于同一个连续低温过程。C路线允许按预注册候选进行L、m选择，但Cold-Val结果是开发阶段选择性结果，存在验证集选择偏差；不能声称跨寒潮事件泛化。最终泛化判断必须等待独立授权后的Final Test。

## 当前授权

- WP0—WP7：允许工程准备。
- 真实赤峰数据拟合：禁止。
- R1/R2正式训练：NO-GO。
- Cold-Val真实预测：工程准备阶段禁止。
- Final Test：SEALED，不得读取。
- GitHub远端仓库、分支、Tag：不得修改。

最终交付状态：
`ENGINEERING PREPARATION COMPLETE / FORMAL TRAINING NOT AUTHORIZED`。
