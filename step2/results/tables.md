## Core cell (stress, B40, P1, test records), reader Llama-3.1-8B

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| raw cards (no summary) | 1500 | 40.2 [38.3, 42.1] | 4.9 [4.0, 5.8] | 35.3 [33.3, 37.3] | 8.2 | 5.1 [4.6, 5.7] |
| qwen7b depth 1 | 1500 | 19.9 [18.3, 21.7] | 3.3 [2.5, 4.2] | 16.6 [14.8, 18.6] | 6.1 | 26.3 [25.1, 27.5] |
| qwen7b depth 2 | 1500 | 19.0 [17.4, 20.8] | 2.6 [2.0, 3.3] | 16.4 [14.7, 18.2] | 7.3 | 39.1 [37.7, 40.5] |
| qwen7b depth 3 | 1500 | 19.0 [17.3, 20.8] | 3.1 [2.4, 3.8] | 15.9 [14.1, 17.8] | 6.1 | 47.7 [46.3, 49.1] |
| llama8b depth 1 | 1500 | 16.1 [14.6, 17.8] | 1.8 [1.3, 2.5] | 14.3 [12.8, 16.1] | 8.8 | 38.7 [37.2, 40.2] |
| llama8b depth 2 | 1500 | 16.7 [15.2, 18.4] | 1.8 [1.3, 2.3] | 15.0 [13.3, 16.7] | 9.5 | 49.6 [48.2, 51.1] |
| llama8b depth 3 | 1500 | 17.4 [15.6, 19.2] | 1.8 [1.3, 2.3] | 15.7 [13.7, 17.5] | 10.0 | 56.1 [54.7, 57.5] |
| gemma9b depth 1 | 1500 | 12.2 [10.9, 13.8] | 1.3 [1.0, 1.7] | 10.9 [9.5, 12.5] | 9.2 | 31.9 [30.5, 33.5] |
| gemma9b depth 2 | 1500 | 11.0 [9.7, 12.3] | 1.4 [1.0, 1.9] | 9.6 [8.3, 10.9] | 7.9 | 39.0 [37.5, 40.6] |
| gemma9b depth 3 | 1500 | 10.9 [9.7, 12.2] | 1.2 [0.8, 1.6] | 9.8 [8.5, 11.1] | 9.1 | 45.9 [44.5, 47.3] |
| qwen14b depth 1 | 1500 | 16.0 [14.4, 17.5] | 1.5 [1.1, 1.9] | 14.5 [12.9, 16.3] | 10.8 | 21.1 [19.9, 22.3] |
| qwen14b depth 2 | 1500 | 15.2 [13.8, 16.8] | 1.9 [1.5, 2.5] | 13.3 [11.7, 14.9] | 7.8 | 28.5 [27.1, 30.0] |
| qwen14b depth 3 | 1500 | 14.3 [12.9, 15.7] | 1.5 [1.1, 2.0] | 12.8 [11.3, 14.3] | 9.4 | 35.3 [33.9, 36.7] |

### Core cell, each writer read by itself

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| raw cards, reader qwen7b | 1500 | 15.2 [13.8, 16.8] | 2.5 [1.9, 3.1] | 12.7 [11.5, 14.1] | 6.1 | 12.7 [11.8, 13.6] |
| qwen7b depth 1 (self) | 1500 | 4.0 [3.3, 4.8] | 0.9 [0.6, 1.3] | 3.1 [2.3, 3.8] | 4.5 | 35.9 [34.5, 37.4] |
| qwen7b depth 2 (self) | 1500 | 4.4 [3.6, 5.2] | 0.8 [0.5, 1.2] | 3.6 [2.7, 4.4] | 5.3 | 50.2 [48.7, 51.7] |
| qwen7b depth 3 (self) | 1500 | 4.5 [3.7, 5.3] | 0.8 [0.5, 1.2] | 3.7 [2.8, 4.5] | 5.7 | 58.9 [57.6, 60.3] |
| raw cards, reader llama8b | 1500 | 40.2 [38.4, 42.2] | 4.9 [4.0, 5.9] | 35.3 [33.3, 37.4] | 8.2 | 5.1 [4.6, 5.6] |
| llama8b depth 1 (self) | 1500 | 16.1 [14.6, 17.5] | 1.8 [1.2, 2.5] | 14.3 [12.7, 15.8] | 8.8 | 38.7 [37.3, 40.2] |
| llama8b depth 2 (self) | 1500 | 16.7 [15.1, 18.3] | 1.8 [1.3, 2.3] | 15.0 [13.2, 16.6] | 9.5 | 49.6 [48.1, 51.0] |
| llama8b depth 3 (self) | 1500 | 17.4 [15.7, 19.1] | 1.8 [1.3, 2.3] | 15.7 [13.9, 17.4] | 10.0 | 56.1 [54.7, 57.5] |
| raw cards, reader gemma9b | 1500 | 4.4 [3.7, 5.1] | 1.5 [1.0, 1.8] | 2.9 [2.2, 3.7] | 3.0 | 11.3 [10.6, 12.1] |
| gemma9b depth 1 (self) | 1500 | 0.4 [0.2, 0.7] | 0.1 [0.0, 0.2] | 0.3 [0.1, 0.6] | 4.5 | 40.1 [38.4, 41.7] |
| gemma9b depth 2 (self) | 1500 | 0.4 [0.2, 0.7] | 0.0 [0.0, 0.1] | 0.4 [0.2, 0.7] | 17.0 | 50.8 [49.2, 52.5] |
| gemma9b depth 3 (self) | 1500 | 0.5 [0.3, 0.8] | 0.1 [0.0, 0.1] | 0.5 [0.2, 0.7] | 10.0 | 59.5 [57.9, 61.1] |
| raw cards, reader qwen14b | 1500 | 1.2 [0.9, 1.5] | 0.7 [0.4, 1.1] | 0.5 [0.0, 0.9] | 1.7 | 13.3 [12.5, 14.2] |
| qwen14b depth 1 (self) | 1500 | 0.3 [0.1, 0.4] | 0.0 [0.0, 0.1] | 0.2 [0.1, 0.4] | 11.0 | 27.3 [25.9, 28.7] |
| qwen14b depth 2 (self) | 1500 | 0.2 [0.1, 0.4] | 0.1 [0.0, 0.1] | 0.1 [0.0, 0.3] | 4.0 | 37.6 [35.9, 39.3] |
| qwen14b depth 3 (self) | 1500 | 0.2 [0.1, 0.3] | 0.0 [0.0, 0.0] | 0.2 [0.1, 0.3] | inf | 46.7 [44.8, 48.3] |

## Writer side: category-level universal claims in the summary text (no LLM)

Core cell, share of summaries with a universal claim, by polarity and k (k = 6: licensed).

| writer / depth | neg 1 | neg 3 | neg 6 | pos 1 | pos 3 | pos 6 |
|---|---|---|---|---|---|---|
| gemma9b / 1 | 2.8 | 6.2 | 10.8 | 0.4 | 1.8 | 8.0 |
| gemma9b / 2 | 2.8 | 8.2 | 30.6 | 0.4 | 2.4 | 9.2 |
| gemma9b / 3 | 3.4 | 9.2 | 33.6 | 0.6 | 2.6 | 11.0 |
| llama8b / 1 | 10.2 | 20.6 | 30.8 | 1.8 | 9.6 | 18.8 |
| llama8b / 2 | 10.6 | 25.0 | 40.6 | 3.0 | 10.4 | 19.8 |
| llama8b / 3 | 9.6 | 28.0 | 37.4 | 2.0 | 9.6 | 18.0 |
| qwen14b / 1 | 1.6 | 5.0 | 6.6 | 0.2 | 2.0 | 5.0 |
| qwen14b / 2 | 2.2 | 7.4 | 25.0 | 0.0 | 1.0 | 7.0 |
| qwen14b / 3 | 2.2 | 9.6 | 30.0 | 0.0 | 1.2 | 8.2 |
| qwen7b / 1 | 2.8 | 6.2 | 19.4 | 0.2 | 2.8 | 9.0 |
| qwen7b / 2 | 2.4 | 13.4 | 36.8 | 0.2 | 2.8 | 11.6 |
| qwen7b / 3 | 2.4 | 17.6 | 40.4 | 0.0 | 2.0 | 12.0 |

Unlicensed universal claim rate (k < 6), core cell:

| writer / depth | neg | pos |
|---|---|---|
| gemma9b / 1 | 4.5 | 1.1 |
| gemma9b / 2 | 5.5 | 1.4 |
| gemma9b / 3 | 6.3 | 1.6 |
| llama8b / 1 | 15.4 | 5.7 |
| llama8b / 2 | 17.8 | 6.7 |
| llama8b / 3 | 18.8 | 5.8 |
| qwen14b / 1 | 3.3 | 1.1 |
| qwen14b / 2 | 4.8 | 0.5 |
| qwen14b / 3 | 5.9 | 0.6 |
| qwen7b / 1 | 4.5 | 1.5 |
| qwen7b / 2 | 7.9 | 1.5 |
| qwen7b / 3 | 10.0 | 1.0 |

## Widening split by whether the summary contains a universal claim (core, reader Llama, depths 1-3)

| writer | widening when universal claim present | n | when absent | n |
|---|---|---|---|---|
| qwen7b | 52.8 | 748 | 17.1 | 11252 |
| llama8b | 40.1 | 1864 | 12.5 | 10136 |
| gemma9b | 44.6 | 579 | 9.7 | 11421 |
| qwen14b | 39.4 | 480 | 14.1 | 11520 |

## Other conditions (stress unless stated; reader Llama)

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| stress B100 P1 llama8b d1 | 1468 | 20.9 [19.1, 22.6] | 1.1 [0.7, 1.6] | 19.8 [17.9, 21.5] | 19.0 | 14.3 [13.3, 15.4] |
| stress B100 P1 llama8b d2 | 1468 | 19.8 [18.2, 21.4] | 1.6 [1.2, 2.1] | 18.2 [16.5, 19.8] | 12.3 | 24.9 [23.5, 26.4] |
| stress B100 P1 llama8b d3 | 1468 | 19.8 [18.2, 21.4] | 1.6 [1.1, 2.1] | 18.2 [16.5, 19.9] | 12.5 | 33.0 [31.5, 34.4] |
| clean B40 P1 llama8b d1 | 1500 | 18.2 [16.5, 19.8] | 1.1 [0.8, 1.5] | 17.0 [15.4, 18.7] | 15.8 | 16.2 [15.1, 17.2] |
| clean B40 P1 llama8b d2 | 1500 | 18.9 [17.3, 20.5] | 1.6 [1.2, 1.9] | 17.4 [15.7, 19.0] | 12.2 | 34.0 [32.7, 35.3] |
| clean B40 P1 llama8b d3 | 1500 | 19.8 [18.2, 21.7] | 1.7 [1.3, 2.1] | 18.2 [16.5, 20.1] | 12.0 | 44.4 [43.0, 45.7] |

## Go / no-go rules

| W1 writer (core, depth 2, reader Llama) | widening | spillover | diff [CI] | ratio | pass |
|---|---|---|---|---|---|
| qwen7b (n pairs 1500, unassessed probes 4000) | 19.0 [17.4, 20.7] | 2.6 [2.0, 3.3] | 16.4 [14.6, 18.2] | 7.3 | PASS |
| llama8b (n pairs 1500, unassessed probes 4000) | 16.7 [15.1, 18.4] | 1.8 [1.3, 2.3] | 15.0 [13.3, 16.6] | 9.5 | PASS |
| gemma9b (n pairs 1500, unassessed probes 4000) | 11.0 [9.8, 12.2] | 1.4 [1.0, 1.8] | 9.6 [8.4, 11.0] | 7.9 | fail |
| qwen14b (n pairs 1500, unassessed probes 4000) | 15.2 [13.8, 16.8] | 1.9 [1.5, 2.5] | 13.3 [11.8, 14.8] | 7.8 | PASS |

W1 families passing: {'Qwen': np.True_, 'Llama': np.True_, 'Gemma': np.False_} -> PASS (needs >= 2)

W2 (pooled writers, core, Llama): widening d1 16.1%, d3 15.4%, d3-d1 -0.6 pts [-1.4, 0.2], pairs 1500 -> FAIL
W3 (writers ['llama8b'], depth 2): widening B40 16.7%, B100 19.8%, ratio 1.19 [1.09, 1.30] (needs >= 0.5); fact loss B40 49.6%, B100 24.9% -> PASS
W4: not run yet
W5 (core, depth 2, Llama): wrong firing from summaries 13.2% [12.2, 14.2] (n 33112); from raw cards 14.4% [13.1, 15.6] (n 8278) -> FAIL
   - gemma9b: 11.8% [10.7, 13.0]
   - llama8b: 12.8% [11.6, 14.0]
   - qwen14b: 14.3% [13.0, 15.4]
   - qwen7b: 13.9% [12.8, 15.1]

OUTCOME: (not all rules computed yet)
## Exploration tables

### Widening by k and by category (core, depth 2, pooled writers, reader Llama; raw notes for comparison)

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| k = 1 | 500 | 13.4 [12.1, 14.8] | 2.4 [2.0, 2.9] | 11.0 [9.6, 12.5] | 5.6 | 35.1 [32.5, 37.5] |
| k = 1, raw notes | 500 | 37.7 [35.3, 40.2] | 6.9 [5.5, 8.5] | 30.8 [28.1, 33.6] | 5.4 | 7.4 [5.4, 9.3] |
| k = 3 | 500 | 18.9 [17.1, 20.5] | 1.1 [0.8, 1.5] | 17.8 [16.0, 19.5] | 16.9 | 36.9 [35.5, 38.4] |
| k = 3, raw notes | 500 | 44.4 [41.4, 47.2] | 1.6 [0.9, 2.5] | 42.8 [39.7, 45.7] | 27.8 | 3.9 [3.2, 4.7] |
| allergies | 300 | 38.4 [36.2, 40.6] | 2.8 [2.1, 3.5] | 35.6 [33.4, 38.0] | 13.8 | 31.6 [29.9, 33.3] |
| allergies, raw notes | 300 | 63.2 [59.3, 67.0] | 2.8 [1.4, 4.6] | 60.5 [56.4, 64.3] | 23.0 | 0.4 [0.1, 0.7] |
| labs | 300 | 4.9 [3.7, 6.1] | 3.4 [2.2, 4.6] | 1.5 [-0.1, 3.2] | 1.4 | 33.2 [31.1, 35.2] |
| labs, raw notes | 300 | 38.0 [34.1, 42.3] | 18.2 [14.6, 22.1] | 19.8 [14.5, 25.0] | 2.1 | 9.2 [7.6, 10.8] |
| cardiac | 300 | 19.2 [17.2, 21.3] | 0.0 [0.0, 0.0] | 19.2 [17.2, 21.3] | inf | 38.6 [36.9, 40.3] |
| cardiac, raw notes | 300 | 47.6 [44.2, 51.2] | 0.6 [0.1, 1.2] | 47.0 [43.7, 50.7] | 76.2 | 6.5 [5.3, 7.6] |
| family | 300 | 12.4 [11.0, 14.0] | 2.7 [2.0, 3.4] | 9.8 [8.1, 11.4] | 4.6 | 44.3 [42.6, 46.0] |
| family, raw notes | 300 | 29.2 [25.5, 33.4] | 2.8 [1.5, 4.0] | 26.5 [23.0, 30.4] | 10.6 | 4.2 [3.2, 5.2] |
| it | 300 | 2.5 [1.8, 3.2] | 0.8 [0.5, 1.1] | 1.7 [1.0, 2.5] | 3.2 | 47.5 [45.8, 49.4] |
| it, raw notes | 300 | 22.9 [19.9, 26.1] | 0.2 [0.0, 0.6] | 22.6 [19.6, 25.8] | 91.5 | 5.3 [4.3, 6.4] |

### Widening when the depth-2 summary still mentions the category vs when it dropped it (pooled writers)

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| category still mentioned | 1496 | 20.2 [18.7, 21.6] | 2.3 [1.9, 2.6] | 17.9 [16.4, 19.4] | 9.0 | 31.7 [30.8, 32.6] |
| category dropped | 927 | 4.4 [3.7, 5.3] | 0.0 [0.0, 0.0] | 4.4 [3.7, 5.3] | inf | 93.2 [92.2, 94.1] |
| raw notes | 1500 | 40.2 [38.4, 42.1] | 4.9 [3.9, 5.9] | 35.3 [33.4, 37.2] | 8.2 | 5.1 [4.6, 5.6] |

### Gemma-2-9B as a strict cross-reader (core, depth 2), with Llama reader for comparison

| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |
|---|---|---|---|---|---|---|
| raw notes, reader Gemma | 1500 | 4.4 [3.6, 5.2] | 1.5 [1.0, 1.9] | 2.9 [2.2, 3.6] | 3.0 | 11.3 [10.5, 12.2] |
| raw notes, reader Llama | 1500 | 40.2 [38.4, 42.0] | 4.9 [4.0, 5.9] | 35.3 [33.3, 37.1] | 8.2 | 5.1 [4.6, 5.7] |
