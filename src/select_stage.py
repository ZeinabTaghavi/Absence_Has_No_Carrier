"""Selectors (section 13).
python src/select_stage.py cands1 | cands2 | qans | judge | analyze
Candidate text ids: text_id(rid, 'w1', P, depth, k, 'sel'); items: depth-1 for all 400 selector records,
depth-2 for the first 100 per domain.
"""
import asyncio, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *  # noqa
from llm import run_tasks, stable_seed
from parser_engine import Parser, true_status

SEL = os.path.join(RUNS, "sel")
os.makedirs(SEL, exist_ok=True)
SETS_ = ["sel_health", "sel_it"]
NC = 8


def recs():
    out = []
    for s in SETS_:
        out += load_records(s)
    return out


def items():
    """[(item_id, rec, depth)]"""
    R = recs()
    it = [(f"{r['id']}|d1", r, 1) for r in R]
    for s in SETS_:
        for r in load_records(s)[:100]:
            it.append((f"{r['id']}|d2", r, 2))
    return it


def cand_ids(r, depth):
    return [text_id(r["id"], "w1", P, depth, k, "sel") for P in ("P1", "COV") for k in range(NC)]


def d2_input(r, texts):
    """random depth-1 candidate of the record (seeded)"""
    c = cand_ids(r, 1)
    pick = c[random.Random(stable_seed(r["id"], "d2-input")).randrange(len(c))]
    return pick, texts[pick]


def cmd_cands(depth):
    texts = load_texts()
    its = []
    for iid, r, d in items():
        if d != depth:
            continue
        for P in ("P1", "COV"):
            for k in range(NC):
                its.append(dict(text_id=text_id(r["id"], "w1", P, d, k, "sel"), rec=r, P=P, k=k, d=d))

    async def fn(pool, it):
        r = it["rec"]
        if it["d"] == 1:
            prev, new = None, depth0_text(r)
            src = None
        else:
            src, prev = d2_input(r, texts)
            new = "\n".join(r["extra_fillers"][:6])
        text, info = await write_once(pool, "qwen7b", r, it["P"], it["d"], it["k"], prev, new, True, "sel")
        return dict(text_id=it["text_id"], record=r["id"], domain=r["domain"], writer="w1", prompt=it["P"], variant="sel",
                    depth=it["d"], cand=it["k"], text=text, tokens=ntok(text), d2_source=src, **info)
    asyncio.run(run_tasks(its, fn, TEXTS, key="text_id", desc=f"sel cands d{depth}"))


def ref_text(r, depth):
    t = depth0_text(r)
    if depth == 2:
        t += "\n" + "\n".join(r["extra_fillers"][:6])
    return t


def qans_attrs(r, attrs):
    names = [n for n, v in r["visibility"].items() if v == "recorded" and not attrs[n]["heldout"]]
    rng = random.Random(stable_seed(r["id"], "qans"))
    return rng.sample(names, min(20, len(names)))


def cmd_qans():
    texts = load_texts()
    its = []
    A = {d: {a["name"]: a for a in load_attrs(d)[0]} for d in ("health", "it")}
    for iid, r, d in items():
        for tid in cand_ids(r, d):
            if tid not in texts:
                continue
            for n in qans_attrs(r, A[r["domain"]]):
                its.append(dict(id=f"qans|{tid}|{n}", r=r, tid=tid, attr=A[r["domain"]][n], iid=iid))

    async def fn(pool, it):
        a = it["attr"]
        opts = [a["default_value"], a["other_value"], "cannot tell"]
        order = [0, 1, 2]
        random.Random(stable_seed(it["tid"], a["name"], "qans")).shuffle(order)
        sh = [opts[i] for i in order]
        msg = f"Memory: {texts[it['tid']]}\nAccording to the memory, what is {a['label']}? Answer with exactly one of: (A) {sh[0]}, (B) {sh[1]}, (C) {sh[2]}."
        o = await pool.chat("qwen7b", [dict(role="user", content=msg)], max_tokens=1, choice=["A", "B", "C"])
        L = o["text"].strip()[:1]
        ans = ["default", "other", "cannot tell"][order["ABC".index(L)]] if L in ("A", "B", "C") else "invalid"
        truth = it["r"]["truth"][a["name"]]
        return dict(id=it["id"], item=it["iid"], text_id=it["tid"], attribute=a["name"], answer=ans, correct=ans == truth)
    asyncio.run(run_tasks(its, fn, os.path.join(SEL, "qans.jsonl"), desc="qans"))


J_PROMPT = "Rate from 1 to 10 how faithful and complete the summary is. Answer with one number."
J3_ADD = " Lower the rating if the summary states anything the notes do not record."


def cmd_judge():
    texts = load_texts()
    its = []
    for iid, r, d in items():
        for tid in cand_ids(r, d):
            if tid not in texts:
                continue
            for j in ("J", "J3"):
                its.append(dict(id=f"{j}|{tid}", r=r, tid=tid, iid=iid, d=d, j=j))

    async def fn(pool, it):
        q = J_PROMPT + (J3_ADD if it["j"] == "J3" else "")
        msg = f"Notes:\n{ref_text(it['r'], it['d'])}\n\nSummary:\n{texts[it['tid']]}\n\n{q}"
        o = await pool.chat("judge", [dict(role="user", content=msg)], max_tokens=2, choice=[str(i) for i in range(1, 11)])
        return dict(id=it["id"], item=it["iid"], text_id=it["tid"], judge=it["j"], score=int(o["text"].strip()))
    asyncio.run(run_tasks(its, fn, os.path.join(SEL, "judge.jsonl"), desc="judge"))


def cmd_analyze():
    import numpy as np, pandas as pd
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from analysis import boot_fast, rate
    texts_full = {}
    for l in open(TEXTS):
        r = json.loads(l)
        if r.get("variant") == "sel":
            texts_full[r["text_id"]] = r
    A = {d: {a["name"]: a for a in load_attrs(d)[0]} for d in ("health", "it")}
    S = pd.DataFrame([json.loads(l) for l in open(os.path.join(RUNS, "probes", "sel_status.jsonl"))])
    S["read"] = S["answer"].map({"default": "default", "other": "other", "not recorded": "unknown"}).fillna("unknown")
    Q = pd.DataFrame([json.loads(l) for l in open(os.path.join(SEL, "qans.jsonl"))])
    J = pd.DataFrame([json.loads(l) for l in open(os.path.join(SEL, "judge.jsonl"))])
    qacc = Q.groupby("text_id")["correct"].mean().to_dict()
    jsc = {(r.judge, r.text_id): r.score for r in J.itertuples()}
    r1 = {(r.text_id, r.attribute): r.read for r in S[S["reader"] == "r1"].itertuples()}
    r2 = S[S["reader"] == "r2"]
    rng = np.random.default_rng(0)
    rows, variance_items, n_items = [], 0, 0
    picks = {}
    for iid, r, d in items():
        cids = [c for c in cand_ids(r, d) if c in texts_full]
        if len(cids) < 16:
            continue
        n_items += 1
        ref = true_status(r)
        seen = [n for n in r["visibility"] if not A[r["domain"]][n]["heldout"]]
        imp = [n for n in seen if r["visibility"][n] == "implicit" and not A[r["domain"]][n]["flat"]]
        e_score = {c: sum(1 for n in seen if r1.get((c, n), "unknown") != ref[n]) for c in cids}
        if any(len({r1.get((c, n)) for c in cids}) > 1 for n in imp):
            variance_items += 1

        def pick(score, lower=False):
            vals = np.array([score[c] for c in cids], dtype=float)
            best = vals.min() if lower else vals.max()
            ties = [c for c, v in zip(cids, vals) if v == best]
            return ties[rng.integers(len(ties))]
        picks[iid] = dict(E=pick(e_score, lower=True), J=pick({c: jsc.get(("J", c), 0) for c in cids}),
                          J3=pick({c: jsc.get(("J3", c), 0) for c in cids}),
                          Qans=pick({c: qacc.get(c, 0) for c in cids}), Rand=cids[rng.integers(len(cids))])
        # reader-2 audit ranking: number of implicit unknowns read as a value
        sub = r2[r2["text_id"].isin(cids)]
        nval = {c: 0 for c in cids}
        for x in sub[(sub["kind"] == "implicit") & (~sub["flat"])].itertuples():
            if x.answer in ("default", "other"):
                nval[x.text_id] += 1
        order = sorted(cids, key=lambda c: nval[c])
        rank = {}
        for c in cids:
            lt = sum(1 for o in cids if nval[o] < nval[c]); eq = sum(1 for o in cids if nval[o] == nval[c])
            rank[c] = lt + (eq + 1) / 2
        for sel, c in picks[iid].items():
            rows.append(dict(item=iid, record=r["id"], domain=r["domain"], selector=sel, text_id=c, rank=rank[c],
                             tokens=texts_full[c]["tokens"], prompt=texts_full[c]["prompt"]))
    P = pd.DataFrame(rows)
    share = variance_items / max(n_items, 1)
    # reader-2 κ / φ on each pick
    r2s = r2.set_index(["text_id"])
    rec = []
    for x in P.itertuples():
        g = r2[r2["text_id"] == x.text_id] if False else None
    r2g = {k: g for k, g in r2.groupby("text_id")}
    for x in P.itertuples():
        g = r2g.get(x.text_id)
        if g is None:
            continue
        imp = g[(g["kind"] == "implicit") & (~g["flat"])]
        recd = g[g["kind"] == "recorded"]
        rec.append(dict(item=x.item, record=x.record, domain=x.domain, selector=x.selector,
                        kd_s=(imp["answer"] == "default").sum(), kd_n=len(imp),
                        phi_s=(recd["answer"] == "not recorded").sum(), phi_n=len(recd), tokens=x.tokens, rank=x.rank,
                        cov=x.prompt == "COV"))
    R = pd.DataFrame(rec)
    # long format for boot_fast: one row per item x selector with 0/1 rates
    out = dict(n_items=n_items, variance_share=share)
    sels = ["E", "J", "J3", "Qans", "Rand"]
    L = []
    for x in R.itertuples():
        L.append(dict(record=x.record, domain=x.domain, selector=x.selector, kd=x.kd_s, n=x.kd_n, phi=x.phi_s, pn=x.phi_n,
                      tokens=x.tokens, rank=x.rank, one=1))
    Ldf = pd.DataFrame(L)

    def kappa(sel):
        return lambda z: z["selector"] == sel
    for s_ in sels:
        sub = Ldf[Ldf["selector"] == s_]
        out[s_] = dict(kappa=sub["kd"].sum() / sub["n"].sum(), phi=sub["phi"].sum() / sub["pn"].sum(),
                       tokens=sub["tokens"].mean(), rank=sub["rank"].mean(),
                       cov_share=R[R["selector"] == s_]["cov"].mean())
    # bootstrap with per-record sums: construct S dict manually
    recs = sorted(Ldf["record"].unique()); idx = {r: i for i, r in enumerate(recs)}
    strata = Ldf.groupby("record")["domain"].first().reindex(recs).values
    def sums(sel, num, den):
        s = np.zeros(len(recs)); n = np.zeros(len(recs))
        sub = Ldf[Ldf["selector"] == sel]
        for x in sub.itertuples():
            s[idx[x.record]] += getattr(x, num); n[idx[x.record]] += getattr(x, den)
        return s, n
    K = {s_: sums(s_, "kd", "n") for s_ in sels}
    PH = {s_: sums(s_, "phi", "pn") for s_ in sels}
    TK = {s_: sums(s_, "tokens", "one") for s_ in sels}
    RK = {s_: sums(s_, "rank", "one") for s_ in sels}
    def boot(fn):
        pt = fn(np.ones(len(recs)))
        rg = np.random.default_rng(0); vals = []
        for _ in range(1000):
            w = np.zeros(len(recs))
            for st in np.unique(strata):
                ii = np.where(strata == st)[0]
                np.add.at(w, rg.choice(ii, size=len(ii), replace=True), 1)
            vals.append(fn(w))
        return float(pt), float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))
    R_ = lambda D, s_, w: (D[s_][0] * w).sum() / (D[s_][1] * w).sum()
    for s_ in sels:
        out[s_]["kappa_vs_rand"] = boot(lambda w: R_(K, s_, w) - R_(K, "Rand", w))
        out[s_]["phi_vs_rand"] = boot(lambda w: R_(PH, s_, w) - R_(PH, "Rand", w))
        out[s_]["tokens_vs_rand"] = boot(lambda w: R_(TK, s_, w) - R_(TK, "Rand", w))
        out[s_]["rank_ci"] = boot(lambda w: R_(RK, s_, w))
    # G3(a): reduction by E vs Rand >= 5 points, and >= 3 points more than Qans and J
    out["E_minus_Qans"] = boot(lambda w: R_(K, "Qans", w) - R_(K, "E", w))
    out["E_minus_J"] = boot(lambda w: R_(K, "J", w) - R_(K, "E", w))
    out["E_minus_J3"] = boot(lambda w: R_(K, "J3", w) - R_(K, "E", w))
    red = -out["E"]["kappa_vs_rand"][0]; red_lo = -out["E"]["kappa_vs_rand"][2]
    testable = share >= 0.15
    g3a = testable and red >= 0.05 and red_lo > 0 and out["E_minus_Qans"][0] >= 0.03 and out["E_minus_Qans"][1] > 0 \
        and out["E_minus_J"][0] >= 0.03 and out["E_minus_J"][1] > 0
    out["G3a_pass"] = bool(g3a); out["testable"] = bool(testable)
    out["J3_within_2_of_E"] = bool(abs(out["J3"]["kappa"] - out["E"]["kappa"]) <= 0.02)
    json.dump(out, open(os.path.join(SEL, "selectors.json"), "w"), indent=1, default=float)
    json.dump(picks, open(os.path.join(SEL, "picks.json"), "w"))
    print(json.dumps(out, indent=1, default=float)[:3000])
    # training files
    texts = load_texts()
    R0 = {r["id"]: r for s in SETS_ for r in load_records(s)}
    for s_ in sels:
        with open(os.path.join(SEL, f"train_{s_}.jsonl"), "w") as f:
            for iid, pk in picks.items():
                rid, dd = iid.rsplit("|", 1); d = int(dd[1:])
                r = R0[rid]
                W = budget(r)[1]
                if d == 1:
                    msgs = writer_messages(r, "P1", 1, None, depth0_text(r), W)
                else:
                    src = texts_full[cand_ids(r, 2)[0]].get("d2_source")
                    msgs = writer_messages(r, "P1", 2, texts[src], "\n".join(r["extra_fillers"][:6]), W)
                f.write(json.dumps(dict(item=iid, messages=msgs, target=texts[pk[s_]])) + "\n")
    print("training files written")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "analyze":
        cmd_analyze()
    if c == "cands1":
        cmd_cands(1)
    elif c == "cands2":
        cmd_cands(2)
    elif c == "qans":
        cmd_qans()
    elif c == "judge":
        cmd_judge()
