# 2026-11-26 | ChatGPT | WP15B-V12-CURVE-DIAGNOSTIC-PLAN

- Task ID: `WP15B-V12-CURVE-DIAGNOSTIC-PLAN-20261126`
- Repository: `havvvv-li/RAFT-Chifeng-H96-Forecasting`
- Input main HEAD: `3429d114c0c7ce47801729f81663c2f4b4f912b2`
- Role: ChatGPT research review and next-step planning
- Status: PRELIMINARY_DIAGNOSIS_COMPLETE / LOCAL_CURVE_REVIEW_RECOMMENDED / NO_NEW_FIT_AUTHORIZATION

## 1. Researcher questions

研究者询问WP15-B V1.2是否加入相似检索、为何最终选择E0、是否已诊断预测曲线问题，以及下一步应上传10份真实PDF到GitHub/当前对话，还是继续分析曲线。

## 2. Protocol facts: WP15-B is not a retrieval experiment

依据冻结的 `01_WP15_B_PROTOCOL_V1.2.md`：
- 本轮目标为V3.1新Train域下的无检索基础预测模型及E1–E4机制对照。
- 输入为历史功率720×3、历史天气720×8、未来Oracle天气96×8、未来日历96×13；L=720、H=96。
- E0为从头训练的B0无检索基线；所有实验臂不调用retrieval、不建立Key-Value memory/cache。
- E1为Level-Dynamic结构；E2为point+0.1 Ramp loss；E3为point+0.1 amplitude loss；E4为软相位加权point loss。
- 协议明确把RAFT检索机制重新设计及显式低温过程建模留待基础预测研究之后；本轮不加入检索资产或低温特征。

因此，WP15-B V1.2并未验证相似检索是否有效，也不能将本轮结果解读为检索机制失败。

## 3. Formal selection facts

依据 `13_reports/WP15-B_V1.2_FORMAL_RESULTS_20261126.md`、`SELECTION_RECOMPUTED.json`、`VAL_GUARDRAILS.csv`：
- E0：双Seed Cold-Val raw nMSE均值 0.108872874，正式选择。
- E4：0.108928944，比E0高约0.052%；两Seed通过12项七日Val保护，但没有严格胜过E0。
- E3：0.109459097，比E0高约0.538%；两Seed通过保护，负荷幅度偏差机制指标均有小幅改善，但综合Cold指标未胜E0。
- E2：均值0.103243824，比E0低约5.17%，但Seed42为0.084556090（比同Seed E0低19.31%），Seed3407为0.121931558（比同Seed E0高7.95%）；两Seed分别有2项/4项保护失败，且Seed间差异大，不能按单一均值选中。
- E1：均值0.114555737，比E0高约5.22%；两Seed分别失败7项/5项保护。
- 保护域是V3.1七日Val（前五日Cold-Val、后两日Val-Aux），不是长期Ordinary Val或普通天气泛化认证。Cold-Val五日为连续留出日期，不等于五个独立寒潮事件。

## 4. Preliminary E0 cold-curve error signatures

从E0 C槽、Cold-Val、raw的已归档聚合指标（两Seed）可见：
- Wind：MAE约126.97/167.94，R²约0.876/0.823；Ramp相关约0.308/0.282；峰值时刻误差约13.0/15.2个15min步。整体曲线统计尚可，但局部变化/Ramp响应弱，且逐日幅值与误差波动较大。
- PV有效白天：MAE约81.61/88.72，R²约0.800/0.736；幅值比约0.861/0.870；Ramp相关约0.805/0.795；峰值时刻误差约4.4/4.2步。白天动态相关相对较好，但存在幅值偏小及日间误差。
- Load：MAE约74.91/73.81，R²约0.705/0.733；幅值比约0.873/0.953；Ramp相关约0.149/0.145。负荷短时变化捕捉较弱，且部分日期R²接近或低于0、幅值偏差明显。
- 这些属于聚合指标支持的初步错误画像；尚未逐页视觉审阅本机真实PDF，不能据此宣布完整根因或模型结构故障。

## 5. What the current experiment does and does not establish

已证实：
1. 在冻结V1.2实现、V3.1划分、双Seed与预注册保护/排序规则下，E1–E4没有产生可正式选中的稳定Cold-Val综合增益；E0按协议回退是正确结果。
2. 各机制有局部目标作用：E2两Seed的Wind/Load Ramp MAE下降、PV白天方向不一致；E3负荷幅值偏差小幅改善；E4 Wind nMSE两Seed小幅下降而PV两Seed上升；E1任务间方向不一致。
3. E0仍暴露出Wind/Load Ramp弱、Load幅值/逐日不稳定、PV白天幅值偏小等问题。

尚未证实：
- E0相对Persistence或其他外部基线的绝对优劣；本轮选择矩阵并未提供该比较。
- 上述错误的最终根因（低温样本稀缺、缺少显式低温过程表征、长时域直接预测的平滑/幅值收缩、目标间冲突等目前均为待检验假设）。
- 对独立寒潮事件的泛化能力；Cold-Val仅为一个连续五日留出窗口。

## 6. Data-access boundary and correct 10-PDF subset

依据 `DATA_ACCESS_AND_ARCHIVE_POLICY.md`、`RESTRICTED_ASSET_ACCESS_REGISTER.csv` 与真实图件README：
- 真实PDF包含观测真值与逐点预测，标记 `REAL_RESTRICTED_LOCAL`；`transfer_permission=none`。
- 不上传GitHub，不上传当前ChatGPT对话，不通过PNG/截图转换规避权限；除非研究者先正式修订权限并记录许可来源/范围。
- 图件Manifest已确定10份最适合首轮寒潮诊断的本机文件：每个E0–E4 × Seed42/3407各一份，且均为 `checkpoint=C, domain=Cold-Val, projection=raw, target=all`。它们是寒潮主选C槽的同Seed对照图，而不是任意抽10张。
- 10个figure_id：
  `WP15B-V12-E0-S42__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E0-S3407__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E1-S42__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E1-S3407__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E2-S42__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E2-S3407__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E3-S42__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E3-S3407__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E4-S42__C__Cold-Val__all__raw__forecast_dynamics`
  `WP15B-V12-E4-S3407__C__Cold-Val__all__raw__forecast_dynamics`

## 7. Recommended next step (proposal, not yet executed)

建议先做 `WP15B-V12-CURVE-DIAGNOSTIC-LOCAL-ONLY`：
1. Codex在研究者本机只读审阅上述10份真实PDF，并用同Seed E0进行配对比较；先不展开全部180份。
2. 本机可生成仅本地可见的曲线接触表/对照图；不得上传。
3. 逐日、逐目标标记：水平偏差、幅值收缩/过冲、相位/峰谷时移、Ramp削弱/过冲、日间/过渡段问题、跨目标冲突及Seed一致性。
4. 结合现有聚合指标，不新增预测、不训练、不重算Test、不改变checkpoint选择；如需对本机NPZ做只读计算，严格限定V3.1开发Cold-Val与已有合法预测，不导出逐点数组。
5. 形成可分享的纯文本脱敏诊断报告：只含允许的聚合指标、定性模式、计数、假设/证据/反证/待验证项；不含真值/预测序列、原始点、真实图、截图、NPZ或Checkpoint。
6. 将合规的纯文本报告和本轮日志提交GitHub，ChatGPT基于该报告继续根因分析。不得启动新Fit或后续实验。

本轮仅提出并解释该诊断路线；尚未授权Codex执行新分析工作包，也未新增实验授权。

Final Test: `SEALED`; no new training, inference, Test read, or Test prediction.
