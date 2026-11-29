# WP17-R1工作包制定与科研决策归档
日期：2026-11-29
Task ID：WP17-R1-WORKPACKAGE-V1.0-20261129
Input main HEAD：47a06a9406cf90b249e9e1166b3ded3a063b53bc

研究者支持制定完整WP17-R1：低温状态表征、条件路径依赖、能源响应失配诊断及Train-only历史检索支持审计。依据WP17六Fit结果、WP17 V1.0冻结协议、P0/P1验收报告、cpa.py/process.py/campaign_wp17.py/diagnostics.py、WP14 Layer-A检索诊断与Query/Key/Value时间合同制定。

关键源代码核对：当前zero-Z路径干预发生在带偏置Linear之前，不能严格关闭Q/FiLM；R1明确改用独立forward hook在zquery/film投影输出后置零，不修改冻结V1.0源码。R1还规定固定C/V Checkpoint复现、Lead0唯一时间戳Train-only Probe、真实Token滞后审计、12月14日负荷水平/中心误差分解，以及D0–D7 Train-only检索支持审计。

本轮仅制定并提交工作包。未运行真实Checkpoint前向、未运行检索、未读取新数据、未训练、无Optimizer更新、无正式Fit、未访问Test。Final Test SEALED。Codex执行门禁保持NOT_AUTHORIZED，需研究者另行明确批准。

新增工作包：06_workpackages/wp17_cold_process_aware/WP17-R1-V1.0-20261129/START_HERE.md及其协议、两个Codex任务书、输出验收、图件合同、重入门槛、任务注册表、执行授权与Manifest。更新HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、CHANGELOG。