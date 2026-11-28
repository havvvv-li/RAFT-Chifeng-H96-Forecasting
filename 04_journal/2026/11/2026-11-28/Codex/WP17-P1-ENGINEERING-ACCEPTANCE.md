
## 2026-11-28 · WP17 P1工程验收与人工运行交接（当前有效）

恢复前b64d88be39610c14c16ee1798ca2d7c432b402b4已备份并作为合并祖先保留，原失败报告字节不变。远端输入d2a06c87b42b0cb497f3aca63e87237083c42861；合并b5a308bf3d3a0ef285317543c9783bb03ad2ab57；P0检查点9658216940e516d80bb280f69a066b7ca7446659已推送回读。P0 A–G PASS，协议冻结标记已绑定未改正文。P1 D/D+S/W完整机制、六Fit身份及初始化、训练/恢复/评价/诊断/绘图接口完成；合成机制、梯度、因果边界、原子恢复及三臂各100步Batch32 Benchmark完成。完整验收与范围见13_reports/wp17_cpa_v1/P1_20261128/ENGINEERING_ACCEPTANCE_REPORT.md，最终发布核验见同目录RELEASE_VERIFICATION.json；命令见RUN_COMMANDS.md；源码07_src/wp17_cpa_v1，配置08_configs/wp17_cpa_v1，测试09_tests/wp17_cpa_v1，合成图与清单12_figures/wp17_cpa_v1/SYNTHETIC。最终Output Commit以Git回执为准。

状态ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。六Fit纯训练合成估算约4.95小时，验证/Probe/保存/绘图另计，建议预留8小时；峰值分配显存约293MiB。正式Fit启动仍仅限研究者本人；Codex未执行formal或resume命令。真实Train/Val模型forward/backward/Optimizer.step=0；Final Test持续SEALED、载荷读取=0。未生成正式预测曲线。历史WP16及早期同步阻断状态不覆盖本段当前事实。

Independent remote verification: core output3e3c710c44dee94015f6f357cdeaf6cebb828220,73/73 selected files match canonical Git blob bytes. The first archive comparison exposed Windows CRLF export conversion; disabling conversion for the verification command resolved it. Two retained synthetic NPZs were explicitly added after the default Git ignore rule excluded them. No formal Fit or Test payload access. Remote receipt is 13_reports/wp17_cpa_v1/P1_20261128/REMOTE_VERIFICATION.json. Final metadata Output Commit follows Git history.
