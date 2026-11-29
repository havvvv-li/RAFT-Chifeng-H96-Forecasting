# WP17-R1 V1.0.1方法修订与决策记录

日期：2026-11-29；输入main HEAD：95a0af924d7d25be8a86fb387c3e382dc657418e。

研究者批准将WP17-R1 V1.0升级为独立V1.0.1，统一研究协议、两个任务书、Codex一次性执行指令、输出/验收和图件合同。V1.0保留历史，不覆盖WP17-CPA V1.0冻结资产。

## 修订一：Probe改为历史轨迹可读性
原方案新增S_t输入对照时，若仍以S_t为目标，会形成S_t→S_t恒等映射。V1.0.1以过去6h/24h/48h/72h温度轨迹24个描述量为目标，比较T*、S_t、Z_t、S_t+Z_t；核心增量为S_t+Z_t相对S_t。32304唯一Train时刻、5折连续阻断、384槽embargo、fold内标准化、Ridge alpha=1.0。Encoder已用完整Train训练，OOF只阻断线性读出器，不代表独立Encoder泛化。

## 修订二：D7分为两个版本
D7-WP17主视角：process.py生成480×8对齐状态序列，使用D+S C槽Checkpoint Train-only mean/sd，8通道与480时间槽等权负均方距离。D7-WP14历史对照：精确保留原20维温度摘要。两者分别与D6融合，不叠加；不在Cold-Val调权。

## 修订三：执行合同统一
统一P0 27项依赖重验、D+S C/V复现、严格投影输出Hook、Probe、D7两个版本、候选池、Top-K锁定、防泄漏、负对照、输出和图件。Codex获授权后P0→P1→P2→P3一次性执行；任何身份/复现/泄漏门禁失败按合同阻断。

## 不变边界
WP17 V1.0六Fit、E0/D/D+S/W、Checkpoint、预测、机制数组、源码、配置、Release、Split和历史结果不变。新增Fit=0，训练=0，backward=0，Optimizer更新=0，Checkpoint重选=0，模型组合=0，Test访问=0。

## 授权
本轮只批准V1.0.1方法修订、文件统一、归档和执行准备。EXECUTION_AUTHORIZATION_V1.0.1.json中的Codex、P0绑定、真实前向、Probe、检索、Value评价仍NOT_AUTHORIZED。

---

## 2026-11-29｜研究者正式授权P0–P3执行

研究者明确指令：“批准Codex执行WP17-R1 V1.0.1的P0–P3，按冻结协议一次性完成固定Checkpoint诊断、Train-only Probe、严格路径干预和检索审计。不新增Fit、不更新模型参数、不访问Final Test。”

据此，EXECUTION_AUTHORIZATION_V1.0.1.json已更新为AUTHORIZED。授权范围包含P0资产/源码绑定、P1固定Checkpoint eval前向与严格外部Hook、固定Checkpoint Train-only Ridge Probe、Attention和误差诊断、P2 Train-only检索、Top-K锁定后的Val Value评价、负对照、P3独立复算/真实图件/报告/归档。

边界：WP17正式Fit=0、神经网络训练=0、backward=0、Optimizer更新=0、模型参数更新=0、Checkpoint重选=0、模型组合=0、Final Test载荷读取=0。Ridge Probe读出器拟合是协议明确授权的诊断，不是WP17正式Fit或ColdEncoder训练。Val真实未来功率只能在Top-K锁定及防泄漏测试通过后由独立评价入口读取。Final Test持续SEALED。

Codex应立即按P0→P1→P2→P3一次性执行，不再询问授权；按协议阻断失败分支，继续独立且合法的分支，并如实归档PASS/BLOCKED/FAILED/NOT_RUN。