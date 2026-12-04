#!/bin/bash
# Size ladder moved to GPU 2 while LoRAs train on GPU 4 (resumable; day-4 ladder step then finds it done).
source $HOME/absence_has_no_carrier/env.sh
cd $PROJ; PY=envs/train/bin/python; R="$PY src/run.py"
set -x
tmux kill-session -t srv2; sleep 20
python3 -c "import json;c=json.load(open('config/servers.json'));c['qwen7b']['urls']=[u for u in c['qwen7b']['urls'] if '8002' not in u];json.dump(c,open('config/servers.json','w'),indent=1)"
bash scripts/start_server.sh 2 Qwen/Qwen2.5-14B-Instruct
until curl -s localhost:8002/v1/models | grep -q 14B; do sleep 10; done
python3 -c "import json;c=json.load(open('config/servers.json'));c['qwen14b']={'model':'Qwen/Qwen2.5-14B-Instruct','urls':['http://localhost:8002/v1']};json.dump(c,open('config/servers.json','w'),indent=1)"
S="--set test_health --nrec 100"
$R write $S --writer qwen14b --wname w14 --prompts P1 --depths 1,4
$R status $S --reader qwen14b --rname r14 --texts "w14:P1:0,4" --stage ladder
$R status $S --reader llama8b --rname r2 --texts "w14:P1:0,4" --stage ladder
touch logs/DONE_ladder_gpu2
echo LADDER_DONE
