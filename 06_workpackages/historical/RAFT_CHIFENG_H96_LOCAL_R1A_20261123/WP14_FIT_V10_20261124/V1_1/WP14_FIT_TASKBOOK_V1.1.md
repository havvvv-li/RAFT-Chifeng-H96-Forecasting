# 历史功率—未来Oracle天气条件化检索与多源时序上下文编码的目标专属多尺度RAFT预测框架

# Codex执行任务书：WP14-FIT V1.1目标专属多尺度融合与正式运行前最终修订

**执行窗口：** 当前RAFT Codex工程窗口  
**工作区：** `D:\codex code\RAFT_CHIFENG_H96_LOCAL_R1A_20261123\WP14_FIT_V10_20261124`  
**性质：** V1.0基础上的定点修订，不重建工程  
**正式拟合：** NO-GO  
**Final Test：** SEALED

## 0. 执行纪律

1. 先读取本ZIP全部文件及三份原始工作包，确认哈希。
2. 不要重启或另建Codex工作窗口；在当前工程继续。
3. 不覆盖WP11、WP12、Layer A、V1.0文件；建立版本化V1.1修订目录。
4. 不启动B0/B1/B2任何真实数据训练，不执行真实数据backward/optimizer.step。
5. 不读取Final Test，不生成Final Test预测或指标。
6. 不进行新的Cold检索视角搜索，不用Cold调权。
7. 不增加任务、种子、Epoch、Top-K或超参数网格。
8. 不引入Ed25519、Grant、ACL、独立管理员账号或新的Conda环境。
9. 若数据身份、训练目标、模型轴或时间索引出现未解释差异，立即停止对应工作并报告，不得静默修复。
10. 不得将“文件存在”“脚本可import”或“合成测试通过”写成真实端到端验收通过。

## WP14.1：Layer A证据与方法边界复核

读取 `01_LAYER_A_EVIDENCE_AND_SCOPE.md` 并对照原始CSV/JSON复核。

交付：
- `LAYER_A_DECISION_REVIEW.md`
- `CURRENT_B0_B1_B2_INFORMATION_PATH.csv`

必须明确：
- D4为Wind/PV Ordinary最优检索视角；
- D0为Load Ordinary最优检索视角；
- D3历史天气Key有局部增益，但没有超过对应最终胜出配置；
- D2日历对PV/Load相对D1有小幅增益，但未超过D4/D0；
- D5/D6/D7均未成为最终最优配置；
- D7只在Ordinary比较中表现较差，不能声称Cold已验证D7；
- Layer A评估的是检索排序增益，不等于历史天气/日历作为预测上下文无效；
- 当前B0/B1/B2的信息路径必须按协议准确描述。

不得重新解释或篡改原始Layer A结果。

## WP14.2：实现目标专属多尺度融合

### 当前代码核对
重点核对 `core.py` 的 `RetrievalProjection`：
- P4/P2/P1分别拥有不同的线性投影矩阵；
- 每个尺度投影矩阵在目标轴上共享；
- 三个尺度投影结果当前直接求和；
- 求和发生在目标专属decoder之前。

### 修改要求
新增9个可学习尺度logits，形状为 `[3 targets, 3 periods]`。每个目标独立学习P4/P2/P1权重。

采用：
`alpha = 3 * softmax(logits, dim=period_axis)`

所有logits零初始化，使alpha初始值全为1。V1.1初始化输出必须与V1.0原始三尺度直接求和结果数值一致。

尺度投影矩阵仍按尺度独立、跨目标共享；不要复制为Wind/PV/Load三套投影矩阵。

对每个检索目标t，其alpha[t,p]必须同时作用于该查询检索得到的完整三通道联合Value，不得只留下同目标Value通道。

B1和B2使用同一融合模块。B1保持共享Power-only排序；B2保持Wind/PV D4、Load D0。B0仍无检索。

### 必测
1. 零初始化等价测试：V1.1 weighted sum 与 V1.0 original sum `allclose`。
2. `alpha` 每目标每尺度有限、非负，三尺度和为3。
3. Wind/PV/Load三个目标的logits参数互相独立。
4. 对每个目标单独构造loss，验证该目标尺度logits获得有限、非零梯度。
5. 其他目标loss不应通过错误索引更新另一目标的尺度logits。
6. B1/B2使用完全相同的尺度融合实现。
7. 联合Value三通道完整保留。
8. P4/P2/P1索引顺序显式映射，不允许数组位置错配。

交付：
- 修改后的模型源码；
- `TARGET_SPECIFIC_SCALE_FUSION_AUDIT.md`
- `SCALE_WEIGHT_TESTS.csv`
- 每个Seed/O/C权重输出Schema。

## WP14.3：建立Phys-v1.1-PVday0派生目标

严格按 `02_WP14_FIT_PROTOCOL_V1.1.md` 第4节执行。

不得从Phys-v2派生；必须从Phys-v1原始资产派生。

使用WP12已审计的同一中央城市太阳高度角序列；白天定义为高度角>0°。只把这些时间点中Phys-v1 PV<0的值置为0。

必须保留：
- Phys-v1原始文件；
- Phys-v2 provisional；
- 原始PV；
- 派生PV；
- 逐点差异CSV；
- 时间/分区/太阳高度；
- 派生代码；
- 父版本SHA256；
- 新版本SHA256。

预期9个点变化仅是审计预期，必须实测。任何Train变化、Wind/Load变化、时间轴变化或Cold变化均触发停止和研究者审阅。

交付：
- `PHYS_V1_1_PVDAY0_MANIFEST.csv`
- `PHYS_V1_1_PVDAY0_POINTWISE_DIFF.csv`
- `PHYS_V1_1_PVDAY0_AUDIT.md`
- `PHYS_V1_1_PVDAY0_BUILD.py`
- `PHYS_VERSION_BINDING.json`

### 版本切换后的只读重核
- 更新受影响Ordinary Query历史输入哈希；
- 重新执行Ordinary Layer A D0-D7诊断，或提交逐Query等价证明；
- 重新计算Ordinary lag96；
- 用冻结WP11权重对新Ordinary Query重推理；
- 更新Ordinary非劣化基线；
- 验证Cold目标及Query输入逐点不变，不重复Cold配置选择；
- 重新绑定Scaler、缓存、评估和配置哈希。

若Train完全不变，可复用Train scaler和Train记忆库的数值，但新版本缓存身份必须重新绑定，不能直接信任旧缓存。

## WP14.4：修复真实Runner与缓存事务

### 真实数据只读Dry-run
在真实开发数据上：
- 读取并验证Train/Ordinary/Cold数据；
- 构建或读取正确身份的Train-only记忆库；
- 取每个分区代表性Batch；
- 执行forward和loss计算；
- 检查输出96×3、有限值、归一化逆变换和索引；
- 不执行backward；
- 不执行optimizer.step；
- 不保存正式模型权重；
- 不输出正式Cold预测评价结果。

Dry-run必须产生明确回执，包含实际Python解释器、PyTorch/CUDA、数据版本、文件哈希、样本索引、显存、耗时和NO-OPTIMIZER-UPDATE证明。

### 缓存事务
修复当前缓存写入异常可能留下单边提交的问题：
- 先写独立staging目录；
- 写完数据文件、索引、完整manifest和校验和；
- 完成后原子提交目录/完成标记；
- 启动时检查manifest、数据指纹、候选索引、mask源码、模型配置和Query哈希；
- 不完整缓存隔离为quarantine，不自动覆盖、不静默删除；
- 有效缓存跨3个Seed和20个Epoch复用；
- B0不建检索缓存；
- B1/B2只构建一次共享底层计算和各自必要排名；
- 提交锁、异常退出和重复启动测试。

### 依赖与源码指纹
记录并绑定：
- Python 3.10.18（沿用已核验环境）；
- PyTorch 2.2.2+cu121；
- NumPy、SciPy及实际版本；
- CUDA runtime、驱动、cuDNN、GPU；
- 天气适配器、日历构造器、太阳几何函数；
- WP11 mask实现；
- RAFT官方源码和本地adapter；
- 当前V1.1源码；
- 数据和所有配置。

不得安装或升级包；若环境不符，报告，不自行修改环境。

## WP14.5：Ordinary非劣化门槛与Checkpoint验证

保持Cold主选、Ordinary非劣化。

在V1.1中明确增加PV有效白天Ramp MAE非劣化约束，以直接覆盖V10诊断中PV白天Ramp +40.16%的风险。

每个C候选、每个Seed对照同Seed WP11 L720 Multi-O，必须同目标版本、同日期、同Query历史输入：
- 三目标全天MAE/RMSE/Ramp MAE；
- PV白天MAE/RMSE/Ramp MAE；
- 每项比率≤1.05；
- 三个Seed分别通过。

编写合成正例/反例测试，证明：
- 1.049通过；
- 1.051失败；
- 任意一个目标或PV白天Ramp失败时，C候选淘汰；
- 不允许跨版本比较；
- 缺指标/NaN/缺失日期均拒绝通过。

O/C独立保存、独立选择、交叉评价，不能互相覆盖。

## WP14.6：最终测试与资源审计

必须重跑V1.1完整单元测试，不得仅引用V1.0的旧日志。

资源测量使用真实模型结构、真实候选库形状和合成Batch，执行forward、backward、梯度裁剪、AdamW更新。不得在真实赤峰训练样本上做optimizer update。

重新估计：
- 一次共享检索缓存耗时；
- 每Fit每Epoch更新数；
- 9 Fit总更新数；
- 验证、Checkpoint、恢复与预测导出开销；
- GPU峰值allocated/reserved；
- CPU RAM峰值；
- 缓存体积；
- 正常/保守运行时间。

9项拟合矩阵和训练配置不得改变。任何估时必须标记实测或外推。

## WP14.7：正式入口与最终交付

默认入口必须保持 `PREPARATION_ONLY`。完成审计后可以提供唯一PowerShell运行命令，但：
- Codex不得执行；
- 不得自动启动训练；
- 不得加入签名/Grant/ACL；
- 由研究者本人手动执行；
- 命令必须绑定V1.1全部输入哈希；
- 重复运行不得覆盖已完成Fit；
- 中断恢复必须先校验Checkpoint和缓存身份。

最终交付：
- `START_HERE.md`
- `WP14_FIT_PROTOCOL_V1.1.md`
- `WP14_FIT_TASKBOOK_V1.1.md`
- `LAYER_A_DECISION_REVIEW.md`
- `CURRENT_B0_B1_B2_INFORMATION_PATH.csv`
- `TARGET_SPECIFIC_SCALE_FUSION_AUDIT.md`
- `SCALE_WEIGHT_TESTS.csv`
- `PHYS_V1_1_PVDAY0_AUDIT.md`
- `PHYS_V1_1_PVDAY0_POINTWISE_DIFF.csv`
- `WP11_BASELINE_REEVALUATION.md`
- `LAYER_A_V1_1_ORDINARY_REEVALUATION.md`
- `RUNNER_REAL_DATA_DRY_RUN.md`
- `CACHE_TRANSACTION_AUDIT.md`
- `DEPENDENCY_FINGERPRINTS.json`
- `ORDINARY_NONINFERIORITY_TESTS.csv`
- `UNIT_TEST_REPORT.md`
- `RESOURCE_AND_RUNTIME_V1_1.md`
- `FINAL_ENGINEERING_READINESS.md`
- `RUN_COMMANDS.ps1`
- `NO_FITTING_ATTESTATION.md`
- `SHA256_MANIFEST.txt`

完成后打包ZIP，并在回复中说明每项验收状态、剩余阻塞、预计正式运行时间和唯一运行命令。不得启动正式拟合。


优先生效范围见 METHOD_SCOPE_AND_NAMING.md、CURRENT_INFORMATION_PATHS.csv 和 LOW_TEMPERATURE_STATE_BOUNDARY.md。
