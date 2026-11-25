# WP0 指定环境补充

研究者已审阅 WP0。历史审计 ZIP 随包保留，原报告未改写。独立目录 D:/codex code/RAFT_CHIFENG_H96_ENGINEERING_V1_4_1 承载本轮源码和证据。

指定解释器 D:/ProgramData/anaconda/envs/pytorch/python.exe。Python 3.10.18、PyTorch 2.2.2+cu121、NumPy 1.26.4、tqdm 4.67.1、pandas 2.1.4、scikit-learn 1.3.2、SciPy 1.15.2、sktime 1.0.1、matplotlib 3.10.7、pytest 8.4.2。CUDA 可用，Torch 编译 CUDA 12.1，cuDNN 8.8.1，RTX 3050 Laptop GPU（nvidia-smi 4096 MiB）。系统 CUDA Toolkit 11.8，显卡驱动 531.88。

官方 README 列 Python 3.9.13、NumPy 1.24.3、Torch 1.10.0、tqdm 4.65.0，当前版本与其不同。已成功导入固定 Commit 的 exp.exp_long_term_forecasting，执行官方模型及检索数值对照。核心迁移代码依赖 NumPy 和 PyTorch。探测中 PyWavelets、tsaug 未安装，查阅主路径未发现它们属于必需依赖。没有安装或变更软件。

初次通过 pytest 模块入口收集时发生 Windows NumPy DLL 初始化异常。禁用第三方 pytest 插件自动加载，并先导入 NumPy 和 Torch 后启动 pytest，复测成功。仅在启动进程设置特定 PATH 和环境变量。

