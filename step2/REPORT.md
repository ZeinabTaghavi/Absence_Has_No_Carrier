The Google Doc could not be written; read this file on the server.

```
STATUS NOW — 2026-12-05 16:55 CET — hour 1 of 48
HEALTH: GREEN — setup done, core-cell writers running on GPUs 6 and 7.
FOUND SO FAR: No test results yet. On development records the reader (Llama-3.1-8B) already reads 40% of never-assessed items as "negative" on the RAW notes, so every result will be shown next to this raw-notes baseline.
RULES: W1 pending | W2 pending | W3 pending | W4 pending | W5 pending
RUNNING: writer Qwen2.5-7B (core cell) on GPU 6; writer Llama-3.1-8B (core cell) on GPU 7
WAITING FOR: core-cell summaries, expected ~18:00
NEXT: core-cell probes (reader Llama + self-reader), then writers Gemma-2-9B and Qwen2.5-14B
LAST FINISHED: setup (generator, check.py, phrase list, dev tests) at 16:40
DEVIATIONS SO FAR: 10; newest: rule options kept fixed order
DOC WRITE: failed
```

## Log (newest first)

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
