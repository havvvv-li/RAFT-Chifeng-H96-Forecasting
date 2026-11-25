# RAFT 赤峰 H96 完整高保真复现与核心消融工作包

**版本：V1.1｜日期：2026-11-22**  
**研究方向：RAFT（ICML 2025）检索增强时间序列预测**  
**任务：赤峰2022风电、光伏、负荷 H96 日前整日直接预测**  
**当前授权：WP0—WP7工程准备；R1/R2正式训练 NO-GO**

> 本工作包只服务于当前 RAFT 研究窗口。不得引入 CfC、PRDFA-CfN、DMP-PCFC、ESDF/A3 等其他研究分支。

## 一、文件导航

| 顺序 | 文件 | 用途 |
|---|---|---|
| 1 | `01_RAFT_PROTOCOL_V1.1.md` | 当前正式研究协议、决策继承和边界 |
| 2 | `02_CODEX_TASKBOOK_WP0-WP7.md` | Codex正式运行前工程任务书 |
| 3 | `03_CODEX_NEW_WINDOW_START_PROMPT.txt` | 新Codex窗口可直接复制的完整启动指令 |
| 4 | `04_CHIFENG_H96_TASK_CONTRACT.yaml` | H96任务、输入、候选库和评价边界 |
| 5 | `05_SOURCE_REGISTER.csv` | RAFT论文和官方代码来源 |
| 6 | `06_R1_R2_EXPERIMENT_MATRIX.csv` | R1完整复现与R2核心消融矩阵 |
| 7 | `07_CODE_AUDIT_CHECKLIST.csv` | 论文—源码映射和工程验收清单 |
| 8 | `08_DECISION_LOG.md` | 已确认决策、V1.1修订和未决项 |
| 9 | `09_REQUIRED_INPUTS_CHECKLIST.md` | 新Codex窗口需获得的工程资料 |
| 10 | `10_CODEX_DELIVERY_TEMPLATE.md` | Codex阶段交付报告模板 |
| 11 | `11_SOURCE_AUDIT_NOTES.md` | 已核实的RAFT原文/源码要点及风险 |

## 二、当前研究方向和实验优先级

1. **R1：完整RAFT高保真迁移。** 保留原始RAFT的多尺度检索、Offset、Pearson相似度、Top-m、Softmax加权、检索结果投影和原始预测头。
2. **R1包含两种任务形式：**
   - `RAFT-Uni`：风电、光伏、负荷分别训练单目标模型；
   - `RAFT-Multi`：风电、光伏、负荷三通道联合历史输入、共享检索并联合输出。
3. **R1历史长度：** `L ∈ {96, 192, 336, 720}`；预测长度固定 `H=96`。
4. **候选窗口：** 沿15min时间轴按原文 stride=1 连续滑动，候选Key长度L，Value为其后连续96点。
5. **检索库：** 仅由Train区间内完整Key-Value候选构成；R1保留原版全Train候选检索和原版训练重叠屏蔽，不擅自改为因果子库。
6. **R2：** 检索、随机检索、Key-Value错配、纯检索参考、多尺度、Offset、预测头及Top-m受控消融。
7. **后续改进（不属于本轮实现/训练）：** 低温工况感知多视角检索（历史功率＋天气条件＋合法低温动态特征）、风光荷目标专属知识选择、支持度/可靠性控制及低可信拒绝/回退全局预测。

## 三、当前阶段许可

允许Codex完成WP0—WP7：
- 工作区和数据资产盘点；
- RAFT论文全文/附录与官方源码审计；
- 论文—源码逐项映射；
- H96查询窗口与stride-1候选库的时间索引审计；
- Uni/Multi接口设计；
- 隔离目录实现；
- 合成数据单元测试；
- 参数量、检索内存和计算资源估计；
- 输出完整审计包。

**不允许：**
- 启动R1/R2正式训练；
- 使用真实Train/Val/Cold-Val进行模型拟合、梯度更新或真实样本预测；
- 反复查看Cold-Val并据此改模型；
- 读取、解码、加载、计算或访问2022年12月Final Test；
- 将Final Test传给官方原版`test`流程；
- 修改现有H96主预测器或其他科研代码；
- 向GitHub远端push、修改branch/tag；
- 擅自加入天气特征、低温特征、门控或可信度模块到R1原版基线。

## 四、使用说明

将整个ZIP交给新Codex窗口，同时打开能够访问当前赤峰H96项目文件的本地工作区。先复制`03_CODEX_NEW_WINDOW_START_PROMPT.txt`。Codex必须先执行WP0资产盘点，确认路径、数据接口和缺失文件后再推进；不得直接给出正式训练命令。

最终状态必须为：

`PREPARATION COMPLETE / R1-R2 TRAINING NOT AUTHORIZED / DECEMBER FINAL TEST SEALED`
