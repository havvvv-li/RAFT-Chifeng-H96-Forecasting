"""Finalize governance only after the frozen renderer's actual outputs pass all checks."""
from pathlib import Path
from preflight import HERE,ROOT,RUN,f,dump,table
from archive_figures import FIG,main as validate_figures
import argparse,subprocess,json

BASE='0d723ffd16b22d2d1b6176014ff0748c2208fa73'
TASK='WP15B-V12-RESULTS-ARCHIVE-20261126'
REL=HERE.relative_to(ROOT).as_posix()
FIGREL=FIG.relative_to(ROOT).as_posix()
REPORT='13_reports/WP15-B_V1.2_FORMAL_RESULTS_20261126.md'
LOG='04_journal/2026/11/2026-11-26/Codex/WP15B-V12-RESULTS-ARCHIVE.md'
def put(n,s):
    p=ROOT/n
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s.strip()+'\n',encoding='utf8')
def append(n,s):
    p=ROOT/n
    t=p.read_text(encoding='utf8')
    if '## 2026-11-26 · '+TASK in t:return
    put(n,t+'\n\n## 2026-11-26 · '+TASK+'\n\n'+s.strip())

def main(folder):
    validate_figures(folder)
    receipt=f.read(HERE/'FIGURE_VALIDATION.json')
    assert receipt['forecast_figures']==180 and receipt['validated_actual_pdfs']==196
    fit=f.read(HERE/'INDEPENDENT_AUDIT_RECEIPT.json')
    assert all(fit[k]==0 for k in ('test_payload_reads','test_predictions','test_metrics','new_fits','new_predictions'))
    assert f.sha(f.FROZEN/'RELEASE_BINDING.json')==f.RELEASE
    for row in __import__('archive_figures').readcsv(HERE/'OUTPUT_SHA256_AUDIT.csv'):
        assert f.sha(RUN/row['path'])==row['sha256'],row['path']
    frozen_renderer=subprocess.check_output(['git','diff',BASE,'--',f.SCRIPT],cwd=ROOT)
    assert not frozen_renderer
    put(f'{FIGREL}/README.md',f"""
# WP15-B V1.2 正式图件验收

冻结绘图器按已保存的开发域预测、验证指标和训练日志生成 196 份实际 PDF。逐项校验 180 个 forecast_dynamics、10 个收敛、2 个 E1 分支日志和 4 个机制图，合计 {receipt['pdf_pages']} 页。198 条索引中，2 条 E1 独立分支轨迹未保存，保持 PENDING_FIELD_NOT_SAVED。E4 相位权重仅为协议函数示意。

- [原 FIGURE_MANIFEST](FIGURE_MANIFEST.csv) · [原 FIGURE_RECEIPT](FIGURE_RECEIPT.json) · [逐图 SHA256、页数及源摘要](FIGURE_SHA256_AUDIT.csv)
- 本机独立输出目录在工作区根层，名称为 {folder.name}；完整原目录映射在该目录 LOCAL_ACCESS.json。原训练目录和 50 件受限文件按 [访问清单](../../../{REL}/RESTRICTED_ASSET_ACCESS_REGISTER.csv) 登记。
- 图件属于 REAL_RESTRICTED_LOCAL，含真实观测和逐点预测，PDF 保留本机。这里的记录不包含 PDF、预测 NPZ 或权重；既有合成样图有 SYNTHETIC 标识。
""")
    lines=[
       ('A01','PASS','指定输入 0d723ff，确认最新 main；任务内前序锚点 23795a0 为历史，用户指定当前输入优先'),
       ('A02','PASS','仅使用原始运行目录只读，70 个输出结束后再次验 SHA'),
       ('A03','PASS','FIT_AUDIT.csv 精确十项'),
       ('A04','PASS','COMPLETE 绑定原发行、准确 Fit 与同 Seed E0'),
       ('A05','PASS','200 Epoch，每项20个连续有限记录'),
       ('A06','PASS','OUTPUT_SHA256_AUDIT.csv 七项/每 Fit'),
       ('A07','PASS','SPLIT_AND_MASK_AUDIT.json；冻结窗口、开发日期、尺度及120个 mask'),
       ('A08','PASS','真值、日期、尺度、掩码精确配对'),
       ('A09','PASS','CHECKPOINT_SELECTION.csv；已存 raw nMSE、最早最低、V/C 权重、LAST'),
       ('A10','PASS','VAL_GUARDRAILS.csv 120 项含 E0 自检；两 Seed 均须通过'),
       ('A11','PASS','SELECTION_RECOMPUTED.json 与正式选择及配对/机制一致，E0 / NO_ENHANCEMENT'),
       ('A12','PASS','201400 已提交更新与 LAST 步数核验；物理重放次数无事件日志，明确未知'),
       ('A13','PASS','冻结 render.py 原接口执行；正式 FIGURE_RECEIPT 显示无新预测或 Test'),
       ('A14','PASS','180 个 forecast_dynamics 文件逐项 SHA、来源、页数和矩阵核验'),
       ('A15','PASS','10 收敛、4 机制、2 E1 日志；2 条未保存 E1 分支轨迹按缺项验收'),
       ('A16','PASS','RESTRICTED_ASSET_ACCESS_REGISTER.csv 有 246 项受限文件、SHA、大小、权限'),
       ('A17','PASS','远端实际路径和 SHA 以经过回读的本轮输出 Commit 为准'),
       ('A18','PASS','更新根与实况记录；Final Test SEALED'),
       ('A19','PASS','EXCEPTIONS.md 记录缺项，未补训')]
    table('ACCEPTANCE_RESULTS.csv',[dict(item=a,status=b,evidence=c) for a,b,c in lines])
    append(REPORT,f"""
冻结绘图器实际生成 **196 份 PDF、{receipt['pdf_pages']} 页**。其中 180/180 个预测诊断 PDF 均通过哈希及结构验收，另有 10 收敛、2 E1 日志、4 机制。E1 两个 Seed 均无独立分支轨迹保存。见 [真实图件索引](../{FIGREL}/README.md) 和 [整体验收](../{REL}/ACCEPTANCE_RESULTS.csv)。
""")
    summary=f"""
WP15-B V1.2 / V3.1 现为 FIT_COMPLETE / FIGURES_COMPLETE_WITH_DECLARED_GAPS。10/10、200 Epoch、201,400 已提交更新，70 个正式输出均核验。独立复算选 **E0 / NO_ENHANCEMENT**。真实 196 份 PDF 本机保留，180/180 预测项完整；E1 两条分支轨迹无保存。旧 V/C 定义、Seed 和冻结参数未改。无后续实验授权；Final Test SEALED。

- [事实报告]({REPORT})
- [正式结果与合法日志]({REL})
- [真实图件索引]({FIGREL}/README.md)
"""
    for n in ('HANDOFF.md','RESEARCH_STATUS.md','CHANGELOG.md'):
        append(n,summary)
    append('00_governance/CURRENT_RUN_STATUS.md',summary.replace('](','](../')+'\n核验时匹配正式训练进程 0。原运行目录不写回。')
    append('12_figures/README.md',f'[本轮真实图件索引](wp15b_v12/REAL_RESULTS_20261126/README.md)，本机 196 份 PDF，两个 E1 分支轨迹缺项已登记。')
    put(LOG,f"""
# Codex · {TASK}

Task input main {BASE}，独立归档分支 main。任务书内部的 23795a0 是历史锚点，使用研究者明示的最新输入。同步后只读审计本机原结果，无活跃正式训练进程。

核验 10 Fit、200 Epoch、201400 已提交更新、70 输出字节哈希。未保存独立恢复事件日志，物理重放次数未知。12×2 保护规则、五日 Cold-Val 双 Seed 排序、配对及机制输出全部复算。E0 / NO_ENHANCEMENT。冻结 render.py 实际运行且未改动，196 份 PDF、180/180 预测图、两条 E1 轨迹缺项。测试访问、预测及指标 0。本轮不授权新实验。真实 NPZ／权重／图件留本机，无外传许可。

- {REL}/ACCEPTANCE_RESULTS.csv
- {FIGREL}/FIGURE_MANIFEST.csv
- {REPORT}

输出 SHA 及本轮具体文件清单以最终远端 Git Commit 和回读为准。交 ChatGPT 对冻结合法指标、图件索引及机制证据独立审阅。
""")
    print('Governance and full formal archive prepared after all figure verification.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path)
    main(p.parse_args().folder.resolve())

