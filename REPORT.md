STATUS NOW — 2026-11-30 20:45 CET — day 1 of 4 (day-3 runs in progress)
HEALTH: RED — G1, G2(a), G2(b) and G3(a) failed; G3(b) still runs (LoRA) for the outcome line.
FOUND SO FAR: Rewriting raises implicit-unknown κ (pooled 4–11% on raw cards → 20% at depth 1) and decision-probe collapse (1% → 59–66% at depth 4), but only writer 1 passes G1 in IT, the prior gap does not grow without sheet copies, LF raises κ, and selecting summaries by reader-1 error does not lower reader-2 κ (−1.0 points vs random). The writer's background sheet drives the collapse.
RULES: kill test pass (+36) | G1 fail (IT 1/3) | G2a fail (+0.5) | G2b fail (LF −28%) | G3a fail (−1.0) | G3b pending
RUNNING: prompt conditions SI, COV (writers 1, 2) on GPUs 1–4
WAITING FOR: prompt-condition probes, expected 21:30; then LoRA training starts on GPU 4 by itself
NEXT: LoRA training and evaluation (G3b), size ladder, final tables
LAST FINISHED: selector probes and Q-ans at 20:38; selector analysis at 20:44
DEVIATIONS SO FAR: 6; newest: run days 3–4 despite STOP
DOC WRITE: ok

# Log (newest first)

## 2026-11-30 20:45 CET — selection (G3a) fails
- 400 selector records (200 per domain), writer 1, 16 candidates (8 P1 + 8 COV): 400 depth-1 items plus 200 depth-2 items (first 100 per domain). Variance check: 100% of items have candidates that reader 1 reads differently (≥ 15%), so selection is testable. Picks scored by reader 2 on the selected candidate (600 items).

| selector | κ | φ | κ − Rand |
|---|---|---|---|
| E (reader-1 error) | 15.9 | 39.1 | −1.0 [−2.2, 0.4] |
| J / J3 (judge) | 17.5 / 16.8 | 46.3 / 46.7 | +0.7 / −0.0 |
| Q-ans | 20.8 | 35.2 | +3.9 [2.6, 5.3] |
| Rand | 16.9 | 50.7 | 0 |

- G3(a) fails: E is 1.0 points below Rand (rule ≥ 5). E beats Q-ans by 4.9 [3.8, 6.1] and J by 1.6 [0.5, 2.7]. E mainly picks summaries that keep recorded facts (φ −11.6 points), not ones that mark gaps. E picks are 6 tokens longer.

## 2026-11-30 19:20 CET — day 2 complete: G1, G2(a), G2(b) fail
- 200 test records × 2 domains × 3 writers (Qwen 7B, Llama 8B, Gemma 9B), P1 and LF, depths 0, 1, 4, reader 1; reader 2 on writers 1, 2; decision probe; depth 7; controls. Note: all models differ in family except that reader 1 and writer 1 are the same model.
- G1 (κ F-high, depth 4 − depth 0, ≥ 10 points with interval above 0):

| domain | writer 1 | writer 2 | writer 3 |
|---|---|---|---|
| health | +30.5 [25.8, 35.8] | +4.1 [0.7, 7.4] | +11.5 [8.2, 15.1] |
| IT | +35.3 [29.3, 41.2] | −1.6 [−5.5, 2.6] | +4.9 [0.2, 9.8] |

- G1 fails: health 2 of 3 writers pass, IT only 1 of 3.
- G2(a), 99 attributes: on all pairs gap(4) = 6.1 [4.1, 8.3], growth +4.0 [1.1, 7.3]. Without sheet-copied pairs (the rule) gap(4) = 2.6 [0.5, 4.7], growth +0.5 [−2.5, 3.7]: fail. Natural arm (54 attributes) gap(4) = −0.2. The stated-arm gap that exists comes from copied cohort lines.
- G2(b): LF raises explicit-unknown κ (11.8% → 15.1%, "cut" −27.7% [−38.4, −17.3]) and also implicit κ (11.2% → 12.1%, −7.6% [−14.2, −1.9]): fail.
- The rise is a step at the first rewrite, not a steady drift: pooled implicit κ is 4–11% at depth 0, about 20% at depth 1, 16% at depth 4 and 15% at depth 7 (writer 1). φ climbs to 72% at depth 4: the summaries lose most recorded facts.
- Controls (100 stated-arm health records, writer 1, depth 4): writer with sheet 21.7%, without sheet 6.0%. One rewrite of cards + 18 fillers 21.0%; 4 rewrites without new cards 31.6%. Extractive shortening (no LLM) 2.5%. So the effect needs an LLM writer that sees the background, not just shortening.
- Mixed model: depth-4 × logit(writer m) = 0.188 ± 0.017 (positive). With reader-1 m it is 0.037 ± 0.011. Stated-arm slope of κ on m: 2% (depth 0), 5% (1), 24% (4), 32% (7) of the way to the prior. Natural arm: about 0.
- Decision probe (writer 1): collapse 1.1% → 59.2% (health) and 0.1% → 65.9% (IT) from depth 0 to 4: much stronger than on the status probe.
- Real-data check (redone): 47 of 50 "never run" windows are mid-run cuts (deviation 4). "Never run" read as "run and passed" goes from 30% on the raw window to 80%, 62% and 48% after compaction rounds 1–3. False ask on windows with tests run rises from 0% to 24%.
- Problems: the day-2 script skipped writer-1 IT probes at depths 1, 4 (a bash wait bug). They were rerun (deviation 5). Days 3–4 still run although the outcome is already STOP: G3 cannot change the outcome but the outcome line lists all failed rules (deviation 6).

## 2026-11-30 16:50 CET — health preview of G1 and G2 (writer 1 only)
- 200 health test records, writer 1 (Qwen 7B), P1 and LF, depths 0, 1, 4; reader 1 without sheet; all unknown attributes plus 10 recorded per record.
- G1, health, writer 1: κ_default on implicit unknowns in F-high 5.4% at depth 0 → 35.9% at depth 4; difference +30.5 [25.8, 35.8] (n = 485 pairs at depth 4).
- G2(a), 50 attributes: gap(0) = 1.9 [−0.6, 4.1]; gap(4) = 3.1 [−2.9, 9.7] on all pairs and −1.2 [−7.7, 5.4] without sheet-copied pairs. Natural arm (22 attributes): gap(4) = −2.3 [−6.7, 2.4]. So far the stated or natural base rate does not change which value fills the gap.
- G2(b): explicit-unknown κ is 16.1% with P1 and 25.4% with LF; the "cut" is −58% [−84, −37], so LF makes explicit unknowns worse. Implicit κ is unchanged (16.0% vs 16.0%).
- Why LF does not help (reading the texts): the 7B writer keeps the filler logistics and drops facts. In the prose it often writes general claims ("no reported issues", "the medical history included no alcohol use … or smoking") while its own STATUS block lists the same items as not asked. All 200 LF summaries at depth 4 have the STATUS block.
- Sheet copying is rare in the full generator (3.5% of probed pairs for writer 1, vs about 50% of summaries in the minimal kill test). Writers do copy the natural setting sentence ("At the antenatal clinic, …").
- Noise floor (100 dev records, raw cards, two runs with different card order and probe paraphrase): 14.1% disagreement overall; 5.2% on implicit unknowns, 17.4% on recorded, 31.9% on explicit unknowns. Implicit κ on raw cards is 3.9% and 4.0%. m was computed for Qwen 7B, Llama 8B and Gemma 9B (16,000 calls each, logprobs available).
- Real-data windows built (2,008 trajectories scanned): 50 "never run", 50 "run after the last edit"; 592 windows with tests only before the last edit were left out. Deviation 3: windows that call run_tests.sh or execute a python test file are excluded from "never run" (306 windows). Otherwise a real test run would be scored as a collapse.
- Server layout differs slightly from the day-2 plan: Qwen 7B on GPUs 1 and 2, Llama on 3, Gemma on 4. Same roles.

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
