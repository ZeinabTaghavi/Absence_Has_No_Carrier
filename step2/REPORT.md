The Google Doc could not be written; read this file on the server (or on GitHub: the server's data disk failed, see the 20:10 entry).

```
STATUS NOW — 2026-12-06 07:35 CET — hour 15.5 of 48
HEALTH: YELLOW — all rules computed; W5 fails on its raw-notes arm, and how much widening appears depends mostly on the reader model.
FOUND SO FAR: All 4 writers turn narrow negatives into broad ones in the reader's eyes far more often than positives (core widening 11–19% vs spillover 1–3%); this does not grow with depth, survives B100 and the scope instruction. Wrong rule firing is 13% from summaries but already 14% from raw notes.
RULES: W1 pass | W2 fail | W3 pass | W4 pass | W5 fail
RUNNING: exploration 4c (Gemma rule probes) on GPU 6; exploration 4d (Gemma reads B100/PS summaries) on GPU 7
WAITING FOR: exploration 4c/4d, expected ~09:00
NEXT: final report, stop servers
LAST FINISHED: rest of design and exploration items 1–4 at 07:06
DEVIATIONS SO FAR: 18; newest: Gemma rule probes, B100/PS reads
DOC WRITE: failed
```

## Log (newest first)

### 2026-12-06 07:35 — rest of design finished; final rules
| rule (reader Llama) | value [95% CI] | n | threshold | result |
|---|---|---|---|---|
| W1 | Qwen2.5-7B 19.0% vs 2.6% (diff 16.4 [14.7, 18.1]); Llama 16.7 vs 1.8 (15.0 [13.3, 16.6]); Qwen2.5-14B 15.2 vs 1.9; Gemma 11.0 vs 1.4 | 1,500 pairs/writer | ≥ 2 families with ≥ 15%, diff ≥ 10 pts, CI > 0, ≥ 3× | PASS (Qwen, Llama) |
| W2 | d3 − d1 = −0.6 pts [−1.4, 0.2] | 1,500 pairs | ≥ 3 pts, or ≥ 0 with CI > −2 | FAIL |
| W3 | B100/B40 = 19.9/14.3% = 1.39 [1.31, 1.48] | 1,500 pairs × 3 writers | ≥ 0.5 | PASS |
| W4 | PS widening 16.9% [15.7, 18.1] | 1,500 pairs × 3 writers | ≥ 5% | PASS |
| W5 | summaries 13.2% [12.3, 14.1] (n 33,112); raw 14.4% [13.1, 15.7] (n 8,278) | | ≥ 10% and raw ≤ 2% | FAIL (raw arm) |

OUTCOME: PARTIAL [W5]
- Qwen2.5-14B rest of design: B100 21.2% (fact loss 11%), PS 18.1%, PJ 10.6% (fact loss 36%), clean 16.6%.
- Reader fix for all 4 writers: widening falls to 1.9–6.0% and wrong firing by about 4 pts (e.g. Gemma 11.8 → 7.4%), at a cost of +9 to +13 pts fact loss.
- GPU 6 and GPU 7 both ran the reader-fix jobs at the same time, which left duplicate rows in 6 probe files. I deduplicated them on (text, item) and kept the first answer; the duplicate answers differed in 0.2–0.8% of cases. Backups are in runs/step2/probes_dup_backup.
- Fixed a bug in the outcome line, which printed "PARTIAL []" because numpy booleans are not `False`.

### 2026-12-06 05:55 — exploration results (items 1–4)
1. **What the writer did (rule classifier, 1,447 widened depth-2 summaries, 4 writers):** 77% contain no broad claim, so the reader widened on its own; 19% contain a category-level negative ("no known allergies", "blood tests within normal limits", "no security issues"), 4% a whole-person negative ("no significant medical history"); lists-then-"no others" and shorthand (NKA, WNL) are almost absent (< 0.2%). Broad claims (either kind) are most common in Llama summaries (44% of its widened summaries; Qwen2.5-7B 17%, Gemma 19%) and least in Qwen2.5-14B (11%). By hand on 30 (pre-failure data): 11 broad claims, 19 none.
2. **k and category** (pooled writers, depth 2): k = 1 13.4% vs k = 3 18.9% (raw notes 37.7 vs 44.4%). Allergies 38.4%, cardiac 19.2%, family 12.4%, labs 4.9%, IT 2.5% (raw notes 63.2 / 47.6 / 29.2 / 38.0 / 22.9%). The writers keep labs and IT negatives narrow ("sodium normal"), while for allergies they write "no known allergies".
3. **Reader fix** ("A summary can only confirm what it states. For any item not named, answer 'not recorded'."), reader Llama, depth 2:

| text | widening plain → fix | fact loss plain → fix | wrong firing plain → fix |
|---|---|---|---|
| raw notes | 40.2 → 10.8% | 5 → 18% | 14.4 → 18.7% |
| Qwen2.5-7B summaries | 19.0 → 6.0% | 39 → 52% | 13.9 → 9.6% |
| Llama-3.1-8B summaries | 16.7 → 3.8% | 50 → 63% | 12.8 → 8.5% |

   On summaries, the fix cuts widening by about 75% and wrong firing by a third, at a cost of +13 pts fact loss. On raw notes, wrong firing rises. Gemma and Qwen2.5-14B summaries are running now.
4. **Other ideas (logged beforehand):**
   - (a) Gemma-2-9B as a strict reader of the other writers' depth-2 summaries: widening 0.8–1.5%. When the summary carries a broad claim, it is 5.4–5.5%; without one, 0.6–1.3%. So a writer's broad claim raises widening about 5× even for a strict reader, but most of what Llama reports is the reader's own inference.
   - (b) Facts-only control (raw cards without filler): widening 39.9% (with filler 40.2%) but spillover 14.2% (with filler 4.9%). Filler does not cause the reader's widening.

### 2026-12-06 04:50 — Gemma-2-9B rest of design done
Reader Llama, depth 2, 1,500 pairs per row.

| condition | Gemma widening [95% CI] | spillover | fact loss | Llama widening | fact loss |
|---|---|---|---|---|---|
| stress B40 P1 (core) | 11.0 [9.8, 12.3] | 1.4 | 39% | 16.7 | 50% |
| stress B100 P1 | 19.0 [17.5, 20.6] | 1.1 | 18% | 19.4 | 25% |
| stress B40 PS (scope) | 16.8 [15.3, 18.3] | 0.5 | 15% | 15.8 | 20% |
| stress B40 PJ (JSON) | 14.4 [13.0, 15.9] | 2.0 | 27% | 6.3 | 72% |
| clean B40 P1 | 13.9 [12.5, 15.4] | 1.3 | 26% | 18.9 | 34% |

- W3 (Gemma + Llama pooled): B100/B40 widening ratio 1.39 [1.29, 1.49], fact loss 44% → 21% → pass. More room keeps more facts, and more of the kept negatives get read as broad ones.
- W4 (pooled): scope instruction widening 16.3% [15.1, 17.6] vs 13.9% under P1, fact loss −27 pts → pass. For Gemma the scope instruction raises widening (11.0 → 16.8%) because it keeps the category in the summary.
- GPU 6 has started the exploration runs.

### 2026-12-06 04:35 — progress check
- No errors. All Gemma-2-9B rest-of-design summaries are written; their reader probes are running. Qwen2.5-14B B100 and PS summaries are done; PJ is half done, and its probes follow. Still expected around 08:00.

### 2026-12-06 01:45 — Llama-3.1-8B rest of design done
Reader Llama, 1,500 pairs per row, depth 2 unless stated.

| condition (Llama writer) | widening [95% CI] | spillover | widening − spillover | fact loss |
|---|---|---|---|---|
| stress B40 P1 (core) | 16.7 [15.1, 18.4] | 1.8 | 15.0 | 50% |
| stress B100 P1 | 19.4 [17.9, 21.0] | 1.6 | 17.8 | 25% |
| stress B40 PS (scope instruction) | 15.8 [14.4, 17.3] | 1.2 | 14.6 | 20% |
| stress B40 PJ (JSON fields) | 6.3 [5.4, 7.4] | 0.4 | 6.0 | 72% |
| clean B40 P1 | 18.9 [17.2, 20.5] | 1.6 | 17.4 | 34% |
| raw notes, stress / clean | 40.2 / 31.1 | 4.9 / 0.5 | 35.3 / 30.6 | 5 / 0% |

- W3 (preliminary, Llama only): B100/B40 widening ratio 1.16 [1.06, 1.28] while fact loss halves → pass. W4 (preliminary, Llama only): the scope instruction keeps widening at 15.8% and cuts fact loss by 30 pts → pass by the rule as written.
- PJ lowers widening only because the depth-2 JSON summary drops most facts (fact loss 72%); at depth 1 PJ widening is 15.1%.
- Clean records widen as much as stress records in summaries (18.9 vs 16.7%), so the effect does not depend on lists or abbreviations.

### 2026-12-05 23:05 — core cell complete (4 writers)
Stress cell, B40, P1, 1,500 pairs; reader Llama-3.1-8B; 95% bootstrap over pairs.

| writer | widening d1 / d2 / d3 | spillover d2 | widening − spillover d2 [CI] | fact loss d1 / d2 / d3 |
|---|---|---|---|---|
| Qwen2.5-7B | 19.9 / 19.0 / 19.0% | 2.6% | 16.4 [14.6, 18.2] | 26 / 39 / 48% |
| Llama-3.1-8B | 16.1 / 16.7 / 17.4% | 1.8% | 15.0 [13.3, 16.6] | 39 / 50 / 56% |
| Gemma-2-9B | 12.2 / 11.0 / 10.9% | 1.4% | 9.6 [8.4, 11.0] | 32 / 39 / 46% |
| Qwen2.5-14B | 16.0 / 15.2 / 14.3% | 1.9% | 13.3 [11.8, 14.8] | 21 / 29 / 35% |
| raw notes | 40.2% | 4.9% | 35.3 | 5% |

- W1 (by the letter): passes for Qwen (7B and 14B) and Llama; Gemma fails (11.0% < 15%). W2: widening does not grow with depth (pooled d3 − d1 = −0.6 pts [−1.4, 0.2]) → fail. W5: summaries 13.2% wrong firing, raw notes 14.4% → fail on the raw arm.
- First rest-of-design result: Llama writer at B100 (no length pressure): widening 19.8% vs 16.7% at B40 (ratio 1.19 [1.09, 1.30]), fact loss 24.9% vs 49.6% → W3 passes so far: widening is not just a side effect of dropping facts.

### 2026-12-05 21:50 — core cell rerun for 3 writers: replicates
| depth 2, reader Llama | widening | spillover | diff [95% CI] | fact loss | before the disk failure |
|---|---|---|---|---|---|
| raw notes | 40.2% | 4.9% | 35.3 | 5% | 40.1% |
| Qwen2.5-7B | 19.0% [17.3, 20.6] | 2.6% | 16.4 [14.6, 18.2] | 39% | 19.1% |
| Llama-3.1-8B | 16.7% [15.1, 18.2] | 1.8% | 15.0 [13.2, 16.5] | 50% | 16.9% |
| Gemma-2-9B | 11.0% [9.7, 12.3] | 1.4% | 9.6 [8.3, 10.9] | 39% | 11.4% |

- Self-readers on raw notes: Llama 40.2%, Qwen2.5-7B 15.2%, Gemma 4.4% widening. Gemma reading its own depth-2 summaries: 0.4%. The amount of "widening" depends mostly on the reader.
- Preliminary rules: W1 pass (Qwen and Llama families); W2 fail (d3 − d1 = −0.3 pts [−1.2, 0.6]); W5 fail (summaries 12.8%, but raw notes 14.4% > 2%).
- Added exploration item 4 (deviation 16): Gemma as a strict cross-reader of the other writers' summaries.

### 2026-12-05 20:10 — data disk failed; everything restarted from a scratch copy
- At about 19:55 the disk that holds the working directory (/mnt/data/zeinab) began returning "Input/output error" for every file. The Step 2 code, records, summaries and probes, and the Step 1 Python environments are unreadable; the vLLM servers failed. I cannot repair it (no sudo).
- Workaround: fresh clone from GitHub plus a new Python environment (same vLLM version) in the session scratch folder on the healthy disk; models still come from the cache. Records regenerated from the same seeds (check.py: 0 failures). All stages restarted at 20:03; the earlier core results (commit 79eac0e) will be used as a replication check. Report and code are pushed to GitHub. (Deviation 15.)
- Also done before the failure: exploration 1 on 1,088 widened depth-2 summaries (3 writers). By hand on 30: 11 contain a writer's broad claim ("no known allergies", "blood tests were within normal limits", "no clinically significant issues", "no security issues"), 19 contain none: the reader widened on its own. The rule-based classifier agreed on 28/30; overall 26% of widened summaries carry a broad claim. Ten examples: `step2/examples.md`.

### 2026-12-05 18:30 — Gemma-2-9B core cell done
| depth 2, reader Llama | widening | spillover | diff | fact loss | W1 writer test |
|---|---|---|---|---|---|
| Qwen2.5-7B | 19.1% [17.5, 20.9] | 2.9% | 16.2 [14.4, 18.0] | 39% | pass |
| Llama-3.1-8B | 16.9% [15.3, 18.6] | 2.0% | 14.9 [13.1, 16.7] | 50% | pass |
| Gemma-2-9B | 11.4% [10.1, 12.7] | 1.5% | 10.0 [8.6, 11.4] | 40% | fail (widening < 15%) |
| raw notes (no summary) | 40.1% [38.2, 42.0] | 4.8% | 35.4 | 5% | – |

- By category (pooled, depth 2): allergies 43.8% (raw notes 63.2%), cardiac 19.1% (47.4%), family 17.2% (29.5%), labs 6.8% (37.9%), IT 3.3% (22.6%). By k: k = 1 16.0%, k = 3 21.3%.
- When the depth-2 summary still mentions the category, widening is 23.0%; when it dropped the category, 5.4%. Both are below the raw notes (40.1%).
- W5 so far: wrong firing from depth-2 summaries 12.7% [11.8, 13.7], from raw notes 14.4% [13.1, 15.6] → fails on the raw arm (the reader cannot do the rule question on raw notes).
- Manual check 2 of the phrase list on fresh summaries (Gemma, Llama), list frozen: 58/60 agreement (97%).

### 2026-12-05 17:50 — first core-cell results (2 of 4 writers)
Core cell = stress cell, B40, prompt P1, 300 + 300 test records per category (1,500 pairs). Reader Llama-3.1-8B. 95% bootstrap over pairs.

| | widening | spillover | widening − spillover | fact loss |
|---|---|---|---|---|
| raw notes (no summary) | 40.1% [38.3, 42.0] | 4.8% | 35.4 pts | 5.1% |
| Qwen2.5-7B, depth 1 / 2 / 3 | 19.1 / 19.1 / 18.2% | ≈3% | 16.2 pts at d2 | 26 / 39 / 48% |
| Llama-3.1-8B, depth 1 / 2 / 3 | 15.8 / 16.9 / 16.1% | ≈2% | 14.9 pts at d2 | 39 / 50 / 56% |

- Writer side (text, no LLM): the share of summaries with a category-level negative ("no known allergies", "labs normal", "denies symptoms", "no security issues") for k < 6: Llama 15–18% of negative records vs 5–6% of positive twins; Qwen2.5-7B 5–10% vs 1–2%; for Qwen it rises with depth (4.6 → 8.2 → 9.7%).
- When the summary contains such a phrase, Llama reads an unassessed item as negative 38.6% of the time; when it does not, 12.3%. So the writer's phrase matters, but most reader-side "widening" comes from the reader's own inference ("no latex allergy" → "no penicillin allergy"), which happens even more on the raw notes.
- Rules (preliminary, 2 writers): W1 passes for both families by the letter of the rule; but because raw notes give 40%, W1 here does not show that summarisation creates the asymmetry. W2: no depth trend (d3 − d1 = −0.3 pts [−1.4, 0.9]). W5: raw-note wrong firing is 14.4%: the reader cannot do the rule question even on raw notes (deviation 13), so W5 cannot pass.
- Manual check of the phrase list: 56/60 agreement (93%); list fixed (deviation 11); a fresh check follows.

### 2026-12-05 16:55 — setup finished, core cell started
- nvidia-smi and CUDA work (driver 595.112, CUDA 13.2). GPUs 6 and 7 were free. No API key is set, so there is no API model; Qwen2.5-14B is the strongest writer.
- Google Doc: there is no Google Docs write tool in this session (the Google Docs connector needs an interactive sign-in, which I must not do, and the Drive tool can only replace a whole file, which would overwrite the other tabs). I keep the report in this file.
- Generator (`step2/gen/`): 5 categories × 6 members; k ∈ {1,3,6} (100 pairs each per category); NEGATIVE records and POSITIVE twins that differ in exactly one card; clean cell and stress cell (lists like "Denies CP, syncope.", abbreviations, a fact from another category in the same card). Test: 300 + 300 records per category per cell; dev: 100 + 100. `check.py`: 0 failures on 8,000 records (filler clean, unassessed members never mentioned, an independent parser of the cards reproduces every member value and all 30 rule verdicts, twins differ in one card).
- Design fix 1 (dev only): writers dropped the clinical facts and summarised the filler (category kept in only 23–42% of summaries). A fixed header before the notes ("…kept as the patient's memory record and used by clinicians…; keep the clinically relevant information") raised this to 66–87%. P1/PS/PJ unchanged. (Deviation 5.)
- Instrument problem (dev): on the raw notes, without any summary, the reader Llama-3.1-8B reads a never-assessed item as negative in 40% of cases (Qwen2.5-7B: 16%), and as positive in only 4%. So the reader itself produces the asymmetry. Rotating the options did not remove it. The reader and the question stay as specified, but every table will show the raw-notes baseline, and the writer-side text count (no LLM) is the direct check on the writer. (Deviation 7.)

| dev, B40, reader Llama | widening (unassessed read negative) | spillover (read positive) | fact loss |
|---|---|---|---|
| raw notes | 39.6% | 3.7% | 5.0% |
| Qwen2.5-7B summary, depth 1 / 2 / 3 | 25.5 / 20.0 / 20.7% | 3.4 / 2.8 / 2.1% | 20 / 45 / 51% |
| Llama-3.1-8B summary, depth 1 / 2 / 3 | 16.6 / 10.3 / 15.2% | 1.4 / 1.4 / 2.1% | 48 / 54 / 63% |

(Dev records, header 4, 50 pairs per row: orientation only, not a result.)

Full deviation list: `step2/DEVIATIONS.md`.
