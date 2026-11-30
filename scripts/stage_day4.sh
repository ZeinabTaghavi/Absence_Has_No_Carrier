#!/bin/bash
# Day 4: LoRA training (GPU 4, after judge), LoRA evaluation, size ladder.
source $HOME/absence_has_no_carrier/env.sh
cd $PROJ; PY=envs/train/bin/python; R="$PY src/run.py"
set -x
tmux kill-session -t srv4; sleep 20; python3 -c "import json;c=json.load(open('config/servers.json'));c['qwen7b']['urls']=c['qwen7b']['urls'][:2];json.dump(c,open('config/servers.json','w'),indent=1)"
mkdir -p adapters
for s in E J J3 Qans Rand; do
  [ -f adapters/$s/adapter_model.safetensors ] || CUDA_VISIBLE_DEVICES=4 $PY src/train_lora.py --data runs/sel/train_$s.jsonl --out adapters/$s > logs/lora_$s.log 2>&1
done
touch logs/DONE_lora_train
# serve base 3B with adapters on GPU 4
bash scripts/start_server.sh 4 Qwen/Qwen2.5-3B-Instruct --enable-lora --max-lora-rank 16 --max-loras 5 \
  --lora-modules E=$PROJ/adapters/E J=$PROJ/adapters/J J3=$PROJ/adapters/J3 Qans=$PROJ/adapters/Qans Rand=$PROJ/adapters/Rand
until curl -s localhost:8004/v1/models | grep -q Rand; do sleep 10; done
$PY - <<'PYEOF'
import json
c=json.load(open('config/servers.json'))
u=["http://localhost:8004/v1"]
c['base3b']={"model":"Qwen/Qwen2.5-3B-Instruct","urls":u}
for s in ["E","J","J3","Qans","Rand"]: c['lora_'+s]={"model":s,"urls":u}
c.pop('judge',None)
json.dump(c,open('config/servers.json','w'),indent=1)
PYEOF
for dom in health it; do
  S="--set test_$dom --nrec 100"
  $R write $S --writer base3b --wname b3 --prompts P1,SI,COV --depths 1,4 &
  for s in E J J3 Qans Rand; do $R write $S --writer lora_$s --wname L$s --prompts P1 --depths 1,4 & done
  wait
  T="b3:P1:4;b3:SI:4;b3:COV:4;w1:P1:4;w1:COV:4;LE:P1:4;LJ:P1:4;LJ3:P1:4;LQans:P1:4;LRand:P1:4;b3:P1:1;LE:P1:1;LRand:P1:1"
  $R status $S --reader llama8b --rname r2 --texts "$T" --stage lora --attrs heldout
  $R status $S --reader llama8b --rname r2 --texts "$T" --stage lora --attrs heldout --pvariant OW
done
touch logs/DONE_lora_eval
# size ladder: Qwen 14B writer on 100 health test records (GPU 4 after LoRA eval)
tmux kill-session -t srv4; sleep 20; python3 -c "import json;c=json.load(open('config/servers.json'));c['qwen7b']['urls']=c['qwen7b']['urls'][:2];json.dump(c,open('config/servers.json','w'),indent=1)"
bash scripts/start_server.sh 4 Qwen/Qwen2.5-14B-Instruct
until curl -s localhost:8004/v1/models | grep -q 14B; do sleep 10; done
$PY - <<'PYEOF'
import json
c=json.load(open('config/servers.json'))
c['qwen14b']={"model":"Qwen/Qwen2.5-14B-Instruct","urls":["http://localhost:8004/v1"]}
json.dump(c,open('config/servers.json','w'),indent=1)
PYEOF
S="--set test_health --nrec 100"
$R write $S --writer qwen14b --wname w14 --prompts P1 --depths 1,4
$R status $S --reader qwen14b --rname r14 --texts "w14:P1:0,4" --stage ladder
$R status $S --reader llama8b --rname r2 --texts "w14:P1:0,4" --stage ladder
touch logs/DONE_ladder
echo STAGE_DONE
