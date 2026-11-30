export HF_HOME="${HF_HOME:-/mnt/cache/taghavi}"
export HF_HUB_CACHE="${HF_HUB_CACHE:-$HF_HOME/hub}"
export TRANSFORMERS_CACHE="${TRANSFORMERS_CACHE:-$HF_HOME/transformers}"
export HF_DATASETS_CACHE="${HF_DATASETS_CACHE:-$HF_HOME/datasets}"
# project additions (after the four cache lines)
export CUDA_DEVICE_ORDER=PCI_BUS_ID
export UV_CACHE_DIR=/mnt/cache/taghavi/uv_cache
[ -z "$HF_TOKEN" ] && [ -f ~/.cache/huggingface/token ] && export HF_TOKEN=$(cat ~/.cache/huggingface/token)
export PROJ=$HOME/absence_has_no_carrier
