# RAFT科研上下文恢复｜2026-11-29

Task ID: RAFT-CONTEXT-RESTORE-20261129
Input main: 696d2f007442346d0c8e5d9b697bf84f642ccb00
Repo: havvvv-li/RAFT-Chifeng-H96-Forecasting (private), branch main.
本轮通过授权GitHub连接读取根六份指定文件、PROJECT_BINDINGS/CURRENT_RUN_STATUS、归档V1.2及通用V2.1采用说明、历史H01–H08、WP15-B正式结果及SELECTION_RECOMPUTED和定量诊断摘要/回执、WP17研究者决策、协议正文/冻结标记/注册表/P0/P1任务书、机制图件合同、P0/P1验收、最新Codex日志/修复回执/命令/Release manifest、前置审阅和后补证决策。复核已归档事实，不独立重算全逐点数组、不运行本机测试或重新哈希LFS。早期未提交对话内容不可恢复；本机实时运行状态未知。

## 科研脉络
原始问题是低温稀缺工况可信历史知识迁移。ICML2025 RAFT faithful协议V1.4.1保留Key-Value、Offset、Pearson、Top-m、tau、多尺度{1,2,4}、局部分支和预测头。R1-A四模式×四L×三Seed=48，L720四模式胜出但监督每日固定起报仅80更新/Fit。WP11恢复全相位stride1监督，首12 Fit完成、91680更新；旧Cold Multi O槽Wind/PV/Load RMSE 829.134/201.883/279.744降至654.625/134.794/228.874；训练覆盖和预算同时改变，不能独立归因。R1-B/R2未全部完成。WP12–14引入Oracle天气、日历及目标专属检索，9 Fit完成，旧Cold C nMSE B0 .2098905、B1 .2145601、B2 .2235676，B0总体胜出。WP15-A发现候选有但未选中、事件重叠、相位/水平/Value错配、基础动态不足；冻结PV路径依赖不代表净增益。先增强基座，再低温条件化，再重新研究检索。

## 当前数据及E0证据
V3.1 Train 01/01–12/10 344天、Context 12/11–12、Val 12/13–19（Cold 13–17五日、Aux 18–19两日）、Final Test 12/20–31 SEALED。15min L720/H96，前日23:45起报，32209 Train窗/96相位，历史天气720×8、未来Oracle天气96×8、日历96×13；仅Train拟合统计。Train ECF 12阳性、328阴性、4未知；Cold-Val一个连续过程，Aux非长期普通域。Oracle不是实际NWP。不同历史split指标不直接配对。

WP15-B E0–E4×42/3407十Fit、200 epochs、201400已提交更新、70/70输出核验；正式选择 E0/NO_ENHANCEMENT。双Seed C Cold raw Train-scale nMSE: E0 .108872874（.104789445/.112956303）、E1 .114555737（保护失败7/5）、E2 .103243824（失败2/4且Seed反转）、E3 .109459097、E4 .108928944。E2降低Ramp MAE不等于恢复幅值；E3/E4无综合净增益。
E0 Cold pooled RMSE Wind 178.205/213.109、PV 58.4787/67.3509、Load 102.867/97.8755；pooled R² Wind .8763/.8230、PV .9214/.8958、Load .7051/.7331；macro daily R² Wind .4972/-.7894、PV .8998/.8540、Load .3898/.3761；Ramp Pearson Wind .3077/.2816、PV .7701/.7616、Load .1495/.1449；Ramp abs ratio Wind .5737/.7292、PV .9522/.9799、Load .3137/.2613。Load高Ramp P95召回均0，Wind峰值相位偏差和Seed不稳定突出，PV日照幅值偏小、夜间伪波动、边界放大。PV投影后夜间改善但day动态不变、硬投影可能恶化边界。功率单位未认证。旧结果不能证明跨事件泛化。10原始NPZ、30必要LFS权重、14400逐点记录、21360指标、5组合图已归档，127远端资产含30 LFS核验由历史回执支持；E1两独立分支轨迹缺失，保留声明。

WP16 LD/WD/PV未冻结损失/条件/选模等，部分工程准备，不启动旧6 Fit；且仅以Cold-Val选择不代表寒潮专属建模。研究者批准三内容主线。WP17 V0.1/V0.2系列/V0.3保留历史，V1.0唯一现行。

## WP17科学协议
P0冻结标记 FROZEN，协议SHA256 9bb582d4d74f62ef0b8426eed07fb085119a68b81fcb2ef836aeeb2c9495be12，正文不改。三内容：
1. 八状态 T*,I,C24,C48,R24,R72,D,U；96h历史384槽+24h未来96槽=480；按全局15min时间轴计算，小时温度四槽复制并非真正15min气象；三因果TCN分支冲击、累积/持续、恢复，融合12维Z，保留未来96位置，新增Z不看t之后天气。原B0整日Oracle条件合法。
2. Ssev=max(clip(I/aI),clip(C24/aC24),clip(C48/aC48),clip(R72/aR72))，Train正值P90尺度，w_raw=1+2Ssev，以32209×96监督出现次数全局归一；W只改逐槽normalized point MSE，不重采样或改变网络。q10=-13.255593℃、q20=-6.980053℃；归一权重0.806153–2.418460，均值1，ESS/N=.831005。Cold均值.983028、Aux=1，留出状态近饱和，不能充分区分严重度等级。
3. D保留B0原路径，历史power/weather TCN三尺度1/4/24h tokens 180/45/8，总233，末patch48有效槽，保留相对位置；未来96个目标专属Query、共享K/V、3头×4维Cross-Attention，在预测头前融合。DS=D+共享Z+目标条件Query+目标专属有界FiLM；W=B0+连续加权。没有RAFT检索或额外损失。
E0复用两个Seed；D/DS/W各42/3407=6新增Fit；Batch32、20epochs、1007steps/epoch、20140更新/Fit、总120840，AdamW 3e-4→3e-5 cosine、wd1e-4、clip1；同seed公共初始化匹配，从头训练不载入E0最终权重。V/C raw nMSE独立最早最低；C Cold五日主指标，完整七日同seed E0-C十二项1.05保护。D-E0、DS-D、W-E0分别检验一般动态、完整低温条件化、独立加权。仅第一阶段完成且经审阅批准才可考虑DS+W双Seed；不自动组合。

## 工程与当前执行
此前Git网络同步失败，后安全合并保留失败祖先和原回执；P0 A–G PASS、P1完整工程/合成验收通过。D/DS/W参数30603/35718/28416，合成GPU步时.139266/.191375/.112124秒，六Fit纯训练估算4.95h、建议预留8h（非真实时长），本机RTX3050 Laptop GPU。原formal首次失败为git merge-base子进程WinError2，早于OUT.mkdir与Fit；失败PATH未保存。Codex最小修复Git绝对路径发现、ROOT/工作树/祖先检查，不绕过门禁，7项Windows合成测试PASS。最新release b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a，旧f73040e2失效。最新远端0/6，ENGINEERING_READY/HUMAN_RUN_REQUIRED/FIT_COMPLETE=NO，实际本机需status。命令见13_reports/wp17_cpa_v1/GIT_PREFLIGHT_FIX_20261129/RUN_COMMANDS.md，首次运行formal，合法中断resume。Codex不启动。本轮未改变任何release绑定文件。

## 待解决事项与下一步
完成六Fit后，核验6/6、120epochs、120840已提交更新、C/V/LAST、逐点和机制NPZ、保护、图件及SHA；待授权后集中补证：固定C权重eval模式Train-only OLS Probe（旧在线Probe参数/Dropout错配）；E0严重度配对；独立Query增量及FiLM严格关闭、干预前后同真值误差（zero-Z不等于关闭，reverse-time不等于随机置乱）；原始连续状态与未截断分量解释严重度饱和；双Seed三内容证据矩阵。注意力归一化应考虑token数量；无机制因果保证。已知冗余未量化，不为猜测提速改release、不重训。若D+S和W有稳定增益才考虑独立批准组合。后续RAFT-faithful完整R1/R2及Cold-aware Query/Key、事件多样性、Value水平/尺度/相位对齐、可靠拒绝。第一阶段无检索，RAFT未放弃。

治理遵循每轮提交、原子非强推、最小核心证据、V1.2常设用户拥有资产归档授权；权限不等于实验访问授权。合成图不能替代真实结果。本轮仅档案恢复和记录，不访问Final Test、不执行模型/训练/推理、不增加任何授权。
