# WP9-2 O/C/Final 身份审计

48 项共 144 个检查点。逐个核对文件 SHA256 与正式回执，使用 weights_only=True 在 CPU 读取。按参数名、dtype、shape 和连续张量原始字节 SHA256 构造排序的 state_dict 指纹。每个 Fit 的 O/C/final 三份文件字节均有差异，所有模型参数逐张量一致，Epoch、MSE、任务绑定及 scaler 等非优化器元数据一致。Adam 步数和保存 LR 一致。抽查归档内部根成员名含各自的临时保存文件名，说明独立序列化可导致文件指纹差异。

| 文件 | 内容 |
|---|---|
| CHECKPOINT_TENSOR_IDENTITY.csv | 每参数指纹 |
| CHECKPOINT_SLOT_IDENTITY.csv | 每文件、模型、元数据指纹、Epoch、两域 MSE、Adam 步数与 LR、Windows 文件修改及创建时间（UTC） |
| CHECKPOINT_FIT_IDENTITY.csv | 每 Fit 同异类别和交叉报告一致性 |

文件系统时间是现存文件时间，应用层未另存精确保存事件。所有 Fit 的三槽整份交叉指标记录精确相等。相同权重、scaler、输入与检索缓存支持相同预测的预期；归档没有逐点预测字节可供直接核验。本次未重新预测，也不以汇总指标相同替代逐点证明。

