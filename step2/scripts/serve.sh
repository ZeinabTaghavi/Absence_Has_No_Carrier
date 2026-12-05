#!/bin/bash
# usage: serve.sh <gpu 6|7> <model_id>   (runs in foreground; call via start_server.sh)
source /mnt/data/zeinab/Absence_Has_No_Carrier/step2/env.sh
g=$1; m=$2; shift 2
case $g in 6|7) ;; *) echo "GPU $g not allowed"; exit 1;; esac
export CUDA_VISIBLE_DEVICES=$g
cd $S2
exec envs/serve/bin/vllm serve $m --dtype bfloat16 --max-model-len 8192 --gpu-memory-utilization 0.90 \
  --enable-prefix-caching --port 86$((g+10)) --max-num-seqs 128 "$@"
