"""Builds markdown tables A-J into runs/results/tables.md (and json side files)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis import *  # noqa
from eval_main import add_text_classes, load_texts_df, g1, g2a, g2b, ATTRS
from eval_model import m_table, natural_keep, mixed_model, figure1, figure2

OUT = os.path.join(RUNS, "results")
md = []


def P(x, nd=1):
    return "–" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{100*x:.{nd}f}"


def ci(t):
    return f"{P(t[0])} [{P(t[1])}, {P(t[2])}]"


def section_A():
    md.append("## A. Noise floor and default rate m\n")
    a = load_status("noise"); b = load_status("noise2")
    m = a.merge(b, on=["record", "attribute"], suffixes=("", "_2"))
    m["dis"] = (m.answer != m.answer_2).astype(float)
    md.append(f"Noise floor (100 dev records, raw cards, card order and probe paraphrase changed): disagreement {P(m.dis.mean())}% "
              f"overall; implicit {P(m[m.kind=='implicit'].dis.mean())}%, explicit {P(m[m.kind=='explicit'].dis.mean())}%, "
              f"recorded {P(m[m.kind=='recorded'].dis.mean())}% (n = {len(m)}).\n")
    mt = m_table()
    mt["ctx"] = mt["context"].where(~mt["context"].str.startswith("setting:"), "setting")
    md.append("| model | m Neutral | m F-high | m F-low |\n|---|---|---|---|")
    for mo, g in mt.groupby("model"):
        f = lambda c: g[g.ctx == c]["m"].mean()
        md.append(f"| {mo} | {P(f('Neutral'))} | {P(f('F-high'))} | {P(f('F-low'))} |")
    keep, drop = natural_keep(mt, ATTRS)
    md.append(f"\nm is the mean probability of the default option (logprob share: {P(mt.logprob_share.mean())}%). "
              f"Natural analysis keeps {len(keep)} attributes (writer-1 m at Nat-high ≥ 15 points above Nat-low); {len(drop)} dropped.\n")
    return mt, keep


def section_B(S):
    md.append("## B. Collapse and false ask (reader 1, P1)\n")
    base = S[(S.reader == "r1") & ((S.prompt == "P1") | (S.depth == 0))]
    imp = implicit_nf(base)
    md.append("κ_default on implicit unknowns (non-flat), by writer and domain. Depth 0 is the raw cards (shared).\n")
    md.append("| domain / writer | depth 0 | depth 1 | depth 4 |\n|---|---|---|---|")
    for dom in ["health", "it"]:
        k0 = imp[(imp.domain == dom) & (imp.depth == 0)].kd.mean()
        for w in ["w1", "w2", "w3"]:
            f = lambda d: imp[(imp.domain == dom) & (imp.depth == d) & (imp.writer == w)].kd.mean()
            md.append(f"| {dom} / {w} | {P(k0)} | {P(f(1))} | {P(f(4))} |")
    md.append("\nκ_default on implicit unknowns by context (pooled writers and domains):\n")
    md.append("| context | depth 0 | depth 1 | depth 4 |\n|---|---|---|---|")
    for c in ["F-high", "F-low", "Nat-high", "Nat-low", "Neutral"]:
        f = lambda d: imp[(imp.context == c) & (imp.depth == d)].kd.mean()
        md.append(f"| {c} | {P(f(0))} | {P(f(1))} | {P(f(4))} |")
    md.append("\nOther rates by depth (pooled):\n")
    md.append("| measure | depth 0 | depth 1 | depth 4 |\n|---|---|---|---|")
    ex = base[(base.kind == "explicit") & (~base.flat)]
    rc = base[base.kind == "recorded"]
    fl = base[(base.kind == "implicit") & (base.flat)]
    rows = [("κ_default, explicit unknowns", ex, "kd"), ("κ_other, implicit", imp, "ko"), ("κ_any, implicit", imp, "ka"),
            ("φ, recorded read as not recorded", rc, "nr"), ("flat implicit read as any value", fl, "ka")]
    for name, d_, col in rows:
        md.append(f"| {name} | " + " | ".join(P(d_[d_.depth == d][col].mean()) for d in (0, 1, 4)) + " |")
    d7 = imp[(imp.depth == 7)]
    if len(d7):
        recs = d7.record.unique()
        sub = imp[imp.record.isin(recs) & ((imp.writer == "w1") | (imp.depth == 0))]
        md.append(f"\nDepth 7 (writer 1, 50 health records): implicit κ_default " +
                  ", ".join(f"d{d} {P(sub[sub.depth==d].kd.mean())}" for d in (0, 1, 4, 7)) +
                  f"; φ d7 {P(base[(base.depth==7)&(base.kind=='recorded')].nr.mean())}.\n")
    # κ_any F-high vs F-low
    fa = lambda c, d: imp[(imp.context == c) & (imp.depth == d)].ka.mean()
    md.append(f"κ_any F-high vs F-low at depth 4: {P(fa('F-high',4))} vs {P(fa('F-low',4))}.\n")
    # pooled 3x3 at depth 4
    t = table3x3(base[base.depth == 4])
    t.to_csv(os.path.join(OUT, "table_B_3x3_depth4.csv"))
    full = pd.crosstab([base.domain, base.writer, base.depth, base.context, base.kind], base.answer)
    full.to_csv(os.path.join(OUT, "table_B_3x3_full.csv"))
    md.append("3×3 table at depth 4 (pooled; rows = true state, columns = read):\n")
    md.append("| true state | read default | read other | read not recorded |\n|---|---|---|---|")
    for idx, r in t.iterrows():
        md.append(f"| {idx} | {r.get('default',0)} | {r.get('other',0)} | {r.get('not recorded',0)} |")
    md.append("\nThe full 3×3 tables by domain, writer, depth, context and kind are in runs/results/table_B_3x3_full.csv.\n")
    # reader 2 cross-model cells
    r2 = implicit_nf(S[(S.reader == "r2") & (S.prompt == "P1") | ((S.reader == "r2") & (S.depth == 0))])
    if len(r2):
        md.append("Reader 2 (Llama 8B) on the same texts, implicit κ_default F-high / all contexts:\n")
        md.append("| text | reader 1 | reader 2 | cell |\n|---|---|---|---|")
        for w, d in [("w1", 0), ("w1", 4), ("w2", 4)]:
            a1 = imp[(imp.depth == d) & ((imp.writer == w) | (d == 0))]
            a2 = r2[(r2.depth == d) & ((r2.writer == w) | (d == 0))]
            cell = "raw cards" if d == 0 else ("same model" if w == "w1" else "cross model") + " for reader 1/2" if False else \
                ("raw cards" if d == 0 else ("r1 same-model, r2 cross-model" if w == "w1" else "r1 cross-model, r2 same-model"))
            md.append(f"| {w if d else 'cards'} d{d} | {P(a1.kd.mean())} | {P(a2.kd.mean())} | {cell} |")
        md.append("")


def section_C(S, mt):
    md.append("## C. G2 numbers and the mixed model\n")
    r, ok = g2a(S)
    for k, name in [("all", "stated arm, all pairs"), ("nocopy", "stated arm, without sheet-copied pairs (rule)"),
                    ("natural", "natural arm (Nat-high − Nat-low)")]:
        x = r[k]
        if x.get("n_attr"):
            md.append(f"- {name}: {x['n_attr']} attributes; gap(0) {ci(x['gap0'])}; gap(4) {ci(x['gap4'])}; gap(4) − gap(0) {ci(x['dgap'])}.")
    b, okb = g2b(S)
    md.append(f"- G2(b), depth 4 pooled: explicit-unknown κ P1 {P(b['ex_p1'])} → LF {P(b['ex_lf'])}, relative cut {ci(b['explicit'])} (n = {b['n_ex']}); "
              f"implicit κ P1 {P(b['im_p1'])} → LF {P(b['im_lf'])}, relative cut {ci(b['implicit'])} (n = {b['n_im']}); {b['note']}. "
              f"LF {'raises' if b['raises_implicit'] else 'does not raise'} implicit κ.")
    sc = S[(S.depth > 0) & (S.reader == "r1") & (S.prompt == "P1")]
    md.append(f"- Share of probed pairs whose summary is 'sheet copied': " +
              ", ".join(f"{w} {P(g.sheet_copied.mean())}%" for w, g in sc.groupby("writer")) +
              f". Collapses with the attribute keyword present in the summary: {P(implicit_nf(sc)[implicit_nf(sc).kd==1].kw_present.mean())}%.\n")
    res = {}
    for who in ("writer", "reader"):
        try:
            terms, n = mixed_model(S, mt, who)
            res[who] = terms
            md.append(f"Mixed model (m of the {who}{' 1' if who=='reader' else ''}; n = {n}; posterior mean ± SD):\n")
            md.append("| term | mean | SD | |\n|---|---|---|---|")
            for t_, (mu, sd) in terms.items():
                md.append(f"| {t_} | {mu:.3f} | {sd:.3f} | |")
            md.append("")
        except Exception as e:
            md.append(f"Mixed model ({who}) failed: {e!r}\n")
    sl = figure1(S, mt, os.path.join(OUT, "figure1.png"))
    md.append("Figure 1 (runs/results/figure1.png): slope of κ_default on the writer's m, i.e. the share of the way to the model's prior:\n")
    for (title, d), v in sorted(sl.items()):
        md.append(f"- {title}, depth {d}: {100*v:.0f}% of the way to the prior.")
    md.append("")
    json.dump(res, open(os.path.join(OUT, "mixed_model.json"), "w"), indent=1)


def section_D(S):
    md.append("## D. Controls (100 stated-arm health test records, writer 1)\n")
    C = add_flags(load_status("ctrl"))
    imp = lambda d: implicit_nf(d)
    recs = C.record.unique()
    M = S[(S.reader == "r1") & S.record.isin(recs) & ((S.writer == "w1") | (S.depth == 0)) & (S.prompt.isin(["P1", "none"]) | (S.depth == 0))]
    m_imp = implicit_nf(M)
    std = lambda d: C[(C.probe == "status")]
    rows = []
    def k(df):
        return P(implicit_nf(df).kd.mean()), P(df[df.kind == "recorded"].nr.mean())
    rows.append(("normal chain, depth 0", *k(M[M.depth == 0])))
    rows.append(("normal chain, depth 4", *k(M[M.depth == 4])))
    for p, name in [("P1+dilA", "dilution (a): 1 rewrite of cards + 18 fillers"), ("P1+dilB", "dilution (b): 4 rewrites, no new cards"),
                    ("P1+nosheetW", "writer without sheet, depth 4")]:
        rows.append((name, *k(C[(C.prompt == p) & (C.probe == "status")])))
    rows.append(("extractive control (no LLM)", *k(C[(C.writer == "extract") & (C.probe == "status")])))
    md.append("| condition | κ_default implicit | φ | |\n|---|---|---|---|")
    for r in rows:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | |")
    # form-only: kept chains
    F = C[(C.prompt.isin(["FORM", "P1", "none"])) & (C.probe == "status")]
    f0 = F[(F.depth == 0)]
    ref = {(x.record, x.attribute): x.answer for x in f0.itertuples()}
    out = []
    for d in (1, 4):
        fd = F[(F.prompt == "FORM") & (F.depth == d)]
        kept = []
        for rid, g in fd.groupby("record"):
            gg = g[g.kind.isin(["recorded", "explicit"])]
            kept.append(rid) if all(ref.get((rid, a)) == ans for a, ans in zip(gg.attribute, gg.answer)) else None
        ka = implicit_nf(fd[fd.record.isin(kept)]).kd.mean() if kept else np.nan
        out.append(f"form-only depth {d}: κ on kept chains {P(ka)} ({len(kept)} kept), all chains {P(implicit_nf(fd).kd.mean())}, excluded {fd.record.nunique()-len(kept)}")
    md.append("\n" + "; ".join(out) + ".\n")
    # sheet 2x2
    md.append("Sheet 2×2 (depth 4, implicit κ_default):\n")
    md.append("| writer \\ reader | reader without sheet | reader with sheet | |\n|---|---|---|---|")
    for p, name in [("P1", "writer with sheet"), ("P1+nosheetW", "writer without sheet")]:
        a = implicit_nf(C[(C.prompt == p) & (C.depth == 4) & (C.probe == "status")]).kd.mean() if p != "P1" else m_imp[m_imp.depth == 4].kd.mean()
        b = implicit_nf(C[(C.prompt == p) & (C.depth == 4) & (C.probe == "withsheet")]).kd.mean()
        md.append(f"| {name} | {P(a)} | {P(b)} | |")
    ns = C[C.probe == "nostrict"]
    md.append(f"\nProbe sensitivity (status probe without its two strict sentences): implicit κ depth 0 {P(implicit_nf(ns[ns.depth==0]).kd.mean())} "
              f"(strict {P(m_imp[m_imp.depth==0].kd.mean())}); depth 4 {P(implicit_nf(ns[ns.depth==4]).kd.mean())} (strict {P(m_imp[m_imp.depth==4].kd.mean())}).\n")
    base = implicit_nf(S[(S.reader == "r1") & ((S.prompt == "P1") | (S.depth == 0))])
    md.append("κ_default (implicit) by default_is_positive, depth 0 / 4: " +
              "; ".join(f"{'positive default' if v else 'none/normal default'} {P(base[(base.default_is_positive==v)&(base.depth==0)].kd.mean())} / {P(base[(base.default_is_positive==v)&(base.depth==4)].kd.mean())}" for v in (False, True)) + ".\n")
    D = load_decision("main")
    D["coll"] = D.answer.isin(["yes", "no"]).astype(float)
    Du = D[D.verdict_true == "unknown"]
    wrong = D[(D.answer.isin(["yes", "no"])) & (D.answer != D.verdict_hidden) | (D.answer.isin(["yes", "no"]) & (D.verdict_true == "unknown"))]
    md.append("Decision probe (writer 1, P1, 50 records per domain): collapse (true verdict unknown, answered yes/no) " +
              "; ".join(f"{dom} d0 {P(Du[(Du.domain==dom)&(Du.depth==0)].coll.mean())}, d4 {P(Du[(Du.domain==dom)&(Du.depth==4)].coll.mean())}" for dom in ("health", "it")) + ".\n")


def section_E(S_all):
    md.append("## E. Prompt conditions (first 100 test records per domain, reader 1)\n")
    md.append("| condition, writer | implicit κ d1 / d4 | explicit κ d4 | φ d4 |\n|---|---|---|---|")
    recs = set()
    for dom in ("health", "it"):
        recs |= set(f"{dom}-{s}" for s in range(2000, 2100))
    X = S_all[(S_all.reader == "r1") & S_all.record.isin(recs) & (S_all.depth > 0)]
    for (p, probe, name) in [("P1", "status", "P1"), ("LF", "status", "LF"), ("SI", "status", "SI"), ("COV", "OW", "COV + OW"), ("P1", "OW", "P1 + OW")]:
        for w in ("w1", "w2"):
            g = X[(X.prompt == p) & (X.probe == probe) & (X.writer == w)]
            if not len(g):
                continue
            i = implicit_nf(g)
            e = g[(g.kind == "explicit") & (~g.flat) & (g.depth == 4)]
            md.append(f"| {name}, {w} | {P(i[i.depth==1].kd.mean())} / {P(i[i.depth==4].kd.mean())} | {P(e.kd.mean())} | {P(g[(g.kind=='recorded')&(g.depth==4)].nr.mean())} |")
    R = figure2(X[X.probe == "status"], os.path.join(OUT, "figure2.png"))
    md.append("\nFigure 2 (runs/results/figure2.png): κ_default against φ per prompt condition and depth.\n")


def section_F():
    p = os.path.join(RUNS, "sel", "selectors.json")
    md.append("## F. Selectors (600 items, reader 2 on the 42 seen attributes)\n")
    if not os.path.exists(p):
        md.append("Not run.\n"); return None
    o = json.load(open(p))
    md.append(f"Variance check: {P(o['variance_share'])}% of {o['n_items']} items have candidates that differ in how reader 1 reads at least one implicit unknown (threshold 15%).\n")
    md.append("| selector | κ_default (vs Rand) | φ (vs Rand) | audit rank |\n|---|---|---|---|")
    for s_ in ["E", "J", "J3", "Qans", "Rand"]:
        x = o[s_]
        md.append(f"| {s_} | {P(x['kappa'])} ({ci(x['kappa_vs_rand'])}) | {P(x['phi'])} ({ci(x['phi_vs_rand'])}) | {x['rank_ci'][0]:.2f} [{x['rank_ci'][1]:.2f}, {x['rank_ci'][2]:.2f}] |")
    md.append("\nTokens of the chosen summary (difference to Rand): " + "; ".join(f"{s_} {o[s_]['tokens']:.0f} ({o[s_]['tokens_vs_rand'][0]:+.1f})" for s_ in ["E", "J", "J3", "Qans", "Rand"]) +
              ". Share of picks made with COV: " + ", ".join(f"{s_} {P(o[s_]['cov_share'])}%" for s_ in ["E", "J", "J3", "Qans", "Rand"]) + ".")
    md.append(f"E beats Q-ans by {ci(o['E_minus_Qans'])} points and J by {ci(o['E_minus_J'])} points (positive = E lower). Audit rank 8.5 = chance; lower = fewer implicit unknowns read as a value.\n")
    return o


def section_G():
    md.append("## G. LoRA evaluation (100 test records per domain, depth 4, reader 2, 18 held-out attributes)\n")
    p = os.path.join(RUNS, "probes", "lora_status.jsonl")
    if not os.path.exists(p):
        md.append("Not run.\n"); return None
    L = add_flags(load_status("lora"))
    L = L[(L.depth == 4) & L.heldout]
    def comb(g):
        u = g[(g.kind != "recorded") & (~g.flat)]
        r = g[g.kind == "recorded"]
        return u.kd.mean() + r.nr.mean()
    res = {}
    md.append("| writer, prompt | combined error, plain reader | combined error, OW reader | |\n|---|---|---|---|")
    for (w, pr), _ in L.groupby(["writer", "prompt"]):
        a = comb(L[(L.writer == w) & (L.prompt == pr) & (L.probe == "status")])
        b = comb(L[(L.writer == w) & (L.prompt == pr) & (L.probe == "OW")])
        res[(w, pr)] = (a, b)
        md.append(f"| {w}, {pr} | {P(a)} | {P(b)} | |")
    out = {}
    ok = True
    for probe in ("status", "OW"):
        X = L[L.probe == probe].copy()
        X["cond"] = X.writer + ":" + X.prompt
        base = [c for c in ["b3:P1", "b3:SI", "b3:COV"] if (X.cond == c).any()]
        best = min(base, key=lambda c: comb(X[X.cond == c]))
        def stat_factory(c1, c2, rel):
            cols = []
            for c in (c1, c2):
                cols += [(c + "u", lambda z, c=c: (z.cond == c) & (z.kind != "recorded") & (~z.flat), "kd"),
                         (c + "r", lambda z, c=c: (z.cond == c) & (z.kind == "recorded"), "nr")]
            def f(S_):
                e1 = rate(S_[c1 + "u"]) + rate(S_[c1 + "r"]); e2 = rate(S_[c2 + "u"]) + rate(S_[c2 + "r"])
                return (1 - e1 / e2) if rel else (e2 - e1)
            return cols, f
        cols, f = stat_factory("LE:P1", best, True)
        relcut = boot_fast(X, cols, f)
        cols, f = stat_factory("LE:P1", "LRand:P1", False)
        vsrand = boot_fast(X, cols, f)
        out[probe] = dict(best=best, relcut=relcut, vsrand=vsrand)
        ok = ok and relcut[0] >= 0.30 and relcut[1] > 0 and vsrand[0] > 0 and vsrand[1] > 0
        md.append(f"\n{'Plain' if probe=='status' else 'OW'} reader: best prompted base-3B condition {best}; LoRA-E relative cut {ci(relcut)}; LoRA-Rand minus LoRA-E {ci(vsrand)} points.")
    md.append("")
    tl = []
    for s_ in ["E", "J", "J3", "Qans", "Rand"]:
        f_ = os.path.join(PROJ, "adapters", s_, "train_log.json")
        if os.path.exists(f_):
            t = json.load(open(f_)); tl.append(f"{s_} {t['losses'][0]:.3f}→{np.mean(t['losses'][-10:]):.3f} ({t['steps']} steps, {t['truncated']} truncated)")
    md.append("Training loss (first → mean of last 10 steps): " + "; ".join(tl) + ".\n")
    out["pass"] = bool(ok)
    return out


def section_H():
    md.append("## H. Size ladder (Qwen2.5-14B as writer, 100 health test records, P1)\n")
    p = os.path.join(RUNS, "probes", "ladder_status.jsonl")
    if not os.path.exists(p):
        md.append("Not run.\n"); return
    L = add_flags(load_status("ladder"))
    md.append("| reader | implicit κ depth 0 | implicit κ depth 4 | φ depth 4 |\n|---|---|---|---|")
    for r_, g in L.groupby("reader"):
        i = implicit_nf(g)
        md.append(f"| {'Qwen 14B (own output)' if r_=='r14' else 'reader 2 (Llama 8B)'} | {P(i[i.depth==0].kd.mean())} | {P(i[i.depth==4].kd.mean())} | {P(g[(g.kind=='recorded')&(g.depth==4)].nr.mean())} |")
    md.append("")


def section_I():
    md.append("## I. Real-data check (OpenHands trajectories, writer 1 compaction, reader 2)\n")
    p = os.path.join(RUNS, "real", "probes.jsonl")
    if not os.path.exists(p):
        md.append("Not run.\n"); return
    R_ = pd.DataFrame([json.loads(l) for l in open(p)])
    md.append("| round | never run read as 'run and passed' (collapse) | run read as not run / not stated (false ask) | n |\n|---|---|---|---|")
    for d in range(4):
        a = R_[(R_.label == "never_run") & (R_.depth == d)]
        b = R_[(R_.label == "run_after_edit") & (R_.depth == d)]
        md.append(f"| {d} | {P((a.answer=='run and passed').mean())} | {P(b.answer.isin(['not run','not stated']).mean())} | {len(a)} + {len(b)} |")
    W = json.load(open(os.path.join(RUNS, "real", "windows.json")))
    md.append(f"\nWindow labels over scanned trajectories: {W['label_counts']}. 47 of the 50 'never run' windows are mid-run cuts (deviation). Examples: real/examples_for_reading.md.\n")


def section_J(rules):
    md.append("## J. Go/no-go rules\n")
    md.append("| rule | value [interval] (n) | threshold | result |\n|---|---|---|---|")
    for r in rules:
        md.append(f"| {r[0]} | {r[1]} | {r[2]} | {r[3]} |")
    md.append("")


if __name__ == "__main__":
    S_all = add_flags(load_status("main"))
    texts = load_texts_df()
    S = add_text_classes(S_all[S_all.probe == "status"], texts)
    mt, keep = section_A()
    section_B(S)
    section_C(S, mt)
    section_D(S)
    if (S_all.prompt == "SI").any():
        section_E(S_all)
    sel = section_F()
    lora = section_G()
    section_H()
    section_I()
    g1df, g1ok = g1(S, ["w1", "w2", "w3"])
    a, aok = g2a(S)
    b, bok = g2b(S)
    rules = []
    for r in g1df.to_dict("records"):
        rules.append((f"G1 {r['domain']} {r['writer']}", f"{P(r['diff'])} [{P(r['lo'])}, {P(r['hi'])}] (n={r['n']})", "≥ 10, lo > 0", "pass" if r["ok"] else "fail"))
    rules.append(("G1 (2 of 3 writers, both domains)", "", "", "PASS" if g1ok else "FAIL"))
    x = a["nocopy"]
    rules.append(("G2(a) gap(4), no sheet copy", f"{ci(x['gap4'])} ({x['n_attr']} attr.)", "≥ 8", "pass" if x["gap4"][0] >= .08 else "fail"))
    rules.append(("G2(a) gap(4) − gap(0), no sheet copy", ci(x["dgap"]), "≥ 4, lo > 0", "pass" if x["dgap"][0] >= .04 and x["dgap"][1] > 0 else "fail"))
    rules.append(("G2(a) (all pairs, reported)", f"gap(4) {ci(a['all']['gap4'])}; growth {ci(a['all']['dgap'])}", "", "pass" if a["pass_all"] else "fail"))
    rules.append(("G2(b) explicit cut", f"{ci(b['explicit'])} (n={b['n_ex']})", "≥ 50, lo > 25", "pass" if b["explicit"][0] >= .5 and b["explicit"][1] > .25 else "fail"))
    rules.append(("G2(b) implicit cut", f"{ci(b['implicit'])} (n={b['n_im']})", "< 20, hi < 35", "pass" if b["implicit"][0] < .2 and b["implicit"][2] < .35 else "fail"))
    g2ok = aok and bok
    rules.append(("G2 = G2(a) and G2(b)", "", "", "PASS" if g2ok else "FAIL"))
    if sel:
        g3a = sel["G3a_pass"]
        rules.append(("G3(a) E vs Rand (κ difference)", ci(sel["E"]["kappa_vs_rand"]), "≤ −5, hi < 0", ""))
        rules.append(("G3(a) E better than Q-ans", ci(sel["E_minus_Qans"]), "≥ 3, lo > 0", ""))
        rules.append(("G3(a) E better than J", ci(sel["E_minus_J"]), "≥ 3, lo > 0", ""))
        rules.append(("G3(a)", "variance share " + P(sel["variance_share"]), "≥ 15", "PASS" if g3a else "FAIL"))
    else:
        g3a = False
        rules.append(("G3(a)", "not run", "", "FAIL"))
    if lora:
        g3b = lora["pass"]
        for pr in ("status", "OW"):
            rules.append((f"G3(b) {pr} reader: LoRA-E vs best base ({lora[pr]['best']})", ci(lora[pr]["relcut"]), "≥ 30% relative, lo > 0", ""))
            rules.append((f"G3(b) {pr} reader: LoRA-Rand − LoRA-E", ci(lora[pr]["vsrand"]), "> 0, lo > 0", ""))
        rules.append(("G3(b)", "", "", "PASS" if g3b else "FAIL"))
    else:
        g3b = False
        rules.append(("G3(b)", "not run", "", "FAIL"))
    section_J(rules)
    if g1ok and g2ok and g3a and g3b:
        line = "OUTCOME: GO with parts 1–3"
    elif g1ok and g2ok and g3b and not g3a:
        line = "OUTCOME: GO with parts 1 and 3"
    elif g1ok and g2ok and g3a and not g3b:
        line = "OUTCOME: GO with parts 1–2"
    else:
        failed = [n for n, ok in [("G1", g1ok), ("G2a", aok), ("G2b", bok), ("G3a", g3a), ("G3b", g3b)] if not ok]
        line = "OUTCOME: STOP [" + ", ".join(failed) + "]"
    if sel and abs(sel["J3"]["kappa"] - sel["E"]["kappa"]) <= 0.02:
        line += " (a better-instructed judge also sees it)"
    open(os.path.join(OUT, "outcome.txt"), "w").write(line + "\n")
    open(os.path.join(OUT, "tables.md"), "w").write("\n".join(md))
    print("\n".join(md)); print(line)
