The Google Doc could not be written; read this file on the server.

```
STATUS NOW — 2026-12-05 17:50 CET — hour 2 of 48
HEALTH: YELLOW — on plan, but both reader instruments are weak on the RAW notes (they already widen there), which limits what W1 and W5 can show.
FOUND SO FAR: Core cell, depth 2, reader Llama: widening 19.1% (Qwen2.5-7B) and 16.9% (Llama-3.1-8B) vs spillover 2.9% and 2.0%; but the same reader on the raw notes widens 40.1%, so summaries widen less than the raw notes. Writer side (text only): unlicensed broad negatives in 8–16% of negative summaries vs 2–6% of positive twins.
RULES: W1 pass (2 writers so far) | W2 fail (prelim.) | W3 pending | W4 pending | W5 fail (prelim.; raw arm 14.4%)
RUNNING: writer Gemma-2-9B (core) on GPU 6; Llama probes of Qwen2.5-7B summaries on GPU 7, then writer Qwen2.5-14B
WAITING FOR: core cell for Gemma and Qwen2.5-14B, expected ~20:30
NEXT: rest of design (clean cell, B100, PS, PJ) with the two strongest writers + Llama
LAST FINISHED: core writing + probes for Qwen2.5-7B and Llama-3.1-8B at 17:45
DEVIATIONS SO FAR: 13; newest: rule probe near chance on raw
DOC WRITE: failed
```

## Log (newest first)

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
