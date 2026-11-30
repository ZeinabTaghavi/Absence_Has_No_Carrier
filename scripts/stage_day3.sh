#!/bin/bash
# Day 3: selectors, prompt conditions. Requires judge server in config (key "judge").
source $HOME/absence_has_no_carrier/env.sh
cd $PROJ; PY=envs/train/bin/python
R="$PY src/run.py"
set -x
$PY src/select_stage.py cands1
$PY src/select_stage.py cands2
touch logs/DONE_sel_cands
# judge (GPU 4) in parallel with reader probes
$PY src/select_stage.py judge > logs/sel_judge.log 2>&1 &
( for s in sel_health sel_it; do $R status --set $s --reader llama8b --rname r2 --texts "w1:P1+sel:1,2;w1:COV+sel:1,2" --ncand 8 --stage sel --attrs seen; done; touch logs/DONE_sel_r2 ) > logs/sel_r2.log 2>&1 &
for s in sel_health sel_it; do
  $R status --set $s --reader qwen7b --rname r1 --texts "w1:P1+sel:1,2;w1:COV+sel:1,2" --ncand 8 --stage sel --attrs seen
done
$PY src/select_stage.py qans
touch logs/DONE_sel_r1
# prompt conditions on first 100 test records per domain, writers 1 and 2 (reader 1)
WP=""
for dom in health it; do
  $R write --set test_$dom --nrec 100 --writer qwen7b --wname w1 --prompts SI,COV --depths 1,4 & WP="$WP $!"
  $R write --set test_$dom --nrec 100 --writer llama8b --wname w2 --prompts SI,COV --depths 1,4 & WP="$WP $!"
done
wait $WP
for dom in health it; do
  $R status --set test_$dom --nrec 100 --reader qwen7b --rname r1 --texts "w1:SI:1,4;w2:SI:1,4" --stage main
  $R status --set test_$dom --nrec 100 --reader qwen7b --rname r1 --texts "w1:COV:1,4;w2:COV:1,4;w1:P1:1,4;w2:P1:1,4" --stage main --pvariant OW
done
touch logs/DONE_day3_prompts
wait
echo STAGE_DONE
