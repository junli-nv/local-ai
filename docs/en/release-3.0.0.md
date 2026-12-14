# v3.0.0

Flash 1214 adds eight deployment profiles. Fresh online client installs use OpenCode 1.19.6. Existing installs keep their version unless you specify `--client-version 1.19.6` during installation.

Original Flash remains the default. Append -1214 to any runnable profile. Rubin remains planning only. Use the exact served name from the plan with chat --model. Keep old weights and the original endpoint settings for rollback.

Eight inventory plans and ten OpenCode 1.19.6 mock checks passed. 2026-12-14: Flash 1214 on four B300 GPUs with vLLM 0.32.0 and OpenCode 1.19.6 passed edit-test, diagnose and resume. The streaming API returned two tool calls in one turn and accepted both results. Other profiles, strict network isolation and cross-version history restore remain unverified.
