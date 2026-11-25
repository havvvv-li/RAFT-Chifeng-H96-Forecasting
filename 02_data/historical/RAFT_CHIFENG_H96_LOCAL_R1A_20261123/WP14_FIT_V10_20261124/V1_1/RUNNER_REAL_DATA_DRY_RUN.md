# 只读真实 Dry-run

在指定 RTX3050 环境加载固定开发容器 Train、Ordinary 和 Cold，完整 Train-only 记忆库，三组分别覆盖每域首、中、尾的代表 Query。只执行 inference_mode 前向、有限 loss 检查和逆变换。逐项规格和资源见回执。没有创建 optimizer、保存模型、发布 Cold 指标或读取 Final Test。该工作验证入口使用的核心真实数据流与张量契约，正式训练/验证各轮的实际收敛须等研究者启动。

