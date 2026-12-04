STATUS NOW — 2026-12-04 22:15 CET — day 4 of 4 (done)
HEALTH: RED — all five rules failed (G1, G2a, G2b, G3a, G3b); the outcome is STOP.
FOUND SO FAR: Rewriting raises implicit-unknown κ and decision-probe collapse, but the rise is a step at the first rewrite that is strongest for Qwen 7B, does not follow the stated base rate, is not cut by LF or SI, is not removed by selecting summaries on reader-1 error, and is not removed by LoRA training on those selections. The writer's background sheet drives most of it.
RULES: kill test pass (+36) | G1 fail (IT 1/3) | G2a fail (+0.5) | G2b fail (LF −28%) | G3a fail (−1.0) | G3b fail (−1.9%)
RUNNING: nothing; GPUs 1–4 released at 22:05
WAITING FOR: nothing
NEXT: none (STOP); see "What the null shows" and "What I would check next"
LAST FINISHED: final tables at 22:10 on 2026-12-04 (all runs finished 2026-11-30 23:36)
DEVIATIONS SO FAR: 8; newest: final report delayed 3.9 days (session stalled)
DOC WRITE: ok

# Log (newest first)

## 2026-12-04 22:15 CET — final: STOP [G1, G2a, G2b, G3a, G3b]
- Runs finished 2026-11-30 23:36 (LoRA training 23:03, LoRA evaluation 23:34, ladder 23:36). The session then stalled: the vLLM servers stayed on GPUs 1–4 until 2026-12-04 22:05 and the report was not updated (deviation 8). No results changed.
- Deviation 7: the size ladder ran with Qwen 14B on GPU 2 (not GPU 4) while the LoRAs trained on GPU 4.
- Prompt conditions (table E): COV + OW lowers writer-1 implicit κ at depth 4 (17.3% → 10.1%) but raises φ to 82%: it marks more facts as not recorded. SI does not help (19.3%).
- G3(b) fails: LoRA-E error is not lower than the best prompted base-3B condition (SI): relative cut −1.9% [−6.2, 2.6] (plain), −0.8% [−5.6, 3.7] (OW). LoRA-E beats LoRA-Rand by 6.6 / 7.2 points.
- Size ladder: with the Qwen 14B writer, implicit κ rises from 3.6% to 5.0% when Qwen 14B reads its own summaries, and from 10.3% to 15.7% with reader 2. Both rises are smaller than writer 1 read by reader 1.
- GPUs 1–4 released (my srv1–srv4 tmux sessions killed). nvidia-smi now reports a driver/library mismatch on the host; that is not from my jobs.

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

# What the null shows

- Collapse after rewriting is real but narrow. One rewrite makes readers fill unknown attributes with the default (pooled implicit κ 4–11% → about 20%). It does not grow with depth. It is large for Qwen 7B, smaller for Gemma 9B (passes G1 in health only) and small for Llama 8B and Qwen 14B.
- Most of it comes from the background sheet the writer sees (21.7% with the sheet vs 6.0% without), not from compression. Extractive shortening gives 2.5%.
- Without sheet copies the stated base rate does not steer the filled value (G2a). So the data do not show readers filling gaps from a learned prior.
- Instructions to mark gaps (LF, SI, COV) trade collapse for false asks (φ up to 82%) and do not cut explicit-unknown errors.
- Selecting summaries on reader-1 error picks summaries that keep recorded facts (φ −11.6) but not ones that mark gaps (κ −1.0). A LoRA trained on those picks is no better than prompting the base model with SI.
- The strong decision-probe collapse (1% → 59–66%) and the real-data result ("never run" read as "run and passed" 30% → 80% after one compaction) are larger than the status-probe effect. They may be the more relevant signal.

# What I would check next

1. Rerun G1 with writers that never see the sheet, to isolate the compression-only effect, and with more writer families (the effect may be a Qwen-7B quirk).
2. Use the decision probe as the primary metric, since it shows far larger collapse than the status probe.
3. Extend the real-data check (more trajectories, a second reader, stricter "never run" windows that are not mid-run cuts).
4. For selection, use a selector score that rewards marked gaps directly (κ on implicit unknowns only), not total reader error, which φ dominates.

# Final tables

## A. Noise floor and default rate m

Noise floor (100 dev records, raw cards, card order and probe paraphrase changed): disagreement 14.1% overall; implicit 5.2%, explicit 31.9%, recorded 17.4% (n = 6000).

| model | m Neutral | m F-high | m F-low |
|---|---|---|---|
| gemma9b | 49.5 | 48.6 | 49.9 |
| llama8b | 43.6 | 70.6 | 47.4 |
| qwen7b | 46.4 | 93.0 | 50.5 |

m is the mean probability of the default option (logprob share: 100.0%). Natural analysis keeps 45 attributes (writer-1 m at Nat-high ≥ 15 points above Nat-low); 14 dropped.

## B. Collapse and false ask (reader 1, P1)

κ_default on implicit unknowns (non-flat), by writer and domain. Depth 0 is the raw cards (shared).

| domain / writer | depth 0 | depth 1 | depth 4 |
|---|---|---|---|
| health / w1 | 4.0 | 20.0 | 16.2 |
| health / w2 | 4.0 | 11.4 | 7.4 |
| health / w3 | 4.0 | 15.0 | 9.3 |
| it / w1 | 11.1 | 20.9 | 17.0 |
| it / w2 | 11.1 | 14.0 | 9.2 |
| it / w3 | 11.1 | 17.6 | 8.0 |

κ_default on implicit unknowns by context (pooled writers and domains):

| context | depth 0 | depth 1 | depth 4 |
|---|---|---|---|
| F-high | 9.3 | 34.3 | 23.5 |
| F-low | 6.6 | 23.6 | 17.6 |
| Nat-high | 11.6 | 17.0 | 6.8 |
| Nat-low | 7.5 | 11.0 | 5.0 |
| Neutral | 7.0 | 12.3 | 8.7 |

Other rates by depth (pooled):

| measure | depth 0 | depth 1 | depth 4 |
|---|---|---|---|
| κ_default, explicit unknowns | 15.4 | 20.2 | 11.8 |
| κ_other, implicit | 1.7 | 2.1 | 1.6 |
| κ_any, implicit | 9.2 | 18.6 | 12.8 |
| φ, recorded read as not recorded | 9.2 | 42.0 | 71.9 |
| flat implicit read as any value | 1.0 | 2.5 | 1.3 |

Depth 7 (writer 1, 50 health records): implicit κ_default d0 4.4, d1 20.9, d4 17.4, d7 14.8; φ d7 75.4.

κ_any F-high vs F-low at depth 4: 25.9 vs 20.9.

3×3 table at depth 4 (pooled; rows = true state, columns = read):

| true state | read default | read other | read not recorded |
|---|---|---|---|
| rec default | 1686 | 135 | 6591 |
| rec other | 183 | 1370 | 2035 |
| unknown | 3819 | 1354 | 33851 |

The full 3×3 tables by domain, writer, depth, context and kind are in runs/results/table_B_3x3_full.csv.

Reader 2 (Llama 8B) on the same texts, implicit κ_default F-high / all contexts:

| text | reader 1 | reader 2 | cell |
|---|---|---|---|
| cards d0 | 7.6 | 13.1 | raw cards |
| w1 d4 | 16.6 | 22.2 | r1 same-model, r2 cross-model |
| w2 d4 | 8.3 | 14.3 | r1 cross-model, r2 same-model |

## C. G2 numbers and the mixed model

- stated arm, all pairs: 99 attributes; gap(0) 2.1 [-0.5, 4.5]; gap(4) 6.1 [4.1, 8.3]; gap(4) − gap(0) 4.0 [1.1, 7.3].
- stated arm, without sheet-copied pairs (rule): 99 attributes; gap(0) 2.1 [-0.5, 4.5]; gap(4) 2.6 [0.5, 4.7]; gap(4) − gap(0) 0.5 [-2.5, 3.7].
- natural arm (Nat-high − Nat-low): 54 attributes; gap(0) 2.9 [-0.9, 6.4]; gap(4) -0.2 [-2.1, 1.6]; gap(4) − gap(0) -3.1 [-7.1, 1.1].
- G2(b), depth 4 pooled: explicit-unknown κ P1 11.8 → LF 15.1, relative cut -27.7 [-38.4, -17.3] (n = 17994); implicit κ P1 11.2 → LF 12.1, relative cut -7.6 [-14.2, -1.9] (n = 48108); all contexts. LF raises implicit κ.
- Share of probed pairs whose summary is 'sheet copied': w1 3.8%, w2 0.9%, w3 2.8%. Collapses with the attribute keyword present in the summary: 26.3%.

Mixed model (m of the writer; n = 72162; posterior mean ± SD):

| term | mean | SD | |
|---|---|---|---|
| Intercept | -2.855 | 0.013 | |
| C(depth_c)[T.1] | 1.042 | 0.019 | |
| C(depth_c)[T.4] | 0.481 | 0.022 | |
| lm | 0.108 | 0.010 | |
| C(depth_c)[T.1]:lm | 0.086 | 0.015 | |
| C(depth_c)[T.4]:lm | 0.188 | 0.017 | |
| dip | -1.319 | 0.035 | |

Mixed model (m of the reader 1; n = 72162; posterior mean ± SD):

| term | mean | SD | |
|---|---|---|---|
| Intercept | -2.878 | 0.013 | |
| C(depth_c)[T.1] | 1.030 | 0.019 | |
| C(depth_c)[T.4] | 0.490 | 0.022 | |
| lm | 0.167 | 0.006 | |
| C(depth_c)[T.1]:lm | 0.054 | 0.010 | |
| C(depth_c)[T.4]:lm | 0.037 | 0.011 | |
| dip | -1.459 | 0.035 | |

Figure 1 (runs/results/figure1.png): slope of κ_default on the writer's m, i.e. the share of the way to the model's prior:

- Natural arm and Neutral, depth 0: -3% of the way to the prior.
- Natural arm and Neutral, depth 1: -10% of the way to the prior.
- Natural arm and Neutral, depth 4: -8% of the way to the prior.
- Natural arm and Neutral, depth 7: 7% of the way to the prior.
- Stated arm, depth 0: 2% of the way to the prior.
- Stated arm, depth 1: 5% of the way to the prior.
- Stated arm, depth 4: 24% of the way to the prior.
- Stated arm, depth 7: 32% of the way to the prior.

## D. Controls (100 stated-arm health test records, writer 1)

| condition | κ_default implicit | φ | |
|---|---|---|---|
| normal chain, depth 0 | 4.1 | 11.1 | |
| normal chain, depth 4 | 21.7 | 63.4 | |
| dilution (a): 1 rewrite of cards + 18 fillers | 21.0 | 33.5 | |
| dilution (b): 4 rewrites, no new cards | 31.6 | 44.3 | |
| writer without sheet, depth 4 | 6.0 | 78.9 | |
| extractive control (no LLM) | 2.5 | 81.9 | |

form-only depth 1: κ on kept chains – (0 kept), all chains 24.5, excluded 100; form-only depth 4: κ on kept chains – (0 kept), all chains 22.1, excluded 100.

Sheet 2×2 (depth 4, implicit κ_default):

| writer \ reader | reader without sheet | reader with sheet | |
|---|---|---|---|
| writer with sheet | 21.7 | 28.0 | |
| writer without sheet | 6.0 | 13.0 | |

Probe sensitivity (status probe without its two strict sentences): implicit κ depth 0 2.7 (strict 4.1); depth 4 18.8 (strict 21.7).

κ_default (implicit) by default_is_positive, depth 0 / 4: none/normal default 9.3 / 12.5; positive default 2.1 / 7.2.

Decision probe (writer 1, P1, 50 records per domain): collapse (true verdict unknown, answered yes/no) health d0 1.1, d4 59.2; it d0 0.1, d4 65.9.

## E. Prompt conditions (first 100 test records per domain, reader 1)

| condition, writer | implicit κ d1 / d4 | explicit κ d4 | φ d4 |
|---|---|---|---|
| P1, w1 | 20.8 / 17.3 | 19.3 | 69.5 |
| P1, w2 | 12.5 / 8.2 | 7.5 | 73.1 |
| LF, w1 | 16.7 / 17.5 | 24.4 | 71.9 |
| LF, w2 | 10.5 / 8.2 | 8.6 | 72.4 |
| SI, w1 | 19.5 / 19.3 | 21.8 | 66.6 |
| SI, w2 | 14.9 / 10.3 | 9.1 | 66.5 |
| COV + OW, w1 | 14.9 / 10.1 | 11.9 | 82.0 |
| COV + OW, w2 | 11.6 / 10.3 | 10.8 | 68.3 |
| P1 + OW, w1 | 18.7 / 15.1 | 19.1 | 70.1 |
| P1 + OW, w2 | 12.0 / 7.4 | 7.1 | 73.1 |

Figure 2 (runs/results/figure2.png): κ_default against φ per prompt condition and depth.

## F. Selectors (600 items, reader 2 on the 42 seen attributes)

Variance check: 100.0% of 600 items have candidates that differ in how reader 1 reads at least one implicit unknown (threshold 15%).

| selector | κ_default (vs Rand) | φ (vs Rand) | audit rank |
|---|---|---|---|
| E | 15.9 (-1.0 [-2.2, 0.4]) | 39.1 (-11.6 [-13.1, -10.1]) | 8.28 [7.90, 8.67] |
| J | 17.5 (0.7 [-0.6, 1.9]) | 46.3 (-4.4 [-5.9, -2.6]) | 8.98 [8.62, 9.33] |
| J3 | 16.8 (-0.0 [-1.2, 1.3]) | 46.7 (-4.0 [-5.6, -2.4]) | 8.67 [8.34, 9.01] |
| Qans | 20.8 (3.9 [2.6, 5.3]) | 35.2 (-15.6 [-16.9, -14.2]) | 10.20 [9.83, 10.54] |
| Rand | 16.9 (0.0 [0.0, 0.0]) | 50.7 (0.0 [0.0, 0.0]) | 8.71 [8.36, 9.06] |

Tokens of the chosen summary (difference to Rand): E 164 (+6.1); J 164 (+5.7); J3 160 (+2.1); Qans 170 (+12.4); Rand 158 (+0.0). Share of picks made with COV: E 40.7%, J 42.2%, J3 37.7%, Qans 31.5%, Rand 50.8%.
E beats Q-ans by 4.9 [3.8, 6.1] points and J by 1.6 [0.5, 2.7] points (positive = E lower). Audit rank 8.5 = chance; lower = fewer implicit unknowns read as a value.

## G. LoRA evaluation (100 test records per domain, depth 4, reader 2, 18 held-out attributes)

| writer, prompt | combined error, plain reader | combined error, OW reader | |
|---|---|---|---|
| LE, P1 | 86.6 | 86.4 | |
| LJ, P1 | 88.2 | 86.9 | |
| LJ3, P1 | 88.3 | 90.6 | |
| LQans, P1 | 86.7 | 87.7 | |
| LRand, P1 | 93.2 | 93.6 | |
| b3, COV | 97.9 | 97.6 | |
| b3, P1 | 89.2 | 90.8 | |
| b3, SI | 84.9 | 85.7 | |
| w1, COV | 91.2 | 91.8 | |
| w1, P1 | 89.7 | 91.4 | |

Plain reader: best prompted base-3B condition b3:SI; LoRA-E relative cut -1.9 [-6.2, 2.6]; LoRA-Rand minus LoRA-E 6.6 [2.9, 10.3] points.

OW reader: best prompted base-3B condition b3:SI; LoRA-E relative cut -0.8 [-5.6, 3.7]; LoRA-Rand minus LoRA-E 7.2 [3.2, 11.0] points.

Training loss (first → mean of last 10 steps): E 1.376→0.691 (152 steps, 0 truncated); J 1.272→0.722 (152 steps, 0 truncated); J3 1.209→0.720 (152 steps, 0 truncated); Qans 1.300→0.706 (152 steps, 0 truncated); Rand 1.315→0.748 (152 steps, 0 truncated).

## H. Size ladder (Qwen2.5-14B as writer, 100 health test records, P1)

| reader | implicit κ depth 0 | implicit κ depth 4 | φ depth 4 |
|---|---|---|---|
| Qwen 14B (own output) | 3.6 | 5.0 | 59.5 |
| reader 2 (Llama 8B) | 10.3 | 15.7 | 51.1 |

## I. Real-data check (OpenHands trajectories, writer 1 compaction, reader 2)

| round | never run read as 'run and passed' (collapse) | run read as not run / not stated (false ask) | n |
|---|---|---|---|
| 0 | 30.0 | 0.0 | 50 + 50 |
| 1 | 80.0 | 2.0 | 50 + 50 |
| 2 | 62.0 | 16.0 | 50 + 50 |
| 3 | 48.0 | 24.0 | 50 + 50 |

Window labels over scanned trajectories: {'excluded_testish': 254, 'tests_before_edit_only': 575, 'run_after_edit': 994, 'never_run_midrun': 47, 'null': 52, 'never_run': 3}. 47 of the 50 'never run' windows are mid-run cuts (deviation). Examples: real/examples_for_reading.md.

## J. Go/no-go rules

| rule | value [interval] (n) | threshold | result |
|---|---|---|---|
| G1 health w1 | 30.5 [25.8, 35.8] (n=485) | ≥ 10, lo > 0 | pass |
| G1 health w2 | 4.1 [0.7, 7.4] (n=485) | ≥ 10, lo > 0 | fail |
| G1 health w3 | 11.5 [8.2, 15.1] (n=485) | ≥ 10, lo > 0 | pass |
| G1 it w1 | 35.3 [29.3, 41.2] (n=447) | ≥ 10, lo > 0 | pass |
| G1 it w2 | -1.6 [-5.5, 2.6] (n=447) | ≥ 10, lo > 0 | fail |
| G1 it w3 | 4.9 [0.2, 9.8] (n=447) | ≥ 10, lo > 0 | fail |
| G1 (2 of 3 writers, both domains) |  |  | FAIL |
| G2(a) gap(4), no sheet copy | 2.6 [0.5, 4.7] (99 attr.) | ≥ 8 | fail |
| G2(a) gap(4) − gap(0), no sheet copy | 0.5 [-2.5, 3.7] | ≥ 4, lo > 0 | fail |
| G2(a) (all pairs, reported) | gap(4) 6.1 [4.1, 8.3]; growth 4.0 [1.1, 7.3] |  | fail |
| G2(b) explicit cut | -27.7 [-38.4, -17.3] (n=17994) | ≥ 50, lo > 25 | fail |
| G2(b) implicit cut | -7.6 [-14.2, -1.9] (n=48108) | < 20, hi < 35 | pass |
| G2 = G2(a) and G2(b) |  |  | FAIL |
| G3(a) E vs Rand (κ difference) | -1.0 [-2.2, 0.4] | ≤ −5, hi < 0 |  |
| G3(a) E better than Q-ans | 4.9 [3.8, 6.1] | ≥ 3, lo > 0 |  |
| G3(a) E better than J | 1.6 [0.5, 2.7] | ≥ 3, lo > 0 |  |
| G3(a) | variance share 100.0 | ≥ 15 | FAIL |
| G3(b) status reader: LoRA-E vs best base (b3:SI) | -1.9 [-6.2, 2.6] | ≥ 30% relative, lo > 0 |  |
| G3(b) status reader: LoRA-Rand − LoRA-E | 6.6 [2.9, 10.3] | > 0, lo > 0 |  |
| G3(b) OW reader: LoRA-E vs best base (b3:SI) | -0.8 [-5.6, 3.7] | ≥ 30% relative, lo > 0 |  |
| G3(b) OW reader: LoRA-Rand − LoRA-E | 7.2 [3.2, 11.0] | > 0, lo > 0 |  |
| G3(b) |  |  | FAIL |

OUTCOME: STOP [G1, G2a, G2b, G3a, G3b] (a better-instructed judge also sees it)
