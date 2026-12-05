#!/bin/bash
# GPU 7: Llama writes PJ (+ probes) while loaded, then Qwen14B writes 4 conditions (+ self probes), then Llama probes of Qwen14B.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8617
ensure 7 meta-llama/Llama-3.1-8B-Instruct
cd0="stress:B40:PJ"; log "write llama8b $cd0"; $PY write.py --writer llama8b $(args $cd0); llama_probe llama8b $cd0
log "swap qwen14b"; ensure 7 Qwen/Qwen2.5-14B-Instruct
for cd in $CONDS; do log "write qwen14b $cd"; $PY write.py --writer qwen14b $(args $cd); done
for cd in $CONDS; do $PY probe.py --reader qwen14b --texts $(stem qwen14b $cd); done
$PY probe.py --reader qwen14b --raw test:clean
log "swap llama"; ensure 7 meta-llama/Llama-3.1-8B-Instruct
for cd in $CONDS; do llama_probe qwen14b $cd; done
log "rest7 done"
