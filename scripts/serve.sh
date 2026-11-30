#!/bin/bash
# usage: serve.sh <gpu 1-4> <model_id> [extra vllm args]
source $HOME/absence_has_no_carrier/env.sh
g=$1; m=$2; shift 2
export CUDA_VISIBLE_DEVICES=$g
cd $PROJ
exec envs/serve/bin/vllm serve $m --dtype bfloat16 --max-model-len 8192 --gpu-memory-utilization 0.90 --enable-prefix-caching --port 800$g --max-logprobs 20 "$@"
