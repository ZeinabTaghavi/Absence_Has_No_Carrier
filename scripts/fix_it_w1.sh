source $HOME/absence_has_no_carrier/env.sh; cd $PROJ; R="envs/train/bin/python src/run.py"
set -x
$R status --set test_it --reader qwen7b --rname r1 --texts "w1:P1:0,1,4;w1:LF:1,4" --stage main
$R decision --set test_it --nrec 50 --reader qwen7b --rname r1 --texts "w1:P1:0,4" --stage main
touch logs/DONE_fix_it_w1
until curl -s localhost:8004/v1/models | grep -q 14B; do sleep 10; done
bash scripts/stage_day3.sh
