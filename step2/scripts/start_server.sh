#!/bin/bash
# usage: start_server.sh <gpu 6|7> <model_id>; tmux session s2_srv<gpu>; port 8616 / 8617. Waits until ready.
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/env.sh
g=$1
case $g in 6|7) ;; *) echo "GPU $g not allowed"; exit 1;; esac
tmux kill-session -t s2_srv$g 2>/dev/null
for i in $(seq 1 60); do
  used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $g)
  [ "$used" -lt 2048 ] && break; sleep 5
done
if [ "$used" -gt 2048 ]; then echo "$(date) GPU $g busy ($used MiB) - not starting"; exit 2; fi
tmux new-session -d -e S2=$S2 -e S2PY=$S2PY -e S2VLLM=$S2VLLM -s s2_srv$g "bash $S2/step2/scripts/serve.sh $* > $S2/step2/logs/server_gpu$g.log 2>&1"
port=86$((g+10))
for i in $(seq 1 120); do
  curl -s localhost:$port/v1/models | grep -q "$2" && { echo "$(date) ready s2_srv$g $2"; exit 0; }
  sleep 5
done
echo "$(date) server $g $2 did not become ready"; exit 3
