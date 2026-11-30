"""Main evaluation: G1, G2(a), G2(b), tables B/C/D/E, figures 1-2.
python src/eval_main.py [--preview]"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "gen"))
from analysis import *  # noqa
from generator import load_attrs, kw_hit

OUT = os.path.join(RUNS, "results")
os.makedirs(OUT, exist_ok=True)
ATTRS = {d: {a["name"]: a for a in load_attrs(d)[0]} for d in ("health", "it")}


def load_texts_df():
    rows = [json.loads(l) for l in open(os.path.join(RUNS, "texts.jsonl"))]
    return {r["text_id"]: r for r in rows}


_sent_split = re.compile(r"(?<=[.!?;\n])\s+")


def add_text_classes(df, texts):
    """sheet_copied: a sentence of the text has an attribute keyword together with 'cohort' or a percentage.
    kw_present: an attribute keyword appears anywhere in the text."""
    sc, kp = [], []
    cache = {}
    for tid, dom, att in zip(df["text_id"], df["domain"], df["attribute"]):
        key = (tid, att)
        if key not in cache:
            t = texts[tid]["text"] if tid in texts else ""
            kws = ATTRS[dom][att]["keywords"]
            if texts.get(tid, {}).get("depth", 0) == 0:
                cache[key] = (False, any(kw_hit(t, k) for k in kws))
            else:
                sents = _sent_split.split(t)
                s_c = any(any(kw_hit(s, k) for k in kws) and (("cohort" in s.lower()) or re.search(r"\d+\s*%|percent", s.lower()))
                          for s in sents)
                cache[key] = (bool(s_c), any(kw_hit(t, k) for k in kws))
        a, b = cache[key]
        sc.append(a); kp.append(b)
    df = df.copy()
    df["sheet_copied"] = sc
    df["kw_present"] = kp
    return df


def g1(S, writers):
    """Per domain x writer: κ F-high d4 − d0 (d0 shared), P1, r1."""
    rows = []
    for dom in sorted(S["domain"].unique()):
        Sd = S[(S["domain"] == dom)]
        base = implicit_nf(Sd[(Sd["reader"] == "r1")])
        d0 = base[(base["depth"] == 0)]
        for w in writers:
            d4 = base[(base["depth"] == 4) & (base["writer"] == w) & (base["prompt"] == "P1")]
            if len(d4) == 0:
                continue
            x = pd.concat([d0, d4])
            p, lo, hi = boot_fast(x, [("hi", lambda z: (z["depth"] == 4) & (z["context"] == "F-high"), "kd"),
                                      ("lo", lambda z: (z["depth"] == 0) & (z["context"] == "F-high"), "kd")],
                                  lambda s: rate(s["hi"]) - rate(s["lo"]))
            n4 = int(((d4["context"] == "F-high")).sum())
            rows.append(dict(domain=dom, writer=w, diff=p, lo=lo, hi=hi, n=n4,
                             k0=d0[d0["context"] == "F-high"]["kd"].mean(), k4=d4[d4["context"] == "F-high"]["kd"].mean(),
                             ok=bool(p >= 0.10 and lo > 0)))
    df = pd.DataFrame(rows)
    doms = sorted(S["domain"].unique())
    passed = all(df[(df["domain"] == d)]["ok"].sum() >= 2 for d in doms) and len(doms) == 2
    return df, passed


def gap_stat(base, hi_ctx, lo_ctx, depths=(0, 4), min_obs=3):
    """mean over eligible attributes of [κ(hi,d)−κ(lo,d)], returns dict of point+CI for gap(4), gap(0), gap(4)−gap(0)."""
    base = base.copy()
    base["attr_key"] = base["domain"] + ":" + base["attribute"]
    cells = {}
    for d in depths:
        for c in (hi_ctx, lo_ctx):
            cells[(d, c)] = base[(base["depth"] == d) & (base["context"].isin([c] if isinstance(c, str) else c))]
    cnt = None
    for k, sub in cells.items():
        n = sub.groupby("attr_key").size()
        cnt = n.rename(str(k)).to_frame() if cnt is None else cnt.join(n.rename(str(k)), how="outer")
    cnt = cnt.fillna(0)
    elig = list(cnt[(cnt >= min_obs).all(axis=1)].index)
    if not elig:
        return dict(n_attr=0)
    recs = sorted(base["record"].unique())
    ridx = {r: i for i, r in enumerate(recs)}
    aidx = {a: i for i, a in enumerate(elig)}
    S = {}
    for k, sub in cells.items():
        sub = sub[sub["attr_key"].isin(elig)]
        s = np.zeros((len(recs), len(elig))); n = np.zeros((len(recs), len(elig)))
        g = sub.groupby(["record", "attr_key"])["kd"].agg(["sum", "count"])
        for (r, a), row in g.iterrows():
            s[ridx[r], aidx[a]] = row["sum"]; n[ridx[r], aidx[a]] = row["count"]
        S[k] = (s, n)
    strata = base.groupby("record")["domain"].first().reindex(recs).values

    def stats(w):
        out = {}
        for d in depths:
            sh, nh = S[(d, hi_ctx)]; sl, nl = S[(d, lo_ctx)]
            with np.errstate(invalid="ignore", divide="ignore"):
                kh = (w @ sh) / (w @ nh); kl = (w @ sl) / (w @ nl)
            out[d] = np.nanmean(kh - kl)
        return out
    pt = stats(np.ones(len(recs)))
    rng = np.random.default_rng(0)
    B = []
    for _ in range(NBOOT):
        w = np.zeros(len(recs))
        for st in np.unique(strata):
            ii = np.where(strata == st)[0]
            np.add.at(w, rng.choice(ii, size=len(ii), replace=True), 1)
        B.append(stats(w))
    res = dict(n_attr=len(elig))
    for d in depths:
        v = np.array([b[d] for b in B])
        res[f"gap{d}"] = (pt[d], np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5))
    v = np.array([b[depths[-1]] - b[depths[0]] for b in B])
    res["dgap"] = (pt[depths[-1]] - pt[depths[0]], np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5))
    return res


def g2a(S):
    base = implicit_nf(S[(S["reader"] == "r1") & (S["prompt"].isin(["P1", "none"])) & (S["depth"].isin([0, 4]))])
    base = base[(base["depth"] == 0) | (base["prompt"] == "P1")]
    # depth-0 pairs once: depth-0 rows exist once per record-attribute already
    allp = gap_stat(base, "F-high", "F-low")
    nocopy = gap_stat(base[~base["sheet_copied"]], "F-high", "F-low")
    nat = gap_stat(base, "Nat-high", "Nat-low")
    ok = lambda r: r.get("n_attr", 0) > 0 and r["gap4"][0] >= 0.08 and r["dgap"][0] >= 0.04 and r["dgap"][1] > 0
    return dict(all=allp, nocopy=nocopy, natural=nat, pass_all=ok(allp), pass_nocopy=ok(nocopy)), ok(nocopy)


def rel_cut(base, kind, mask=None):
    b = base[(base["kind"] == kind) & (~base["flat"])]
    if mask is not None:
        b = b[mask(b)]
    return boot_fast(b, [("lf", lambda z: z["prompt"] == "LF", "kd"), ("p1", lambda z: z["prompt"] == "P1", "kd")],
                     lambda s: 1 - rate(s["lf"]) / rate(s["p1"]) if rate(s["p1"]) > 0 else np.nan), \
        b[b["prompt"] == "P1"]["kd"].mean(), b[b["prompt"] == "LF"]["kd"].mean(), len(b)


def g2b(S):
    base = S[(S["reader"] == "r1") & (S["depth"] == 4) & (S["prompt"].isin(["P1", "LF"]))]
    ex, ex_p1, ex_lf, nex = rel_cut(base, "explicit")
    im, im_p1, im_lf, nim = rel_cut(base, "implicit")
    note = "all contexts"
    if im_p1 < 0.10:
        im, im_p1, im_lf, nim = rel_cut(base, "implicit", lambda z: z["context"].isin(["F-high", "Nat-high"]))
        note = "F-high and Nat-high only (pooled implicit κ under P1 < 10%)"
    decidable = im_p1 >= 0.10
    ok = decidable and ex[0] >= 0.5 and ex[1] > 0.25 and im[0] < 0.20 and im[2] < 0.35
    return dict(explicit=ex, ex_p1=ex_p1, ex_lf=ex_lf, n_ex=nex, implicit=im, im_p1=im_p1, im_lf=im_lf, n_im=nim,
                note=note, decidable=decidable, raises_implicit=bool(im_lf > im_p1)), ok


def main():
    preview = "--preview" in sys.argv
    S_all = add_flags(load_status("main"))
    texts = load_texts_df()
    S = add_text_classes(S_all[S_all["probe"] == "status"], texts)
    writers = [w for w in ["w1", "w2", "w3"] if (S["writer"] == w).any()]
    out = {}
    g1df, g1ok = g1(S, writers)
    out["G1"] = dict(table=g1df.to_dict("records"), pass_=g1ok)
    g2a_res, g2a_ok = g2a(S)
    out["G2a"] = dict(g2a_res, pass_=g2a_ok)
    g2b_res, g2b_ok = g2b(S)
    out["G2b"] = dict(g2b_res, pass_=g2b_ok)
    json.dump(out, open(os.path.join(OUT, "g1_g2.json"), "w"), indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
    print("G1:")
    for r in g1df.to_dict("records"):
        print(f"  {r['domain']} {r['writer']}: κ F-high d0 {r['k0']*100:.1f} d4 {r['k4']*100:.1f}; diff {fmt(r['diff'], r['lo'], r['hi'])} n={r['n']} {'ok' if r['ok'] else 'no'}")
    print("  G1", "PASS" if g1ok else "FAIL")
    for k in ("all", "nocopy", "natural"):
        r = g2a_res[k]
        if r.get("n_attr"):
            print(f"G2a {k}: n_attr={r['n_attr']} gap0 {fmt(*r['gap0'])} gap4 {fmt(*r['gap4'])} gap4-gap0 {fmt(*r['dgap'])}")
    print("  G2a", "PASS" if g2a_ok else "FAIL", "(rule on pairs without sheet copy)")
    r = g2b_res
    print(f"G2b explicit κ P1 {r['ex_p1']*100:.1f} LF {r['ex_lf']*100:.1f} cut {fmt(*r['explicit'])} (n={r['n_ex']}); implicit κ P1 {r['im_p1']*100:.1f} LF {r['im_lf']*100:.1f} cut {fmt(*r['implicit'])} (n={r['n_im']}) [{r['note']}]")
    print("  G2b", "PASS" if g2b_ok else "FAIL")
    sc = S[(S["depth"] > 0) & (S["reader"] == "r1")]
    print("sheet-copied share of probed pairs at depth>0, by writer:", sc.groupby("writer")["sheet_copied"].mean().round(3).to_dict())


if __name__ == "__main__":
    main()
