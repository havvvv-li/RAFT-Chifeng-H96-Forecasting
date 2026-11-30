# RAFT预测曲线候选审计执行范围收敛记录

- 日期：2026-11-30
- Task ID：RAFT-CURVE-CANDIDATE-AUDIT-V1.0-20261130
- Input main HEAD：c9357cd4e084b170986c696f284f34f31d37d4a4
- Output：待本次提交确认

## 本轮判断

研究者明确要求Codex只完成当前核心任务，避免额外审计、严格但非必要的工程要求和工作时间。复核V1.0任务书后确认，原指令确实包含过宽范围：WP17可选扫描、所有日期/Seed保留、全量源资产SHA、独立通用脚本、合成测试、较多治理文件重复读取等。

## 收敛后的核心任务

只寻找1–2组真实、身份清楚、适合汇报展示的无检索/有检索预测曲线对照。

- 第一优先：WP15-A B0/B1/B2现成逐点最终预测和共同真值；
- 第二优先：WP10少量相关最终预测及合法无检索对照；
- 第三按需：WP15-B仅提供无检索参考曲线。WP15-B E0–E4均不使用检索，不能作为检索开关对照；
- WP17默认跳过。

只核验候选的日期、目标、H96时间轴、Seed、Checkpoint、单位和检索状态；不做全量穷举。交付简明报告、精简候选表、最多两张预览和简短Receipt。对入选源文件记录必要身份和SHA。没有逐点预测则不重跑推理。

## 保留的硬边界

不训练、不Fit、不Forward、不新增预测、不重算检索、不访问Final Test。不能跨实验拼接伪造严格配对，不能把组件输出误称为最终预测。单日局部改善不得被表述为整体收益。候选审计完成后停止，等待研究者选择，再进入最终六图/七图绘制。

## 本轮修改

- 将CODEX_EXECUTION_PROMPT.md更新为轻量V1.0.1执行指令；
- 新增EXECUTION_SCOPE_REFINEMENT_V1.0.1.md；
- 更新START_HERE、HANDOFF、RESEARCH_STATUS、RESEARCH_RESUME_PROMPT、CURRENT_RUN_STATUS；
- 保留原V1.0科研配对规则和Final Test隔离原则。
