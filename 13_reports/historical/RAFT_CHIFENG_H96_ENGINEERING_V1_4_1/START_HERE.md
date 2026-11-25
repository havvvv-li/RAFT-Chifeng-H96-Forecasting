# RAFT 赤峰 H96 工程准备审计

**ENGINEERING PREPARATION PARTIALLY COMPLETE / BLOCKERS DOCUMENTED / FORMAL TRAINING NOT AUTHORIZED**

依据 [V1.4.1 协议](protocol/01_PROTOCOL_V1.4.1.md) 和 [WP0—WP7 任务书](protocol/02_CODEX_TASKBOOK_WP0_WP7_V1.3.1.md)。2026-11-22 连续工程准备交付。Final Test SEALED。

- [验收和准备度](reports/ENGINEERING_ACCEPTANCE_REPORT.md) 及 [未解决事项](reports/UNRESOLVED_ISSUES.md)
- [WP0 环境补充](reports/WP0_ENVIRONMENT_ADDENDUM.md) 和 [历史 WP0 审计](evidence/RAFT_CHIFENG_H96_WP0_20261122.zip)
- [论文全文及附录审计](reports/PAPER_FULLTEXT_AUDIT.md)、[官方源码审计](reports/OFFICIAL_REPOSITORY_AUDIT.md)、[逐项映射](audit/SOURCE_CODE_MAP.csv)
- [时间合同](reports/H96_TIME_INDEX_CONTRACT.md)、[样本索引](audit/H96_SAMPLE_INDEX.csv)、[记忆库索引](audit/MEMORY_BANK_INDEX.csv)、[检索时间审计](reports/RETRIEVAL_TIME_AUDIT.md)
- [Uni/Multi 共同实现](src/raft.py)、[数据适配](src/data.py)、[任务规划](src/plan.py)、[Test-free Runner](src/runner.py)、[评价](src/evaluation.py)
- [R1 注册表](audit/R1_TASK_REGISTRY.csv)、[R2 注册表](audit/R2_TASK_REGISTRY.csv)、[R1 配置](R1_CONFIGS.yaml)、[R2 配置](R2_CONFIGS.yaml)
- [合成验收](reports/UNIT_TEST_REPORT.md)、[RTX 3050 资源评估](reports/RESOURCE_ESTIMATION.md)、[NO-GO 证明](reports/NO_TRAINING_ATTESTATION.md)
- [包内 SHA256 清单](SHA256_MANIFEST.txt)

在解压根目录使用指定解释器执行合成测试。PowerShell 中将该解释器目录及其 Library/bin 和 Scripts 加到本进程 PATH，设置 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1，再通过该绝对路径执行：

~~~powershell
$p = 'D:\ProgramData\anaconda\envs\pytorch'
$env:PATH = "$p;$p\Library\bin;$p\Scripts;$env:PATH"
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
$env:PYTHONDONTWRITEBYTECODE = '1'
& "$p\python.exe" -c 'import numpy, torch, pytest; raise SystemExit(pytest.main(["-p","no:cacheprovider","-q","tests"]))'
~~~

evidence/upstream 保存了上游 MIT 源码原文用于核查和合成数值对照。上游训练脚本以 .txt 后缀存放。该目录是源码证据，迁移入口位于工作包根目录。

