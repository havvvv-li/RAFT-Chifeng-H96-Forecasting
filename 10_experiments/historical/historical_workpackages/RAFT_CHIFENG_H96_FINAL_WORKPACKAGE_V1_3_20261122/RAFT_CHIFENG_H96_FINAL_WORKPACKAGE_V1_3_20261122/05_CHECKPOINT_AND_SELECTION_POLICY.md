# R1/R2配置选择与双Checkpoint政策

## 1. 为什么不能只保存一个最佳模型

本研究同时关注一般工况预测能力和极端低温工况预测能力。Ordinary Val与Cold-Val可能对应不同的最佳训练Epoch。只保存普通验证最优模型，可能丢失寒潮工况下值得分析的模型状态；只保存寒潮验证最优模型，又会让一个连续低温事件承担过多模型选择责任。

因此每个训练配置、每个seed并行保存Checkpoint-O和Checkpoint-C。

## 2. 配置选择与Checkpoint选择分开

### 配置选择
- 历史长度L：按R1-A三个seed的Ordinary Val MSE均值选择，每个模式独立选择。
- Top-m：在该模式自己的参考L上比较1、5、10、20，按三个seed的Ordinary Val MSE均值选择。
- 不使用Cold-Val选择L或m。
- 不根据Cold-Val反复调整模型架构、输入、训练预算或特征。

### Checkpoint-O
- 每个Epoch在Ordinary Val计算MSE；
- 保存Ordinary Val MSE最低的Epoch；
- Ordinary Val控制Early Stopping（若实际触发）和学习率调度所需的验证信号，具体按核验后的官方训练逻辑执行。

### Checkpoint-C
- 在获准进入正式训练阶段后，每个Epoch计算Cold-Val MSE并记录；
- 保存Cold-Val MSE最低的Epoch；
- 不控制Early Stopping；
- 不控制学习率调度；
- 不控制L、m、架构或其他超参数选择；
- 不覆盖Checkpoint-O。

当前工程准备阶段不得对真实Cold-Val运行预测；只能用合成数据测试Checkpoint-C代码路径。

## 3. Checkpoint-C成绩的解释

Checkpoint-C是按Cold-Val选择出来的模型状态，因此它在同一Cold-Val上的分数具有选择偏差。报告中必须：
- 明确标注`Cold-Val-selected checkpoint`；
- 同时报告Checkpoint-O在Cold-Val上的结果；
- 同时报告Checkpoint-C在Ordinary Val上的结果；
- 不将Checkpoint-C的Cold-Val分数称为独立测试成绩；
- 不把三天称为三个独立寒潮事件。

## 4. Multi的MSE

Multi的Checkpoint-O/C选择损失必须与训练时的通道归一化及Loss聚合方式一致。归一化器只允许Train-fit。另行报告风电、光伏、负荷逐目标指标，不能只报告一个联合MSE。

## 5. Top-m训练公平性

WP1必须核实m是否影响训练期前向传播。若影响，则m=1/5/10/20必须分别训练。不得只在推理阶段切换m后，把同一权重的四种输出称为四个独立训练模型。m=20可复用R1-A所选L对应的模型结果。
