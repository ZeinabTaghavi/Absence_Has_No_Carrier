source ${S2:-/mnt/data/zeinab/Absence_Has_No_Carrier}/step2/scripts/lib.sh
CONDS="clean:B40:P1 stress:B100:P1 stress:B40:PS stress:B40:PJ"
stem(){ IFS=: read c b p <<< "$2"; echo "$1__test__${c}__${b}__${p}"; }
args(){ IFS=: read c b p <<< "$1"; echo "--cell $c --budget $b --prompt $p"; }
ensure(){ cur=$(curl -s localhost:$S2_PORTS/v1/models); echo "$cur" | grep -q "$2" || swap $1 $2; refresh_servers >/dev/null; }
llama_probe(){ $PY probe.py --reader llama8b --texts $(stem $1 $2); $PY probe.py --reader llama8b --kind rule --depths 2 --texts $(stem $1 $2); }
