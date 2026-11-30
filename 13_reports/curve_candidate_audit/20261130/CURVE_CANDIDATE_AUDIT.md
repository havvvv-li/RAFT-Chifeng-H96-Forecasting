# RAFT H96曲线候选筛选（V1.0.1轻量）

输入d4efc519f1c066b5bf9171ba65dd2729eb410895；状态CANDIDATES_READY / WAITING_FOR_RESEARCHER_SELECTION。

## 结论与两组候选
WP15-A已有合格逐点最终预测，无需检查WP10/WP15-B/WP17。只核验Seed0、C槽、Cold-Val的PV，日期11-28和11-30；未穷举日期或Seed。优先从既有MODEL_PAIRED_PER_SEED的Seed0 Cold-Val PV C汇总发现可用对照（B0/B1/B2 RMSE分别103.6407/88.1408/87.3575），随后只复核这两日。两张预览均为真实值+B0无检索+B2检索的三线图；B1只作已检查替代项记录在表及逐点导出中。

|候选|日期|B0 MAE→B2 MAE|B0 RMSE→B2 RMSE|视觉价值与限制|
|---|---|---|---|---|
|1|2022-11-28|51.6477→45.2892|87.6529→64.6241|B2减轻中午过预测，但两模型仍过高且B2清晨负值更明显；未恢复真实局部波动|
|2|2022-11-30|91.3030→67.2631|115.6511→96.2495|B2缓解午间峰值低估，夜间更接近零；仍低估真实峰值，晚段偏高，形状并非全面改善|

B1已核验的两日指标也保留：11-28 MAE52.3362（比B0略差）、RMSE74.9181；11-30 MAE82.9526、RMSE98.3375。选B2预览因这两日MAE/RMSE均低于B1，并非宣称总体胜出。

## 配对与来源
来源为本机现存WP15-A DEVELOPMENT_FIGURE_SOURCE.npz，SHA与原SHA256_MANIFEST条目一致，具体SHA/读取成员见AUDIT_RECEIPT.json。只加载Cold-Val/dates、truth和B0/B1/B2-s0/C成员，shape=(3,96,3)，仅绘制两日PV96点。SELECTED_CURVES.csv保留192条所选时刻的共同真值、B0/B1/B2和时间轴，足够直接复画，无需补跑模型或依赖整套NPZ。

WP15-A归档源码wp15_diagnose.py记录：图源stash来自冻结模型最终predict输出；其调用的WP14 V1.1.2 runner.predict以预测*Train_SD+Train_mean反标准化，保存raw最终物理预测，不是纯Value/中间分支。本轮只阅读该源码证明语义，没有调用。目标日00:00–23:45，15分钟，起报前日23:45，北京时间。绝对物理功率单位在本轮未另认证，所以图标原始功率尺度，不擅自标MW。保留原始负值，不做PV裁剪或平滑。

B0为无检索，B1/B2含检索，依据已归档WP14_IMPLEMENTATION_REPLAY_AUDIT.md。是同Seed不同训练实验臂及各自C槽，不是同Checkpoint检索开关干预：B0 C=epoch18，B1/B2 C=epoch6，见原CHECKPOINT_SELECTED_EPOCHS.csv。共同truth和同一NPZ的date/目标轴确保配对；不跨实验拼接、不冒充严格检索因果消融。

## 整体背景与停止点
既有FORECAST_SEED_SUMMARY.csv的三Seed Cold-Val PV C均值：B0 RMSE89.4299，B1 93.2151，B2 91.5099；B0 MAE71.9286，B1 74.0488，B2 70.1782。故本轮Seed0局部正例不能称跨Seed整体稳定增益。没有将此旧三日域与WP15-B V3.1或WP17混合。

交付仅此报告、紧凑候选表、两图、192行选中曲线导出、最小绘图脚本与短Receipt；无通用框架、无合成测试、无全面资产清单。图为180dpi候选预览，非最终论文图。已视觉核对时间轴、三线图例和负值保留；无曲线插值或模型计算。

Fit/training/forward/inference/new prediction/retrieval recomputation/Top-K search/reorder/Final Test access均0；Final Test SEALED。既有OWNER.json未改动。到此停止，等待研究者与ChatGPT选择最终案例，不制作最终六图/七图。
