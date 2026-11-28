# 2026-11-27 | ChatGPT | WP16工程准备独立审阅与协议冻结建议

- 审阅输入main HEAD：`c34c64eca7ca1884cf39afa7c8c13c6d15eb7b5c`
- 审阅归档Commit：`1f5513ff0e372279bb4916e2d43adff221381ff6`
- 性质：只读审阅、运行状态判断、协议冻结候选建议；未修改WP16正式模型协议，未启动Codex或实验。

## 1. 审阅结论

当前不可正式运行WP16。准确状态：
`ENGINEERING PARTIALLY COMPLETE / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO / FINAL_TEST=SEALED`。

Codex正确阻断：LD/WD/PV定义不唯一；实际新增网络未实现；TargetResidual只是注入合同，project_pv只是投影函数。公共B0预检不等于三模块验收。

## 2. 已核验事实

- main HEAD仍为Codex输出`c34c64eca7ca1884cf39afa7c8c13c6d15eb7b5c`。
- `PREFLIGHT_RECEIPT.json`记录公共B0合成更新/恢复、Train窗口哨兵、PV投影小测试、单批Train无梯度前向；正式Fit=0，真实Backward=0，真实Optimizer.step=0，Val/Cold-Val推理=0，Final Test SEALED。
- `FIT_REGISTRY.csv`仅登记LD/WD/PV×Seed42/3407六Fit，每Fit20 Epoch、20,140更新、32,209窗口。
- `prepare.py`中的TargetResidual仅为目标残差注入合同，不是三个实际模块；PV投影函数也不等于PV训练模块。
- `Run-WP16.ps1 -Mode status`只输出静态JSON，不检查Windows实时进程/锁；`-Mode stop`当前不具备真实安全停止功能。formal/resume仍被Python入口明确拒绝。
- `PROTOCOL_V0.1.md`状态字段和正文仍保留旧Codex正式Fit授权/门禁后自动执行语句；START_HERE/CODEX_TASK/ADDENDUM也存在旧文字，需要清理，而不是继续叠加覆盖条款。
- B0单批前向峰值allocated 22.6MB/reserved 48.2MB不能代表新模块训练显存。

## 3. 命令与耗时

静态status命令安全，不会启动Fit：
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp16\Run-WP16.ps1" -Mode status`。
它不是真实进程状态检查，且Python路径硬编码。已完成的preflight不需要反复运行；重复会重新执行公共合成B0测试、计算Train统计并覆盖回执/合成图。

WP15-B V1.2历史10 Fit总时长约5:23:04，单Fit约29.95–34.55分钟。WP16六Fit如同速约3:00–3:27（均值约3:14），新模块额外计算未知。建议完成模块后只用合成张量做每模块100–200步短benchmark，再预留20%–30%余量，初步安排4–5小时。六Fit是3模块×2 Seed最小跨Seed矩阵，不属于额外超参搜索。

## 4. 协议冻结候选

独立审阅报告第6节给出一个轻量统一多尺度局部编码器模板，以及LD低通趋势/残差监督、WD有符号Ramp辅助监督、PV物理投影/违规辅助/边界Ramp监督和Projected选模的明确候选公式与固定系数。

该候选目前`PROPOSAL ONLY / NOT FROZEN`，不能由Codex擅自作为正式参数，也不能据此运行Fit。须由研究者确认或修改后才能形成唯一冻结协议。

完整审阅：
`11_reviews/2026-11-27_CHATGPT_WP16_ENGINEERING_READINESS_REVIEW_AND_FREEZE_PROPOSAL.md`

## 5. 下一步

研究者确认或修改第6节候选；形成唯一Protocol Freeze Decision。随后Codex清理旧矛盾文字、按冻结协议实现三模块、做模块级合成/恢复/资源测试、短时合成benchmark，交付人工正式运行命令并停止。Final Test持续SEALED。


## 6. 最终远端归档核验

协议冻结候选中LD主损失已明确保留三目标等权point MSE，趋势/残差两项各作为0.1辅助监督，避免Load任务权重意外下降。报告修订Commit：`0bce36a35535768a5b3a700fb654b562bc884d73`。本轮最终main HEAD：`0bce36a35535768a5b3a700fb654b562bc884d73`。该修订仍为PROPOSAL ONLY，不改变正式协议或运行授权。
