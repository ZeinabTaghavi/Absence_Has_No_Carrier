#!/bin/bash
# usage: start_server.sh <gpu 6|7> <model_id>; tmux session s2_srv<gpu>; port 8616 / 8617
source /mnt/data/zeinab/Absence_Has_No_Carrier/step2/env.sh
g=$1
case $g in 6|7) ;; *) echo "GPU $g not allowed"; exit 1;; esac
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $g)
tmux kill-session -t s2_srv$g 2>/dev/null; sleep 3
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i $g)
if [ "$used" -gt 2048 ]; then echo "GPU $g busy ($used MiB)"; exit 2; fi
tmux new-session -d -s s2_srv$g "bash $S2/step2/scripts/serve.sh $* > $S2/step2/logs/server_gpu$g.log 2>&1"
echo started s2_srv$g $2
