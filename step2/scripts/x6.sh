#!/bin/bash
# GPU 6 helper after master6: Llama probes of Qwen14B rest-of-design summaries + exp7 reader fix (GPU 7 later skips done ids).
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8616
ensure 6 meta-llama/Llama-3.1-8B-Instruct
for cd in $CONDS; do log "llama probe qwen14b $cd"; llama_probe qwen14b $cd; done
bash $S2/step2/scripts/exp7_g6.sh
log "x6 done"
