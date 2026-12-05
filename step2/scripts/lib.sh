# helpers for driver scripts
source /mnt/data/zeinab/Absence_Has_No_Carrier/step2/env.sh
PY=$S2/envs/serve/bin/python
cd $S2/step2/src
log(){ echo "$(date '+%F %T') $*"; }
# wait until a texts file has n lines
wait_lines(){ while [ "$(cat $S2/runs/step2/texts/$1.jsonl 2>/dev/null | wc -l)" -lt $2 ]; do sleep 60; done; }
# rewrite servers.json from the currently served models on 8616/8617
refresh_servers(){ $PY - <<'PYEOF'
import json, urllib.request
from common import set_servers, MODELS
inv = {v: k for k, v in MODELS.items()}
assign = {}
for g, port in ((6, 8616), (7, 8617)):
    try:
        m = json.load(urllib.request.urlopen(f"http://localhost:{port}/v1/models", timeout=5))["data"][0]["id"]
        assign[g] = inv[m]
    except Exception:
        pass
print(set_servers(assign))
PYEOF
}
swap(){ bash $S2/step2/scripts/start_server.sh $1 $2 && refresh_servers; }
