#!/bin/bash
source $HOME/absence_has_no_carrier/env.sh
for m in "$@"; do
  echo "=== $m $(date)"
  uvx --from 'huggingface_hub[cli]' hf download $m --exclude "*.pth" --exclude "original/*" || echo "FAILED $m"
done
echo ALLDONE $(date)
