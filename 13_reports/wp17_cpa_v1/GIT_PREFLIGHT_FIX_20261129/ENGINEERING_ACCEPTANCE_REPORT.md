# Windows launch preflight repair acceptance
Task ID: WP17-GIT-PREFLIGHT-FIX-20261129
Input main: c3760b8ad75aeebd709a2ea09db14681c1ef5f5e
Status: ENGINEERING_READY / HUMAN_RUN_REQUIRED / FIT_COMPLETE=NO

ROOT exists and resolves to the expected repository top-level. Current tool-shell PATH finds Codex bundled Git; standard Program Files / user Programs Git paths were absent. The failed researcher process PATH was not captured, so PATH absence remains the supported likely explanation rather than a reconstructed fact. An empty-PATH synthetic test now succeeds using an absolute executable.

Only campaign verify_release's Git call is replaced by the stdlib git_preflight helper. It checks ROOT, prefers shutil.which, checks common Windows installation locations then the installed Codex Git location under the current user home, executes the absolute executable, verifies rev-parse --show-toplevel equals ROOT, and retains merge-base --is-ancestor with the original input_commit. Missing Git, invalid cwd, invalid/wrong worktree, non-ancestor and other Git failures are distinct blocking errors. No result is downgraded to PASS.

All seven synthetic Git tests PASS, including all five required scenarios. No model modules were imported by the tests. The extra checks cover a bare repository and incorrect top-level. Test attempts initially exposed environment restoration in unittest.patch.dict losing Git's empty GIT_CONFIG_VALUE variable; the test now restores PATH alone without clearing the environment. Existing acceptance/benchmark evidence is inherited; no model tests were rerun because model execution is outside this repair authorization.

The original release manifest's files were checked unchanged except the intended campaign edit. New helper/test hashes are added, the manifest is re-signed, input_commit and all frozen asset bindings are preserved. No build_release invocation, initialization regeneration, data/model loading, forward/backward/optimizer, formal or resume invocation. Model/state/attention/FiLM/weighting/config/registry/E0/split/selection remain unchanged. Final Test SEALED, payload reads=0. Post-fit diagnostic gaps previously noted by ChatGPT remain outside this task.

New current commands are in RUN_COMMANDS.md. The prior release remains traceable through Git and the previous_release_sha256 field. SHA256_MANIFEST.txt lists the full release files plus expected frozen references and this patch's reports. Output Commit follows actual Git history; remote byte readback is required before final receipt.

Previous release: f73040e2c30b301b4248b9181aa564ae7e70005dc021d27754305d7ad0c83b5d
New release: b05c20f59a4197bfa4c0ab57d141879d641d9f21d540c8dbcaef7c964f85ed4a
