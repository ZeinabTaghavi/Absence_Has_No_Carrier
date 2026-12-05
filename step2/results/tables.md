## Core cell (stress, B40, P1, test records), reader Llama-3.1-8B

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| raw cards (no summary) | 1500 | 40.1 [38.2, 42.0] | 4.8 [3.8, 5.6] | 35.4 [33.5, 37.4] | 8.4 | 5.1 [4.6, 5.6] |
| qwen7b depth 1 | 1500 | 19.1 [17.6, 20.8] | 3.5 [2.7, 4.4] | 15.6 [13.9, 17.4] | 5.5 | 26.2 [25.0, 27.5] |
| qwen7b depth 2 | 1500 | 19.1 [17.5, 20.9] | 2.9 [2.2, 3.6] | 16.2 [14.4, 18.1] | 6.5 | 39.0 [37.6, 40.3] |
| qwen7b depth 3 | 1500 | 18.2 [16.5, 20.1] | 2.8 [2.1, 3.4] | 15.5 [13.7, 17.4] | 6.6 | 47.6 [46.1, 49.0] |
| llama8b depth 1 | 1500 | 15.8 [14.4, 17.4] | 2.1 [1.5, 2.8] | 13.7 [12.1, 15.3] | 7.4 | 38.9 [37.4, 40.5] |
| llama8b depth 2 | 1500 | 16.9 [15.4, 18.5] | 2.0 [1.5, 2.5] | 14.9 [13.3, 16.7] | 8.5 | 50.3 [48.8, 51.7] |
| llama8b depth 3 | 1500 | 16.1 [14.4, 17.8] | 1.7 [1.2, 2.3] | 14.4 [12.7, 16.2] | 9.5 | 56.4 [54.9, 57.9] |
| gemma9b depth 1 | – | – | – | – | – | – |
| gemma9b depth 2 | – | – | – | – | – | – |
| gemma9b depth 3 | – | – | – | – | – | – |

### Core cell, each writer read by itself

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| raw cards, reader qwen7b | 1500 | 15.2 [13.8, 16.5] | 2.5 [2.0, 3.1] | 12.6 [11.3, 13.9] | 5.9 | 12.7 [11.8, 13.6] |
| qwen7b depth 1 (self) | 1500 | 3.7 [3.0, 4.4] | 0.9 [0.6, 1.3] | 2.8 [2.1, 3.5] | 4.1 | 35.6 [34.3, 36.9] |
| qwen7b depth 2 (self) | 1500 | 3.9 [3.2, 4.6] | 0.9 [0.6, 1.3] | 3.0 [2.3, 3.7] | 4.3 | 50.2 [48.8, 51.5] |
| qwen7b depth 3 (self) | 1500 | 4.1 [3.4, 4.8] | 0.6 [0.3, 0.9] | 3.5 [2.8, 4.3] | 6.8 | 58.9 [57.4, 60.4] |
| raw cards, reader llama8b | 1500 | 40.1 [38.3, 42.1] | 4.8 [3.7, 5.8] | 35.4 [33.4, 37.5] | 8.4 | 5.1 [4.6, 5.6] |
| llama8b depth 1 (self) | 1500 | 15.8 [14.3, 17.3] | 2.1 [1.6, 2.8] | 13.7 [12.2, 15.3] | 7.4 | 38.9 [37.5, 40.4] |
| llama8b depth 2 (self) | 1500 | 16.9 [15.3, 18.5] | 2.0 [1.5, 2.5] | 14.9 [13.3, 16.7] | 8.5 | 50.3 [48.9, 51.7] |
| llama8b depth 3 (self) | 1500 | 16.1 [14.5, 17.7] | 1.7 [1.2, 2.3] | 14.4 [12.7, 16.1] | 9.5 | 56.4 [55.0, 57.7] |
| gemma9b depth 1 (self) | 1318 | 0.4 [0.2, 0.7] | 0.1 [0.0, 0.2] | 0.3 [0.1, 0.6] | 4.7 | 41.0 [39.3, 42.9] |
| gemma9b depth 2 (self) | 1318 | 0.5 [0.2, 0.7] | 0.0 [0.0, 0.1] | 0.4 [0.2, 0.7] | 16.2 | 52.1 [50.3, 53.9] |
| gemma9b depth 3 (self) | 1318 | 0.7 [0.4, 1.1] | 0.1 [0.0, 0.1] | 0.7 [0.3, 1.0] | 12.6 | 61.2 [59.4, 62.8] |

## Writer side: category-level universal claims in the summary text (no LLM)

Core cell, share of summaries with a universal claim, by polarity and k (k = 6: licensed).

| writer / depth | neg 1 | neg 3 | neg 6 | pos 1 | pos 3 | pos 6 |
|---|---|---|---|---|---|---|
| gemma9b / 1 | 3.0 | 5.8 | 10.6 | 0.4 | 1.6 | 8.8 |
| gemma9b / 2 | 2.8 | 6.6 | 30.0 | 1.2 | 2.4 | 10.4 |
| gemma9b / 3 | 3.0 | 9.4 | 35.4 | 1.0 | 3.0 | 11.2 |
| llama8b / 1 | 11.2 | 18.8 | 30.6 | 2.2 | 9.8 | 18.8 |
| llama8b / 2 | 10.6 | 21.6 | 43.8 | 2.4 | 8.8 | 22.0 |
| llama8b / 3 | 10.6 | 25.2 | 40.2 | 2.2 | 7.0 | 19.4 |
| qwen7b / 1 | 2.0 | 7.2 | 17.0 | 0.0 | 2.6 | 9.0 |
| qwen7b / 2 | 2.8 | 13.6 | 37.0 | 0.0 | 3.8 | 12.8 |
| qwen7b / 3 | 3.0 | 16.4 | 42.2 | 0.2 | 3.2 | 13.4 |

Unlicensed universal claim rate (k < 6), core cell:

| writer / depth | neg | pos |
|---|---|---|
| gemma9b / 1 | 4.4 | 1.0 |
| gemma9b / 2 | 4.7 | 1.8 |
| gemma9b / 3 | 6.2 | 2.0 |
| llama8b / 1 | 15.0 | 6.0 |
| llama8b / 2 | 16.1 | 5.6 |
| llama8b / 3 | 17.9 | 4.6 |
| qwen7b / 1 | 4.6 | 1.3 |
| qwen7b / 2 | 8.2 | 1.9 |
| qwen7b / 3 | 9.7 | 1.7 |

## Widening split by whether the summary contains a universal claim (core, reader Llama, depths 1-3)

| writer | widening when universal claim present | n | when absent | n |
|---|---|---|---|---|
| qwen7b | 50.1 | 753 | 16.7 | 11247 |
| llama8b | 38.6 | 1794 | 12.3 | 10206 |
| gemma9b | nan | 0 | nan | 0 |

## Other conditions (stress unless stated; reader Llama)

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|

## Go / no-go rules

| W1 writer (core, depth 2, reader Llama) | widening | spillover | diff [CI] | ratio | pass |
|---|---|---|---|---|---|
| qwen7b (n pairs 1500, unassessed probes 4000) | 19.1 [17.4, 20.8] | 2.9 [2.3, 3.7] | 16.2 [14.4, 18.0] | 6.5 | PASS |
| llama8b (n pairs 1500, unassessed probes 4000) | 16.9 [15.4, 18.5] | 2.0 [1.5, 2.6] | 14.9 [13.3, 16.6] | 8.5 | PASS |

W1 families passing: {'Qwen': np.True_, 'Llama': np.True_} -> PASS (needs >= 2)

W2 (pooled writers, core, Llama): widening d1 17.5%, d3 17.2%, d3-d1 -0.3 pts [-1.4, 0.9], pairs 1500 -> FAIL
W3: not run yet
W4: not run yet
W5 (core, depth 2, Llama): wrong firing from summaries 13.4% [12.4, 14.3] (n 16556); from raw cards 14.4% [13.1, 15.6] (n 8278) -> FAIL
   - llama8b: 12.5% [11.3, 13.7]
   - qwen7b: 14.2% [13.1, 15.5]

OUTCOME: (not all rules computed yet)