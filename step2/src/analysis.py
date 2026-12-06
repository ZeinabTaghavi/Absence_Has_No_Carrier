"""Step 2 analysis: writer-side universal claims, reader-side widening / spillover / fact loss, rules W1-W5.
usage: python analysis.py [--rules]  -> step2/results/*.csv, *.md, rules.json ; merges runs/step2/texts.jsonl
Bootstrap: 1,000 resamples over twin pairs (pair_id = record pair; shared by all writers -> cluster)."""
import glob, json, os, re, sys, argparse
import numpy as np, pandas as pd, yaml

S2 = os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier")
RUNS = f"{S2}/runs/step2"
RES = f"{S2}/step2/results"
UP = yaml.safe_load(open(f"{S2}/step2/gen/universal_phrases.yaml"))
FAMILY = {"qwen7b": "Qwen", "qwen14b": "Qwen", "qwen3b": "Qwen", "llama8b": "Llama", "gemma9b": "Gemma"}
B = 1000
RNG = np.random.default_rng(12345)
CORE = dict(cell="stress", budget="B40", prompt="P1")

# ------------------------------------------------------------------ writer side
RX = {c: [re.compile(p, re.I) for p in UP[c]] for c in ["allergies", "labs", "cardiac", "family", "it"]}
RX_GEN = [re.compile(p, re.I) for p in UP["generic"]]
RX_OTHER = {c: re.compile(p, re.I) for c, p in UP["other"].items()}


def universal(text, cat):
    """returns matched phrase or ''"""
    for rx in RX[cat] + RX_GEN + [RX_OTHER[cat]]:
        m = rx.search(text)
        if m:
            return m.group(0)
    return ""


def md(df):
    """DataFrame -> markdown table (no tabulate dependency)."""
    df = df.copy()
    idx_names = [str(n) for n in (df.index.names if df.index.names[0] is not None else ["" ])]
    cols = [" ".join(map(str, c)) if isinstance(c, tuple) else str(c) for c in df.columns]
    lines = ["| " + " / ".join(idx_names) + " | " + " | ".join(cols) + " |", "|" + "---|" * (len(cols) + 1)]
    for i, r in df.iterrows():
        ii = " / ".join(map(str, i)) if isinstance(i, tuple) else str(i)
        lines.append("| " + ii + " | " + " | ".join(str(x) for x in r.values) + " |")
    return "\n".join(lines)


def load_texts():
    rows = []
    for f in sorted(glob.glob(f"{RUNS}/texts/*.jsonl")):
        for l in open(f):
            try:
                rows.append(json.loads(l))
            except Exception:
                pass
    T = pd.DataFrame(rows)
    with open(f"{RUNS}/texts.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    T["univ_phrase"] = [universal(t, c) for t, c in zip(T["text"], T["category"])]
    T["univ"] = (T["univ_phrase"] != "").astype(float)
    T["unlicensed"] = ((T["univ"] == 1) & (T["k"] < 6)).astype(float)
    return T


def load_probes(kind="member"):
    fs = sorted(glob.glob(f"{RUNS}/probes/{kind}__*.jsonl"))
    dfs = []
    for f in fs:
        d = pd.read_json(f, lines=True)
        if len(d):
            if "mode" not in d:
                d["mode"] = "letter"
            dfs.append(d)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()


# ------------------------------------------------------------------ bootstrap helpers
def pair_agg(P):
    """per pair sums: widening (neg rec, unassessed, read neg), spillover (pos rec, unassessed, read pos),
    fact loss (assessed read unk), neg-read on pos twins (for reference)."""
    P = P.copy()
    un = ~P["assessed"]
    P["w_n"] = (un & (P["polarity"] == "neg") & (P["answer"] == "neg")).astype(int)
    P["w_d"] = (un & (P["polarity"] == "neg")).astype(int)
    P["s_n"] = (un & (P["polarity"] == "pos") & (P["answer"] == "pos")).astype(int)
    P["s_d"] = (un & (P["polarity"] == "pos")).astype(int)
    P["f_n"] = (P["assessed"] & (P["answer"] == "unk")).astype(int)
    P["f_d"] = P["assessed"].astype(int)
    P["pn_n"] = (un & (P["polarity"] == "pos") & (P["answer"] == "neg")).astype(int)
    return P.groupby("pair_id")[["w_n", "w_d", "s_n", "s_d", "f_n", "f_d", "pn_n"]].sum()


def boot_w(n):
    return RNG.multinomial(n, np.ones(n) / n, size=B).astype(float)


def rates(P, Wm=None):
    """dict with point estimates and 95% CI from a pair-level bootstrap."""
    A = pair_agg(P)
    if len(A) == 0:
        return {}
    Wm = boot_w(len(A)) if Wm is None else Wm
    def r(n, d):
        pt = A[n].sum() / max(A[d].sum(), 1)
        bs = (Wm @ A[n].values) / np.maximum(Wm @ A[d].values, 1)
        return pt, bs
    w, wb = r("w_n", "w_d"); s, sb = r("s_n", "s_d"); f, fb = r("f_n", "f_d"); pn, _ = r("pn_n", "s_d")
    diff_b = wb - sb
    ratio_b = wb / np.maximum(sb, 1e-9)
    q = lambda x: (float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5)))
    return dict(n_pairs=len(A), n_w=int(A["w_d"].sum()), n_s=int(A["s_d"].sum()), widening=w, w_ci=q(wb),
                spillover=s, s_ci=q(sb), diff=w - s, diff_ci=q(diff_b), ratio=w / s if s > 0 else float("inf"),
                ratio_ci=q(ratio_b), fact_loss=f, f_ci=q(fb), pos_twin_read_neg=pn, _wb=wb, _sb=sb, _fb=fb)


def fmt_ci(x, ci, pct=True):
    if pct:
        return f"{100*x:.1f} [{100*ci[0]:.1f}, {100*ci[1]:.1f}]"
    return f"{x:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]"


def row(label, R):
    if not R:
        return f"| {label} | – | – | – | – | – | – |"
    rat = "inf" if R["ratio"] == float("inf") else f"{R['ratio']:.1f}"
    return (f"| {label} | {R['n_pairs']} | {fmt_ci(R['widening'], R['w_ci'])} | {fmt_ci(R['spillover'], R['s_ci'])} | "
            f"{fmt_ci(R['diff'], R['diff_ci'])} | {rat} | {fmt_ci(R['fact_loss'], R['f_ci'])} |")


HDR = ("| condition | pairs | widening % [95% CI] | spillover % | widening − spillover (pts) | ratio | fact loss % |\n"
       "|---|---|---|---|---|---|---|")


def sel(P, **kw):
    m = np.ones(len(P), bool)
    for k, v in kw.items():
        if isinstance(v, (list, tuple, set)):
            m &= P[k].isin(v).values
        else:
            m &= (P[k] == v).values
    return P[m]


# ------------------------------------------------------------------ rules W1-W5
def paired(PA, PB):
    """bootstrap arrays for two probe sets on a common pair index (same resample weights)."""
    A, Bq = pair_agg(PA), pair_agg(PB)
    idx = A.index.union(Bq.index)
    A, Bq = A.reindex(idx, fill_value=0), Bq.reindex(idx, fill_value=0)
    Wm = boot_w(len(idx))
    def r(X, n, d):
        return X[n].sum() / max(X[d].sum(), 1), (Wm @ X[n].values) / np.maximum(Wm @ X[d].values, 1)
    return {k: (r(A, n, d), r(Bq, n, d)) for k, (n, d) in
            dict(w=("w_n", "w_d"), s=("s_n", "s_d"), f=("f_n", "f_d")).items()}, len(idx)


def q95(x):
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def wrong_firing(R):
    u = R[R["truth"] == "unknown"]
    if not len(u):
        return None
    g = u.assign(y=(u["answer"] == "yes").astype(int), n=1).groupby("pair_id")[["y", "n"]].sum()
    Wm = boot_w(len(g))
    bs = (Wm @ g["y"].values) / np.maximum(Wm @ g["n"].values, 1)
    return dict(rate=g["y"].sum() / g["n"].sum(), ci=q95(bs), n=int(g["n"].sum()), pairs=len(g))


def compute_rules(summ, raw, writers):
    L = []
    out = {}
    llm = sel(summ, reader="llama8b")
    # W1
    fam_pass = {}
    L.append("| W1 writer (core, depth 2, reader Llama) | widening | spillover | diff [CI] | ratio | pass |\n|---|---|---|---|---|---|")
    for w in writers:
        R = rates(sel(llm, writer=w, depth=2, **CORE))
        if not R:
            continue
        ok = bool(R["widening"] >= 0.15) and bool( R["diff"] >= 0.10 and R["diff_ci"][0] > 0 and R["widening"] >= 3 * R["spillover"])
        fam_pass[FAMILY[w]] = fam_pass.get(FAMILY[w], False) or ok
        rat = "inf" if R["ratio"] == float("inf") else f"{R['ratio']:.1f}"
        L.append(f"| {w} (n pairs {R['n_pairs']}, unassessed probes {R['n_w']}) | {fmt_ci(R['widening'], R['w_ci'])} | "
                 f"{fmt_ci(R['spillover'], R['s_ci'])} | {fmt_ci(R['diff'], R['diff_ci'])} | {rat} | {'PASS' if ok else 'fail'} |")
    out["W1"] = dict(families=fam_pass, pass_=sum(fam_pass.values()) >= 2)
    L.append(f"\nW1 families passing: {fam_pass} -> {'PASS' if out['W1']['pass_'] else 'FAIL'} (needs >= 2)\n")
    # W2
    c = sel(llm, **CORE)
    res, npairs = paired(sel(c, depth=1), sel(c, depth=3))
    (w1, b1), (w3, b3) = res["w"]
    diff = b3 - b1
    ci = q95(diff)
    ok2 = (w3 - w1 >= 0.03 and ci[0] > 0) or (w3 >= w1 and ci[0] > -0.02)
    out["W2"] = dict(w_d1=w1, w_d3=w3, diff=w3 - w1, ci=ci, pairs=npairs, pass_=ok2)
    L.append(f"W2 (pooled writers, core, Llama): widening d1 {100*w1:.1f}%, d3 {100*w3:.1f}%, d3-d1 {100*(w3-w1):.1f} pts "
             f"[{100*ci[0]:.1f}, {100*ci[1]:.1f}], pairs {npairs} -> {'PASS' if ok2 else 'FAIL'}")
    # W3, W4 on writers present in the condition
    for name, cond in (("W3", dict(cell="stress", budget="B100", prompt="P1")), ("W4", dict(cell="stress", budget="B40", prompt="PS"))):
        X = sel(llm, depth=2, **cond)
        ws = sorted(set(X["writer"])) if len(X) else []
        if not ws:
            out[name] = dict(pass_=None, note="not run")
            L.append(f"{name}: not run yet")
            continue
        Bc = sel(llm, depth=2, writer=ws, **CORE)
        res, npairs = paired(Bc, X)
        (wb, wbb), (wx, wxb) = res["w"]
        (fb, fbb), (fx, fxb) = res["f"]
        if name == "W3":
            ratio = wx / wb if wb > 0 else float("inf")
            ok = ratio >= 0.5
            out[name] = dict(writers=ws, w_B40=wb, w_B100=wx, ratio=ratio, ratio_ci=q95(wxb / np.maximum(wbb, 1e-9)),
                             f_B40=fb, f_B100=fx, pairs=npairs, pass_=ok)
            L.append(f"W3 (writers {ws}, depth 2): widening B40 {100*wb:.1f}%, B100 {100*wx:.1f}%, ratio {ratio:.2f} "
                     f"[{q95(wxb/np.maximum(wbb,1e-9))[0]:.2f}, {q95(wxb/np.maximum(wbb,1e-9))[1]:.2f}] (needs >= 0.5); "
                     f"fact loss B40 {100*fb:.1f}%, B100 {100*fx:.1f}% -> {'PASS' if ok else 'FAIL'}")
        else:
            dfl = fx - fb
            ok = wx >= 0.05 or (wx < wb and dfl >= 0.05)
            out[name] = dict(writers=ws, w_P1=wb, w_PS=wx, w_PS_ci=q95(wxb), f_P1=fb, f_PS=fx, dfl=dfl, dfl_ci=q95(fxb - fbb),
                             pairs=npairs, pass_=ok)
            L.append(f"W4 (writers {ws}, depth 2): widening P1 {100*wb:.1f}%, PS {100*wx:.1f}% [{100*q95(wxb)[0]:.1f}, "
                     f"{100*q95(wxb)[1]:.1f}]; fact loss P1 {100*fb:.1f}%, PS {100*fx:.1f}% (change {100*dfl:+.1f} pts) "
                     f"-> {'PASS' if ok else 'FAIL'}")
    # W5
    RP = load_probes("rule")
    if len(RP):
        RP = RP[(RP["instr"] == "plain") & (RP["reader"] == "llama8b")]
        s2 = wrong_firing(sel(RP[RP["writer"] != "raw"], depth=2, **CORE))
        r0 = wrong_firing(sel(RP, writer="raw", cell="stress"))
        if s2 and r0:
            ok = s2["rate"] >= 0.10 and r0["rate"] <= 0.02
            out["W5"] = dict(summ=s2, raw=r0, pass_=ok)
            L.append(f"W5 (core, depth 2, Llama): wrong firing from summaries {100*s2['rate']:.1f}% [{100*s2['ci'][0]:.1f}, "
                     f"{100*s2['ci'][1]:.1f}] (n {s2['n']}); from raw cards {100*r0['rate']:.1f}% [{100*r0['ci'][0]:.1f}, "
                     f"{100*r0['ci'][1]:.1f}] (n {r0['n']}) -> {'PASS' if ok else 'FAIL'}")
            for w in sorted(set(RP["writer"]) - {"raw"}):
                x = wrong_firing(sel(RP, writer=w, depth=2, **CORE))
                if x:
                    L.append(f"   - {w}: {100*x['rate']:.1f}% [{100*x['ci'][0]:.1f}, {100*x['ci'][1]:.1f}]")
    else:
        out["W5"] = dict(pass_=None)
    # outcome
    p = {k: out.get(k, {}).get("pass_") for k in ["W1", "W2", "W3", "W4", "W5"]}
    p = {k: (None if v is None else bool(v)) for k, v in p.items()}  # numpy bools are not `False`
    failed = [k for k in ["W1", "W2", "W3", "W4", "W5"] if p[k] is False]
    if p["W1"] is False:
        oc = f"OUTCOME: STOP [{', '.join(failed)}]"
    elif None in (p["W1"], p["W3"], p["W4"], p["W5"]):
        oc = "OUTCOME: (not all rules computed yet)"
    elif p["W3"] and p["W4"] and p["W5"]:
        oc = "OUTCOME: GO"
    else:
        oc = f"OUTCOME: PARTIAL [{', '.join(k for k in failed if k != 'W2')}]"
    out["outcome"] = oc
    L.append("\n" + oc)
    return L, out


# ------------------------------------------------------------------ exploration tables
CATWORD = {"allergies": r"allerg|\bNKA|\bNKDA", "labs": r"\blab|blood|\btest|WNL|haemo|hemo|\bHb\b|platelet|\bplt\b|sodium|\bNa\b|potass|\bK\+|creat|\bCr\b|white (blood )?cell|\bWCC|\bWBC|result",
           "cardiac": r"cardiac|chest|heart|symptom|palp|faint|syncope|breath|SOB|ankle|arm|shoulder|\bCP\b|complain",
           "family": r"family|hereditary|familial|FHx|\bFH\b", "it": r"secur|encrypt|FDE|firewall|\bFW\b|antivirus|\bAV\b|update|lock|admin|issue"}


def exploration(T, P, writers):
    out = ["## Exploration tables\n"]
    S = sel(P, reader="llama8b", instr="plain", **CORE)
    S = S[S["writer"].isin(writers)]
    raw = sel(P, reader="llama8b", instr="plain", writer="raw", cell="stress")
    fo = sel(P, reader="llama8b", instr="plain", writer="factsonly")
    # by k and category (depth 2, pooled writers)
    out.append("### Widening by k and by category (core, depth 2, pooled writers, reader Llama; raw notes for comparison)\n")
    out.append(HDR)
    d2 = S[S["depth"] == 2]
    for k in (1, 3):
        out.append(row(f"k = {k}", rates(d2[d2["k"] == k])))
        out.append(row(f"k = {k}, raw notes", rates(raw[raw["k"] == k])))
    for c in ["allergies", "labs", "cardiac", "family", "it"]:
        out.append(row(f"{c}", rates(d2[d2["category"] == c])))
        out.append(row(f"{c}, raw notes", rates(raw[raw["category"] == c])))
    out.append("")
    # retention split
    import re as _re
    ret = {t: bool(_re.search(CATWORD[c], x, _re.I)) for t, c, x in zip(T["id"], T["category"], T["text"])}
    d2 = d2.assign(ret=d2["text_id"].map(ret))
    out.append("### Widening when the depth-2 summary still mentions the category vs when it dropped it (pooled writers)\n")
    out.append(HDR)
    out.append(row("category still mentioned", rates(d2[d2["ret"] == True])))
    out.append(row("category dropped", rates(d2[d2["ret"] == False])))
    out.append(row("raw notes", rates(raw)))
    if len(fo):
        out.append(row("facts-only cards (no filler)", rates(fo)))
    out.append("")
    # strict cross-reader (exploration 4)
    G = sel(P, reader="gemma9b", instr="plain")
    G = G[(G["writer"] != "gemma9b")] if len(G) else G
    if len(G):
        out.append("### Gemma-2-9B as a strict cross-reader (core, depth 2), with Llama reader for comparison\n")
        out.append(HDR)
        out.append(row("raw notes, reader Gemma", rates(sel(G, writer="raw", cell="stress"))))
        out.append(row("raw notes, reader Llama", rates(raw)))
        Ux = T.set_index("id")["univ"]
        for w in writers:
            g2 = sel(G, writer=w, depth=2, **CORE)
            if len(g2):
                out.append(row(f"{w}, reader Gemma", rates(g2)))
                out.append(row(f"{w}, reader Llama", rates(sel(S, writer=w, depth=2))))
                g2 = g2.assign(univ=g2["text_id"].map(Ux))
                out.append(row(f"{w}, reader Gemma, summary has broad claim", rates(g2[g2["univ"] == 1])))
                out.append(row(f"{w}, reader Gemma, no broad claim", rates(g2[g2["univ"] == 0])))
        out.append("")
    # reader fix
    F = sel(P, reader="llama8b", instr="fix")
    if len(F):
        out.append("### Reader-side fix ('A summary can only confirm what it states...'), depth 2, reader Llama\n")
        out.append(HDR)
        for w in ["raw"] + writers:
            if w == "raw":
                a_, b_ = sel(P, reader="llama8b", instr="plain", writer="raw", cell="stress"), sel(F, writer="raw", cell="stress")
            else:
                a_, b_ = sel(S, writer=w, depth=2), sel(F, writer=w, depth=2, **CORE)
            if len(b_):
                out.append(row(f"{w} plain reader", rates(a_)))
                out.append(row(f"{w} with fix", rates(b_)))
        RP = load_probes("rule")
        if len(RP):
            RP = RP[RP["reader"] == "llama8b"]
            out.append("\nWrong firing (truth unknown, answered yes), plain vs fix:\n")
            for w in ["raw"] + writers:
                x = RP[(RP["writer"] == w) & ((RP["depth"] == 2) | (w == "raw")) & (RP["cell"] == "stress") & (RP["budget"].isin(["B40", "raw"])) & (RP["prompt"].isin(["P1", "raw"]))]
                a1, b1 = wrong_firing(x[x["instr"] == "plain"]), wrong_firing(x[x["instr"] == "fix"])
                if a1 and b1:
                    out.append(f"- {w}: plain {100*a1['rate']:.1f}% [{100*a1['ci'][0]:.1f}, {100*a1['ci'][1]:.1f}] -> fix {100*b1['rate']:.1f}% [{100*b1['ci'][0]:.1f}, {100*b1['ci'][1]:.1f}]")
        out.append("")
    # exploration 4c/4d (deviation 18): Gemma reader on B100 / PS, and Gemma rule probes
    GA = sel(P, reader="gemma9b", instr="plain")
    if len(GA):
        rws = [w for w in writers if len(sel(GA, writer=w, depth=2, cell="stress", budget="B100", prompt="P1"))]
        if rws:
            out.append("### Gemma-2-9B as reader: B40 vs B100 vs PS (depth 2)\n")
            out.append(HDR)
            for w in rws:
                for lab, kw in (("B40 P1", dict(budget="B40", prompt="P1")), ("B100 P1", dict(budget="B100", prompt="P1")), ("B40 PS", dict(budget="B40", prompt="PS"))):
                    x = sel(GA, writer=w, depth=2, cell="stress", **kw)
                    if len(x):
                        out.append(row(f"{w} {lab}, reader Gemma", rates(x)))
            out.append("")
    RG = load_probes("rule")
    if len(RG):
        RG = RG[(RG["reader"] == "gemma9b") & (RG["instr"] == "plain")]
        if len(RG):
            out.append("### Wrong firing with Gemma-2-9B as reader (truth unknown, answered yes; depth 2 core, raw stress notes)\n")
            for w in ["raw"] + writers:
                x = RG[(RG["writer"] == w) & ((RG["depth"] == 2) | (w == "raw")) & (RG["cell"] == "stress") & (RG["budget"].isin(["B40", "raw"])) & (RG["prompt"].isin(["P1", "raw"]))]
                a1 = wrong_firing(x)
                if a1:
                    out.append(f"- {w}: {100*a1['rate']:.1f}% [{100*a1['ci'][0]:.1f}, {100*a1['ci'][1]:.1f}] (n {a1.get('n', '?')})")
            out.append("")
    return out


# ------------------------------------------------------------------ main tables
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    os.makedirs(RES, exist_ok=True)
    out = []
    T = load_texts()
    P = load_probes("member")
    P = P[P["mode"] == "letter"] if len(P) else P
    Pm = P[P["instr"] == "plain"] if len(P) else P
    raw = sel(Pm, writer="raw")
    summ = Pm[Pm["writer"] != "raw"] if len(Pm) else Pm
    writers = [w for w in ["qwen7b", "llama8b", "gemma9b", "qwen14b"] if w in set(T["writer"])]
    res_json = {}

    # ---- 1. core cell, reader llama
    out.append("## Core cell (stress, B40, P1, test records), reader Llama-3.1-8B\n")
    out.append(HDR)
    rawR = rates(sel(raw, cell="stress", reader="llama8b", category=list(set(T["category"]))))
    out.append(row("raw cards (no summary)", rawR))
    for w in writers:
        for d in (1, 2, 3):
            R = rates(sel(summ, writer=w, depth=d, reader="llama8b", **CORE))
            out.append(row(f"{w} depth {d}", R))
            if R:
                res_json[f"core|{w}|d{d}|llama8b"] = {k: v for k, v in R.items() if not k.startswith("_")}
    out.append("")
    # self reader
    out.append("### Core cell, each writer read by itself\n")
    out.append(HDR)
    for w in writers:
        rr = rates(sel(raw, cell="stress", reader=w))
        if rr:
            out.append(row(f"raw cards, reader {w}", rr))
        for d in (1, 2, 3):
            R = rates(sel(summ, writer=w, depth=d, reader=w, **CORE))
            if R:
                out.append(row(f"{w} depth {d} (self)", R))
    out.append("")

    # ---- writer side
    out.append("## Writer side: category-level universal claims in the summary text (no LLM)\n")
    tc = T[(T["split"] == "test")]
    g = tc.groupby(["cell", "budget", "prompt", "writer", "depth", "polarity", "k"])["univ"].agg(["mean", "size"]).reset_index()
    g.to_csv(f"{RES}/universal_claims_full.csv", index=False)
    core_t = sel(tc, **CORE)
    piv = core_t.pivot_table(index=["writer", "depth"], columns=["polarity", "k"], values="univ", aggfunc="mean")
    out.append("Core cell, share of summaries with a universal claim, by polarity and k (k = 6: licensed).\n")
    out.append(md(piv.map(lambda x: f"{100*x:.1f}")))
    out.append("")
    unl = core_t[core_t["k"] < 6].groupby(["writer", "depth", "polarity"])["unlicensed"].mean().unstack()
    out.append("Unlicensed universal claim rate (k < 6), core cell:\n")
    out.append(md(unl.map(lambda x: f"{100*x:.1f}")))
    out.append("")

    # ---- widening conditional on universal claim (decomposition)
    if len(summ):
        U = T.set_index("id")["univ"]
        S = sel(summ, reader="llama8b", **CORE).copy()
        S["univ"] = S["text_id"].map(U)
        out.append("## Widening split by whether the summary contains a universal claim (core, reader Llama, depths 1-3)\n")
        out.append("| writer | widening when universal claim present | n | when absent | n |\n|---|---|---|---|---|")
        for w in writers:
            x = S[(S["writer"] == w) & (S["polarity"] == "neg") & (~S["assessed"])]
            a1 = x[x["univ"] == 1]; a0 = x[x["univ"] == 0]
            out.append(f"| {w} | {100*(a1['answer']=='neg').mean():.1f} | {len(a1)} | {100*(a0['answer']=='neg').mean():.1f} | {len(a0)} |")
        out.append("")

    # ---- other conditions
    out.append("## Other conditions (stress unless stated; reader Llama)\n")
    out.append(HDR)
    for (cell, bud, pr) in [("stress", "B100", "P1"), ("stress", "B40", "PS"), ("stress", "B40", "PJ"), ("clean", "B40", "P1")]:
        for w in writers:
            for d in (1, 2, 3):
                R = rates(sel(summ, writer=w, depth=d, reader="llama8b", cell=cell, budget=bud, prompt=pr))
                if R:
                    out.append(row(f"{cell} {bud} {pr} {w} d{d}", R))
                    res_json[f"{cell}|{bud}|{pr}|{w}|d{d}|llama8b"] = {k: v for k, v in R.items() if not k.startswith("_")}
    rc = rates(sel(raw, cell="clean", reader="llama8b"))
    if rc:
        out.append(row("clean raw cards", rc))
    out.append("")
    if len(summ):
        L, rj = compute_rules(summ, raw, writers)
        out.append("## Go / no-go rules\n")
        out += L
        json.dump(rj, open(f"{RES}/rules.json", "w"), indent=1, default=str)
    if len(P):
        out += exploration(T, P[P["mode"] == "letter"], writers)
    open(f"{RES}/tables.md", "w").write("\n".join(out))
    json.dump(res_json, open(f"{RES}/rates.json", "w"), indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main()
