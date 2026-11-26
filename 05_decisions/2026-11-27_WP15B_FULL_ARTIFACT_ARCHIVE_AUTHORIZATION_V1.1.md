# WP15-B V1.2 完整科研资产上传与ChatGPT复核授权 V1.1

- Decision ID：`WP15B-FULL-ARTIFACT-ARCHIVE-20261127`
- 日期：2026-11-27
- 研究者批准：本轮对话明确授权
- 适用仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`，当前已核验为Private
- 输入 main HEAD：`6f2052d18efc288f480e6e9c278c9005327b91e8`
- 状态：`FULL_DEVELOPMENT_ASSET_ARCHIVE_AUTHORIZED`

## 1. 对此前V1.0限制的修订

本决策明确 supersede：
- `05_decisions/2026-11-27_WP15B_COLDVAL_QUANT_DIAGNOSTIC_AUTHORIZATION_V1.0.md`中关于禁止上传NPZ、逐点数组和真实曲线的限制；
- `WP15B_V12_RESULTS_ARCHIVE_20261126/DATA_ACCESS_AND_ARCHIVE_POLICY.md` V1.0中相应禁止条款；
- `WP15B_COLDVAL_QUANT_DIAGNOSTIC_V1.0/CODEX_TASK.md`中要求真实曲线和逐点数据仅本机保留的条款。

旧文件保留为历史版本，不删除、不追溯改写。新的有效规则见 `00_governance/RESEARCH_DATA_ARCHIVE_AND_CHATGPT_REVIEW_POLICY_V1.0.md`。

## 2. 本轮当前资产明确授权

研究者明确授权将当前访问登记中所有WP15-B V1.2非Test开发资产上传本私人GitHub，并供ChatGPT复核：
- 50项`formal_run`：10个完整DEVELOPMENT_PREDICTIONS.npz、30个V.pt/C.pt/LAST.pt Checkpoint、10个COLD_CURVES.svg；
- 196项`real_figures`真实科研图件；
- 30项已授权PNG继续保持原许可。

共276项资产。登记表原有SHA/字节数作为上传前身份依据。Codex不得改动源文件；逐文件校验后按原字节归档，上传后远端复核SHA。若本机文件与登记不符，停止该文件并报告，不得用新SHA覆盖旧身份。

完整NPZ包含其内部全部开发域数组。允许整体归档，供以后审阅和复算；但本轮Cold-Val定量诊断的实际计算范围仍为C/Cold-Val的dates/day/night/truth/raw，不自动读取其他成员。

## 3. ChatGPT复核数据

除原始NPZ外，Codex必须输出本轮10个Fit的Cold-Val逐点CSV，包含date、15min index/time、target、truth、raw prediction、residual、day mask、night mask；并提供NPZ成员/shape/dtype目录、读取脚本、指标脚本、指标表、曲线图和SHA/Commit索引。CSV是ChatGPT可直接读取和独立复算的接口；原始NPZ作为完整字节级源文件保留。

## 4. 未来默认授权

本决策同时确认研究者采纳长期政策：本仓库今后所有非Test开发实验的核心原始实验结果、真值/预测/残差数组、模型Checkpoint、真实科研图件、日志、代码、配置、指标和复核包，默认允许上传私人GitHub并供ChatGPT复核，不再逐实验申请相同类别的上传许可。

原始输入数据仅在研究者拥有或取得再分发权时纳入；第三方/学校/合作单位受限数据按其许可保留。Final Test仍SEALED，解封前不得上传或分析。该授权不等于批准新的训练、拟合、推理或数据集解封。

## 5. 执行边界

上传前确认仓库仍为Private；不得上传凭据/秘密/个人敏感信息。保留原件，禁止静默覆盖。大文件按政策使用LFS/制品存储。每轮逐文件核验SHA、远端回读、更新访问登记和科研记录。
