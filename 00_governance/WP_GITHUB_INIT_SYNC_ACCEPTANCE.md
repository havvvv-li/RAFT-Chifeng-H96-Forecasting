# WP-GITHUB-INIT-SYNC V1.0 最终验收

输入 main 183d3f0b7f8e68127c22406737ca573637073c2a。ChatGPT 首次科研归档 03f2f1cc3d40863ea8d4e50a8c0d7b1ce6b18e7f 的父为 b15eea4003fcef9dca3794ec17a62f4be691077d；183d3f0 是其原字节元数据补交。两个提交涉及的 39 条最终路径逐条读取、比对 Git blob 与工作区文本，SHA256 使用 Git 原 bytes。原两份补交元数据未重传，保持原 blob。

|ID|状态|证据或限制|
|---|---|---|
|G01|PASS|指定私仓 main，ChatGPT 已有实际写入，Codex 同步并推送回读。|
|G02|PASS|PROJECT_BINDINGS、H01–H08、共用 split 的身份来源清楚。|
|G03|PASS|AGENTS、HANDOFF、状态、README、CHANGELOG、接续入口俱在。|
|G04|PASS|四个治理文件与实际双方记录。|
|G05|PASS|固定输入工作包、补充说明、源和任务路径均核验。|
|G06|PASS|实际工件迁移或权限登记；完整源、结果与历史缺失见迁移账。|
|G07|PASS|H01–H08、决策台账、否定结果与证据等级完整同步。|
|G08|PASS|SYNC_EVIDENCE_CROSSWALK.csv 对 46 条现存、5 条补证逐字节重算 SHA，51/51 精确；待补成员索引与原清单已由 ChatGPT 关闭。|
|G09|PASS|SYNC_RUN_STATUS.json 核验 0/10、无匹配进程、无正式输出或检查点，SEALED。|
|G10|PENDING|独立绘图准备及合成验收通过。真实 WP15-B 图仍无结果可画；WP9 两张历史图原绘图脚本缺失，L720 对比图原槽未获精确证明。|
|G11|PASS|main 中央图件总索引、4 个旧图及新 WP15-B 子清单；历史图文件未改。|
|G12|PASS|沿用 GitHub LFS 215 对象历史回执；本轮补证仅获准文本和汇总，真实混合观测留本机。|
|G13|PASS|ff-only 同步并核远端；不强推；冻结工程及历史提交保留。|
|G14|PASS|A/B 接续使用本仓实际 URL 和最新权限核验。|
|G15|PASS|ChatGPT 两个提交的父链和 39 条变更已核验，Codex 同步回执随本提交推送，以返回的远端 SHA 为准。|
|G16|PASS|本轮日志、输入 Commit、档案路径、缺口、授权与远端输出回执。|
|G17|PASS|母版与适配登记及全部治理快照已在前序验收，本轮继续采用。|
|G18|PASS|所有测试仅合成；冻结 release SHA 未变，无新真实预测、训练或 Test 访问。|

图件历史边界：WP15-A 收敛图与干预图映射到 report.py 中的 plots() 和已存输入；干预明细部分依权限留本机。WP9 两张 PNG 的 SHA 与原清单对应，可定位 R1A_CONVERGENCE_FITS.csv 和 RAFT_LAG96_SEED_SUMMARY.csv。现有 audit_wp9.py 是指标/证据生产脚本，源中没有绘图调用。无原逐 Epoch Train Loss，不构造 R1-A 收敛图。历史图的仓库 Commit 表示归档版本。
