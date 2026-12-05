#!/bin/bash
# usage: rest_gpu.sh <gpu> <writer_key> <hf_model> "<llama-writer conditions for this GPU>" [rawclean]
# Phase 1: writer runs 4 conditions + self probes. Phase 2: swap to Llama; Llama writes its share of conditions,
# Llama probes (member + rule depth 2) on this writer's and Llama's texts.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/lib.sh
g=$1; W=$2; M=$3; LCONDS=$4; RAWCLEAN=$5
export S2_PORTS=86$((g+10))
CONDS="clean:B40:P1 stress:B100:P1 stress:B40:PS stress:B40:PJ"
stem(){ IFS=: read c b p <<< "$2"; echo "$1__test__${c}__${b}__${p}"; }
args(){ IFS=: read c b p <<< "$1"; echo "--cell $c --budget $b --prompt $p"; }
log "rest gpu$g writer $W"
cur=$(curl -s localhost:86$((g+10))/v1/models | grep -o "\"id\":\"[^\"]*\"" | head -1)
echo "$cur" | grep -q "$M" || swap $g $M
for cd in $CONDS; do log "write $W $cd"; $PY write.py --writer $W $(args $cd); done
for cd in $CONDS; do $PY probe.py --reader $W --texts $(stem $W $cd); done
$PY probe.py --reader $W --raw test:clean
log "swap to llama"; swap $g meta-llama/Llama-3.1-8B-Instruct
for cd in $LCONDS; do log "write llama8b $cd"; $PY write.py --writer llama8b $(args $cd); done
for cd in $CONDS; do
  $PY probe.py --reader llama8b --texts $(stem $W $cd)
  $PY probe.py --reader llama8b --kind rule --depths 2 --texts $(stem $W $cd)
done
for cd in $LCONDS; do
  $PY probe.py --reader llama8b --texts $(stem llama8b $cd)
  $PY probe.py --reader llama8b --kind rule --depths 2 --texts $(stem llama8b $cd)
done
if [ -n "$RAWCLEAN" ]; then
  $PY probe.py --reader llama8b --raw test:clean
  $PY probe.py --reader llama8b --kind rule --raw test:clean
fi
log "rest gpu$g done"
