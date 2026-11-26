# ChatGPT可读科研复核包规范 V1.0

## 目的

原始NPZ/Checkpoint作为字节级正式原件完整保存在GitHub；本目录提供ChatGPT可直接读取的文本复核接口，避免只提供二进制链接。

## 当前WP15-B Cold-Val导出

每个Fit一份`COLDVAL_POINTWISE__<FIT_ID>.csv`，long format：
`fit_id,arm,seed,date,slot_0_95,time_local,target,truth,raw_prediction,residual,day_mask,night_mask`。

每Fit应有5日×96点×3目标=1440行。不得降采样、四舍五入或只导出均值。残差定义为raw_prediction-truth。时间按2022年本地15min序列映射，slot_0_95保留整数索引。

另需：
- NPZ_MEMBER_MANIFEST.csv：全部成员名、shape、dtype、文件内压缩/未压缩大小（可得时）。
- FIELD_DICTIONARY.md：字段定义、目标顺序、掩码语义、单位和未知单位声明。
- SHA256_MANIFEST.csv：原始NPZ、CSV、脚本和报告逐文件SHA。
- REPRODUCE_METRICS.md：说明如何用原始NPZ或CSV独立复算主要指标。

## 后续实验通用要求

对每个需要ChatGPT复核的开发域，导出无损机器可读的真值/预测点值（按Fit/Seed/目标/日期分片），包括时间索引、单位、mask、预测分支/后处理版本和残差。大型数据可分片；不能只交图片或聚合结果。原始二进制文件保持原样并与导出CSV通过Manifest绑定。

## ChatGPT使用声明

ChatGPT可以通过已连接GitHub读取文本CSV/JSON/Markdown并检查、比较和复算。NPZ/PT等二进制文件需要配套CSV/JSON或可访问的文件分析运行路径；不得声称仅有GitHub链接就已在Python中载入二进制。
