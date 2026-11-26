# WP15-B V1.2真实曲线图件有限共享授权与数据访问规则补充 V1.1

日期：2026-11-26；Decision ID：WP15B-REAL-FIGURE-TRANSFER-20261126  
批准者：研究者（当前ChatGPT对话中的明确授权）  
目的地：havvvv-li/RAFT-Chifeng-H96-Forecasting私人仓库及当前ChatGPT对话视觉审阅。

## 1. 授权决定

批准上传10份真实PDF原件，并允许当前ChatGPT通过已授权GitHub连接读取其PNG页面。范围仅E0–E4 × Seed42/3407、checkpoint C、Cold-Val、raw、all、2022-12-13至17。源身份见工作包PDF_SOURCE_MANIFEST.csv。

每份PDF共9页。本轮只导出第1页逐日H96曲线、第2页连续五日趋势、第4页日内Ramp曲线，共30张PNG。第3、5–9页保留在PDF原件中，不单独转换；因此不制作90张PNG。10份PDF合计2,290,563 bytes（约2.18 MiB）。

## 2. 权限补充

本文件仅在10份PDF及其指定30页PNG范围内，对WP15-B V1.2原数据归档政策V1.0的“真实PDF/PNG一律留本机”规则建立例外。V1.0对其他所有资产继续有效。

指定10条PDF访问登记更新为`allowed_private_github_chatgpt_visual_review_2026-11-26`。Codex实际生成30张PNG后，新增30条派生资产登记，记录路径、大小、SHA、源PDF及页码，使用相同授权值。

## 3. 明确排除

其他186份PDF、未选60页PNG、其他真实图件、NPZ/逐点真值预测数组、Checkpoint/权重、原始气象/功率数据、Final Test资产及其他目的地均不在本授权范围。不得以LFS、截图、压缩、编码或格式转换规避。

## 4. 执行边界

Codex只做源SHA核验、PDF复制、指定页面PNG栅格化、哈希、Git提交和远端回读。不得训练、拟合、预测、推理、重算指标、读取NPZ/Checkpoint/原始数据或开展模型诊断。当前ChatGPT在上传完成后负责视觉分析。Final Test继续SEALED。该授权不构成公开发布或第三方再分发许可。
