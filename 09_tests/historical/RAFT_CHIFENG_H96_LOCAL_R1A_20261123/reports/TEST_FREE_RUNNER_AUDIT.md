# WP4 Test-free Runner

> WP0–WP7 历史基线。R2-C、type1 和授权预检的当前状态见 [WP8 集中收尾](WP8_REPORT.md)。

迁移入口为 R1_TRAINING_ENTRY.py 和 R1_EVALUATION_ENTRY.py。训练默认 PREPARATION_ONLY。授权函数在输出目录、参数更新、模型输入或提供的授权路径访问前拒绝真实及未知 scope。当前发行没有经过研究者批准的授权文件信任锚和格式，真实及 Cold-Val 数据执行全部拒绝。合成执行由 Runner 内部生成数据，独立预计算 Train、模拟 Ordinary Val、模拟 Cold-Val 的检索，随后执行 CPU 或 CUDA 的 Adam 更新。评估只接受 synthetic scope，读取合成三槽检查点并报告模拟开发域。

无 Test 文件参数、Test 数据对象、Test 检索预计算、每 Epoch Test loss 或结束后 Test。测试包括注入 I/O canary、拒绝默认及真实模式、拒绝 Final Test 路由、对真实模式 CLI 子进程断言非零退出且无输出。单独的 WP2 native 只读数据核验未被 Runner 导入调用。

