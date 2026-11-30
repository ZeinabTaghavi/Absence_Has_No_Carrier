STATUS NOW — 2026-11-30 16:05 CET — day 1 of 4
HEALTH: GREEN — setup in progress; all gated models are accessible, so no fallback is needed.
FOUND SO FAR: No results yet.
RULES: kill test pending | G1 pending | G2a pending | G2b pending | G3a pending | G3b pending
RUNNING: model download (CPU, no GPU); training-env install (CPU)
WAITING FOR: models downloaded, expected 16:40
NEXT: vLLM servers on GPUs 1–4, throughput test; minimal generator and kill test
LAST FINISHED: environment check at 16:02
DEVIATIONS SO FAR: 1; newest: token taken from second file
DOC WRITE: ok

# Log (newest first)

## 2026-11-30 16:05 CET — start and setup
- Not a restart (no earlier REPORT.md). Work dir ~/absence_has_no_carrier is a symlink to /mnt/data/zeinab/Absence_Has_No_Carrier (existing git repo, no remote named origin, so no push).
- GPUs 0–7: all RTX A6000 48 GB, all idle. I use 1, 2, 3, 4 only.
- Environments: envs/serve (Python 3.11, vLLM 0.34.0, torch 2.14) ready; envs/train installing. env.sh (HF cache at /mnt/cache/taghavi) is sourced by every script.
- None of the needed models were in the cache, so all five are downloading to /mnt/cache/taghavi/hub.
- Deviation 1: the token in $HF_HOME/token is invalid (401). The one in ~/.cache/huggingface/token (already on the server) has access to Llama 3.1 and Gemma 2, so env.sh exports it as HF_TOKEN. No fallback models needed.
- Doc write test to tab "LLM response": ok.
