# RAFT 赤峰 H96 WP8.1 核验交付

**READ-ONLY DEVELOPMENT ASSET AUDIT AUTHORIZED / FORMAL TRAINING NOT AUTHORIZED / FINAL TEST SEALED**

- [Phys 实物核验、三日汇总及标签](reports/WP8_1_ASSET_AUDIT.md) · [机器可读证据](audit/WP8_1_PHYS_AUDIT.json)
- [Phys 候选数据绑定](protocol/WP8_1_PHYS_BINDING.md) · [真实 Runner 及签发边界](reports/WP8_1_FORMAL_RUNNER.md)
- [真实入口源码](REAL_TRAINING_ENTRY.py) · [Runner](src/formal_runner.py) · [授权验证](src/authorization.py) · [Phys 解析](src/phys.py)
- [WP8.1 重新验收](reports/WP8_1_TEST_REPORT.md) · [逐项用例](audit/WP8_1_TEST_CASE_RESULTS.csv) · [需签名绑定的发行指纹](audit/WP8_1_AUTHORIZATION_ARTIFACT_HASHES.csv)
- [V1.4.1 基础协议](protocol/01_PROTOCOL_V1.4.1.md) · [WP8-E1 勘误](protocol/WP8_PROTOCOL_ERRATA.md) · [SHA256 清单](SHA256_MANIFEST.txt)

WP0–WP8 旧报告保留为历史记录；关于 Phys 实物、逻辑资产角色及真实入口，以 WP8.1 报告和绑定文件为准。Phys 为三分区统一候选，待研究者最终签发。真实训练和 Cold-Val 模型预测均未执行。

只运行合成测试的已验证 PowerShell 方法：

~~~powershell
$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
& "$p\python.exe" -c 'import numpy, torch, pytest; raise SystemExit(pytest.main(["-p","no:cacheprovider","-q","tests"]))'
~~~

