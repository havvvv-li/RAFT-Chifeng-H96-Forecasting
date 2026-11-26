# WP15B-V12-REAL-FIGURE-TRANSFER-20261126

- 日期：2026-11-26。分支：main。
- Input Commit：f9f392f5cefcefb47379d7fc016f4bf7f3b2d472。
- 授权：10 份 PDF 原件及每份第 1、2、4 页的 PNG，仅限私人仓库和当前 ChatGPT 视觉审阅。
- 通过 LOCAL_ACCESS.json 的 real_figures 字段定位源文件。对 10 份源文件核对授权清单、正式访问登记及原图件 SHA256 审计，并经 Poppler 核验每份 9 页。
- 逐字节复制 PDF。按页面白名单用 Poppler 以 180 dpi 转换，Pillow 逐图完整解码并检查尺寸和分辨率。PNG pHYs 以整数像素/米保存，Poppler 写入值对应 179.9844 dpi，验收容差为一个 pHYs 单位。
- 三十条派生 PNG 登记使用本轮授权值，既有权限条目保留。二进制资产合计 11,453,618 字节。
- 图件和审计：[图件目录](../../../../../12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/README.md)及[远端回执](../../../../../12_figures/wp15b_v12/REAL_RESULTS_20261126/CHATGPT_VISUAL_REVIEW/ASSET_TRANSFER_RECEIPT.json)。
- 本轮只读取授权 PDF 和相关元数据。训练、预测、推理、指标重算、NPZ、Checkpoint、原始数据及 Final Test 访问均为零。Final Test SEALED。
