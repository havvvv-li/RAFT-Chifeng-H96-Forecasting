# WP16 工程核验与阻断报告

实际输入 main 为787f1d984007f8b354712b550a9cef1f8d734e97。当前人工运行决策覆盖全部旧自动运行语句。正式Fit、Val/Cold模型评价均未执行，Final Test SEALED。

## 三模块协议门禁

|模块|证据|未冻结内容|最小修订|
|---|---|---|---|
|LD-1|PROTOCOL_V0.1.md:35；ADDENDUM §3.3|低通核/窗口/边界、趋势残差监督公式权重、Ramp辅助定义权重|研究者给出唯一数学定义、系数和边界约定|
|WD-1|PROTOCOL_V0.1.md:38；ADDENDUM §3.4|方向/幅度辅助监督定义、权重与条件注入细节|冻结目标公式、权重、天气通道使用与注入位置|
|PV-1|PROTOCOL_V0.1.md:46与53；ADDENDUM §3.1–3.2|projected与raw选择冲突、raw违规项公式/系数/归一化|逐项冻结训练主损失、V/C选模、保护、主排序与推理口径及违规损失|

上述缺项在当前工作包没有唯一值。WP15-B原E2/E3的0.1系数只定义旧实验，不能视作WP16新损失系数。这里没有替研究者选参数。模块实现和完整Runner依赖上述定义，保持BLOCKED。现有TargetResidual仅为可注入独立模块的张量接线合同，不是已实现LD/WD/PV网络。

## B0真实源码映射

相对根07_src/historical/RAFT_CHIFENG_H96_LOCAL_R1A_20261123/：
- WP14_FIT_V10_20261124/V1_1/V1_1_1/V1_1_2/core.py:126 Model及:138 forward。power/weather长历史TCN、global_mix、Oracle/calendar编码、各目标local/decoder/head。
- WP15_B_PREP_V12_SPLIT_V31_20261125/model.py:forward通过arm=B0调用真实基线，E1替换旧heads不自动用于WP16。
- 同目录campaign.py在raw反标准化预测上按七日/前五日normalized MSE更新V/C、再输出两槽各域预测；campaign_base.py:epoch_commit保存optimizer和RNG。
- development_v31.py:DevelopmentInput原实现加载整个开发容器；本轮没有调用该加载器。新prefix读取器只流式读取前33024行，不读取Val/Cold数组负载。
- development_v31.py:export_indexes记录天气顺序temperature/humidity/pressure/precipitation/wind_speed/direction_sin/direction_cos/diffuse。
- model.py:loss原E0等权normalized MSE，E2/E3/E4仅历史机制，未改动。

## 完成矩阵

|项目|状态|证据与影响|
|---|---|---|
|main同步及工作包阅读|COMPLETE|本报告输入Commit|
|B0接口/预算/天气通道映射|COMPLETE|上文真实源码|
|模块张量接线及物理投影合同|PARTIAL|07_src/wp16/prepare.py|
|LD/WD/PV实际网络及损失|BLOCKED|协议表；未猜测系数|
|Train-only统计/首尾窗口|COMPLETE或见PREFLIGHT_RECEIPT|仅前33024点，末start32208，全部96相位|
|六项Seed任务登记|COMPLETE|FIT_REGISTRY；非已授权自动启动|
|公共合成反向/AdamW/原子保存恢复|见PREFLIGHT_RECEIPT|B0公共合同，不冒充三模块测试|
|三模块梯度/零初始化/确定性全验收|BLOCKED|架构/损失待冻结|
|真实Train有限无梯度前向|见PREFLIGHT_RECEIPT|单批B0，无保存预测、无指标|
|正式Runner/预测导出/选模/中断恢复|BLOCKED|无法定义正确的模块训练及PV排序|
|合成绘图接口|PARTIAL|公共B0合成图；正式模块图PENDING|
|正式脚本|PARTIAL|默认preflight，formal/resume始终报告协议缺口|
|状态/停止|PARTIAL|状态报告；未创建正式进程，停止不会杀其他任务|
|完整GPU/RAM预算|BLOCKED|公共基线实测不能外推未定义模块|
|正式Fit|BLOCKED|研究者本人运行且先关闭协议缺口|

## 预算

六项总120 Epoch、120840次更新，保持32209窗口与尾批17。历史E0约每Fit半小时只能作为旧基线参考，不是WP16耗时测量。三个新增网络及辅助损失尚不能唯一构建，无法可靠给出六项正式模型的RAM/显存及时间预算。不能把一次B0前向峰值作为WP16训练显存。真实前向和当前设备数据见PREFLIGHT_RECEIPT；初始RTX3050为4096MiB且0MiB占用。

## 操作入口

脚本07_src/wp16/Run-WP16.ps1默认preflight。普通PowerShell可运行：
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\codex code\RAFT-Chifeng-H96-Forecasting\07_src\wp16\Run-WP16.ps1" -Mode status

preflight将Mode改为preflight，stop查询本轮无正式进程状态且不终止其他任务。
正式启动预留语法为同脚本 -Mode formal -HumanLaunch，恢复预留语法为-Mode resume -HumanLaunch；当前两者均拒绝执行。没有可绕过门禁的正式运行命令。Codex没有调用这两个路径。
正式预期输出应为独立WP16每Fit目录，含V/C/LAST、Epoch长表、预测容器、逐目标逐日指标、图件索引及回执；当前未创建正式输出目录。

## 未完成项与结论

三个模块的完整网络、正式损失、真实模型资源预算、模块级恢复/导出/绘图和可用正式Runner均受协议缺口阻断。公共接口准备成果已保留，继续工作所需的是上表最小科研定义。不能将此状态报告ENGINEERING_READY。

ENGINEERING PARTIALLY COMPLETE / FIT_BLOCKED_PROTOCOL_GAP / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO / FINAL TEST SEALED
