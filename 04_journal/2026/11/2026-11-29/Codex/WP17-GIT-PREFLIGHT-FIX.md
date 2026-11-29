
## 2026-11-29 · WP17 Windows Git启动预检修复（当前有效）

Task ID WP17-GIT-PREFLIGHT-FIX-20261129；输入c3760b8ad75aeebd709a2ea09db14681c1ef5f5e。仅修复verify_release的Git发现与ROOT/工作树/祖先门禁错误分类；优先shutil.which，回退Windows常见位置及当前用户Codex内置Git，以绝对路径调用，不跳过祖先检查。7项合成Git验收PASS。当前ROOT为预期仓库根目录；研究者失败进程PATH未保存，故不伪称已还原该进程环境。模型、数据、矩阵、初始化、E0、选模和训练预算未改变。

重新签发Release SHA256：b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a；旧f73040e2…启动签发值已被取代。完整报告、SHA清单、Windows测试和当前formal/resume/status命令：13_reports/wp17_cpa_v1/GIT_PREFLIGHT_FIX_20261129/。状态ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO。Codex未运行formal/resume、真实forward/backward、Optimizer更新或Test载荷读取；Final Test SEALED。正式运行仍由研究者本人执行；此前失败在Fit之前，首次启动应使用新formal命令。后续诊断补证仍按既定权限，非本轮修复范围。
