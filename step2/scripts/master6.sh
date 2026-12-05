#!/bin/bash
# Full GPU-6 sequence (used after the /mnt/data outage): core (Qwen7B, Gemma) -> rest6 -> exp6. Resumable.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/lib.sh
export S2_PORTS=8616
swap 6 Qwen/Qwen2.5-7B-Instruct
log "write qwen7b core"; $PY write.py --writer qwen7b
bash $S2/step2/scripts/core_gpu6.sh
bash $S2/step2/scripts/rest6.sh
bash $S2/step2/scripts/exp6.sh
log "master6 done"
