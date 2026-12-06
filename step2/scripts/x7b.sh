#!/bin/bash
# Exploration 4d (deviation 18): Gemma member probes on depth-2 B100 and PS summaries of Llama and Qwen14B.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8617
ensure 7 google/gemma-2-9b-it
for w in llama8b qwen14b; do for cd in stress:B100:P1 stress:B40:PS; do $PY probe.py --reader gemma9b --depths 2 --texts $(stem $w $cd); done; done
log "x7b done"
