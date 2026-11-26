# WP15-B V1.2 曲线诊断工作包（本机只读 / 不外传）

- Task ID: `WP15B-V12-CURVE-DIAGNOSTIC-LOCAL-ONLY-V1.0`
- Status: `PREPARED_NOT_AUTHORIZED`
- Input main HEAD: `4dd10bd71732e88c6dd77a04353fffe4d91f4118`
- Protocol: WP15-B V1.2 + SPLIT V3.1 + Dual-Seed Addendum（冻结，不修改）
- Purpose: 对已完成开发域预测的10份真实PDF进行本机只读视觉诊断
- Final Test: `SEALED`

## 1. 决策

研究者询问是否把10份真实PDF提交GitHub并由当前ChatGPT审阅。结论：**不上传真实PDF**。正式访问登记中这类真实图件的 `transfer_permission=none`，正式数据归档政策也明确禁止上传含观测/预测的真实PDF/PNG、截图、逐点数组、NPZ及Checkpoint。GitHub Private并不豁免该规则；GitHub连接器也不支持直接读取二进制PDF作为可视内容。

采用替代路线：Codex在研究者本机对原PDF做只读审阅，原PDF及任何含真实曲线的派生图均留在本机；仅将经逐项检查的脱敏聚合文字报告、审计元数据提交GitHub。当前ChatGPT审阅该脱敏报告和已有合法聚合指标，进行科研判断。ChatGPT不会声称直接看过原PDF。

本工作包只定义任务，不代表执行授权。研究者须在ChatGPT对话中另行明确批准 Codex 执行本机只读诊断后，方可运行。

## 2. 必须阅读的输入

1. `AGENTS.md`
2. `HANDOFF.md`
3. `RESEARCH_STATUS.md`
4. `PROJECT_BINDINGS.md`
5. `00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md`
6. `00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md`
7. `06_workpackages/wp15b_v12/WP15B_V12_RESULTS_ARCHIVE_20261126/DATA_ACCESS_AND_ARCHIVE_POLICY.md`
8. `10_experiments/WP15-B/V1.2/SPLIT_V3.1/2026-11-26_FORMAL/RESTRICTED_ASSET_ACCESS_REGISTER.csv`
9. `12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md`
10. `12_figures/wp15b_v12/REAL_RESULTS_20261126/FIGURE_MANIFEST.csv`
11. `12_figures/wp15b_v12/REAL_RESULTS_20261126/FIGURE_SHA256_AUDIT.csv`
12. `04_journal/2026/11/2026-11-26/ChatGPT/WP15B-V12-CURVE-DIAGNOSTIC-PLAN.md`

必须同步最新main HEAD；本工作包的输入Commit是上面记录的 `4dd10bd71732e88c6dd77a04353fffe4d91f4118`。若main已前进，先同步并核对是否有Codex/其他窗口新增事实，不得重置、强推或覆盖。

## 3. 唯一允许审阅的10份文件

只审阅下列 `figure_id` 对应的PDF，且必须同时满足：

- checkpoint = `C`
- domain = `Cold-Val`
- projection = `raw`
- target = `all`
- arm = E0/E1/E2/E3/E4
- seed = 42 或 3407

```text
WP15B-V12-E0-S42__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E0-S3407__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E1-S42__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E1-S3407__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E2-S42__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E2-S3407__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E3-S42__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E3-S3407__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E4-S42__C__Cold-Val__all__raw__forecast_dynamics
WP15B-V12-E4-S3407__C__Cold-Val__all__raw__forecast_dynamics
```

从本机真实图件根目录的 `LOCAL_ACCESS.json` 和仓库Manifest解析实际路径；禁止猜测、重命名、移动或复制源PDF。逐文件核对 figure_id、源路径、字节数、SHA256 与正式访问登记。任一文件缺失、哈希不符、映射不唯一或访问登记冲突，立即停止该文件并报告，不得改用其他图件补位。

## 4. 本机诊断内容

逐页核对PDF实际页面、日期、目标、图例、单位、横纵轴和时间连续性；不要预设页数或数据点数量。只做视觉诊断，不反算/导出真实点值。

按 Wind、PV、Load 分目标记录：

- 水平/基线偏差：整体偏高、偏低或无明显系统偏差；
- 幅值：振幅收缩、过冲、峰谷幅值失配；
- 相位：峰值/谷值时移、日内变化出现过早或过晚；
- 动态：Ramp被平滑、Ramp过冲、方向错误、突变响应迟缓；
- Wind：爬坡/回落、峰谷与局部波动；
- PV：夜间、日出/日落过渡、白天峰值、负值或截断现象；只描述图上可见内容，不重新定义物理掩码；
- Load：早晚峰、日内平台、突变和波动幅度；
- Seed稳定性：同一arm两Seed是否出现相同或相反模式；
- 相对E0差异：E1–E4只与同Seed的E0配对比较，不跨Seed拼接、不只挑最好Seed。

每个观察项标注 `NONE / MILD / MODERATE / SEVERE / UNCERTAIN`，并记录视觉证据所在的本机PDF页码。若坐标尺度、图例或渲染质量不足以判断，标记UNCERTAIN，不得猜测。

## 5. 输出合同

### 5.1 本机受限输出（不得提交GitHub或发送到ChatGPT）

放在单独的本机 `LOCAL_ONLY/WP15B_CURVE_DIAGNOSTIC_V1.0/` 目录：

- 原PDF只读，不修改；
- 可选本地缩略接触表/页面渲染图；
- 逐PDF、逐页、逐目标详细视觉观察记录；
- 本地详细审阅表和本机路径映射。

这些内容可能暴露真实观测/预测轨迹，必须继续按受限资产管理；不得上传、附件发送、截图转存或通过其他服务传输。

### 5.2 可提交GitHub的脱敏输出

在本机生成后逐文件检查，确认不含真实曲线/点值/逐点预测/真值/可逆数据后，才可提交：

1. `SANITIZED_CURVE_DIAGNOSTIC_REPORT.md`：仅写跨5日、三目标、两Seed、五实验臂汇总的模式计数、方向性观察、证据与反证、局限和待检验假设。不得列出逐日真实序列或逐点值。
2. `SANITIZED_AUDIT_RECEIPT.json`：任务ID、输入Commit、10个figure_id、核验通过/失败数量、审阅完成数量、输出脚本版本/哈希、无Fit/推理/Test访问声明；不含PDF内容或本机绝对路径。
3. 更新本轮Codex工程日志、HANDOFF、必要状态和CHANGELOG。

若某个观察只能通过展示真实曲线或逐点数据说明，则保留在LOCAL_ONLY详细记录，不得写入共享报告。

## 6. 禁止事项

- 不得把10份PDF提交GitHub（包括LFS、Release、Issue附件、PR附件、Actions Artifact、Wiki、Gist）。
- 不得上传由PDF生成的PNG/JPG/SVG、截图、缩略图、接触表或视频。
- 不得上传/粘贴真实曲线、真值/预测序列、逐点表格、NPZ、Checkpoint或包含这些信息的日志。
- 不得把受限资产先提交后删除；不得用压缩包、编码、Base64或重命名规避。
- 不得访问原始训练数据、天气/功率逐点文件或Final Test。
- 不得新增预测、推理、训练、拟合、重选Checkpoint或改变E0正式选择。
- 不得修改V3.1、WP15-B V1.2、Seed、日期划分、模型、损失、标准化、PV掩码或结果。
- 不得根据视觉观察直接启动新实验。
- 不得把5个连续Cold-Val日期描述为5个独立寒潮事件。
- 不得将本机视觉诊断表述成ChatGPT直接查看了PDF。

## 7. 合成测试与停止条件

如新增诊断脚本，先用人工构造的合成PDF/假数据验证文件识别、图例/页码读取、标签枚举、脱敏过滤和输出合同；合成内容必须标记 `SYNTHETIC`。不得用真实PDF替代合成测试样本。

出现以下情况立即停止：输入HEAD不匹配且无法安全rebase；源文件SHA不符；访问权限不明确；本机图件目录无法唯一定位；PDF无法正确渲染；诊断需要读取受限NPZ/源数据；脱敏报告无法可靠排除逐点泄露。

## 8. 验收

- 10/10指定figure_id已核对身份；缺失/异常如实报告；
- 仅本机只读访问；源PDF SHA前后不变；
- 10份文件的实际页数、目标/日期/轴/单位信息均有审阅记录；
- 每个arm × seed × target均有明确观察或UNCERTAIN；
- E1–E4均按同Seed配对E0，不混Seed；
- 本机详细材料与共享脱敏材料严格分离；
- 共享报告经逐文件内容审计，无点值/序列/图像/路径泄露；
- 无Fit、推理、Test访问或协议更改；
- 提交GitHub前再次核对main HEAD，非强推提交，完成远端回读。

## 9. Codex完成后必须回复

报告 Task ID、输入/输出Commit、实际本机源文件核验数量、PDF页数、10份审阅完成情况、目标×Seed覆盖矩阵、局部模式统计、UNCERTAIN项、共享文件列表及逐文件脱敏审计结果、源PDF SHA前后核验、无训练/推理/Test访问证据、未完成事项。不能只报告“完成”。
