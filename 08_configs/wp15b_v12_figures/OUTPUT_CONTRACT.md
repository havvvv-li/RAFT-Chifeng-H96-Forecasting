# WP15-B V1.2 独立绘图接口｜SPLIT V3.1

绘图器只读取已落盘的十项完整回执、DEVELOPMENT_PREDICTIONS.npz、VALIDATION_METRICS.json、EPOCH_LOG.json。校验冻结发行 SHA、Fit ID、Seed、同 Seed E0 回执 SHA、各输出 SHA，以及 V/C 对应的最早最低 Epoch。只读取 12 月 13–19 日的冻结开发结果。输入载荷必须恰好包含 V/C 与 Val 7 日、Cold-Val 5 日、Val-Aux 2 日的日期、真值、昼夜掩码、Train SD、标准化预测、raw、PV 非负和夜间物理投影。三个域按已存日期切片核验；同 Seed E0 的真值、日期、尺度和掩码逐项核验。任一 Fit 缺失或结果身份冲突，本批保持 PENDING 并写 receipt。没有新推理路径。

|图组|范围与来源|
|---|---|
|forecast_dynamics|10 Fit × V/C × 7/5/2 三域 × 三个投影版本，共 180 个 PDF 记录。每个 PDF 包含 Wind/PV/Load 的全部目标日 H96，真值、同 Seed E0 及候选；连续多日曲线标日界；实测对预测散点与 1:1 线；Ramp 保持日内差分、不跨午夜，PV 白天与过渡分别标记；逐日及全域 MAE/RMSE/R²、Ramp、振幅、去均值与峰谷。缺失指标用 NA/断线，禁止拿全域 R² 替代逐日；单位未认证采用原始数值标度。|
|convergence|十项逐 Epoch loss、point、适用时 Ramp/振幅、V/C nMSE、LR 及最佳 V/C 标记，保留同 Seed E0。仅使用既有日志。|
|E1_level_dynamic_logs|两个 Seed 的现有水平与动态 Epoch 汇总，包括标准差、范数、塌缩与相关。缺字段标 PENDING；冻结产物没有独立分支轨迹，另列 PENDING_FIELD_NOT_SAVED。|
|mechanism|E1 去均值误差、E2 日内 Ramp（PV 白天）、E3 振幅比距 1、E4 raw nMSE 及静态权重。每域、每槽对同 Seed E0，列两 Seed 差及均值/样本 SD。另绘三目标两 Seed 的 MAE/RMSE/R²，各投影分开。E4 静态权重是协议示意，没有测量训练逐相位响应。|
|扩展物理口径|冻结产物不含 Train 高 Ramp 阈值定义，未新增阈值。PV 过渡用保存的日/夜掩码及夜间 mask 异或差分对。|

输出是独立新目录，文件名带 Fit、Seed、槽、域及投影，FIGURE_MANIFEST.csv 和 FIGURE_RECEIPT.json 与 PDF 同目录。真实图含混合观测与预测，输出目录必须位于 Git 工作区和冻结工程树之外；保留于本机，后续仅按获准范围迁移。图件独立于拟合事务。补图或失败均不触发训练。

## 调用

独立后处理只在存在已经合法完成的正式结果并获准读取时运行。本轮仅执行合成测试命令。PowerShell 示例中输出路径须是尚不存在的新本机目录。

```powershell
& 'D:/ProgramData/anaconda/envs/pytorch/python.exe' -B 'D:/codex code/RAFT-Chifeng-H96-Forecasting/07_src/wp15b_v12_figures/render.py' --output 'D:/codex code/RAFT_WP15B_V12_FIGURES_LOCAL'
```

合成回归入口是 09_tests/wp15b_v12_figures/test_synthetic.py。它构造十个 Fit 的 20 轮假回执，在临时目录测格式、日期、缺值、配对、字体、图例、身份及输出。提交的样图显示 SYNTHETIC，其数值不可用于科研结论。
