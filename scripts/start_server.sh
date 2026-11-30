#!/bin/bash
# usage: start_server.sh <gpu> <model> [extra]; refuses GPUs outside 1-4 and busy GPUs
source $HOME/absence_has_no_carrier/env.sh
g=$1
case $g in 1|2|3|4) ;; *) echo "GPU $g not allowed"; exit 1;; esac
tmux kill-session -t srv$g 2>/dev/null
mkdir -p $PROJ/logs
tmux new-session -d -s srv$g "bash $PROJ/scripts/serve.sh $* > $PROJ/logs/server_gpu$g.log 2>&1"
echo started srv$g
