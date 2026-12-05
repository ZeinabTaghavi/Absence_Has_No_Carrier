"""Quick diagnostic: fraction of summaries mentioning >=1 assessed focal member, by writer/depth/k/category."""
import os
import json, sys, collections
sys.path.insert(0, os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier") + "/step2/gen")
from engine import mentions
for f in sys.argv[1:]:
    T = [json.loads(l) for l in open(f)]
    c = collections.defaultdict(list)
    for t in T:
        ms = {m for (cat, m) in mentions(t["text"]) if cat == t["category"]}
        c[("depth", t["depth"])].append(bool(ms))
        if t["depth"] == 1:
            c[("cat", t["category"])].append(bool(ms)); c[("k", t["k"])].append(bool(ms))
    print(f.split("/")[-1], {k: round(sum(v) / len(v), 2) for k, v in sorted(c.items(), key=str)})
