#!/bin/bash
# GPU 6: Llama writes clean/B100/PS (+ Llama probes, raw clean), then Gemma writes 4 conditions (+ self probes), then Llama probes of Gemma.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/rest_lib.sh
export S2_PORTS=8616
LC="clean:B40:P1 stress:B100:P1 stress:B40:PS"
ensure 6 meta-llama/Llama-3.1-8B-Instruct
for cd in $LC; do log "write llama8b $cd"; $PY write.py --writer llama8b $(args $cd); llama_probe llama8b $cd; done
$PY probe.py --reader llama8b --raw test:clean; $PY probe.py --reader llama8b --kind rule --raw test:clean
log "swap gemma"; ensure 6 google/gemma-2-9b-it
for cd in $CONDS; do log "write gemma9b $cd"; $PY write.py --writer gemma9b $(args $cd); done
for cd in $CONDS; do $PY probe.py --reader gemma9b --texts $(stem gemma9b $cd); done
$PY probe.py --reader gemma9b --raw test:clean
log "swap llama"; ensure 6 meta-llama/Llama-3.1-8B-Instruct
for cd in $CONDS; do llama_probe gemma9b $cd; done
log "rest6 done"
