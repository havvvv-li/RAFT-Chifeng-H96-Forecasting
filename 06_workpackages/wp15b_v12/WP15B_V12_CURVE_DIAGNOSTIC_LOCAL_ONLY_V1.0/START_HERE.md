# WP15-B V1.2 曲线诊断工作包入口

- Task ID: `WP15B-V12-CURVE-DIAGNOSTIC-LOCAL-ONLY-V1.0`
- Status: `PREPARED_NOT_AUTHORIZED`
- Input main HEAD: `4dd10bd71732e88c6dd77a04353fffe4d91f4118`
- 当前 main HEAD（工作包提交后）：`f57b1912e8b74c11399179bec117210f05bf6a56`

## 决策摘要

**不上传10份真实PDF。** 正式访问登记为 `transfer_permission=none`；数据归档政策禁止上传含真实观测/预测的PDF/PNG/截图/逐点数据/NPZ/Checkpoint。GitHub Private不构成豁免，当前GitHub连接器也不能把二进制PDF直接呈现给ChatGPT进行视觉审阅。

推荐替代方式：Codex在研究者本机只读审阅指定10份PDF，原PDF及所有含真实曲线的派生图留本机；只提交经逐文件审计的脱敏聚合文字报告和审计回执。当前ChatGPT审阅共享报告及已有合法聚合指标，不声称直接看过原PDF。

## 重要：尚未授权执行

本工作包目前仅完成准备，**不得开始实际读取/渲染/审阅PDF**，直至研究者在ChatGPT明确批准本机只读诊断。无训练、推理、Test访问权限；Final Test继续SEALED。

## Codex入口

- 完整任务书：[CODEX_TASK.md](CODEX_TASK.md)
- 脱敏报告模板：[SANITIZED_REPORT_TEMPLATE.md](SANITIZED_REPORT_TEMPLATE.md)

Codex先同步最新main，读取任务书及其全部引用文件，确认权限和本机路径；未收到明确执行批准前，只做工作包审阅，不运行诊断。
