# RAFT 赤峰 H96 WP8 审阅包

2026-11-23 集中收尾。依据 [V1.4.1 基础协议](protocol/01_PROTOCOL_V1.4.1.md) 与 [WP8-E1 正式勘误](protocol/WP8_PROTOCOL_ERRATA.md)。WP0–WP7 报告作为历史基线，WP8 结论以此页链接为准。

- [集中收尾与签发准备度](reports/WP8_REPORT.md)
- [R2-C 定义及接口](reports/WP8_R2_C_DEFINITION.md) · [源码](src/r2_c.py) · [R2 配置](R2_CONFIGS.yaml)
- [数据身份、PV 规则及 Cold-Val 最小批准范围](reports/WP8_DATA_IDENTITY.md) · [数据指纹清单](audit/WP8_DATA_IDENTITY.csv)
- [授权规范](reports/WP8_AUTHORIZATION_SPEC.md) · [验证源码](src/authorization.py) · [只读预检入口](REAL_AUTHORIZATION_PREFLIGHT.py)
- [重新验收](reports/WP8_TEST_REPORT.md) · [逐项测试结果](audit/WP8_TEST_CASE_RESULTS.csv)
- [SHA256 清单](SHA256_MANIFEST.txt)

当前入口为 PREPARATION_ONLY。正式数据口径和 Cold-Val 现物身份待研究者确认。未授予 FORMAL TRAINING AUTHORIZED。Final Test SEALED。

合成测试使用指定 Python 绝对路径及当前进程 PATH 配置。以 PowerShell 在解包根目录执行：

~~~powershell
$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
& "$p\python.exe" -c 'import numpy, torch, pytest; raise SystemExit(pytest.main(["-p","no:cacheprovider","-q","tests"]))'
~~~

