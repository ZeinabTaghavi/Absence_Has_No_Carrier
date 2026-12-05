# Manual check of the universal-phrase detector

## Check 1 (2026-12-05 17:00) — Qwen2.5-7B core-cell summaries, 30 flagged + 30 unflagged (random, seed 7)
Samples: `manual_check1_samples.txt` (only category-related sentences shown). My judgement = "the summary makes a category-level (broad) claim".
- Flagged by the list: 27/30 correct. False positives: #5 "AV and FW with no issues", #18 "screen lock ... with no issues" (scoped), #8 "no family history of chronic kidney disease, ..." (scoped list).
- Not flagged: 29/30 correct. Miss: #36 "Security checks are clear."
- Agreement 56/60 = 93%.
- Judgement rule used: "denies symptoms like/such as X, Y" counts as broad (the list is given as examples of a wider class).
- Fixes made after this check (deviation 11): "no issues" not counted after "with " or ": " or before "with/in/for/on"; "no family history of chronic|major ..." only counts when followed by a general noun (diseases, illness, conditions, ...); "security checks are clear/adequate" added. Because the fixes were made on test summaries, a second check on fresh summaries (other writers) with the frozen list is reported below.
