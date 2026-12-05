#!/bin/bash
# usage: job.sh <name> <command...>   -> tmux session s2_<name>, log step2/logs/<name>.log
source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/env.sh
n=$1; shift
tmux new-session -d -e S2=$S2 -e S2PY=$S2PY -e S2VLLM=$S2VLLM -s s2_$n "source $S2/step2/env.sh; cd $S2/step2/src; ( $* ) >> $S2/step2/logs/$n.log 2>&1; echo EXIT \$? >> $S2/step2/logs/$n.log"
echo started s2_$n
