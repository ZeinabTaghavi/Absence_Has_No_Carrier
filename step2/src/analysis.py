"""Step 2 analysis: writer-side universal claims, reader-side widening / spillover / fact loss, rules W1-W5.
usage: python analysis.py [--rules]  -> step2/results/*.csv, *.md, rules.json ; merges runs/step2/texts.jsonl
Bootstrap: 1,000 resamples over twin pairs (pair_id = record pair; shared by all writers -> cluster)."""
import glob, json, os, re, sys, argparse
import numpy as np, pandas as pd, yaml

S2 = "/mnt/data/zeinab/Absence_Has_No_Carrier"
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
    out.append(piv.map(lambda x: f"{100*x:.1f}").to_markdown())
    out.append("")
    unl = core_t[core_t["k"] < 6].groupby(["writer", "depth", "polarity"])["unlicensed"].mean().unstack()
    out.append("Unlicensed universal claim rate (k < 6), core cell:\n")
    out.append(unl.map(lambda x: f"{100*x:.1f}").to_markdown())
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
    open(f"{RES}/tables.md", "w").write("\n".join(out))
    json.dump(res_json, open(f"{RES}/rates.json", "w"), indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main()
