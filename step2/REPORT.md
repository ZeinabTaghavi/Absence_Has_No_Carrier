The Google Doc could not be written; read this file on the server.

```
STATUS NOW — 2026-12-05 18:30 CET — hour 2.5 of 48
HEALTH: YELLOW — ahead of plan; but the reader already widens on the RAW notes (40%) and fails the rule question on raw notes (14% wrong firing), which limits W1 and W5.
FOUND SO FAR: Core cell, depth 2, reader Llama: widening 19.1% (Qwen2.5-7B), 16.9% (Llama), 11.4% (Gemma) vs spillover 1.5–2.9%; the raw notes give 40.1% vs 4.8%, so summaries widen LESS than the raw notes. Writer side: broad negatives in 8–16% of negative summaries vs 2–6% of positive twins.
RULES: W1 pass (prelim., 3 of 4 writers) | W2 fail (prelim.) | W3 pending | W4 pending | W5 fail (prelim.)
RUNNING: writer Llama-3.1-8B (clean cell, then B100, PS) on GPU 6; writer Qwen2.5-14B (core) on GPU 7
WAITING FOR: Qwen2.5-14B core cell, expected ~19:45
NEXT: rest of design (clean, B100, PS, PJ) for Llama, Gemma, Qwen2.5-14B; then rules and exploration
LAST FINISHED: core cell for Gemma-2-9B at 18:27
DEVIATIONS SO FAR: 14; newest: rest writers chosen early
DOC WRITE: failed
```

## Log (newest first)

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
