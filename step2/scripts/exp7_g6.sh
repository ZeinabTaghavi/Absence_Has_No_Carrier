#!/bin/bash
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8616
ensure 6 meta-llama/Llama-3.1-8B-Instruct
for w in gemma9b qwen14b; do
  log "exp: reader fix $w"
  $PY probe.py --reader llama8b --instr fix --depths 2 --texts ${w}__test__stress__B40__P1
  $PY probe.py --reader llama8b --instr fix --kind rule --depths 2 --texts ${w}__test__stress__B40__P1
done
log "exp7 done"
