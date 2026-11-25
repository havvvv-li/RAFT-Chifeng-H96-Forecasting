# WP8 重新验收

使用 D:/ProgramData/anaconda/envs/pytorch/python.exe，PyTorch 2.2.2+cu121，RTX 3050 Laptop。WP7 原 31 项与 WP8 新增 17 项共 48 项全部通过，零失败、零跳过，逐项结果见 audit/WP8_TEST_CASE_RESULTS.csv 和 audit/wp8_pytest.log。

新增验证 Ed25519 正例、受信任路径限制、真实入口拦截、签名篡改、未知公钥、有效期、撤销、签署范围不含封存、错阶段、重复任务、版本及配置绑定。Uni/Multi 的 R2-C 同权检索与原三尺度的 period=1 输出对照，R1/R2 注册表和配置计数交叉核验。WP7 原用例继续覆盖独立 O/C/final 恢复、Cold-Val 不参与早停优化、Test-free 和梯度流。Warn 行仅来自保留的官方源码元组断言。

