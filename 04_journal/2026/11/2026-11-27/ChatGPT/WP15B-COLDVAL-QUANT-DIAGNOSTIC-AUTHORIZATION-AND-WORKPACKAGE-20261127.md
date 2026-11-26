# 2026-11-27 | ChatGPT | WP15-B Cold-Val只读定量诊断授权与工作包

- Task ID：`WP15B-COLDVAL-QUANT-DIAGNOSTIC-20261127`
- Input HEAD：`8ff38c1ed067f64c0b5265eeb7abf37840ed0076`
- Status：`WORKPACKAGE_PUBLISHED / AUTHORIZED_LOCAL_READ_ONLY / NOT_YET_EXECUTED`

研究者明确批准对WP15-B V1.2现有Cold-Val预测/真值数组进行只读定量诊断，允许Codex本机计算，并允许将脱敏聚合统计、指标图、报告、审计回执和合法代码提交私人GitHub供当前ChatGPT读取审阅。

核验正式访问登记和数据归档政策后，采用最小权限：只读10个Fit NPZ中的C/Cold-Val/dates、day、night、truth、raw成员；NPZ本体及逐点数据的transfer_permission=none继续有效。禁止读取其他NPZ成员、Train/Val-Aux/Test、Checkpoint或原始母本；禁止训练/推理/新预测；Final Test SEALED。

工作包包含10项NPZ身份/SHA清单、指标定义、绘图输出接口、脱敏合同、Codex工程任务和停止条件。特别禁止复用旧render.py的全域loader；如果无法隔离Cold-Val成员，必须停止。Codex完成后由当前ChatGPT直接审阅GitHub中的合法派生结果，不需新开对话或重复上传原始数组。

本轮尚未读取本机NPZ、未计算指标、未运行Codex、未生成真实数据图。Fit=0、预测/推理=0、Test访问=0。
