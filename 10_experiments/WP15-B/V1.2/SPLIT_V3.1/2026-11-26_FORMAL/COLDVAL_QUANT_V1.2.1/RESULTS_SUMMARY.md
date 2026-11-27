# WP15-B V1.2.1 Cold-Val 定量诊断

输入 Commit 为 e818c268354ec5d71f2736f40a4bb24afc1ed9ac。仅分析 C/Cold-Val 五类白名单成员，2022-12-13—17，E0–E4 × Seed42/3407。功率单位未认证，称原始功率数值单位。归一化误差使用本次 Cold-Val 每目标真值总体标准差，标为 Cold-Val-scale，与正式 Train-only 选模指标区分。

## E0 实测

| seed | target | scope | metric | value |
|---|---|---|---|---|
| 42 | Wind | pooled | rmse | 178.205 |
| 42 | Wind | pooled | r2 | 0.876257 |
| 42 | Wind | macro_daily | r2 | 0.497224 |
| 42 | Wind | ramp_pooled | ramp_pearson | 0.307683 |
| 42 | Wind | ramp_pooled | ramp_abs_ratio | 0.573715 |
| 42 | PV | pooled | rmse | 58.4787 |
| 42 | PV | pooled | r2 | 0.921421 |
| 42 | PV | macro_daily | r2 | 0.899809 |
| 42 | PV | ramp_pooled | ramp_pearson | 0.770082 |
| 42 | PV | ramp_pooled | ramp_abs_ratio | 0.952228 |
| 42 | Load | pooled | rmse | 102.867 |
| 42 | Load | pooled | r2 | 0.705141 |
| 42 | Load | macro_daily | r2 | 0.389768 |
| 42 | Load | ramp_pooled | ramp_pearson | 0.149491 |
| 42 | Load | ramp_pooled | ramp_abs_ratio | 0.313723 |
| 3407 | Wind | pooled | rmse | 213.109 |
| 3407 | Wind | pooled | r2 | 0.823037 |
| 3407 | Wind | macro_daily | r2 | -0.789423 |
| 3407 | Wind | ramp_pooled | ramp_pearson | 0.281591 |
| 3407 | Wind | ramp_pooled | ramp_abs_ratio | 0.729176 |
| 3407 | PV | pooled | rmse | 67.3509 |
| 3407 | PV | pooled | r2 | 0.895769 |
| 3407 | PV | macro_daily | r2 | 0.853982 |
| 3407 | PV | ramp_pooled | ramp_pearson | 0.761647 |
| 3407 | PV | ramp_pooled | ramp_abs_ratio | 0.979932 |
| 3407 | Load | pooled | rmse | 97.8755 |
| 3407 | Load | pooled | r2 | 0.733062 |
| 3407 | Load | macro_daily | r2 | 0.376053 |
| 3407 | Load | ramp_pooled | ramp_pearson | 0.144873 |
| 3407 | Load | ramp_pooled | ramp_abs_ratio | 0.261333 |

Wind 的 pooled R² 为0.8763/0.8230，macro-daily R²为0.4972/-0.7894。跨日水平差异可显著抬高拼接R²，必须同时报告逐日结果。Load的Ramp相关仅0.1495/0.1449，平均绝对Ramp幅值比0.3137/0.2613，支持局部动态不足。PV pooled R²为0.9214/0.8958，还需结合白天/过渡/夜间细分。

这些是已有预测数组的复算事实。信息不足、损失偏向条件均值、共享表示干扰、解码限制仍为待验证假设，此诊断不能识别因果根源。

## 同Seed配对

百分比变化为候选相对同Seed E0，负值表示误差减少。全体逐日、逐目标和掩码细分见统一长表。

| arm | seed | target | scope | metric | value |
|---|---|---|---|---|---|
| E1 | 42 | Wind | pooled | rmse | 5.32046 |
| E1 | 42 | Wind | ramp_pooled | ramp_mae | 10.2469 |
| E1 | 42 | PV | pooled | rmse | -1.89084 |
| E1 | 42 | PV | ramp_pooled | ramp_mae | 6.76186 |
| E1 | 42 | Load | pooled | rmse | 1.63991 |
| E1 | 42 | Load | ramp_pooled | ramp_mae | 2.26746 |
| E1 | 3407 | Wind | pooled | rmse | -7.62107 |
| E1 | 3407 | Wind | ramp_pooled | ramp_mae | 3.25778 |
| E1 | 3407 | PV | pooled | rmse | 3.41464 |
| E1 | 3407 | PV | ramp_pooled | ramp_mae | -4.00631 |
| E1 | 3407 | Load | pooled | rmse | 7.64762 |
| E1 | 3407 | Load | ramp_pooled | ramp_mae | 1.23956 |
| E2 | 42 | Wind | pooled | rmse | 16.8709 |
| E2 | 42 | Wind | ramp_pooled | ramp_mae | -6.9228 |
| E2 | 42 | PV | pooled | rmse | -1.52738 |
| E2 | 42 | PV | ramp_pooled | ramp_mae | -11.3815 |
| E2 | 42 | Load | pooled | rmse | -21.4429 |
| E2 | 42 | Load | ramp_pooled | ramp_mae | -2.75225 |
| E2 | 3407 | Wind | pooled | rmse | -11.2399 |
| E2 | 3407 | Wind | ramp_pooled | ramp_mae | -15.9065 |
| E2 | 3407 | PV | pooled | rmse | 2.22594 |
| E2 | 3407 | PV | ramp_pooled | ramp_mae | 0.136428 |
| E2 | 3407 | Load | pooled | rmse | 9.79326 |
| E2 | 3407 | Load | ramp_pooled | ramp_mae | -0.654596 |
| E3 | 42 | Wind | pooled | rmse | -0.0879808 |
| E3 | 42 | Wind | ramp_pooled | ramp_mae | 0.0887322 |
| E3 | 42 | PV | pooled | rmse | -0.199144 |
| E3 | 42 | PV | ramp_pooled | ramp_mae | -0.416854 |
| E3 | 42 | Load | pooled | rmse | 0.544109 |
| E3 | 42 | Load | ramp_pooled | ramp_mae | 0.365305 |
| E3 | 3407 | Wind | pooled | rmse | 1.57021 |
| E3 | 3407 | Wind | ramp_pooled | ramp_mae | 0.683526 |
| E3 | 3407 | PV | pooled | rmse | -0.765746 |
| E3 | 3407 | PV | ramp_pooled | ramp_mae | -0.914976 |
| E3 | 3407 | Load | pooled | rmse | 0.308491 |
| E3 | 3407 | Load | ramp_pooled | ramp_mae | 0.00940549 |
| E4 | 42 | Wind | pooled | rmse | -0.885626 |
| E4 | 42 | Wind | ramp_pooled | ramp_mae | 0.112301 |
| E4 | 42 | PV | pooled | rmse | 1.47403 |
| E4 | 42 | PV | ramp_pooled | ramp_mae | 0.340075 |
| E4 | 42 | Load | pooled | rmse | -0.458035 |
| E4 | 42 | Load | ramp_pooled | ramp_mae | -0.0554487 |
| E4 | 3407 | Wind | pooled | rmse | -0.154303 |
| E4 | 3407 | Wind | ramp_pooled | ramp_mae | -0.11744 |
| E4 | 3407 | PV | pooled | rmse | 0.138504 |
| E4 | 3407 | PV | ramp_pooled | ramp_mae | -0.00991159 |
| E4 | 3407 | Load | pooled | rmse | 0.213443 |
| E4 | 3407 | Load | ramp_pooled | ramp_mae | -0.00865494 |

正式选择继续为E0 / NO_ENHANCEMENT，沿用既有七日Val十二项保护和双Seed Cold主排序。本轮只分析Cold-Val，未重选检查点或重新计算七日保护。新实验由研究者另行决定。

## 口径和局限

std使用ddof=0，接近零分母阈值1e-12记NA，macro按有效天均值并保留计数。逐日RMSE²=Bias²+CenteredRMSE²已校验。PV峰谷只用既有day掩码、并列极值取首点。transition为既有day/night之外点，未重算太阳位置。

Ramp仅每日日内95对，PV拆分day-day、night-night、night掩码异或边界。P90/P95仅使用本Cold-Val真值日内Ramp，共用阈值，超阈取>=，属于探索性诊断。五日是连续留出窗口，不能称五个独立事件。无Persistence对照、无显著性或泛化置信区间。五张300dpi组合图展示全部Seed和实验臂；振幅相位图颜色为std_ratio、数字为有符号峰值槽差。

## 资产

十个NPZ按原字节归档，白名单外仅检查NPY头元数据，不物化数组。三十个权重全部保留，V/C为独立选模及正式预测来源，LAST保存最终optimizer、模型及CPU/CUDA RNG恢复状态（冻结campaign_base.py:130）。本轮未反序列化权重。

196份PDF源SHA已核验，198条图件中的两条E1分支轨迹确未保存。既有10PDF+30PNG保持原路径。其余186PDF与10SVG可由已归档NPZ、既有指标/日志、render.py和plot_cold.py重绘，原件均保留。重绘等级为科研内容可复核，不承诺不同工具版本下字节相同。无唯一原件被清理，本轮无保留临时文件。

无新增Fit、推理或预测。Final Test SEALED。
