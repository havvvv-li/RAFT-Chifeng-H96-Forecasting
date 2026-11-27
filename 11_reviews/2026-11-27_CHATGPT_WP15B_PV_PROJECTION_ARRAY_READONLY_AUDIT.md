# WP15-B V1.2.1｜PV物理投影数组只读读取审计

日期：2026-11-27
仓库：`havvvv-li/RAFT-Chifeng-H96-Forecasting`
输入Commit：`1ba2f0c7d9b72a1fd56564b82968779ddf9e474e`
状态：READ_ONLY_ARRAY_ACCESS_COMPLETE / NO_OTHER_NPZ_MEMBERS_READ / NO_MODEL_EXECUTION

## 1. 授权范围

本轮仅按研究者明确批准的范围，从现有10个WP15-B V1.2正式预测NPZ中读取：
- `C/Cold-Val/nonnegative.npy`
- `C/Cold-Val/night_projected.npy`

没有读取同一NPZ内的raw、truth、day、night、dates、train_sd或其他成员；没有模型前向、训练、推理、重新预测、数据写入或Final Test访问。

## 2. 归档核验与读取方法

正式资产目录：
`10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/COLDVAL_QUANT_V1.2.1/assets/`

10个NPZ均已存在于输入Commit对应的GitHub main。原始`NPZ_MEMBER_MANIFEST.csv`中，10个Fit对应的两个指定成员共20行，形状均为(5,96,3)，dtype均为float64，原始`content_read`标记均为False。

本轮通过已连接GitHub读取NPZ二进制Base64内容，在只读内存中解析ZIP目录，并仅解压上述两个指定NPY成员。10/10 NPZ成功解析，20/20数组形状核验通过。未改变原NPZ、原始成员清单或原始SHA256清单。

Cold-Val对应2022-12-13至2022-12-17，共5×96×3；PV为第三维通道索引1。每Fit的PV点数为480。

## 3. 结果

### 3.1 各Fit的夜间投影变更数量

`night_projected`相对`nonnegative`的差异，按PV通道统计。变更定义为同一位置的nonnegative值大于0，且night_projected值变为0（容差1e-12）。

| Arm | Seed | 非负输出零值数 | 夜间投影后零值数 | 被投影清零的PV点 | 480点占比 |
|---|---:|---:|---:|---:|---:|
| E0 | 42 | 214 | 282 | 68 | 14.17% |
| E0 | 3407 | 253 | 279 | 26 | 5.42% |
| E1 | 42 | 250 | 286 | 36 | 7.50% |
| E1 | 3407 | 86 | 273 | 187 | 38.96% |
| E2 | 42 | 265 | 291 | 26 | 5.42% |
| E2 | 3407 | 227 | 281 | 54 | 11.25% |
| E3 | 42 | 216 | 282 | 66 | 13.75% |
| E3 | 3407 | 250 | 278 | 28 | 5.83% |
| E4 | 42 | 211 | 283 | 72 | 15.00% |
| E4 | 3407 | 252 | 279 | 27 | 5.63% |

10 Fit合计：
- PV预测位置：4,800；
- nonnegative到night_projected新增清零：590；
- 比例：12.2917%；
- 10个nonnegative数组均无负值；
- 10个night_projected数组均无负值。

此处590是10个模型输出中的位置总数，不是590个不同的真实时间点，也不是预测误差改善率。

### 3.2 按Cold-Val日期的新增清零点数

日期顺序为2022-12-13、12-14、12-15、12-16、12-17。

| Arm/Seed | 12-13 | 12-14 | 12-15 | 12-16 | 12-17 |
|---|---:|---:|---:|---:|---:|
| E0/42 | 31 | 8 | 26 | 2 | 1 |
| E0/3407 | 10 | 12 | 0 | 2 | 2 |
| E1/42 | 13 | 1 | 0 | 5 | 17 |
| E1/3407 | 38 | 50 | 12 | 55 | 32 |
| E2/42 | 10 | 10 | 0 | 2 | 4 |
| E2/3407 | 33 | 11 | 9 | 0 | 1 |
| E3/42 | 31 | 7 | 26 | 2 | 0 |
| E3/3407 | 11 | 12 | 0 | 3 | 2 |
| E4/42 | 32 | 8 | 28 | 3 | 1 |
| E4/3407 | 12 | 11 | 0 | 2 | 2 |

### 3.3 初步科研解释

1. 物理输出投影确实改变了模型预测。不能只用raw或nonnegative预测解释最终PV输出。
2. Seed差异明显，尤其E1：Seed42有36点被投影清零，而Seed3407有187点。不能把这一差异解释为精度差异，但它表明E1输出端对Seed更敏感。
3. 各模型被投影清零的数量从26到187不等。投影影响具有模型和Seed依赖性。
4. nonnegative和night_projected两种输出的负值计数均为0，符合其定义；但由于本轮未读取night掩码，不能独立验证每个被清零位置的时间掩码身份。
5. 不能仅凭清零数量多少评价模型好坏。更多被清零可能代表raw头夜间违规更多；更少被清零也不意味着日照预测更准确。

## 4. 本轮未能回答的问题

由于授权范围仅包含nonnegative和night_projected两个数组，本轮没有读取：
- `C/Cold-Val/raw.npy`
- `C/Cold-Val/truth.npy`
- `C/Cold-Val/day.npy`
- `C/Cold-Val/night.npy`
- `C/Cold-Val/dates.npy`

因此本轮尚未计算：
- raw/nonnegative/night_projected三者相对真实PV的MAE、RMSE、R²；
- 有效日照、夜间、昼夜过渡分区误差；
- 日照区Ramp及夜间—过渡边界Ramp；
- 物理投影是否改善或损害有效发电时段的预测精度；
- 投影后E0–E4的PV准确性排序。

这些指标需要另行明确授权读取对应成员后才能计算，不得以当前590个清零点代替精度评价。

## 5. 下一步建议

建议研究者另行批准仅限10个NPZ的`C/Cold-Val`成员：
- `raw.npy`
- `truth.npy`
- `day.npy`
- `night.npy`
- `dates.npy`

随后即可在不重新推理的情况下，完成raw、nonnegative、night_projected三种输出的配对误差复算及日照/夜间/过渡区Ramp分析。仍不读取其他域，不训练，不访问Final Test。

## 6. 研究边界

本轮仅为只读NPZ成员访问和派生统计。无新Fit、无前向推理、无模型/数据变更、无Final Test访问。原始NPZ、NPZ_MEMBER_MANIFEST.csv和SHA256_MANIFEST.txt保持不变。

**状态：10/10 NPZ READ / 20/20 AUTHORIZED MEMBERS PARSED / 590 PV POINTS PROJECTED TO ZERO / ACCURACY AUDIT PENDING ADDITIONAL READ AUTHORIZATION / FINAL TEST SEALED。**
