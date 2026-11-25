# 历史功率—未来Oracle天气条件化检索与多源时序上下文编码的目标专属多尺度RAFT预测框架

# RAFT赤峰H96：WP14-FIT科研与运行协议 V1.1

**版本：V1.1**  
**继承：WP14-FIT V1.0 + WP12-PRE/WP14 V1.2.1**  
**状态：工程修订准备；正式拟合仍 NO-GO；Final Test SEALED**

## 1. 不变的研究设计

以下内容全部继承 V1.0，不得擅自更改：

- 赤峰2022年15分钟风电、光伏、负荷数据；
- H96日前整日直接预测；
- L720历史功率与历史天气；
- Train stride=1，24,433个监督窗口；
- Train-only Key-Value候选库与WP11完整足迹重叠屏蔽；
- Train-only归一化；
- 三组 B0/B1/B2；
- 三个固定种子 0/1/2；
- 共9项正式拟合；
- Batch=32，Epoch=20，AdamW，LR=3e-4，最低LR=3e-5，weight decay=1e-4，gradient clip=1.0，epochwise cosine；
- P=1/2/4三个检索尺度，K=20，temperature=0.1，Offset保留；
- Oracle未来天气；
- Cold主选、Ordinary非劣化；
- ECF-B2主要事后分层，GB辅助事后分层；
- 不重新划分数据，不重新识别寒潮；
- 不开展WP15可靠性门控、低温状态门控或Final Test评价。

## 2. V1.1唯一模型结构修订：目标专属多尺度融合

### 2.1 当前V1.0结构问题
当前每个尺度有独立投影矩阵，但同一尺度投影矩阵在Wind/PV/Load三个检索目标轴上共享；三个尺度投影结果在进入目标专属解码器之前直接相加。因此三个目标不能分别学习自己的尺度组合。

### 2.2 V1.1修订
保留：
- P=1、2、4完整检索；
- 各尺度独立 Query/Key/Value池化；
- Pearson相似度；
- Top-K；
- temperature Softmax；
- 完整联合 H96×3 Value；
- 每尺度独立线性投影；
- Offset处理与恢复；
- 目标专属预测解码器和预测头。

仅在多尺度投影结果求和前增加每个检索目标专属的3个可学习尺度Logits，共9个标量参数。

令代码中的尺度顺序为 `[P4, P2, P1]`（如实现顺序不同，必须显式按尺度名映射，不能错位）：

\[
\alpha_{t,p}=3\cdot \operatorname{softmax}(z_{t,:})_p,\quad z_{t,p}=0\text{ 初始化}
\]

\[
R_{b,t,c,h}=\sum_{p\in\{4,2,1\}}\alpha_{t,p}
\operatorname{Proj}_{p}(V^{(p)}_{b,t,c,:})_h
\]

其中：
- \(t\)：当前检索查询目标 Wind/PV/Load；
- \(c\)：被检索的联合Value通道 Wind/PV/Load；
- \(p\)：检索尺度；
- \(h\)：96个预测时刻。

采用 `3 × softmax` 而不是普通 softmax，是为了在零初始化时每个尺度权重均为1，V1.1初始前向与V1.0原版“3个投影结果直接求和”完全一致，不改变初始总尺度幅度。

### 2.3 严格实现边界
- 每个尺度仍只有一个独立投影矩阵；不把投影矩阵复制成目标专属矩阵。
- 新增的9个尺度权重按检索目标t独立学习。
- 对某个检索目标t，其尺度权重同时作用于该目标检索得到的三个Value通道，保留完整跨目标联合Value。
- B1与B2使用完全相同的尺度融合模块。
- B1仍是共享Power-only排名；B2仍是Wind/PV D4、Load D0。
- B0仍不使用检索，零检索参考保持不变。
- 不增加动态门控、Cross-Attention、检索拒绝、可靠性回退、WP15机制。
- 不根据Cold-Val人工设置或调整尺度权重。
- 尺度权重必须由预测训练损失端到端反向传播学习。

### 2.4 必须报告
每个Seed、每个O/C Checkpoint分别输出：
- Wind/PV/Load 的 P4/P2/P1 权重；
- 权重和（应为3）；
- 权重是否有限、是否出现NaN；
- 每个目标权重梯度；
- 参数量变化；
- B1/B2尺度权重是否独立；
- 初始V1.1输出与V1.0原始求和输出的数值等价误差。

不得仅凭权重大小宣称某尺度有因果贡献；仍需结合B1/B2和后续受控消融解释。

## 3. B0/B1/B2研究范围冻结

### B0：Global Context-only
共同预测输入：历史功率720×3、历史天气720×8、未来Oracle天气96×8、未来日历96×13。无检索。

### B1：Global Context + RAFT Power-only Multi-scale Retrieval
共同预测输入不变。使用共享三通道Power-only Key；P=1/2/4独立检索，完整联合Value。V1.1增加目标专属尺度融合权重。

### B2：Global Context + Weather-conditioned Target-specific Retrieval
共同预测输入不变：
- Wind：目标专属Power相似度 + 未来Oracle天气匹配（D4）；
- PV：目标专属Power相似度 + 未来Oracle天气匹配（D4）；
- Load：复用D0共享Power-only排名。
各尺度分别检索并形成完整联合Value。V1.1增加与B1相同的目标专属尺度融合权重。

历史天气和日历在当前三组中是共同预测上下文，不是检索排序视角。低温过程状态不进入当前模型。不要把当前B2描述为历史天气Key+未来天气+日历+低温状态的全多视角检索。

## 4. PV目标版本：独立派生 Phys-v1.1-PVday0

### 4.1 派生规则
从已冻结 Phys-v1 派生，不覆盖 Phys-v1，也不直接采用现有 Phys-v2 provisional：
1. 完整继承Phys-v1的原始时间轴、Wind、Load和既有夜间掩码；
2. 仅对中央城市代理太阳高度角 >0° 且 Phys-v1 PV<0 的点，将PV置为0；
3. 其他PV点原样保留；
4. 保存原始PV、派生PV、逐点差异、太阳高度角、处理代码和SHA256；
5. 命名为 `Phys-v1.1-PVday0`，并明确其父版本为Phys-v1。

现有审计预期白天负值为9点，均在Ordinary Val；Train和Cold-Val预期无变化。Codex必须逐点验证，不得硬编码此预期。

**注意：** Phys-v1仍有部分处于中央代理太阳高度角≤0°、但未被原Phys-v1夜间guard归零的过渡时段负值。此派生版本不改变这些过渡时段，也不改变Phys-v1夜间guard。若要采用“所有太阳高度角≤0°均归零”的规则，那是现有Phys-v2所代表的另一种夜间边界政策，不属于本次V1.1。

### 4.2 物理语义声明
数据方尚未确认PV通道是否为净计量、厂用电是否计入及符号约定。白天负值归零应表述为本研究的非负发电目标定义/敏感性处理，不得写成已证明原始数据错误。

### 4.3 版本切换门槛
只有同时满足以下条件，才将 Phys-v1.1-PVday0 作为9项拟合的目标版本：
- 时间轴完全一致；
- Wind/Load逐点完全一致；
- Train PV逐点完全一致（若不一致必须停下审阅）；
- 预期的Ordinary白天负值变更逐点可追踪；
- Cold-Val目标及其720点历史Query完全不变；
- Phys-v1原件及Phys-v2 provisional原件哈希不变；
- 所有scaler、Query、缓存、评价与基线身份均明确绑定新版本。

如果任一条件不满足，停止版本切换，提交差异报告，不得自动改用Phys-v2。

### 4.4 受影响资产重核
新版本只要改变Ordinary目标值和其后续历史Query，就必须：
- 重新生成受影响的Ordinary Query内容哈希；
- 重新执行Ordinary Layer A D0-D7检索诊断，或以逐Query精确重算并证明未受影响部分逐项一致；
- 重新计算Ordinary lag96；
- 使用冻结WP11权重对新Ordinary Query重新推理，更新WP11 O基线指标；
- 更新Ordinary非劣化比较基线；
- 验证Cold-Val输入/目标与旧版逐点一致，因此不重复进行Cold检索配置选择。
Train未变时可以复用已验证的Train scaler和Train记忆库数值，但缓存身份必须包含新目标版本及Query哈希，不得把旧版完整缓存无条件当作新版本缓存。

## 5. 训练与Checkpoint规则

沿用V1.0：
- 9项：B0/B1/B2 × seed 0/1/2；
- Batch32、20 Epoch、AdamW、LR 3e-4、min LR 3e-5、weight decay 1e-4、gradient clip 1.0、epochwise cosine；
- 每Epoch分别评价Ordinary与Cold；
- C槽按Cold预注册指标选择；
- O槽按Ordinary预注册指标独立选择；
- O/C均交叉评价两个开发域；
- Cold不参与梯度、学习率、早停或预算控制；
- 三天Cold只代表一个连续过程，不作独立事件统计推断。

## 6. Ordinary非劣化约束增强

每个C候选、每个Seed分别与同Seed冻结WP11 L720 Multi-O在同一目标版本、同一日期、同一Query输入口径下比较。所有比率均须≤1.05：
- Wind/PV/Load全天 MAE、RMSE、Ramp MAE；
- PV有效白天 MAE、RMSE、Ramp MAE。

新增PV有效白天Ramp MAE门槛，是针对V10已观察到的D4-MS Ramp退化的直接保护。三个Seed必须分别通过。若无候选通过，保持NO-GO，不得放宽阈值。

O槽用于Ordinary独立选择；C槽为寒潮主选。不得把Ordinary最优和Cold最优混成一个Checkpoint。

## 7. V10多尺度退化证据的处理

必须保留V10 D4-MS诊断原始表：
- D4-MS相对D4-P1，Wind RMSE +0.10%、PV白天RMSE +0.75%；
- PV白天Ramp MAE 17.81→24.97，+40.16%；
- 差分相关0.795→0.632。

该诊断是无训练Value轨迹的等权多尺度参考，不等同于V1.1训练后“独立投影+目标专属可学习尺度权重+TCN解码器”的完整模型输出。因此：
- 不得隐瞒或删除该风险；
- 不得将其直接当作训练后模型必然退化的证据；
- 不再使用该未训练等权Value参考作为唯一硬性NO-GO条件；
- 训练后必须执行第6节严格的Ordinary非劣化门槛，特别是PV白天Ramp MAE。

## 8. 工程准备与验收

V1.1只允许工程修改、真实开发数据只读Dry-run、合成训练测试和资源测量。不得在真实数据上执行backward或optimizer.step。

必须完成：
- 目标专属尺度权重单元测试；
- V1.0原始求和初始化等价测试；
- B1/B2同构和尺度权重独立性测试；
- Phys-v1.1派生版本审计；
- Layer A与WP11 Ordinary基线更新；
- 真实数据只读端到端Dry-run；
- 缓存原子事务、损坏/中断恢复；
- O/C/Last Checkpoint恢复；
- 依赖与源码完整指纹；
- Ordinary非劣化门槛正例/反例测试；
- RTX 3050真实模型形状的合成forward/backward/AdamW资源测试；
- Final Test封存门禁测试。

不安装/升级Conda环境，不引入Ed25519、Grant、ACL或独立管理员账号。

## 9. 最终状态

只有所有验收项通过，才可标记：

`WP14-FIT V1.1 ENGINEERING READY / 9 FITS FROZEN / FORMAL FITTING NOT AUTHORIZED / FINAL TEST SEALED`

Codex可以准备唯一正式PowerShell命令，但不得执行。正式拟合由研究者本人手动启动。


优先生效范围见 METHOD_SCOPE_AND_NAMING.md、CURRENT_INFORMATION_PATHS.csv 和 LOW_TEMPERATURE_STATE_BOUNDARY.md。
