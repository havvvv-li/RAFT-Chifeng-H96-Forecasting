# WP14-FIT V1.0 审阅

WP14-FIT ENGINEERING PREPARED / B0-B1-B2 CANDIDATE MATRIX FROZEN / D4-MS PV RAMP GATE BLOCKED / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED

先读协议和 D4_MULTISCALE_ORDINARY_DIAGNOSTIC.csv。Wind D4-MS 对 D4-P1 的 RMSE / MAE / Ramp MAE 变化为 +0.10% / +0.07% / +4.57%。PV 白天为 +0.75% / +1.11% / +40.16%，日内一阶差分相关由 0.795 降至 0.632。D0-MS 的 PV Ramp MAE 为 24.89，D4-MS 为 24.97，表明等权原始多尺度参考中两种检索均有变化量代价。MS 先对每尺度的加权原生 Value 展开再等权平均，用于比较形状；学习后的独立投影没有真实数据验证。

推荐把 B0/B1/B2 及同一尺度比较保留为冻结候选，请研究者决定是否带着已知的 PV Ramp 风险批准原矩阵，或先另行登记一个对两臂一致的诊断修订。未经审阅不切到 P1 或改变权重。RUN_COMMANDS.ps1 保存唯一候选手动入口，当前会拒绝启动，不能用作本批放行证明。

模型、缓存和 Runner 源码在同目录。V1.2.1 基准从完整 ZIP 验证并核对本地副本，历史 12 个 WP11 Fit 的 36 个权重与 12 个预测哈希核验。审计 ZIP 仅含新准备资产及引用证据。

