from pathlib import Path
from hashlib import sha256
from zipfile import ZipFile,ZIP_DEFLATED
import csv,re
r=Path(__file__).resolve().parent
a=Path(r'C:\Users\fudih\Downloads\WP11_RUN_CODEX_WORKPACKAGE_V1_0_20261123.zip')
orig=r.parent/'WP11_20261123.zip'
h=lambda b:sha256(b).hexdigest()
bad='6a4a97880cf46eccc3c933dbe810f6fbe16d7bc838e558562e7af8358bf1d39f22'
good='6a4a97880cf46eccc3c933dbe810f6fbe16d7bc838e5585629e7084485289c31'
assert h(orig.read_bytes())=='ecf9c87e396ae30db2c881c8d3658109605e9d91e7f9e57a9d234f2598ab1786'
with ZipFile(orig) as z:
    assert h(z.read('WP11_CANDIDATE_CONFIGS.yaml'))==h((r.parent/'WP11_20261123/WP11_CANDIDATE_CONFIGS.yaml').read_bytes())==good
with ZipFile(a) as z:
    members={Path(x).name:z.read(x) for x in z.namelist() if not x.endswith('/')}
for line in members.pop('10_SHA256_MANIFEST.txt').decode().splitlines():
    sig,f=line.split('  ',1);assert h(members[f])==sig
out=r/'workpackage_v1_1';out.mkdir(exist_ok=True)
changes=[]
for name,data in members.items():
    s=data.decode('utf-8-sig').replace(bad,good).replace('Python 3.11','Python 3.10.18').replace('expected_python: "3.11"','expected_python: "3.10.18"')
    if name=='01_WP11_RUN_PROTOCOL_V1.0.md':
        p=s.index('## 2.'); q=s.index('## 3.')
        s=s[:p]+"""## 2. MANUAL_LAUNCH_REQUIRED

研究范围已批准，仅限白名单 12 项。Codex 只完成 P0–P3；通过全部门槛后交付命令并停止，由研究者在普通 PowerShell 主动运行。签发或重复审批不作为启动前提。任一关键门槛失败，正式 Fit 为零。本批结束即停止，不派发其他阶段。正式命令必须包含 WP11-LR1E4-FIRST12。

"""+s[q:]
    if name=='03_CODEX_EXECUTION_PROMPT.txt':
        s='MANUAL_LAUNCH_REQUIRED。Codex 完成 P0–P3 后交付固定白名单命令并停止。研究者亲自运行。按协议保留全部训练、封存和失败停止规则。\n'
    replacements={
       '自动执行第一批 12 项正式拟合':'交付命令，由研究者启动第一批 12 项正式拟合',
       '自动执行本协议规定的第一批 12 项':'由研究者手动执行第一批 12 项',
       '自动执行 `04_FIRST_BATCH_12_FIT_IDS.csv`':'由研究者手动执行 `04_FIRST_BATCH_12_FIT_IDS.csv`',
       '自动执行这 12 项':'交付这 12 项的启动命令并停止',
       '若 Codex 可以直接运行，则按 P4 执行；若本地执行权限/终端策略要求研究者启动，则输出唯一、无占位符的 PowerShell 命令，等待研究者执行，不得伪造已启动。':'Codex 不运行 P4。交付唯一、无占位符的 PowerShell 命令，等待研究者执行。',
       'auto_execute_after_all_gates_pass: true':'launch_mode: MANUAL_LAUNCH_REQUIRED',
       '随后执行第一批 12 个正式 Fit':'随后由研究者手动执行第一批 12 个正式 Fit',
       '执行 `04_FIRST_BATCH_12_FIT_IDS.csv` 的 12 个正式 Fit。':'由研究者执行 `04_FIRST_BATCH_12_FIT_IDS.csv` 的 12 个正式 Fit。',
       '若 Dry-run 通过且第一批已运行：完成 12 项后停止，等待研究者审阅。':'若 Dry-run 通过：Codex 提供启动命令后停止。用户启动的批次在完成 12 项后停止。',
    }
    for x,y in replacements.items():s=s.replace(x,y)
    s=s.replace('**本任务已授权自动执行**','**由研究者在本地手动执行**')
    assert '自动执行' not in s and 'Python 3.11' not in s,(name,[l for l in s.splitlines() if '自动执行' in l])
    if name.endswith('.md'):
        s=s.replace('工作包 V1.0','工作包 V1.1').replace('WP11-RUN 正式执行协议 V1.0','WP11-RUN 正式执行协议 V1.1')
        if name[:2] in ('00','01','02','09'):
            s += '\nV1.1 执行方式为 MANUAL_LAUNCH_REQUIRED。Codex 仅办理 P0–P3，不调用正式入口。\n'
    if name.endswith('.yaml'):s=s.replace('WP11_RUN_V1.0','WP11_RUN_V1.1')
    if name=='00_START_HERE.md':s=s.replace('01_WP11_RUN_PROTOCOL_V1.0.md','01_WP11_RUN_PROTOCOL_V1.1.md').replace('02_CODEX_TASKBOOK_WP11_RUN_V1.0.md','02_CODEX_TASKBOOK_WP11_RUN_V1.1.md')
    dst=name.replace('V1.0','V1.1')
    b=s.encode('utf-8');(out/dst).write_bytes(b)
    changes.append((name,dst,h(data),h(b)))
with (r/'V1_0_TO_V1_1_HASH_DIFF.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['original','revised','original_sha256','revised_sha256']);w.writerows(changes)
files=sorted(out.iterdir())
(out/'10_SHA256_MANIFEST.txt').write_text(''.join(f'{h(p.read_bytes())}  {p.name}\n' for p in files),encoding='utf-8')
with ZipFile(r/'WP11_RUN_V1_1_WORKPACKAGE.zip','x',compression=ZIP_DEFLATED) as z:
    for f in sorted(out.iterdir()):z.write(f,f.name)
print('V1.1',len(changes),'files',good)

