# Codex任务：WP15-B V1.2真实曲线图件有限转移

Task ID: `WP15B-V12-REAL-FIGURE-TRANSFER-20261126`  
Status: `AUTHORIZED_READY_FOR_CODEX`  
Package base HEAD: `af8a3b5450b633c5ec72f53ac58e75d801dab355`  
执行输入：最新main HEAD，必须包含本工作包；回执记录实际输入Commit。  
授权依据：研究者于2026-11-26在当前ChatGPT对话中明确批准；见 [有限共享授权与政策V1.1](../../../05_decisions/2026-11-26_WP15B_REAL_FIGURE_TRANSFER_AUTHORIZATION_AND_POLICY_V1.1.md)。

## 1. 任务性质与职责

只做已完成科研结果的文件复制、PDF页面渲染、SHA256和Git归档。研究者批准上传10份指定PDF原件，并从每份PDF导出第1、2、4页，共30张PNG，供当前ChatGPT视觉审阅。

**这不是实验。** 禁止训练、拟合、预测、推理、指标重算、模型诊断或任何新增实验。不得读取NPZ、Checkpoint、原始天气/功率数据或访问Final Test。Codex只负责文件传递；上传完成后由当前ChatGPT开展科研视觉分析。

## 2. 必读文件

AGENTS.md、HANDOFF.md、RESEARCH_STATUS.md、PROJECT_BINDINGS.md、RESEARCH_RESUME_PROMPT.md、00_governance/TURN_ARCHIVE_AND_CONTINUITY_PROTOCOL_V1.0.md、00_governance/SCIENTIFIC_FIGURE_POLICY_V1.0.md、本任务包PDF_SOURCE_MANIFEST.csv和PNG_PAGE_SELECTION.csv、05_decisions/2026-11-26_WP15B_REAL_FIGURE_TRANSFER_AUTHORIZATION_AND_POLICY_V1.1.md、正式访问登记、12_figures/wp15b_v12/REAL_RESULTS_20261126/README.md、FIGURE_MANIFEST.csv、FIGURE_SHA256_AUDIT.csv、07_src/wp15b_v12_figures/render.py、08_configs/wp15b_v12_figures/OUTPUT_CONTRACT.md。

先同步最新main HEAD。若HEAD已前进，保留并合并其他窗口事实；不得reset、force push、覆盖他人提交或冻结运行目录。冲突时先停下报告。

## 3. 唯一允许资产及本机定位

仅处理PDF_SOURCE_MANIFEST.csv中的10份PDF，身份为E0–E4 × Seed42/3407、checkpoint C、Cold-Val、raw、all、2022-12-13至17。

本机目录名称：`RAFT_WP15B_V12_REAL_FIGURES_LOCAL_20261126`。读取该目录中的`LOCAL_ACCESS.json`获取原始映射，按映射定位PDF。不得猜测路径、重命名或用其他文件替代。目录或映射不存在/不唯一时立即停止，不要求重跑实验。

## 4. 源PDF核验

10份全部核验后再上传：文件名、字节数、SHA256与PDF_SOURCE_MANIFEST.csv、访问登记及FIGURE_SHA256_AUDIT.csv一致；PDF可读且恰好9页。任一缺失、SHA不符或页数异常，停止并报告，不得找替代文件。

10份PDF登记总大小2,290,563 bytes（约2.18 MiB）；以本机实际核验值为准。上传前后PDF SHA必须完全相同。

## 5. 仅导出30张PNG

严格按PNG_PAGE_SELECTION.csv导出每份PDF的：
- 第1页：五天逐日H96曲线；
- 第2页：连续五日趋势；
- 第4页：日内Ramp曲线。

建议180 dpi，保持页面比例、完整画布、坐标轴、图例、文字和曲线。只做页面栅格化；不得裁剪、拼接、重绘、平滑或更改颜色/坐标。不得导出第3、5–9页，不得制作90张PNG、接触表、缩略图、截图或视频。单张PNG超过10 MiB时可降到150 dpi并记录原因。不得OCR或从图片反算逐点值。

优先使用本机已安装的PyMuPDF/pdftoppm等工具，不使用在线转换网站。若需轻量导出脚本，提交至`07_src/wp15b_v12_figures/transfer_selected_pdf_pages.py`，不需要新增复杂测试框架。

## 6. 仓库路径

PDF：`12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/pdf/`  
PNG：`12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/png/`

文件名严格匹配清单。不要放入原始数据、模型、Test或其他实验目录；普通Git提交即可，无需为这批小文件启用LFS。不得使用Release、Issue附件、Actions Artifact、Gist或其他服务。

## 7. 上传后登记

新增：
1. `CHATGPT_VISUAL_REVIEW_MANIFEST.csv`：30行，含figure_id、source_pdf、source_pdf_sha256、page_number、page_role、repo_path、bytes、sha256、dpi、status。
2. `ASSET_TRANSFER_RECEIPT.json`：任务ID、输入/输出Commit、10/10源PDF核验、10/10上传、30/30导出/上传、逐文件SHA、页数/页码及无训练/推理/NPZ/Checkpoint/Test访问声明。
3. 更新RESTRICTED_ASSET_ACCESS_REGISTER.csv：10条PDF保持本次授权值；新增30条PNG派生资产行，登记路径、实际大小、SHA、源PDF/页码及同一授权值。不得改动其他资产权限。
4. 更新本目录README、12_figures/wp15b_v12/README.md、Codex执行日志、HANDOFF、RESEARCH_STATUS和CHANGELOG。

检查Git diff，确认没有其他PDF/PNG、NPZ、Checkpoint、原始数据、临时文件、绝对路径或凭据。

## 8. 禁止事项与停止条件

禁止读取/复制NPZ、Checkpoint、原始数据；禁止训练、拟合、推理、重算指标；禁止Final Test访问；禁止上传其他186份PDF、未选60页PNG及任何其他真实图件；禁止修改冻结协议、数据划分、模型、Seed、Checkpoint选择和正式结果；禁止视觉诊断或启动后续实验。

遇到源文件缺失、SHA不符、页面异常、目录映射不唯一、授权外内容混入或远端HEAD竞争，立即停止并报告，不扩大范围、不强推。

## 9. 远端验收与最终回执

提交前核对main HEAD，正常fast-forward，不强推。推送后核验远端HEAD等于输出Commit；逐文件核验10 PDF + 30 PNG存在、大小和SHA；抽样读取PNG确认可解码；回读访问登记、README、Manifest、Receipt、HANDOFF和STATUS。

最终回复Task ID、输入/输出Commit、10份PDF源SHA及上传SHA、30张PNG页码/dpi/大小/SHA/路径、总上传字节数、权限登记核验、远端逐文件验收、无训练/推理/NPZ/Checkpoint/Final Test访问证据、未完成项和恢复方式。
