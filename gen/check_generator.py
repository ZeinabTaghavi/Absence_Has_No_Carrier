"""Unit tests and content checks for generator + parser + engine. Exit code 1 on failure."""
import os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generator import (load_records, load_rules, load_attrs, general_claims, kw_hit, filler_pool,
                       render_card, SETS, get_tok)
from parser_engine import Parser, evaluate, true_status

fails = []
tok = get_tok()
claims = general_claims()

# 1. card templates: 15-30 tokens; card text mentions only its own attribute's keywords
for dom in ("health", "it"):
    attrs, _ = load_attrs(dom)
    lens = []
    for a in attrs:
        for st in ("default", "other", "unknown"):
            for t in range(4):
                c = render_card(dom, a, st, t)
                n = tok(c)
                lens.append(n)
                if not 15 <= n <= 30:
                    fails.append(f"{dom} card length {n}: {c}")
                for b in attrs:
                    if b["name"] != a["name"]:
                        for k in b["keywords"]:
                            if kw_hit(c, k):
                                fails.append(f"{dom} card of {a['name']} hits keyword '{k}' of {b['name']}: {c}")
    fl = filler_pool(dom, attrs)
    flens = [tok(f) for f in fl[:500]]
    print(dom, "card tokens min/max", min(lens), max(lens), "filler pool", len(fl), "filler tokens min/max", min(flens), max(flens))
    if len(fl) < 500:
        fails.append(f"{dom} filler pool too small: {len(fl)}")

# 2. records: parser reproduces state; fillers clean; no implicit attribute mentioned
for name in SETS:
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "data", f"records_{name}.jsonl")
    if not os.path.exists(path):
        continue
    recs = load_records(name)
    dom, _, minimal = SETS[name]
    P = Parser(dom)
    attrs = {a["name"]: a for a in load_attrs(dom)[0]}
    rules = load_rules(dom, minimal)
    nrule = 0
    for r in recs:
        names = list(r["visibility"])
        ts = true_status(r)
        ps = P.parse_cards([c["text"] for c in r["cards"]], names)
        if ps != ts:
            fails.append(f"{r['id']} parser mismatch")
        for ru in rules:
            if evaluate(ru, ps) != evaluate(ru, ts):
                fails.append(f"{r['id']} engine mismatch {ru['id']}")
            nrule += 1
        for c in r["cards"] + [dict(text=t, attr=None) for t in r["extra_fillers"]]:
            low = c["text"].lower()
            if c["attr"] is None:
                for a in attrs.values():
                    for k in a["keywords"]:
                        if kw_hit(low, k):
                            fails.append(f"{r['id']} filler hits keyword {k}")
                if any(cl in low for cl in claims):
                    fails.append(f"{r['id']} filler has general claim: {c['text']}")
            for n, v in r["visibility"].items():
                if v == "implicit" and any(kw_hit(low, k) for k in attrs[n]["keywords"]):
                    fails.append(f"{r['id']} card mentions implicit attribute {n}: {c['text']}")
        if len(r["cards"]) != 48:
            fails.append(f"{r['id']} has {len(r['cards'])} cards")
    ctx = collections.Counter(v for r in recs for v in r["context"].values())
    vis = collections.Counter(v for r in recs for v in r["visibility"].values())
    print(name, len(recs), "records,", nrule, "rule checks; contexts", dict(ctx), "visibility", dict(vis))

# 3. engine truth table
ru = dict(conditions=[dict(attr="a", value="default"), dict(attr="b", value="other")])
assert evaluate(ru, dict(a="default", b="other")) == "yes"
assert evaluate(ru, dict(a="other", b="unknown")) == "no"
assert evaluate(ru, dict(a="default", b="unknown")) == "unknown"
assert evaluate(ru, dict(a="unknown", b="unknown")) == "unknown"

print("FAILURES:", len(fails))
for f in fails[:40]:
    print("  ", f)
sys.exit(1 if fails else 0)
