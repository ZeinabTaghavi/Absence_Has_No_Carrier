#!/bin/bash
source $HOME/absence_has_no_carrier/env.sh
cd $PROJ; PY=envs/train/bin/python
set -x
$PY src/run.py status --set noise --reader qwen7b --rname r1 --texts "cards:none:0" --stage noise --attrs all &
$PY src/mprobe.py --model llama8b --mname llama8b --domain health > logs/m_llama_h.log 2>&1 && $PY src/mprobe.py --model llama8b --mname llama8b --domain it > logs/m_llama_i.log 2>&1 &
$PY src/mprobe.py --model gemma9b --mname gemma9b --domain health > logs/m_gemma_h.log 2>&1 && $PY src/mprobe.py --model gemma9b --mname gemma9b --domain it > logs/m_gemma_i.log 2>&1 &
wait %1
$PY src/run.py status --set noise --reader qwen7b --rname r1 --texts "cards_shuf:none:0" --stage noise2 --attrs all --pvariant para
$PY src/mprobe.py --model qwen7b --mname qwen7b --domain health
$PY src/mprobe.py --model qwen7b --mname qwen7b --domain it
wait
echo STAGE_DONE
