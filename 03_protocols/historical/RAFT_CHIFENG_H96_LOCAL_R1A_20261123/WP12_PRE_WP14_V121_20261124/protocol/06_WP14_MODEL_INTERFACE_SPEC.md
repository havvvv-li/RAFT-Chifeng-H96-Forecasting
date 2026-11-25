# WP14 Layer B：RAFT-Weather模型接口规范（工程准备，不训练）

## 1. 结构定位

WP14是原版RAFT之上的天气条件化适配方法，不再声称是原论文高保真复现。原版RAFT保留为冻结基准。WP14不提前加入WP15可靠性门控。

## 2. 输入与输出

### Query输入
- `P_hist`: [B,720,3]
- `W_hist`: [B,720,F]
- `W_future_oracle`: [B,96,F]，可配置关闭，明确Oracle标识
- `C_future`: [B,96,G]
- `Cold_state`: 连续数值描述，可配置关闭

### 检索候选
- `K_power`: [N,720,3]
- `K_weather`: [N,720,F]
- `V_power`: [N,96,3]
- `V_weather`: [N,96,F]
- `V_calendar`: [N,96,G]
- 候选身份与时间审计字段

### 输出
- `Y_hat`: [B,96,3]
- Wind/PV/Load独立预测头输出；
- 每个目标的Top-K候选ID、相似度分量、融合分数、权重；
- 检索Value加权参考；
- 全局/局部路径输出；
- 可复现配置和模型身份。

## 3. 推荐首版架构

1. Global context encoder：编码历史功率、历史天气、未来Oracle天气、日历。
2. Retrieval module：按Layer A冻结的视角组合进行检索；每个目标可有独立Top-K。
3. Joint Value reader：每个目标的Top-K候选仍读取完整96×3联合Value。
4. Target-specific heads：Wind/PV/Load三个独立轻量预测头，融合全局上下文与该目标检索到的联合Value。
5. WP15 reliability interface：只定义输入/输出接口，不在WP14训练；未来可接入支持度、熵、Neff、Value分歧并控制回退。

## 4. 训练策略接口

- Train监督Query stride=1；
- Train-only候选记忆库；
- WP11完整足迹重叠屏蔽；
- Train-only归一化；
- 检索排序可预计算，但必须记录检索配置、候选身份、相似度、Top-K和权重；
- 预测头学习如何利用检索Value；
- 不声称Top-K相似度权重由预测损失端到端学习；
- 目标专属头独立输出三个目标；
- 同一模型任务的所有输入和预测索引必须可审计。

## 5. 多尺度接口

保留两个互不混淆的维度：
- RAFT原版池化倍率{1,2,4}：同一历史长度内下采样，不改变覆盖时长；
- WP14过程窗口6h/24h/72h（24/96/288点），168h（672点）仅可选。

所有过程窗口右端对齐到同一Query/候选Key结束时刻。不得把两者混称。

## 6. 不训练要求

本轮仅实现模型、配置、Runner、评价器、检查点接口和合成测试。真实赤峰数据不得进入optimizer/backward。正式训练入口必须默认拒绝执行并打印NO-GO状态。

## 7. 不提前实现的内容

WP15内容不进入本轮模型训练：
- 目标专属可靠性门控；
- 低支持度拒绝；
- 动态降权；
- 全局预测回退训练；
- 门控样本外训练。

可以预留接口和schema，不得偷偷训练门控。

## V1.2.1 生效口径

同组使用单一目标版本。Layer A 的 Cold 仅在冻结后确认一次；未来正式模型选择为 Cold 主选、Ordinary 非劣化，见 V1.2.1_PROTOCOL_ERRATA.md。O/C 独立并交叉评价。正式拟合 NO-GO。
