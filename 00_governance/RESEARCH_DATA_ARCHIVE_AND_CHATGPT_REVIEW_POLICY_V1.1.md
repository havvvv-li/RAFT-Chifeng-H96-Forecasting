# RAFT科研证据归档、文件减量与精选图件政策 V1.1

通用标准：PRDFA Universal Research Standard V2.1（Commit `3a7fa6db7811378d69f224205b1a863560e5a9aa`）。本文件取代V1.0，旧版保留。

科研证据完整、文件精简、展示精选、复算可行。**Codex不得以生成文件数量、图片数量、代码行数或产物体积衡量任务完成度；验收以科研问题是否得到回答、关键证据是否完整、结果是否能够独立复算、核心成果是否清晰呈现为准。**

G/R/E/F/T分级：G治理；R复现核心；E数值证据；F精选科研图件；T临时缓存、调试图、重复导出（默认不入库）。批次优先使用RESULTS_SUMMARY、RUN_MANIFEST、METRICS_LONG、ARTIFACT_MANIFEST、FIGURE_MANIFEST和必要合并日志，不按Seed/日期/目标/Lead拆大量同构文件。

正式评价/选模实际使用的Checkpoint必须保留；V/C承担不同验证域身份时不得合并删除。LAST仅在唯一最终状态、恢复或审计价值成立时保留。未选资产不删除，登记LOCAL_ONLY路径、size、SHA、用途、理由和复算入口。NPZ等核心二进制按授权归档，配套机器可读CSV/JSON、成员目录、shape/dtype和SHA；不生成多份重复导出。

每阶段约4–6类核心组合图作为规划起点，不设硬性上限；额外图须回答独立问题。多Seed/目标/日期优先多面板、热图、长表；不默认每张图输出PNG/PDF/SVG三套。已有曲线图足以审阅时直接引用，不重复生成。复现状态：REPRODUCIBLE_FROM_REPO、REPRODUCIBLE_WITH_LOCAL_ASSETS、EVIDENCE_ARCHIVED_NOT_RERUNNABLE、BLOCKED_MISSING_ASSET。

WP15-B V1.2：
- 10个DEVELOPMENT_PREDICTIONS.npz完整保留并上传；本轮诊断只读C/Cold-Val指定成员。
- 30个V.pt/C.pt/LAST.pt按正式V/C槽依赖、LAST最终状态/恢复用途审计；必要者保留，未选者本机保留并记录SHA。
- 10个COLD_CURVES.svg审计重复/重建性，不默认上传。
- 196个PDF全部审计；FIGURE_MANIFEST为198条，其中2条PENDING_FIELD_NOT_SAVED。类型：180 forecast_dynamics、10 convergence、2 E1_level_dynamic_logs、2 E1_branch_trajectories（缺失）、4 mechanism。
- 原始权限基线Commit `6f2052d18efc288f480e6e9c278c9005327b91e8`：50 formal_run原件none、186 PDF none、10份Cold-Val raw PDF和30 PNG有限授权。V1.1曾扩大为全量上传；V1.2修正。
- 既有10 PDF+30 PNG保留并核验，不重复上传；其余186 PDF默认本机保留。
- Cold-Val逐点数据一份合并CSV（14,400行）；指标一份长表；默认5类组合图。临时缓存、调试图、重复格式不入库。
Final Test SEALED；第三方输入须有再分发权；不改变科研协议或实验授权。
