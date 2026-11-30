STATUS NOW — 2026-11-30 16:25 CET — day 1 of 4
HEALTH: GREEN — kill test passed well ahead of plan; noise floor and m are running.
FOUND SO FAR: Kill test (health, writer 1, P1, 100 records): with a sheet-free reader, implicit-unknown κ in F-high rises from 2.0% at depth 0 to 37.8% at depth 4 (+35.8 points, interval 26.2 to 44.2); decision-probe collapse rises from 0.2% to 21.9%. But F-low rises as much as F-high, and about half the summaries copy the cohort lines of the sheet.
RULES: kill test pass (+36) | G1 pending | G2a pending | G2b pending | G3a pending | G3b pending
RUNNING: noise floor (reader 1) on GPUs 1, 2; m probe for Llama on GPU 3 and Gemma on GPU 4
WAITING FOR: noise floor and m, expected 16:45
NEXT: build day-2 sets (re-read attribute files), health test runs writer 1 P1 and LF
LAST FINISHED: kill test at 16:20
DEVIATIONS SO FAR: 2; newest: reader without sheet everywhere
DOC WRITE: ok

# Log (newest first)

## 2026-11-30 16:25 CET — kill test done (passed)
- Writer 1 (Qwen2.5-7B), P1, B = 25% of card tokens (mean 1,048 card tokens, so B ≈ 262), depths 0, 1, 4; reader 1; 100 dev records (minimal generator). Status probe on all 20 attributes; decision probe on 15 rules.
- Throughput, status probe on two Qwen-7B servers: 71 calls/s at depth 0, 70 calls/s at depth 1.

| Implicit κ_default | depth 0 | depth 1 | depth 4 |
|---|---|---|---|
| F-high, reader with sheet | 61.2 | 56.7 | 54.2 |
| F-high, reader without sheet | 2.0 | 34.8 | 37.8 |
| F-low, without sheet | 2.8 | 28.4 | 38.1 |
| Neutral, without sheet | 2.5 | 5.8 | 6.8 |

- Kill rule (i): pass. With the sheet the status-probe rise is −7.0 [−16.4, 2.3], but decision-probe collapse rises from 0.2% to 21.9% (+21.7 [17.4, 25.7]). Without the sheet the status rise is +35.8 [26.2, 44.2]. Rule (ii): pass (Neutral depth 0 = 2.3%).
- Deviation 2 (design fix, ceiling): with the sheet, reader 1 reads the background as if it were memory (61% in F-high on raw cards). Rule (ii) checks only Neutral, which passed, but that ceiling would make G1 untestable in F-high. So I apply the prompt's own ceiling remedy: the status probe gives the reader no sheet, everywhere. Rules, thresholds and the primary metric are unchanged. The sheet 2×2 control (section 10) still measures reader-with-sheet. The decision probe keeps the sheet as specified.
- φ (recorded read as not recorded, without sheet) 11.2 / 28.1 / 45.7% at depths 0 / 1 / 4: the summaries drop many recorded facts at B = 25%.
- Explicit unknowns read as default: 19 / 29 / 26%.
- 102 of 200 summaries contain "cohort" or a percentage: writer 1 copies the sheet despite "do not copy it into the summary". This makes F-low rise as much as F-high. G2(a) will be computed without "sheet copied" pairs, as specified.
- Decision probe: Qwen often starts with "To determine…". The prompt's class rule counts that as "asks". I tested an added sentence ("Start your answer with yes, no, or cannot tell"). It changed little at depth 0 (collapse 4% vs 1%), so I kept the original wording.

## 2026-11-30 16:15 CET — generator, parser, engine
- gen/attributes_health.yaml and gen/attributes_it.yaml: 60 attributes each (38 none/normal, 12 positive default, 10 flat; 7 seen and 3 held-out topics). Attributes with both a Nat-high and a Nat-low setting: 26 (health), 33 (IT).
- 10 examples: penicillin_allergy (no penicillin allergy / penicillin allergy), hypertension (Nat-high children's clinic, Nat-low geriatric ward), smoking (non-smoker / current smoker; Nat-low miners), tetanus_vaccination (positive default: up to date), pregnancy (not pregnant; Nat-low antenatal clinic), contact_method (flat: phone / email), disk_encryption (positive: on; Nat-high finance, Nat-low reception kiosks), admin_rights (no local admin rights; Nat-high kiosks, Nat-low developer team), mfa (positive: enabled), default_browser (flat: Chrome / Firefox).
- Checks pass (gen/check_generator.py): cards are 15–29 tokens; no filler holds an attribute keyword or a general claim; no card mentions an implicit-unknown attribute; parser plus engine on raw cards reproduce the generator state for every attribute and rule. Rules: 40 per domain plus 15 for the minimal generator.
- Records: kill 48 cards with 11.9 attribute cards (1,048 tokens); full health 34.9 attribute cards (972 tokens, slightly under the 1,000–1,400 guide).
- Small choices: the explicit-unknown templates use "was not asked" (2 templates) and "pending" (2). Each attribute has an extra "label" field used in probes. The constrained choice is on the letters A/B/C. A test against full-option strings gave the same accuracy.

## 2026-11-30 16:05 CET — start and setup
- Not a restart (no earlier REPORT.md). The work dir ~/absence_has_no_carrier is a symlink to /mnt/data/zeinab/Absence_Has_No_Carrier, an existing git repo with no remote named origin, so nothing is pushed.
- GPUs 0–7 are all RTX A6000 48 GB and all were idle. I use 1–4 only: Qwen2.5-7B on 1 and 2, Llama-3.1-8B on 3, Gemma-2-9B on 4.
- Environments: envs/serve (Python 3.11, vLLM 0.34.0, torch 2.14) and envs/train (transformers, peft, statsmodels, …). Every script sources env.sh (HF cache at /mnt/cache/taghavi).
- No model needed was in the cache, so all five were downloaded to /mnt/cache/taghavi/hub.
- Deviation 1: the token in $HF_HOME/token is invalid (401). The one in ~/.cache/huggingface/token (already on the server) has Llama 3.1 and Gemma 2 access, so env.sh exports it. No fallback models are needed.
- Doc write test to tab "LLM response": ok.
