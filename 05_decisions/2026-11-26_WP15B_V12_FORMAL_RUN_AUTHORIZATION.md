# WP15-B-FORMAL-V1.2-V3.1 — 研究者正式运行许可
日期 2026-11-26；输入 main ae848d395b941920f52d3104eaaaab4e6183c247。
研究者原文：
> 我正式批准 WP15-B V1.2 / SPLIT V3.1 冻结的10项 Fit（E0–E4 × Seed 42、3407）进入正式运行。保持代码、配置、数据划分、训练参数和选择规则不变，Final Test 继续 SEALED。我将使用正式 PowerShell 命令手动启动。请给出正式运行记录及启动后监控验收要求。

AUTHORIZED / MANUAL LAUNCH PENDING CONFIRMATION。仅 E0–E4 × 42/3407，L720/H96，32209 stride1窗口、96相位、Batch32/尾批17、20 epoch/Fit、1007更新/epoch、201400计划更新、200 epoch。E0从头；E1水平动态、E2 Ramp、E3振幅、E4软相位不变。Train1/1–12/10，Context12/11–12，Val12/13–19，Cold13–17，Aux18–19，Final Test12/20–31 SEALED。Oracle离线。V/C raw nMSE，七日同Seed E0-C 12项1.05保护，双Seed均通过，Cold五日均值主排序，E0可回退。双Seed补充覆盖原15项提案。冻结release SHA256 77eac1601e0c949439e587ea68aa24a3d700dc7dbbb2fa2c3ca30c68daf77282。
依据：00_governance/SYNC_RUN_STATUS.json、WP_GITHUB_INIT_SYNC_ACCEPTANCE.md，以及原V1.2目录 RELEASE_BINDING.json、FIT_REGISTRY.csv、V1.2_DUAL_SEED_ADDENDUM.md、FORMAL_RUN_COMMAND.md、SELECTION_CONTRACT.md。最新本机回执0/10无活跃Runner；本轮未取得启动证据。无需再次签发、不修改冻结文件；历史准备未授权证明保留。G08/G15通过，G10绘图准备通过/真实图待结果与历史缺项不阻断。研究者手动启动，不自动另起进程。无额外Seed、检索、组合、WP15-C/D拟合或Test访问授权；受限原始/混合数据及图件不因此获准外传。监控验收 06_workpackages/wp15b_v12/WP15B_FORMAL_RUN_MONITOR_AND_ACCEPTANCE.md。
