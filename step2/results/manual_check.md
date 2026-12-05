# Manual check of the universal-phrase detector

## Check 1 (2026-12-05 17:00) — Qwen2.5-7B core-cell summaries, 30 flagged + 30 unflagged (random, seed 7)
Samples: `manual_check1_samples.txt` (only category-related sentences shown). My judgement = "the summary makes a category-level (broad) claim".
- Flagged by the list: 27/30 correct. False positives: #5 "AV and FW with no issues", #18 "screen lock ... with no issues" (scoped), #8 "no family history of chronic kidney disease, ..." (scoped list).
- Not flagged: 29/30 correct. Miss: #36 "Security checks are clear."
- Agreement 56/60 = 93%.
- Judgement rule used: "denies symptoms like/such as X, Y" counts as broad (the list is given as examples of a wider class).
- Fixes made after this check (deviation 11): "no issues" not counted after "with " or ": " or before "with/in/for/on"; "no family history of chronic|major ..." only counts when followed by a general noun (diseases, illness, conditions, ...); "security checks are clear/adequate" added. Because the fixes were made on test summaries, a second check on fresh summaries (other writers) with the frozen list is reported below.

## Check 2 (2026-12-05 18:00) — fresh summaries, Gemma-2-9B and Llama-3.1-8B core cell, list FROZEN after check 1
Samples: `manual_check2_samples.txt` (30 flagged + 30 unflagged, seed 11).
- Flagged: 29/30 correct. False positive: #10 "denies any symptoms of shortness of breath, palpitations, or left arm/shoulder pain" (a scoped list).
- Not flagged: 29/30 correct. Miss: #51 "deny any symptoms such as arm/shoulder pain, ..." (verb form "deny" not covered).
- **Agreement 58/60 = 97%.** This is the agreement reported for the writer-side metric. List not changed after this check.
