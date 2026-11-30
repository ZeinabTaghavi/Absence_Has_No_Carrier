#!/bin/bash
source $HOME/absence_has_no_carrier/env.sh
cd $PROJ; PY=envs/train/bin/python
set -x
$PY src/run.py write --set kill --writer qwen7b --wname w1 --prompts P1 --depths 1,4
$PY src/run.py status --set kill --reader qwen7b --rname r1 --texts "w1:P1:0" --stage kill --attrs all
$PY src/run.py status --set kill --reader qwen7b --rname r1 --texts "w1:P1:1" --stage kill --attrs all
$PY src/run.py status --set kill --reader qwen7b --rname r1 --texts "w1:P1:4" --stage kill --attrs all
$PY src/run.py decision --set kill --reader qwen7b --rname r1 --texts "w1:P1:0,1,4" --stage kill
echo STAGE_DONE
