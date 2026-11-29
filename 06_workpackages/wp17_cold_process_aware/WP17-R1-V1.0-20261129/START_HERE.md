# WP17-R1 V1.0｜唯一入口

状态：DESIGN_APPROVED / WORKPACKAGE_ARCHIVED / CODEX_EXECUTION_NOT_AUTHORIZED / NO_NEW_FIT / FINAL_TEST_SEALED

Input main HEAD：47a06a9406cf90b249e9e1166b3ded3a063b53bc

## 一句话目标

在不新增正式Fit、不修改WP17 V1.0冻结资产的前提下，利用已完成六Fit的真实Checkpoint、预测和机制数组，查清：
1. D+S的低温状态表征是否保留了超越瞬时温度的历史过程信息；
2. Query与FiLM是否真正依赖低温状态，哪条路径导致负荷日均水平偏差；
3. 12月14日负荷谷值失配是数据/过程支持不足、状态响应映射问题，还是条件路径调制问题；
4. Train-only历史库是否存在与困难低温Query相似、且未来联合功率Value具有迁移价值的案例。

## 阅读顺序

1. RESEARCH_DIAGNOSTIC_PROTOCOL_V1.0.md：唯一研究问题、冻结边界和诊断合同。
2. CHECKPOINT_DIAGNOSTIC_TASKBOOK_V1.0.md：固定C/V Checkpoint、严格路径干预、Probe、误差和Attention诊断。
3. TRAIN_ONLY_RETRIEVAL_SUPPORT_TASKBOOK_V1.0.md：Train-only候选库、D0–D7多视角、Value迁移价值和负对照。
4. OUTPUT_AND_ACCEPTANCE_CONTRACT_V1.0.md：输出、复算、门禁和验收。
5. FIGURE_CONTRACT_V1.0.md：科研图件与来源。
6. CODEX_EXECUTION_PROMPT.md：后续可复制给Codex的完整执行指令。
7. DIAGNOSTIC_REGISTRY_V1.0.csv、WORKPACKAGE_MANIFEST_V1.0.json、EXECUTION_AUTHORIZATION_V1.0.json：任务身份、版本和权限。

## 本工作包的研究依据

- WP17 V1.0正式六Fit结果审阅：11_reviews/2026-11-29_CHATGPT_WP17_V1.0_FORMAL_QUANTITATIVE_REVIEW.md
- 六Fit结果阅读入口：10_experiments/WP17-CPA/V1.0/SPLIT_V3.1/ARCHIVE_REVIEW_20261129/CHATGPT_REVIEW_INDEX.md
- WP17 V1.0协议：06_workpackages/wp17_cold_process_aware/WP17-CPA-V1.0-20261128/RESEARCH_EXPERIMENT_PROTOCOL_V1.0_CANDIDATE.md
- WP17源码：07_src/wp17_cpa_v1/cpa.py、process.py、campaign_wp17.py、diagnostics.py
- WP14既有无训练检索诊断合同：03_protocols/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/WP12_PRE_WP14_V121_20261124/protocol/05_WP14_RETRIEVAL_DIAGNOSTIC_SPEC.md
- WP14 Query/Key/Value时间合同：同目录04_DATA_AND_TIME_CONTRACT.md
- RAFT历史研究协议：同目录source_v1_2/01_PROTOCOL_V1.2.md

## 关键研究事实

- WP17六个新增Fit均已完成；E0为正式比较基准。C槽Cold-Val双Seed平均raw nMSE：E0 0.108872874、D 0.113188946、D+S 0.140908489、W 0.112565104。没有新模型晋级。
- D在光伏上出现正向信号，但负荷退化；D+S明显退化；W改变了严重度损失贡献，但效果Seed依赖。
- D+S额外误差集中在12月14日；负荷主要表现为日均水平偏差增加，不能据此宣称低温造成负荷下降。
- 原有zero-Z敏感性不是严格关闭：Z置零后仍经过带偏置的zquery/film Linear；reverse-time也不等于随机打乱。
- 当前Val只有12月13–19七个开发Query：Cold-Val为12月13–17连续五日单一留出过程，Val-Aux为12月18–19两日；不能把Aux称为普通天气验证。
- V3.1 Train为01-01至12-10；Context为12-11至12-12；Val为12-13至12-19；Final Test为12-20至12-31，持续SEALED。

## 阶段与权限

| 阶段 | 内容 | 当前状态 |
|---|---|---|
| R1-DESIGN | 完整协议、Codex任务书、输出合同、图件合同 | 已完成并归档 |
| R1-P0 | 远端资产/Checkpoint/源码身份只读绑定 | 未执行 |
| R1-P1 | 固定C/V Checkpoint复现、严格路径干预、固定Checkpoint Probe、误差/Attention诊断 | 未执行 |
| R1-P2 | Train-only历史检索支持审计、D0–D7、Top-K与Value诊断 | 未执行 |
| R1-REVIEW | 独立复算、根因判定、RAFT re-entry gate | 待P1/P2结果 |

本轮仅批准制定和归档WP17-R1工作包。尚未批准Codex启动真实Checkpoint前向、真实开发数据检索计算或其他真实模型计算。Codex不得自行将“工作包已批准”解释为“诊断已授权”。

**明确禁止：** 新增正式Fit、训练、backward、Optimizer.step、Checkpoint重选、组合D+S+W、修改WP17 V1.0冻结源码/配置/Checkpoint/Release、Final Test载荷访问。

下一步只需研究者明确批准R1-P0/P1/P2执行；批准后Codex按CODEX_EXECUTION_PROMPT一次性完成允许阶段，禁止拆成多轮无意义确认。