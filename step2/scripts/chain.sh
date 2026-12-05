#!/bin/bash
# usage: chain.sh <wait-for-session> <script>: waits until tmux session ends, then runs script
while tmux has-session -t $1 2>/dev/null; do sleep 60; done
bash $2
