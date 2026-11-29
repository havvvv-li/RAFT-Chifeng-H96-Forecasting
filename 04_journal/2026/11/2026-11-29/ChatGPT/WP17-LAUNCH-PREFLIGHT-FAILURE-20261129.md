# WP17人工启动前置检查失败记录｜2026-11-29
Task WP17-V1-LAUNCH-PREFLIGHT-FAILURE-20261129
Input 5d0358a7c2061b4c775c69a8d4c78289b512f19f
用户截图显示Status成功：六Fit NOT_STARTED，lock=false，owner=null，HUMAN_ONLY，Final Test SEALED。Formal在campaign_wp17.py verify_release的subprocess.run(['git','merge-base',...],cwd=ROOT)处FileNotFoundError WinError2，发生在OUT.mkdir和任何run_fit之前。远端源码核对显示PowerShell wrapper使用固定Python环境，ROOT为入口脚本parents[2]；SHA/冻结资产/Python-Torch-CUDA-GPU校验顺序均在Git子进程前，traceback已到Git调用。最可能是Git executable不在继承PATH；仍要求Codex检查ROOT和git路径以排除cwd原因。顶层profile执行策略提示与-NoProfile Bypass命令无关。
正式Fit=0/6，未发生真实数据载入、模型前向/反向、优化器更新或Fit；无需resume，未损坏checkpoint；Final Test SEALED。已登记Codex最小修复、Windows合成测试、release重签和新命令要求；禁止跳过Git祖先校验，禁止Codex启动正式Fit。详见11_reviews/2026-11-29_CHATGPT_WP17_LAUNCH_PREFLIGHT_FAILURE.md。
