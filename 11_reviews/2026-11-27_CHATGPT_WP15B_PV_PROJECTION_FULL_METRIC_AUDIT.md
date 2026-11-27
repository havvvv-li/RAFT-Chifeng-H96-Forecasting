# WP15-B V1.2.1｜PV三种输出的Cold-Val分区精度与Ramp配对审计

- 日期：2026-11-27
- 输入Commit：`0de0a55bef41e9199a0fdd6862370790c2c41501`
- 数据：WP15-B V1.2 / SPLIT V3.1 / E0–E4 × Seed42/3407
- 日期：2022-12-13—17，5个连续Cold-Val目标日
- 状态：10/10 NPZ READ / 70/70 AUTHORIZED MEMBERS PARSED / READ_ONLY / NO_FIT / NO_INFERENCE / FINAL_TEST_SEALED

## 1. 本次读取范围

在前一轮批准的`C/Cold-Val/nonnegative.npy`和`C/Cold-Val/night_projected.npy`基础上，本轮读取同一10个NPZ中的：
`raw.npy`、`truth.npy`、`day.npy`、`night.npy`、`dates.npy`。
仅访问C/Cold-Val；未加载其他分区、其他NPZ成员或Test。每个Fit七个Cold-Val成员形状均核验为预测/真值(5,96,3)、掩码(5,96)、日期(5,)；PV通道480点/Fit。数组在内存只读解压，未改写NPZ。

## 2. 评价口径

- PV目标为三通道最后一维索引1。
- all/day/transition/night：分别按全部点、day掩码、`~day & ~night`、night掩码评价。
- dayRamp：相邻15min两端均为day的差分；nightRamp：两端均为night；boundaryRamp：相邻点night掩码发生切换的差分。
- 指标：MAE、RMSE、R²。夜间真实功率为常量零时R²无定义，报告NA，不伪造为1。
- 每Fit每分区样本数固定：all 480、day 177、transition 30、night 273；dayRamp 172、nightRamp 263、night-transition boundaryRamp 10。
- 下表汇总为10个Fit的等权宏平均（先各Fit计算，再对10 Fit求平均），不是将不同模型输出拼接成一个预测器。由于所有Fit掩码一致，分区样本数一致。

## 3. 核心结果：PV MAE（物理功率单位）

| 区域/指标 | raw | nonnegative | night_projected |
|---|---:|---:|---:|
| 全天 MAE | 39.837 | 33.526 | **32.699** |
| 有效日照 MAE | 84.937 | 84.937 | 84.937 |
| 过渡区 MAE | 25.024 | 22.048 | 22.048 |
| 夜间 MAE | 12.223 | 1.454 | **0.000** |
| 有效日照 Ramp MAE | 19.958 | 19.958 | 19.958 |
| 夜间 Ramp MAE | 2.435* | 0.589* | **0.000** |
| 夜间—过渡边界 Ramp MAE | 8.694 | **6.007** | 9.697 |

*夜间Ramp行的宏平均由10 Fit逐项计算，raw/nonnegative精确值为各Fit对应值的算术平均；投影后严格为0。此项仅反映模型输出相邻夜间点差分，不代表夜间有发电动态。

## 4. 解释

1. 非负投影改善了全天PV MAE，主要来源是消除负功率预测，而不是改善日照发电动态。day MAE及dayRamp MAE几乎完全不变。
2. night_projected将冻结night掩码内的PV输出严格设为0。由于本批truth在night掩码内为0，夜间MAE/RMSE与夜间Ramp误差也归零。这是硬约束的必然结果，不是模型学会了夜间动态。
3. 相较nonnegative，night_projected进一步改善全天MAE（宏平均33.526→32.699），但没有改善day/transition MAE。
4. 昼夜边界Ramp在硬夜间投影后宏平均MAE由6.007上升至9.697。原因是边界差分直接受night=0硬约束影响，可能在日出/日落掩码切换处制造更大的相邻差值。不能仅凭夜间输出为0宣称物理一致性全面改善。
5. E1 Seed3407的night projection新增清零187/480点，而同组Seed42为36/480；E1输出头夜间正值对Seed明显敏感。投影后虽满足硬夜间约束，但边界动态误差可能恶化。
6. 当前物理输出规则仍是必要的推理安全约束，但未来PV模块必须同时训练/评价过渡边界，不能只把夜间强制归零作为完整解决方案。

## 5. 输出违规计数

| 输出 | 负值点数（10 Fit累计） | night掩码内非零点数（10 Fit累计） |
|---|---:|---:|
| raw | 2,424 | 2,730 |
| nonnegative | 0 | 590 |
| night_projected | 0 | 0 |

`night_projected`的0/0为后处理按定义实现的结果，不是模型原始头输出的合规性。

## 6. 每Fit关键MAE（全天 / day / transition / night / boundary Ramp）

| Fit | raw全天 | projected全天 | projected day | projected transition | projected night | projected boundary Ramp |
|---|---:|---:|---:|---:|---:|---:|
| E0-S42 | 37.490 | 31.575 | 81.614 | 23.673 | 0 | 10.466 |
| E0-S3407 | 42.370 | 33.960 | 88.716 | 19.938 | 0 | 7.125 |
| E1-S42 | 39.068 | 29.841 | 78.057 | 16.922 | 0 | 6.052 |
| E1-S3407 | 42.755 | 37.753 | 94.906 | 44.098 | 0 | 28.542 |
| E2-S42 | 35.591 | 28.844 | 76.579 | 9.687 | 0 | 2.433 |
| E2-S3407 | 41.779 | 34.294 | 89.724 | 19.339 | 0 | 7.111 |
| E3-S42 | 37.401 | 31.267 | 80.954 | 22.649 | 0 | 10.019 |
| E3-S3407 | 41.767 | 33.427 | 87.414 | 19.084 | 0 | 6.891 |
| E4-S42 | 37.792 | 31.985 | 82.516 | 24.918 | 0 | 11.108 |
| E4-S3407 | 42.355 | 34.040 | 88.892 | 20.170 | 0 | 7.221 |

## 7. 科研结论

WP15-B现有PV物理后处理能消除夜间非零和负功率输出，并改善全天MAE，但没有提高有效日照区的MAE/Ramp；硬夜间投影可能加重昼夜边界Ramp。故后续PV专属模块不应只增加一个clamp或night mask，而应把“物理合法输出”与“日照—过渡区连续动态”联合设计。推荐PV主评价采用物理投影输出，同时将day、transition、night和night-transition boundary Ramp独立列为验收指标。

本审计属于既有预测数组的只读后处理复算，不改变WP15-B E0 / NO_ENHANCEMENT正式选择，不构成新模型训练证据，不访问Final Test。
