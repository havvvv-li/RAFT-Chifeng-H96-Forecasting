# WP15-B Cold-Val定量诊断指标规范 V1.0

适用任务：E0–E4 × Seed42/3407，C槽Cold-Val，2022-12-13至17，H96，15min，目标顺序Wind/PV/Load。

## 1. 输入与样本单位

每Fit使用C/Cold-Val/dates、day、night、truth、raw五个成员。truth/raw形状(5,96,3)，day/night形状(5,96)。逐日指标的样本单位是“目标日×目标”，不是独立寒潮事件。Cold-Val为一个连续五日窗口，禁止把五天解释成五个独立寒潮过程。

## 2. 整体误差

每Fit×Seed×Target×Day计算：
- Bias = mean(pred - truth)，保留符号；
- MAE = mean(abs(pred - truth))；
- RMSE = sqrt(mean((pred - truth)^2))；
- R² = 1 - SSE/SST；真实日内方差为0时NA；
- Pearson相关；任一方方差为0时NA；
- nMAE/nRMSE，以本次Cold-Val该目标真实值标准差为分母，标注Cold-Val-scale。

另计算五日拼接pooled指标和五日逐日指标macro mean。pooled R²与macro-daily R²必须分开报告，不能只以pooled指标代表逐日预测能力。单位未认证时称“原始功率数值单位”，不得擅自标MW。

## 3. 水平偏差—形状误差分解

令e=pred-truth，Bias=mean(e)，CenteredRMSE=sqrt(mean((e-Bias)^2))。逐Fit/Seed/Target/Day验证：
`RMSE² = Bias² + CenteredRMSE²`。
报告Bias、CenteredRMSE、RMSE。浮点误差容差写入合成测试。

## 4. 振幅

逐日计算：
- std_ratio = std(pred)/std(truth)；
- q90_q10_ratio = (Q90(pred)-Q10(pred))/(Q90(truth)-Q10(truth))；
- range_ratio = (max(pred)-min(pred))/(max(truth)-min(truth))。

分母接近零记NA。PV分别报告all/day/transition/night点掩码；Wind/Load报告all。

## 5. 峰谷相位

逐日计算argmax、argmin预测索引减真实索引，报告15min槽和分钟（槽差×15）。PV仅在day mask内寻找峰谷；Wind/Load全天。并列极值固定first-index规则；有效点不足记NA。仅描述性诊断，不用于选模。

## 6. Lead区间

H96分成8个固定12点区间：
- L01–12：00:00–02:45
- L13–24：03:00–05:45
- L25–36：06:00–08:45
- L37–48：09:00–11:45
- L49–60：12:00–14:45
- L61–72：15:00–17:45
- L73–84：18:00–20:45
- L85–96：21:00–23:45

在五日对应Lead位置上汇总MAE、RMSE、Bias、相关和nRMSE。不得导出逐Lead残差向量作为额外指标文件；逐点值本身由已授权ChatGPT复核CSV单独保存。

## 7. 日内Ramp

每个目标日内部只计算95个相邻15min差分，严禁跨午夜差分。Wind/Load报告全天；PV报告all、day-day、night-night、night/day边界相邻点对。计算Ramp MAE、RMSE、Pearson、符号一致率、mean absolute ramp ratio。

## 8. 高Ramp尾部捕获

对每个目标，仅使用Cold-Val五日真实日内Ramp绝对值计算共同P90和P95阈值，所有Fit/Seed共用。计算真实极端事件数、预测超阈值数、Precision、Recall、真实极端事件方向一致率和预测Ramp幅值比。必须声明这是Cold-Val相对阈值的探索性诊断，不是Train经验阈值，也不用于训练或选模。

## 9. 同Seed配对

E1–E4分别与同Seed E0比较。误差指标报告candidate−E0绝对差及相对百分比；相关指标报告绝对差；振幅比报告与1的距离变化。逐日差异和五日聚合差异分开。两Seed分别呈现，Seed均值仅描述，不作显著性推断。

## 10. 禁止的推断

不构造Persistence基线；不使用训练数据定义新Ramp阈值；不计算跨午夜Ramp；不把连续五天当五个独立事件；不作显著性检验或泛化置信区间；不据本次诊断改变E0正式选择；不读取Final Test。
