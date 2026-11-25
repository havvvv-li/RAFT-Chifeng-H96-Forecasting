# RAFT赤峰H96：WP14-FIT V1.1 工作包

**版本：** V1.1  
**日期：** 2026-11-24  
**依据：** WP12-PRE/WP14 V1.2.1、WP14-FIT V1.0、V10最终工程审计  
**执行对象：** 当前 RAFT Codex 工程窗口  
**本轮性质：** 目标专属多尺度融合、PV数据派生版本、最终工程修订与验收  
**正式拟合：** NO-GO，必须由研究者后续手动启动  
**Final Test：** SEALED


> **重要补充：** 本包另含 `08_SCOPE_CLARIFICATION_ADDENDUM_A.md`。请将其作为研究名称、B0/B1/B2信息路径和低温状态边界的优先解释文件；它不改变9项拟合矩阵和训练配置。

## 给 Codex 的第一条指令

请先完整读取本工作包所有文件，再读取并核对下列本地原始资产：

1. `RAFT_CHIFENG_H96_WP12_PRE_WP14_V1.2.1_20261124.zip`
2. `RAFT_CHIFENG_WP14_FIT_PREPARATION_V1.0_20261124.zip`
3. `RAFT_CHIFENG_WP14_FIT_V10_FINAL_ENGINEERING_AUDIT_20261124.zip`
4. 当前工作目录中的 `WP14_FIT_TASKBOOK_V1.0.md`、`WP14_FIT_PROTOCOL_V1.0.md`、`core.py`、`multiscale.py`、`runner.py`、`cache.py`、`D4_MULTISCALE_ORDINARY_DIAGNOSTIC.csv`、`CHECKPOINT_SELECTION_PROTOCOL.md` 和最终审计文件。

不得只读本工作包摘要代替原始源码与审计材料。不得创建新的研究分支或新工作区。应在现有 `WP14_FIT_V10_20261124` 工作区内建立 V1.1 修订副本或版本化补丁，保留 V1.0 所有历史文件和哈希。

## V1.1 的唯一目标

在不扩大实验矩阵、不增加种子、不增加 Epoch、不改变 B0/B1/B2 科学问题的前提下：

1. 为 B1/B2 增加极轻量的目标专属多尺度融合权重；
2. 明确当前 Layer A 证据与 B0/B1/B2 的真实检索范围；
3. 在 Phys-v1 基础上建立独立的白天负 PV 归零派生版本，并完成受影响资产重核；
4. 修复真实 Runner、缓存事务、依赖指纹和 Ordinary 非劣化验收；
5. 交付唯一正式运行命令，但 Codex 不得执行该命令。

除本工作包明确修改的事项外，WP14-FIT V1.0 的架构、训练预算、9 项任务、数据划分、H96/L720、检索参数、O/C选择规则和Final Test封存规则全部保持不变。

## 输入 ZIP 身份（当前上传文件）

- WP12-PRE/WP14 V1.2.1：`9d5cc74f1aaa5c538afa5cc587191ec19eaba32ed9010367b454ac134374d0cd`
- WP14-FIT V1.0准备包：`2c477a732fcbb233ed63cf4b5d40aedd711f452145285c9bf5fb911f125b6c90`
- WP14-FIT V10最终工程审计包：`9005b2e61f015fdfe08c63cb268a47f25b92a585b023614019a46f0146949306`

如果本机 ZIP 哈希与上述不一致，先报告差异，不得覆盖或猜测版本。

## 最终交付

提交完整 V1.1 审计 ZIP、逐文件 SHA256、完成矩阵、资源预算和唯一 PowerShell 运行命令。所有真实拟合仍须由研究者亲自启动。
