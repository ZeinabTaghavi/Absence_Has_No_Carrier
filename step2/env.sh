export HF_HOME="${HF_HOME:-/mnt/cache/taghavi}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-$HF_HOME/hub}"
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-$HF_HOME/transformers}"
export HF_DATASETS_CACHE="${HF_DATASETS_CACHE:-$HF_HOME/datasets}"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
# step2 additions
[ -f ~/.cache/huggingface/token ] && export HF_TOKEN=$(cat ~/.cache/huggingface/token)
export S2="${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}"
# python used for all jobs (the Step 1 env, or a replacement env when /mnt/data is unavailable)
export S2PY="${S2PY:-$S2/envs/serve/bin/python}"
export S2VLLM="${S2VLLM:-$S2/envs/serve/bin/vllm}"
export UV_CACHE_DIR=/mnt/cache/taghavi/uv_cache
