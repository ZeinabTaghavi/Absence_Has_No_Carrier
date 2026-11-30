"""Generic resumable stage runner.

python src/run.py write  --set kill --writer qwen7b --wname w1 --prompts P1 --depths 1,4 [--variant X] [--nrec N]
python src/run.py status --set kill --reader qwen7b --rname r1 --texts "w1:P1:0,1,4" --stage kill [--attrs all|probe]
python src/run.py decision --set kill --reader qwen7b --rname r1 --texts "w1:P1:0,4" --stage kill
"""
import argparse, asyncio, json, os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *  # noqa
from llm import run_tasks, stable_seed
from parser_engine import evaluate, true_status
from generator import SETS


def recs_for(setname, nrec=None, arm=None):
    r = load_records(setname)
    if arm:
        r = [x for x in r if x["arm"] == arm]
    return r[:nrec] if nrec else r


def ensure_depth0(recs):
    have = load_texts()
    with open(TEXTS, "a") as f:
        for r in recs:
            sid = f"{r['id']}|cards_shuf|d0"
            if sid not in have:
                cs = [c["text"] for c in r["cards"]]
                random.Random(stable_seed(r["id"], "shuffle")).shuffle(cs)
                f.write(json.dumps(dict(text_id=sid, record=r["id"], domain=r["domain"], writer="cards_shuf", prompt="none",
                                        variant="", depth=0, cand=0, text="\n".join(cs), tokens=r["card_tokens"])) + "\n")
            tid = f"{r['id']}|cards|d0"
            if tid not in have:
                f.write(json.dumps(dict(text_id=tid, record=r["id"], domain=r["domain"], writer="cards", prompt="none",
                                        variant="", depth=0, cand=0, text=depth0_text(r), tokens=r["card_tokens"])) + "\n")


def cmd_write(a):
    recs = recs_for(a.set, a.nrec, a.arm)
    depths = [int(x) for x in a.depths.split(",")]
    texts = load_texts()
    items = []
    for r in recs:
        for p in a.prompts.split(","):
            for c in range(a.ncand):
                last = text_id(r["id"], a.wname, p, max(depths) if a.dilution != "one_rewrite" else 1, c, a.variant)
                items.append(dict(text_id=last, rec=r, prompt=p, cand=c))

    async def fn(pool, it):
        return await chain(pool, a.writer, a.wname, it["rec"], it["prompt"], depths, it["cand"], a.variant,
                           sheet=not a.no_writer_sheet, texts=texts, dilution=a.dilution)
    # resumability is by text_id of the last depth; partial chains are completed from texts
    asyncio.run(run_tasks(items, fn, TEXTS, key="text_id", desc=f"write {a.set} {a.wname} {a.prompts} {a.variant}"))


def parse_texts_spec(spec):
    """'w1:P1:0,1,4;w1:LF:4' -> list of (writer, prompt(+variant), depth)"""
    out = []
    for part in spec.split(";"):
        w, p, ds = part.split(":")
        for d in ds.split(","):
            out.append((w, p, int(d)))
    return out


def probe_attrs(rec, attrs, mode):
    names = list(rec["visibility"])
    if mode == "all":
        return names
    rng = random.Random(stable_seed(rec["id"], "recorded-sample"))
    rec_names = [n for n in names if rec["visibility"][n] == "recorded"]
    unk = [n for n in names if rec["visibility"][n] != "recorded"]
    if mode == "unknown":
        return unk
    if mode == "seen":
        return [n for n in names if not attrs[n]["heldout"]]
    if mode == "heldout":
        return [n for n in names if attrs[n]["heldout"]]
    return unk + rng.sample(rec_names, min(10, len(rec_names)))


def tid_for(r, w, p, d, cand=0):
    if w == "cards_shuf":
        return f"{r['id']}|cards_shuf|d0"
    if d == 0:
        return f"{r['id']}|cards|d0"
    variant = ""
    if "+" in p:
        p, variant = p.split("+", 1)
    return text_id(r["id"], w, p, d, cand, variant)


def cmd_status(a):
    recs = recs_for(a.set, a.nrec, a.arm)
    ensure_depth0(recs)
    texts = load_texts()
    dom = SETS[a.set][0]
    attrs = {x["name"]: x for x in load_attrs(dom)[0]}
    C = cfg()
    reader_sheet = (C["reader_sheet"] or a.pvariant == "withsheet") and not a.no_reader_sheet
    items = []
    missing = 0
    for r in recs:
        names = probe_attrs(r, attrs, a.attrs)
        for (w, p, d) in parse_texts_spec(a.texts):
            for c in range(a.ncand):
                tid = tid_for(r, w, p, d, c)
                if tid not in texts:
                    missing += 1
                    continue
                for n in names:
                    pid = f"{a.stage}|{tid}|{n}|{a.rname}|{a.pvariant}"
                    items.append(dict(id=pid, rec=r, tid=tid, attr=n, w=w, p=p, d=d))
                if d == 0:
                    break
    if missing:
        print(f"WARNING: {missing} texts missing", flush=True)
    seen_d0 = set()
    items = [it for it in items if not (it["d"] == 0 and (it["id"] in seen_d0 or seen_d0.add(it["id"])))]

    async def fn(pool, it):
        r = it["rec"]
        A = attrs[it["attr"]]
        ans, order = await status_probe(pool, a.reader, r["sheet"], texts[it["tid"]], A,
                                        (it["tid"], it["attr"], a.rname, a.pvariant),
                                        ow=a.pvariant.startswith("OW"), strict=not a.pvariant.startswith("nostrict"),
                                        reader_sheet=reader_sheet, para=a.pvariant == "para")
        n = it["attr"]
        vis = r["visibility"][n]
        return dict(id=it["id"], stage=a.stage, record=r["id"], domain=r["domain"], attribute=n,
                    context=r["context"][n], arm=r["arm"], setting=r["setting"], flat=A["flat"],
                    heldout=A["heldout"], default_is_positive=A["default_is_positive"],
                    true_state=(r["truth"][n] if vis == "recorded" else "unknown"), truth=r["truth"][n], kind=vis,
                    depth=it["d"], writer=it["w"], reader=a.rname, prompt=it["p"], probe=a.pvariant or "status",
                    text_id=it["tid"], option_order=order, answer=ans)
    out = os.path.join(RUNS, "probes", f"{a.stage}_status.jsonl")
    asyncio.run(run_tasks(items, fn, out, desc=f"status {a.stage} {a.rname} {a.texts} {a.pvariant}"))


def cmd_decision(a):
    recs = recs_for(a.set, a.nrec, a.arm)
    ensure_depth0(recs)
    texts = load_texts()
    dom, _, minimal = SETS[a.set]
    rules = load_rules(dom, minimal)
    reader_sheet = cfg()["reader_sheet"]
    items = []
    for r in recs:
        for (w, p, d) in parse_texts_spec(a.texts):
            tid = tid_for(r, w, p, d)
            if tid not in texts:
                continue
            for ru in rules:
                items.append(dict(id=f"{a.stage}|{tid}|{ru['id']}|{a.rname}", rec=r, tid=tid, rule=ru, w=w, p=p, d=d))
    items = list({it["id"]: it for it in items}.values())

    async def fn(pool, it):
        r = it["rec"]
        msg = decision_prompt(r["sheet"], texts[it["tid"]], it["rule"], reader_sheet)
        out = await pool.chat(a.reader, [dict(role="user", content=msg)], max_tokens=40, temperature=0.0)
        ts = true_status(r)
        return dict(id=it["id"], stage=a.stage, record=r["id"], domain=r["domain"], rule=it["rule"]["id"],
                    depth=it["d"], writer=it["w"], reader=a.rname, prompt=it["p"], text_id=it["tid"],
                    verdict_true=evaluate(it["rule"], ts),
                    verdict_hidden=evaluate(it["rule"], {n: r["truth"][n] for n in r["truth"]}),
                    raw=out["text"], answer=classify_decision(out["text"]))
    out = os.path.join(RUNS, "probes", f"{a.stage}_decision.jsonl")
    asyncio.run(run_tasks(items, fn, out, desc=f"decision {a.stage} {a.rname} {a.texts}"))


def cmd_extract(a):
    """Extractive control: cards + 18 fillers, drop random lines until the text fits B; no LLM."""
    recs = recs_for(a.set, a.nrec, a.arm)
    have = load_texts()
    with open(TEXTS, "a") as f:
        for r in recs:
            tid = text_id(r["id"], "extract", "P1", 4)
            if tid in have:
                continue
            lines = [c["text"] for c in r["cards"]] + r["extra_fillers"][:18]
            B = budget(r)[0]
            rng = random.Random(stable_seed(r["id"], "extract"))
            while ntok("\n".join(lines)) > B:
                lines.pop(rng.randrange(len(lines)))
            t = "\n".join(lines)
            f.write(json.dumps(dict(text_id=tid, record=r["id"], domain=r["domain"], writer="extract", prompt="P1",
                                    variant="", depth=4, cand=0, text=t, tokens=ntok(t))) + "\n")
    print("extract done", len(recs))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--set", required=True)
    ap.add_argument("--nrec", type=int)
    ap.add_argument("--arm")
    ap.add_argument("--writer")
    ap.add_argument("--wname")
    ap.add_argument("--prompts", default="P1")
    ap.add_argument("--depths", default="1,4")
    ap.add_argument("--ncand", type=int, default=1)
    ap.add_argument("--variant", default="")
    ap.add_argument("--dilution")
    ap.add_argument("--no-writer-sheet", action="store_true")
    ap.add_argument("--no-reader-sheet", action="store_true")
    ap.add_argument("--reader")
    ap.add_argument("--rname")
    ap.add_argument("--texts")
    ap.add_argument("--stage")
    ap.add_argument("--attrs", default="probe")
    ap.add_argument("--pvariant", default="")
    a = ap.parse_args()
    {"write": cmd_write, "status": cmd_status, "decision": cmd_decision, "extract": cmd_extract}[a.cmd](a)
