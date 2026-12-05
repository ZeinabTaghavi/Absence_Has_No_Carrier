#!/bin/bash
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/lib.sh
export S2_PORTS=8617
C="--cell stress --budget B40 --prompt P1"
log "wait llama8b core texts"; wait_lines llama8b__test__stress__B40__P1 9000
$PY probe.py --reader llama8b --texts llama8b__test__stress__B40__P1
$PY probe.py --reader llama8b --raw test:stress
$PY probe.py --reader llama8b --kind rule --raw test:stress
$PY probe.py --reader llama8b --kind rule --depths 2 --texts llama8b__test__stress__B40__P1
wait_lines qwen7b__test__stress__B40__P1 9000
$PY probe.py --reader llama8b --texts qwen7b__test__stress__B40__P1
$PY probe.py --reader llama8b --kind rule --depths 2 --texts qwen7b__test__stress__B40__P1
log "swap to qwen14b"; swap 7 Qwen/Qwen2.5-14B-Instruct
$PY write.py --writer qwen14b $C
$PY probe.py --reader qwen14b --texts qwen14b__test__stress__B40__P1
$PY probe.py --reader qwen14b --raw test:stress
log "swap to llama8b"; swap 7 meta-llama/Llama-3.1-8B-Instruct
$PY probe.py --reader llama8b --texts qwen14b__test__stress__B40__P1
$PY probe.py --reader llama8b --kind rule --depths 2 --texts qwen14b__test__stress__B40__P1
log "core gpu7 done"
