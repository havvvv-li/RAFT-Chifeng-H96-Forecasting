# WP17-CPA V1.0｜机制证据与科研图件输出合同

## 一、所有实验共同证据
- E0正式预测和Checkpoint身份复核；D/D+S/W每个Fit的V/C Checkpoint、20 Epoch日志、逐点预测和SHA。
- 全部Cold-Val五天、Val-Aux两天、全部Wind/PV/Load、两个Seed；不得只展示最佳Seed。
- Cold-Val主指标按C槽raw normalized MSE；V槽和PV投影为补充。
- 12项七日Val保护逐Seed逐项报告。
- 同一日期、真值、Train SD、mask和时间轴配对。
- Persistence两个合法描述性基线。
- Train-only严重度分层和样本支持数。

## 二、研究内容一：过程表征证据
1. 绝对温度T、I、C24、C48、R24、R72、D、U全过程曲线。
2. 冲击/累积/持续/恢复之间的共存关系、状态转折与连续性。
3. Z[B,96,12]逐目标共享状态轨迹；线性Probe与状态分层。
4. Z置零/时间置乱的推理敏感性，区分Query和FiLM路径；不得解释为因果效应。
5. 证明状态输入确实来自历史＋Oracle天气，不含未来功率或事后标签。

## 三、研究内容二：连续严重度学习证据
1. Train-only正值P90尺度、Ssev与归一化权重分布。
2. 权重均值、分位数、最大值、ESS、ESS/N。
3. 32209×96训练槽的出现次数归一化核验；三个目标共享权重。
4. 按连续日期段、ECF阳性/阴性/未知覆盖、严重度层统计训练损失贡献。
5. W vs E0逐Seed、逐日、逐目标、Cold主指标和动态指标对照。

## 四、研究内容三：动态协同证据
D：
- 三尺度token数量、位置、partial patch mask和历史覆盖；
- 96个未来Query对233历史Tokens的注意力热图；
- 注意力熵、尺度贡献、历史滞后分布；
- Cross-Attention上下文进入预测隐藏特征的幅度与梯度。

D+S：
- 与D相同的历史Tokens/Query注意力证据；
- Z如何改变Query和注意力选择；
- Wind/PV/Load各自gamma/beta时间曲线、分布、非零程度；
- 三个目标状态调制的差异；
- Query路径、FiLM路径的独立只读敏感性；
- D+S vs D同Seed预测和动态指标变化。

## 五、预测效果图
- Wind：逐日H96、5日连续趋势、Ramp方向/幅值、峰值时差。
- PV：day/night/transition分段、night-transition boundary Ramp、raw/nonnegative/night_projected分开。
- Load：逐日H96、Ramp、高Ramp尾部、峰谷及日内幅值。
- 汇总：E0/D/D+S/W双Seed配对、每日误差热图、严重度分层误差。
- 收敛：每个新增Fit 20 Epoch Train loss、Val/C槽指标和LR。

## 六、图件纪律
所有正式图必须来自真实授权开发预测；合成图标记SYNTHETIC。完整证据覆盖所有日期/目标/Seed，论文展示图可精选但不只挑最佳结果。图件配套脚本、来源结果、split、checkpoint、日期、指标定义和FIGURE_MANIFEST。Final Test无图、无载荷访问。
