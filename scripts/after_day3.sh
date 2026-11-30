source $HOME/absence_has_no_carrier/env.sh; cd $PROJ
until grep -q STAGE_DONE logs/stage_day3.log && [ -f logs/DONE_sel_r2 ]; do sleep 30; done
envs/train/bin/python src/select_stage.py analyze > logs/sel_analyze.log 2>&1
touch logs/DONE_sel_analyze
if grep -q '"testable": true' runs/sel/selectors.json; then bash scripts/stage_day4.sh > logs/stage_day4.log 2>&1; else echo "variance check failed: LoRA skipped" > logs/stage_day4.log; fi
