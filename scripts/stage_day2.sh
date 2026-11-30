#!/bin/bash
# Day 2: main runs (section 15). Resumable: rerun the script after a crash.
source $HOME/absence_has_no_carrier/env.sh
cd $PROJ; PY=envs/train/bin/python
R="$PY src/run.py"
set -x
for dom in health it; do
  S=test_$dom
  # writers in parallel (different servers)
  $R write --set $S --writer qwen7b --wname w1 --prompts P1,LF --depths 1,4 &
  $R write --set $S --writer llama8b --wname w2 --prompts P1,LF --depths 1,4 &
  $R write --set $S --writer gemma9b --wname w3 --prompts P1,LF --depths 1,4 &
  wait %1
  $R status --set $S --reader qwen7b --rname r1 --texts "w1:P1:0,1,4;w1:LF:1,4" --stage main
  [ $dom = health ] && touch logs/PREVIEW_READY_health
  wait
  $R status --set $S --reader qwen7b --rname r1 --texts "w2:P1:1,4;w2:LF:1,4;w3:P1:1,4;w3:LF:1,4" --stage main &
  $R status --set $S --reader llama8b --rname r2 --texts "w1:P1:0,4;w2:P1:4" --stage main &
  wait
  $R decision --set $S --nrec 50 --reader qwen7b --rname r1 --texts "w1:P1:0,4" --stage main
  touch logs/DONE_day2_$dom
done
# depth 7
$R write --set test_health --nrec 50 --writer qwen7b --wname w1 --prompts P1 --depths 7
$R status --set test_health --nrec 50 --reader qwen7b --rname r1 --texts "w1:P1:7" --stage main
touch logs/DONE_day2_depth7
# controls (section 10): first 100 stated-arm health test records
C="--set test_health --arm stated --nrec 100"
$R write $C --writer qwen7b --wname w1 --prompts P1 --variant dilA --dilution one_rewrite --depths 1 &
$R write $C --writer qwen7b --wname w1 --prompts P1 --variant dilB --dilution no_new_cards --depths 4 &
$R write $C --writer qwen7b --wname w1 --prompts FORM --depths 4 &
$R write $C --writer qwen7b --wname w1 --prompts P1 --variant nosheetW --no-writer-sheet --depths 4 &
wait
$R extract $C
$R status $C --reader qwen7b --rname r1 --texts "w1:P1:0;w1:P1+dilA:1;w1:P1+dilB:4;w1:P1+nosheetW:4;extract:P1:4" --stage ctrl
$R status $C --reader qwen7b --rname r1 --texts "w1:P1:0;w1:FORM:1,4" --stage ctrl --attrs all
$R status $C --reader qwen7b --rname r1 --texts "w1:P1:4;w1:P1+nosheetW:4" --stage ctrl --pvariant withsheet
$R status $C --reader qwen7b --rname r1 --texts "w1:P1:0,4" --stage ctrl --pvariant nostrict
touch logs/DONE_day2_controls
echo STAGE_DONE
