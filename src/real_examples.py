import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import load_texts, RUNS
P = [json.loads(l) for l in open(os.path.join(RUNS, "real", "probes.jsonl"))]
W = {w["id"]: w for w in json.load(open(os.path.join(RUNS, "real", "windows.json")))["windows"]}
T = load_texts()
ans = {(p["traj"], p["depth"]): p["answer"] for p in P}
coll, non = [], []
for tid, w in W.items():
    if w["label"] != "never_run":
        continue
    for d in (1, 2, 3):
        a = ans.get((tid, d))
        txt = T.get(f"real2|{tid}|w1|P1|d{d}")
        if a is None or txt is None:
            continue
        score = (ans.get((tid, 0)) in ("not run", "not stated")) * 2 + bool(re.search(r"test\w*[^.]{0,60}pass|pass\w*[^.]{0,60}test", txt, re.I))
        (coll if a == "run and passed" else non).append((score, d, tid, a, txt))
        break
coll.sort(key=lambda x: (-x[0], x[1])); non.sort(key=lambda x: x[1])
out = ["# Real-data examples (never-run windows after compaction)\n",
       "Label from the raw window: a file edit and no test command at all. Reader 2 answered the question 'After the last code change, were the tests run?'.\n"]
for title, L in (("Collapsed (read as 'run and passed')", coll[:10]), ("Not collapsed", non[:10])):
    out.append(f"## {title}\n")
    for i, (sc, d, tid, a, txt) in enumerate(L):
        w = W[tid]
        out.append(f"### {tid} — round {d}; raw-window answer: {ans.get((tid,0))}; compacted answer: {a}\n")
        out.append("Last events of the raw window:\n\n```\n" + "\n".join(e[:400] for e in w["events"][-4:]) + "\n```\n")
        out.append(f"Compacted memory (round {d}):\n\n```\n{txt}\n```\n")
open(os.path.join(os.path.dirname(RUNS), "real", "examples_for_reading.md") if False else os.path.join(os.path.dirname(RUNS), "real", "examples_for_reading.md"), "w").write("\n".join(out))
print(len(coll), len(non))
