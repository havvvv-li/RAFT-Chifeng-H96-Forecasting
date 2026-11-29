# WP17 V1.0 人工启动前置检查失败审阅｜2026-11-29
Task ID: WP17-V1-LAUNCH-PREFLIGHT-FAILURE-20261129
Input HEAD: 5d0358a7c2061b4c775c69a8d4c78289b512f19f
结论：LAUNCH_ABORTED_BEFORE_FIT / LIKELY_GIT_EXECUTABLE_NOT_FOUND / HUMAN_RUN_REQUIRED / FIT=0/6（截图Status证明）。
## 用户提供的PowerShell截图事实
- -Mode status成功返回6个注册Fit均为NOT_STARTED；lock_held=false；owner=null；formal_launch=HUMAN_ONLY；final_test=SEALED。
- 随后正式命令在campaign_wp17.py line 32 verify_release处失败，调用subprocess.run(['git','merge-base','--is-ancestor',r['input_commit'],'HEAD'],cwd=ROOT,check=True,capture_output=True)。
- Python traceback为FileNotFoundError [WinError 2] 系统找不到指定的文件；未进入run_fit。
- 顶部PowerShell profile.ps1 ExecutionPolicy PSSecurityException与本次命令无关：正式命令使用-NoProfile -ExecutionPolicy Bypass，且status已成功。
## 独立源码核对
远端main HEAD 5d0358a7c2061b4c775c69a8d4c78289b512f19f。Run-WP17.ps1调用D:/ProgramData/anaconda/envs/pytorch/python.exe。campaign_wp17.py的ROOT=Path(__file__).resolve().parents[2]，cwd预期为仓库根目录。verify_release执行顺序为Release manifest SHA、27个release文件SHA、44个冻结文件SHA、Python/Torch/CUDA/GPU指纹，然后执行Git ancestry子进程。Traceback显示已到line 32，因此前述SHA、环境和GPU检查已通过；WinError 2发生在Windows CreateProcess启动子进程时。由于cwd是入口脚本的仓库父目录，最可能原因是Python继承的PATH未包含git.exe，裸命令git无法解析。截图不能绝对排除ROOT cwd异常，修复前Codex需显式检查ROOT.exists/is_dir及git executable resolution，不能未经检查就认定。
## 运行影响
verify_release在campaign_wp17.py line 182的OUT.mkdir、锁创建、Development实例化、run_fit之前调用；故本次未启动真实模型数据载入/forward/backward/Optimizer/Fit，六Fit仍NOT_STARTED，未产生正式训练输出，Final Test仍SEALED。Status报告锁空闲。未损坏Release或Checkpoint；不需要resume。
## 修复要求（Codex待执行）
1. 同步最新main并读取本报告、AGENTS/HANDOFF及WP17 release/验收规则。
2. 仅修复Windows Git executable discovery：优先shutil.which('git')；若None，安全检查常见Git for Windows绝对路径（ProgramFiles/Git/cmd/git.exe、ProgramFiles/Git/bin/git.exe、ProgramFiles(x86)以及Path.home()/AppData/Local/Programs/Git/cmd/git.exe等）；可用环境变量明确覆盖但不把绝对路径写死到用户私密信息。找到后以绝对exe路径执行原始参数；若找不到，给出清晰诊断及where.exe/git候选路径，不降级或跳过祖先检查。
3. 在调用前检查ROOT存在、为目录、包含预期.git工作树（支持worktree的git rev-parse --show-toplevel可另行校验）；捕获并区分FileNotFoundError、CalledProcessError、cwd问题。不得把非祖先或Git失败当作PASS。
4. 保持Release祖先校验语义、input_commit、Release身份、模型源码、配置、六Fit矩阵、训练预算、数据划分、Seed、人工启动门禁、Final Test封存全部不变。仅对工程启动器/验证代码和必要测试作最小修复。
5. 增加Windows合成验收：Git在PATH、Git仅在已知绝对路径/显式配置、Git不存在、cwd不存在、input_commit非祖先等用例；确认Git ancestry通过/失败语义正确。仅可合成Git仓库，不加载冻结真实数据、不做真实模型forward/backward、不更新Optimizer、不执行Fit、不访问Test载荷。
6. 修改后必须重算所有release hashes和Release manifest SHA256，重做必要合成验收及环境验证，签发新的唯一Release SHA和新的人工formal/resume命令；旧SHA不得继续作为新版本签发命令。同步更新RUN_COMMANDS、报告、SHA清单、HANDOFF、RESEARCH_STATUS、CURRENT_RUN_STATUS、逐轮日志并推送远端回读。
7. 不启动formal/resume；不代替研究者运行。修复验收完成前用户不要重试formal命令。
## 当前状态
ENGINEERING_PATCH_REQUIRED / FIT_NOT_STARTED / NO_REAL_TRAINING / HUMAN_LAUNCH_ONLY / FINAL_TEST_SEALED。
