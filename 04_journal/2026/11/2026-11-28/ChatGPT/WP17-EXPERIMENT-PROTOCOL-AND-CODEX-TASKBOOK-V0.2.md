# WP17-CPA实验协议与Codex任务书V0.2｜ChatGPT逐轮科研日志
Task ID：WP17-CPA-EXPERIMENT-PROTOCOL-AND-P0-TASKBOOK-V0.2-20261128
Input main HEAD：2ddadd0645e56774a16cca54899da8ed887e8066
状态：PROTOCOL_CANDIDATE / P0_TASKBOOK_PREPARED / NOT_AUTHORIZED / NO_NEW_FIT

## 本轮依据
已核对main最新HEAD、AGENTS、HANDOFF、RESEARCH_STATUS、PROJECT_BINDINGS、CURRENT_RUN_STATUS、V3.1协议、WP15-B V1.2正式协议与双Seed补充、E0正式结果、Cold-Val定量审阅、WP17 V0.1和WP16机制复审。

## 研究判断
上一轮D+W/D+S/D+M矩阵没有充分覆盖三项研究内容。本轮改为E0共同基线，分别验证人工多尺度过程序列、学习型多尺度过程编码、二元/连续权重、共享/目标专属条件调制，并加入P-M-T-W-C整合臂。新增7组×Seed42/3407=14 Fit，E0复用既有正式结果。核心对照和研究内容一一对应。

## 新设计要点
- 过程状态8维：Tz/I/C24/C48/R24/R72/D/U；15min序列由原生小时天气四槽复制计算，不能声称真实15min气象变化。
- 编码器输入候选为过去72h状态+目标H96状态，共384×8；状态自身最长72h滚动依赖，最大原始天气依赖约144h，L720可覆盖但须Codex索引审计。
- 连续权重基于Train-only正值P90，W-C=1+2S；W-B使用冻结ECF阳性/阴性/未知标签；未知中性权重，不等于阴性。
- 内容三使用共享过程编码器、FiLM隐藏特征调制，比较直接拼接、共享调制、目标专属调制；不做输出端残差。
- 第一批沿用E0原损失，不加入Ramp/幅值辅助损失、检索、生成样本或新动态主干。

## 交付
工作包：06_workpackages/wp17_cold_process_aware/WP17-CPA-V0.2-20261128/
含实验协议候选、Codex P0只读任务书、8组矩阵CSV、图件合同、阶段门禁及入口说明。

## 权限与未完成事项
本轮未执行P0、未启动Codex、未训练、未真实模型前向、未预测/推理/指标重算、未访问Final Test。P0任务书尚未获执行批准。协议候选尚未冻结；需研究者确认E0共同基线、8组矩阵和P0只读审计。Final Test SEALED。


## 同位置机制对照修订 V0.2.1
复核P-F/P-E/P-M机制对照后发现，若P-E在Decoder输入拼接而P-M在Decoder输出调制，会同时改变接入位置与运算方式，产生结构混杂。已新增RESEARCH_EXPERIMENT_PROTOCOL_CANDIDATE_V0.2.1.md：P-F、P-E、P-M-S、P-M-T统一在B0目标Decoder输出隐藏特征之后、原预测头之前接入；P-F/P-E拼接+1×1投影，P-M使用FiLM调制。V0.2原件保留。Codex P0任务书与START_HERE改为引用V0.2.1。未执行P0或任何模型实验。


## V0.2.2正文一致性修订
检查远端V0.2.1时发现正文4.3/6.1仍残留“P-E拼接到Decoder输入”的旧表述，与修订说明冲突。已新建V0.2.2完整候选文本，正文统一P-F/P-E/P-M-S/P-M-T在Decoder输出隐藏特征之后、预测头之前接入。V0.2/V0.2.1保留历史。P0任务书与START_HERE同步指向V0.2.2。未运行P0或任何模型实验。
