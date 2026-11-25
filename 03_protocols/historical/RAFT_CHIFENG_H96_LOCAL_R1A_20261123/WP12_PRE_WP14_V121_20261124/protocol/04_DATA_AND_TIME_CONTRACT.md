# WP12-PRE / WP14 数据与时间合同

## 1. 固定数据分区

| 分区 | 时间范围 | 用途 |
|---|---|---|
| Train | 2022-01-01—2022-09-20 | 拟合、Train-only记忆库 |
| Ordinary Val | 2022-09-21—2022-11-27 | 主要开发诊断 |
| Cold-Val | 2022-11-28—2022-11-30 | 冻结方案后的有限确认 |
| Final Test | 2022-12-01—2022-12-31 | SEALED，不得访问 |

Cold-Val三天属于同一连续低温过程，不得当成三个独立事件。

## 2. H96查询时间

对目标日d：
- 起报：d−1日23:45；
- 23:45观测包含在历史Query；
- L=720；
- Query首点：d−8日12:00；
- Query末点：d−1日23:45；
- 目标：d日00:00—23:45，共96点。

## 3. 候选Key-Value时间

候选起点为s：
- Key功率/天气：s至s+719；
- Value功率：s+720至s+815；
- Value天气元数据：与Value功率完全相同的96个时间戳；
- Value日历元数据：与Value功率完全相同的96个时间戳；
- 候选Key、Value及元数据必须完整属于Train。

`available_at`至少记录Value最后一个时间戳及其真实可用时间。验证Query只可使用available_at早于查询起报时刻的候选；由于候选限定Train，应逐条验证这一点。

## 4. Train查询与重叠屏蔽

Train监督Query采用stride=1。候选记忆库也采用stride=1。每个Train Query检索时，必须复用WP11已经验收的完整足迹重叠屏蔽：Query的历史Key+未来目标区间与候选的Key+Value只要时间足迹重叠，即按WP11规则屏蔽。不得只屏蔽Key重叠而遗漏Value重叠。

## 5. Weather字段时间可用性

每个天气字段必须登记：
- `field_name`
- `unit`
- `source`
- `native_frequency`
- `timestamp_semantics`
- `timezone`
- `coverage_start/end`
- `missing_count`
- `duplicate_count`
- `available_from`
- `usable_as_history`
- `usable_as_future_oracle`
- `usable_as_historical_candidate_future`
- `nwp_issue_time_available`
- `nwp_lead_time_available`
- `nwp_valid_time_available`

原生1h天气即使映射到15min索引，也必须标记有效分辨率仍为1h。不得凭空插值出15min独立信息。

## 6. Query/Key/Value信息流

Query：
- 历史功率720×3；
- 历史天气720×F；
- 目标日未来Oracle天气96×F（离线上限）；
- 目标日已知日历；
- 连续低温状态数值特征。

候选：
- 历史功率Key 720×3；
- 历史天气Key 720×F；
- 真实联合功率Value 96×3；
- 候选Value对应天气元数据96×F；
- 候选Value对应日历96×G；
- 连续低温过程描述。

目标未来真实功率只能用于检索完成后的离线评分，不得进入Query特征、相似度、Top-K或权重。

## 7. Oracle与NWP

- Oracle：目标日事后实况/再分析天气，仅为离线上限。
- NWP：必须有起报时刻发布的预报档案，并核实issue time、lead time、valid time和发布时间。
- 没有真实NWP档案时，明确报告“当前无可核实NWP”，不得将Oracle称为NWP。
- 历史候选未来天气可以是该候选Value期间的已观测天气，因为候选完整发生于Train并在当前Val起报前可用。

## 8. 功率口径

Phys-v1 历史档冻结。Phys-v2 为 V1.2.1 独立物理候选；仅在语义与站点通过后才可正式采用。任何单组的 Key/Value/scaler/lag96/评价使用同版本；历史基准不可重标。

## 9. Final Test防护

不得读取、解压、扫描、解码、哈希、加载、计算或绘制2022年12月数据。若数据容器包含12月且不能在不读取封存部分的情况下安全提取开发域，立即停止并请求独立导出。
