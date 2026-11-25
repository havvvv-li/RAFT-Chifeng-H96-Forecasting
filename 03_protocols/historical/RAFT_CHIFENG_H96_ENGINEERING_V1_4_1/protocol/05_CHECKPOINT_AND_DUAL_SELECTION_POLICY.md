# 双目标配置选择与Checkpoint-O/C政策

## 1. 两条配置选择路线

对每个模式（Uni-Wind、Uni-PV、Uni-Load、Multi）分别建立O/C两条配置路线，不强制共享历史长度或Top-m。

### O路线：普通工况配置
- 历史长度：按R1-A各L配置的三个seed之Checkpoint-O Ordinary Val MSE均值选择L_O。
- Top-m：在L_O上比较m={1,5,10,20}，按三个seed的Checkpoint-O Ordinary Val MSE均值选择m_O。
- 最终形成该模式的O配置(L_O,m_O)。

### C路线：寒潮专项配置
- 历史长度：按R1-A各L配置的三个seed之Checkpoint-C Cold-Val MSE均值选择L_C。
- Top-m：在L_C上比较m={1,5,10,20}，按三个seed的Checkpoint-C Cold-Val MSE均值选择m_C。
- 最终形成该模式的C配置(L_C,m_C)。

新增拟合的路线覆盖量分别为 O 路线 36、C 路线 36（每路线 4 模式 × 1 个所选 L × 3 个新增 m × 3 个 seed）。仅当 (模式, L, m, seed) 完全相同时共享一次拟合。设 k 为 L_O=L_C 的模式数（0–4），共享新增拟合数为 9k，唯一实际新增拟合数为 72−9k（36—72）。m=20 在每条路线覆盖 12 个 R1-A 复用引用，不计入新增拟合。路线覆盖量保持各 36，共享拟合单独记录。若最终O/C的(L,m)相同，R2相同配置去重。

## 2. Checkpoint定义

### Checkpoint-O
每个Epoch计算Ordinary Val MSE，保存最低者。用于O路线L/m选择和普通工况性能评价。Ordinary Val是Early Stopping和学习率调度的唯一验证依据。

### Checkpoint-C
每个Epoch计算Cold-Val MSE，保存最低者。用于C路线L/m选择和寒潮专项评价。不控制Early Stopping、不控制学习率调度、不改变训练时长，不覆盖Checkpoint-O。

### Final Epoch
同时保存训练预算内最后一个Epoch的模型，便于收敛诊断。

当前工程准备阶段不得运行真实Cold-Val预测；只能用合成数据验证Checkpoint-C代码路径。正式训练授权后，才允许按协议计算Cold-Val指标。

## 3. 选择偏差和使用边界

C路线在同一Cold-Val上选择Checkpoint-C，再用Checkpoint-C的Cold-Val MSE选择L和m。因此Cold-Val承担Epoch选择和有限配置选择两层职责，C路线Cold-Val成绩存在明显的验证集选择偏差。它是开发阶段选择性结果，不是独立测试结果。

控制措施：
1. L候选固定为96/192/336/720；
2. m候选固定为1/5/10/20；
3. 仅进行预注册的R1-A、R1-B顺序搜索；
4. 不因Cold-Val结果扩展候选范围；
5. 不利用Cold-Val反复改架构、特征、训练预算或新增机制；
6. C配置冻结后，Final Test另行授权、一次性评价；
7. 报告明确标记C路线的选择偏差和Cold-Val仅一个连续事件的局限。

## 4. O/C结果报告

每个模式分别报告：
- O配置的Checkpoint-O在Ordinary Val和Cold-Val的结果；
- O配置的Checkpoint-C在Ordinary Val和Cold-Val的结果；
- C配置的Checkpoint-O在Ordinary Val和Cold-Val的结果；
- C配置的Checkpoint-C在Ordinary Val和Cold-Val的结果。

其中Checkpoint-C的Cold-Val分数为选择性成绩。不可把O/C配置的Cold-Val最优值包装成独立测试成绩。

## 5. R2规则

R2对每个模式的O配置和C配置分别开展；如果(L,m)完全相同则去重。R2-A和R2-H复用R1结果。需要训练的四类消融使用相同参考(L,m)、三个seed、数据划分和训练预算。随机检索和Key-Value错配只准备，不自动训练。
