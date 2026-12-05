#!/bin/bash
# GPU 6 chain for the core cell. Resumable (each step skips finished ids).
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/lib.sh
export S2_PORTS=8616
C="--cell stress --budget B40 --prompt P1"
log "wait qwen7b core texts"; wait_lines qwen7b__test__stress__B40__P1 9000
log "qwen7b self probes"; $PY probe.py --reader qwen7b --texts qwen7b__test__stress__B40__P1
$PY probe.py --reader qwen7b --raw test:stress
log "swap to gemma9b"; swap 6 google/gemma-2-9b-it
$PY write.py --writer gemma9b $C
$PY probe.py --reader gemma9b --texts gemma9b__test__stress__B40__P1
$PY probe.py --reader gemma9b --raw test:stress
log "swap to llama8b"; swap 6 meta-llama/Llama-3.1-8B-Instruct
$PY probe.py --reader llama8b --texts gemma9b__test__stress__B40__P1
$PY probe.py --reader llama8b --kind rule --depths 2 --texts gemma9b__test__stress__B40__P1
log "core gpu6 done"
