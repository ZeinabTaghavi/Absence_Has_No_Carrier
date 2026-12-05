#!/bin/bash
# Full GPU-7 sequence: core (Llama, then Qwen14B) -> rest7 -> exp7. Resumable.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/lib.sh
export S2_PORTS=8617
swap 7 meta-llama/Llama-3.1-8B-Instruct
log "write llama8b core"; $PY write.py --writer llama8b
bash $S2/step2/scripts/core_gpu7.sh
bash $S2/step2/scripts/rest7.sh
bash $S2/step2/scripts/exp7.sh
log "master7 done"
