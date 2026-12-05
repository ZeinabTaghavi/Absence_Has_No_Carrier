import json, os, sys
S2 = os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier")
RUNS = f"{S2}/runs/step2"
sys.path.insert(0, f"{S2}/step2/gen")
from engine import CATS, members, minfo, rules_for  # noqa

MODELS = {
    "qwen7b": "Qwen/Qwen2.5-7B-Instruct",
    "llama8b": "meta-llama/Llama-3.1-8B-Instruct",
    "gemma9b": "google/gemma-2-9b-it",
    "qwen14b": "Qwen/Qwen2.5-14B-Instruct",
    "qwen3b": "Qwen/Qwen2.5-3B-Instruct",
}
PORT = {6: 8616, 7: 8617}


def set_servers(assign):
    """assign: {gpu: model_key}. Writes step2/config/servers.json."""
    conf = {}
    for g, k in assign.items():
        conf.setdefault(k, {"model": MODELS[k], "urls": []})["urls"].append(f"http://localhost:{PORT[g]}/v1")
    os.makedirs(f"{S2}/step2/config", exist_ok=True)
    json.dump(conf, open(f"{S2}/step2/config/servers.json", "w"), indent=1)
    return conf


def load_records(split):
    return [json.loads(l) for l in open(f"{RUNS}/data/{split}.jsonl")]


def read_jsonl(path):
    out = []
    if os.path.exists(path):
        for l in open(path):
            try:
                out.append(json.loads(l))
            except Exception:
                pass
    return out


def nwords(t):
    return len(t.split())


if __name__ == "__main__":
    # usage: python common.py 6=qwen7b 7=llama8b
    print(set_servers({int(a.split("=")[0]): a.split("=")[1] for a in sys.argv[1:]}))
