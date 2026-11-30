"""python src/manifest.py stage <name> | dev "<text>" | role <role> <model> | versions"""
import json, os, sys, subprocess, datetime
P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "manifest.json")
m = json.load(open(P)) if os.path.exists(P) else dict(stages=[], deviations=[], roles={}, versions={})
now = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
cmd = sys.argv[1]
if cmd == "stage":
    m["stages"].append(dict(stage=sys.argv[2], finished=now))
elif cmd == "dev":
    m["deviations"].append(dict(n=len(m["deviations"]) + 1, text=sys.argv[2], at=now))
elif cmd == "role":
    m["roles"][sys.argv[2]] = sys.argv[3]
elif cmd == "versions":
    root = os.path.dirname(P)
    for env in ("serve", "train"):
        out = subprocess.run([f"{root}/envs/{env}/bin/python", "-c",
            "import importlib.metadata as M,sys;print(sys.version.split()[0]);[print(p,M.version(p)) for p in "
            "['vllm','torch','transformers','peft','accelerate','datasets','statsmodels','pandas','scipy','matplotlib','httpx'] "
            "if __import__('importlib.util').util.find_spec(p.replace('-','_'))]"], capture_output=True, text=True).stdout.split("\n")
        m["versions"][env] = dict(python=out[0], **{l.split()[0]: l.split()[1] for l in out[1:] if l.strip()})
    m["versions"]["nvidia_driver"] = subprocess.run(["nvidia-smi", "--query-gpu=driver_version", "--format=csv,noheader", "-i", "1"], capture_output=True, text=True).stdout.strip()
json.dump(m, open(P, "w"), indent=1)
print(json.dumps(m)[:300])
