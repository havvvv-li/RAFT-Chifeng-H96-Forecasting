# Codex任务书：WP15-B-PREP V1.1

**任务性质：** 工程准备、只读Dry-run、合成验收、资源预算  
**正式拟合：** 禁止  
**Final Test：** SEALED  
**工作区：** 在当前RAFT工程窗口和既有工作区继续，不新建研究分支。

## 0. 必读资产
完整读取并登记：
1. WP14-FIT V1.1.2完整工程审计资产；
2. WP15-A完整/轻量诊断资产；
3. WP14 B0源码、配置、Checkpoint、预测轨迹和SHA256；
4. Phys-v1.1-PVnonneg派生审计；
5. WP11 stride=1训练窗口索引及23:45相位子集审计；
6. 此前固定相位/相位对齐/相位采样实验的原始协议、脚本、日志和指标。

不得仅凭摘要推断源码。资产缺失时列出准确路径，不得猜测或替代。

## 1. 执行边界
严格遵循`01_WP15_B_RESEARCH_PROTOCOL_V1.1.md`。
- E0复用既有B0，不重训。
- E1—E4各3个Seed，共12项候选Fit。
- 不增加其他实验。
- 不使用RAFT检索、Key-Value库或缓存。
- 不访问Final Test。
- 不执行真实数据Backward或Optimizer.step。
- 不运行最终PowerShell启动命令。

## 2. P0：B0基线身份核验
核对源码commit/文件哈希、Phys-v1.1-PVnonneg、Train/Ordinary/Cold划分、Train-only scaler、L720/H96窗口、B0三个Seed、O/C Checkpoint、预测轨迹、指标和SHA256。确认可直接复用。身份不一致立即停止，不得重训替代。

## 3. P1：此前相位证据复核
定位此前固定23:45/相位对齐实验，报告：
- 方案定义及相位索引；
- 训练Query总数与固定相位Query数量；
- 采样或损失权重实现；
- Wind/PV/Load指标及Ordinary/Cold结果（如有）；
- 原始日志、脚本路径；
- 证据支持和不能支持的结论。

WP11已知L720 stride=1为24,433个Train监督窗口，23:45相位子集为255个，必须核对资产是否一致。不得将硬筛选与E4软加权混为一谈。若相位定义不一致，停止报告。

## 4. P2：E1水平—动态预测头
仅修改B0预测头，复用四类输入编码路径。每个目标独立：
- Level head输出12个低频控制点，插值为96点；
- Dynamic head输出96点修正；
- Dynamic输出按每个样本/目标逐日零均值中心化；
- Dynamic最后一层零初始化；
- 最终`Y_hat=Y_level+Y_dynamic`；
- 不共享Wind/PV/Load最终头参数。

验收：初始化Dynamic输出为零；初始化预测等于Level输出；Dynamic时间均值为零（容差明确）；三目标梯度隔离；输出96点；参数量不超过B0的125%；记录两分支均值、标准差、范数、相关性及塌缩诊断。超出参数预算或出现功能不分离，停止报告。

## 5. P3：E2 Ramp loss
`L=L_point+0.1*L_ramp`。
- Train-only标准化；
- 三目标等权；
- PV仅排除相邻两点均为冻结夜间掩码的差分对；
- 日出/日落过渡差分保留；
- 分别记录point/ramp loss；
- 不加入Amplitude loss。

## 6. P4：E3 Amplitude loss
`L=L_point+0.1*L_amp`。
- 振幅定义为每个预测日标准差；
- Wind/Load完整96点；
- PV冻结有效白天点；
- Train-only尺度；
- 不加入Ramp loss。

## 7. P5：E4软相位损失加权
所有合法stride=1窗口保留；禁止硬筛选、固定相位配额或删减其他相位。

`d=min(abs(phi-95),96-abs(phi-95))`
`w=1+0.25*exp(-d^2/(2*2^2))`

phi为历史窗口最后一个观测时刻的15分钟日内相位，23:45对应95。归一化权重均值为1，用于逐样本loss加权；总更新预算与B0相同。

测试96个相位全部保留、目标相位权重最高、相邻相位连续衰减、平均权重为1。不得改变窗口定义或偷偷转成硬相位采样。

## 8. P6：Runner、Checkpoint、恢复
Fit ID：
- `WP15B-E1-S0/S1/S2`
- `WP15B-E2-S0/S1/S2`
- `WP15B-E3-S0/S1/S2`
- `WP15B-E4-S0/S1/S2`

E0复用已有B0，不新增Fit ID。

Checkpoint-C：Cold-Val normalized MSE最低Epoch。Checkpoint-O：Ordinary Val normalized MSE最低Epoch。二者独立保存、恢复、交叉评价。normalized MSE沿用V1.1.1定义和同分规则。

候选选择：先执行WP14 V1.1.2原Ordinary 1.05非劣化门槛（包括PV有效白天RMSE和白天Ramp MAE）；通过的组按Cold-Val normalized MSE（三Seed汇总）主排序。不得修改原门槛定义。

测试原子保存、RNG恢复、重复启动、已完成任务跳过、异常中断、双进程锁和哈希核验。

## 9. P7：PV物理输出
使用Phys-v1.1-PVnonneg和冻结夜间掩码。保存raw、反标准化、非负投影、夜间掩码投影。验证夜间输出全零、其他时段非负、所有正向过渡功率保留。不得增加太阳高度角代理掩码。

## 10. P8：低温优先评价
Cold-Val作为有限低温开发选择域，三天按一个连续过程；Ordinary Val作为保护域。报告Cold三天逐日和整体指标，三个目标各自MAE/RMSE/R²/normalized MSE、去均值相关、幅度比、Ramp指标；PV全天/有效白天/过渡区；Ordinary 68天逐日结果。

Final Test完全不访问。Cold-Test定义为模型全部冻结后，按冻结ECF-B2标签从Final Test做的一次性低温分层评价；不得用于训练、调参、早停或选择。准备阶段不得打开Final Test目标数据或预测。若独立低温事件支持不足，报告局限，不把连续日期数当作独立事件数。

## 11. P9：测试与资源
合成数据允许forward/backward/optimizer/resume测试。真实开发数据只读Dry-run允许读取、预处理、索引、前向和评价接口；禁止真实数据Backward及Optimizer.step。

RTX 3050完成满尺寸合成训练烟测，测E1—E4每步时间、显存峰值、Checkpoint I/O、验证代理、总预算和保守预算。不构建RAFT缓存，不重复测量无关WP14资源。

## 12. P10：交付
交付完整审计ZIP、协议、任务书、E0—E4矩阵、12项Fit注册表、源码/配置/依赖SHA256、P0—P9完成矩阵、相位证据报告、E1分支审计、Ramp/Amplitude/phase测试、PV物理输出测试、O/C选择恢复测试、真实只读Dry-run证明、Final Test未访问证明、真实Backward=0和Optimizer.step=0证明、RTX 3050资源预算及唯一正式运行PowerShell命令。

最终状态：
`WP15-B-PREP COMPLETE / 12 FITS FROZEN / COLD-PRIORITY SELECTION FROZEN / REAL DATA UPDATES 0 / FINAL TEST SEALED / FORMAL FITTING NOT AUTHORIZED`

不得执行正式运行命令。准备完成后等待研究者审阅，不增加重复签发流程。
