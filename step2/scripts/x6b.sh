#!/bin/bash
# Exploration 4c (deviation 18): Gemma rule probes on raw stress notes and core depth-2 summaries.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8616
ensure 6 google/gemma-2-9b-it
$PY probe.py --reader gemma9b --kind rule --raw test:stress
for w in qwen7b llama8b gemma9b qwen14b; do $PY probe.py --reader gemma9b --kind rule --depths 2 --texts ${w}__test__stress__B40__P1; done
log "x6b done"
