#!/bin/bash
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8616
ensure 6 meta-llama/Llama-3.1-8B-Instruct
log "exp: facts-only control"; $PY probe.py --reader llama8b --raw test:stress --factsonly 1
log "exp: reader fix raw"; $PY probe.py --reader llama8b --raw test:stress --instr fix; $PY probe.py --reader llama8b --kind rule --raw test:stress --instr fix
for w in qwen7b llama8b; do
  log "exp: reader fix $w"
  $PY probe.py --reader llama8b --instr fix --depths 2 --texts ${w}__test__stress__B40__P1
  $PY probe.py --reader llama8b --instr fix --kind rule --depths 2 --texts ${w}__test__stress__B40__P1
done
log "exp6 main done"
log "exp4: Gemma as strict cross-reader of core depth-2 summaries"
ensure 6 google/gemma-2-9b-it
for w in qwen7b llama8b qwen14b; do $PY probe.py --reader gemma9b --depths 2 --texts ${w}__test__stress__B40__P1; done
log "exp6 extra done"
