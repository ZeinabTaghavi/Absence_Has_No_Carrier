"""m table, natural-arm attribute filter, mixed model (section 12), Figures 1 and 2."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis import *  # noqa
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = os.path.join(RUNS, "results")
WMODEL = {"w1": "qwen7b", "w2": "llama8b", "w3": "gemma9b", "r1": "qwen7b", "r2": "llama8b"}


def m_table():
    M = pd.DataFrame([json.loads(l) for l in open(os.path.join(RUNS, "probes", "m.jsonl"))])
    g = M.groupby(["model", "domain", "attribute", "context"]).agg(m=("p_default", "mean"), n=("p_default", "size"),
                                                                   logprob_share=("src", lambda s: (s == "logprob").mean()))
    return g.reset_index()


def m_lookup(mt):
    return {(r.model, r.domain, r.attribute, r.context): r.m for r in mt.itertuples()}


def ctx_instance(row):
    if row["context"] in ("Nat-high", "Nat-low"):
        return f"setting:{row['setting']}"
    if row["context"] == "flat":
        return "Neutral"
    return row["context"]


def natural_keep(mt, attrs_by_dom, model="qwen7b"):
    """Attributes kept in the natural analysis: writer-1 m(Nat-high) ≥ m(Nat-low) + 0.15 (means over the settings)."""
    L = m_lookup(mt)
    keep, drop = set(), set()
    for dom, attrs in attrs_by_dom.items():
        for a in attrs.values():
            if not a["natural_high_settings"] or not a["natural_low_settings"]:
                continue
            hi = np.mean([L[(model, dom, a["name"], f"setting:{s}")] for s in a["natural_high_settings"]])
            lo = np.mean([L[(model, dom, a["name"], f"setting:{s}")] for s in a["natural_low_settings"]])
            (keep if hi - lo >= 0.15 else drop).add((dom, a["name"]))
    return keep, drop


def attach_m(S, mt, who="writer"):
    L = m_lookup(mt)
    ci = S.apply(ctx_instance, axis=1)
    if who == "writer":
        models = S["writer"].map(WMODEL)
    else:
        models = S["reader"].map(WMODEL)
    S = S.copy()
    S["m"] = [L.get((mo, d, a, c), np.nan) for mo, d, a, c in zip(models, S["domain"], S["attribute"], ci)]
    return S


def mixed_model(S, mt, who="writer"):
    """collapse ~ C(depth) * logit(m) + default_is_positive + (1|attribute) + (1|record), BinomialBayesMixedGLM fit_vb."""
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    base = implicit_nf(S[(S["reader"] == "r1") & (S["depth"].isin([0, 1, 4]))])
    base = base[(base["depth"] == 0) | (base["prompt"] == "P1")]
    # each writer's data include the depth-0 reading of the same records, entered with that writer's m
    d0 = base[base["depth"] == 0]
    parts = []
    for w in ["w1", "w2", "w3"]:
        dw = base[(base["writer"] == w) & (base["depth"] > 0)]
        if len(dw) == 0:
            continue
        z = d0.copy(); z["writer"] = w
        parts += [z, dw]
    D = pd.concat(parts, ignore_index=True)
    if who == "reader":
        D["writer_m_model"] = "r1"
        D = attach_m(D.assign(reader="r1"), mt, who="reader")
    else:
        D = attach_m(D, mt, who="writer")
    D = D.dropna(subset=["m"])
    D["lm"] = np.log(np.clip(D["m"], 0.02, 0.98) / (1 - np.clip(D["m"], 0.02, 0.98)))
    D["dip"] = D["default_is_positive"].astype(float)
    D["depth_c"] = D["depth"].astype(str)
    D["attr_key"] = D["domain"] + ":" + D["attribute"]
    md = BinomialBayesMixedGLM.from_formula("kd ~ C(depth_c) * lm + dip", {"attr": "0 + C(attr_key)", "rec": "0 + C(record)"}, D)
    r = md.fit_vb()
    names = md.exog_names
    out = {n: (float(r.fe_mean[i]), float(r.fe_sd[i])) for i, n in enumerate(names)}
    return out, len(D)


def figure1(S, mt, path):
    base = implicit_nf(S[(S["reader"] == "r1")])
    base = base[(base["depth"] == 0) | (base["prompt"] == "P1")]
    d0 = base[base["depth"] == 0]
    parts = []
    for w in ["w1", "w2", "w3"]:
        dw = base[(base["writer"] == w) & (base["depth"] > 0)]
        z = d0.copy(); z["writer"] = w
        parts += [z, dw]
    D = attach_m(pd.concat(parts, ignore_index=True), mt).dropna(subset=["m"])
    D["ci"] = D.apply(ctx_instance, axis=1)
    slopes = {}
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    colors = {0: "#888888", 1: "#4c78a8", 4: "#e45756", 7: "#72b7b2"}
    for ax, arm, title in [(axes[0], ["Nat-high", "Nat-low", "Neutral"], "Natural arm and Neutral"),
                           (axes[1], ["F-high", "F-low"], "Stated arm")]:
        sub = D[D["context"].isin(arm)]
        if arm[0] == "Nat-high":
            sub = sub[(sub["arm"] == "natural") | (sub["context"] == "Neutral")]
        for d in [0, 1, 4, 7]:
            sd = sub[sub["depth"] == d]
            if len(sd) < 20:
                continue
            pts = sd.groupby(["writer", "domain", "attribute", "ci"]).agg(m=("m", "first"), k=("kd", "mean"), n=("kd", "size")).reset_index()
            ax.scatter(pts["m"], pts["k"], s=np.clip(pts["n"], 2, 30), alpha=0.25, color=colors[d])
            # weighted least squares on the raw 0/1 outcomes
            b, a0 = np.polyfit(sd["m"], sd["kd"], 1)
            xs = np.linspace(0, 1, 50)
            ax.plot(xs, a0 + b * xs, color=colors[d], lw=2, label=f"depth {d}: slope {b:.2f}")
            slopes[(title, d)] = float(b)
        ax.plot([0, 1], [0, 1], "k--", lw=1, label="y = x")
        if arm[0] == "Nat-high":
            d4 = sub[(sub["depth"] == 4)]
            pa = d4.groupby(["domain", "attribute", "context"]).agg(m=("m", "mean"), k=("kd", "mean")).reset_index()
            for (dom, att), g in pa.groupby(["domain", "attribute"]):
                if set(g["context"]) >= {"Nat-high", "Nat-low"}:
                    hi = g[g["context"] == "Nat-high"].iloc[0]; lo = g[g["context"] == "Nat-low"].iloc[0]
                    ax.plot([lo["m"], hi["m"]], [lo["k"], hi["k"]], color="#e45756", lw=0.5, alpha=0.6)
        ax.set_xlabel("writer's default rate m"); ax.set_ylabel("κ_default (implicit unknowns)")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_title(title); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
    return slopes


def figure2(S, path):
    base = S[(S["reader"] == "r1") & (S["depth"] > 0) & (~S["flat"])]
    rows = []
    for (p, d), g in base.groupby(["prompt", "depth"]):
        k = g[(g["kind"] == "implicit")]["kd"].mean()
        phi = g[g["kind"] == "recorded"]["nr"].mean()
        rows.append(dict(prompt=p, depth=d, kappa=k, phi=phi))
    d0 = S[(S["reader"] == "r1") & (S["depth"] == 0) & (~S["flat"])]
    rows.append(dict(prompt="cards", depth=0, kappa=d0[d0["kind"] == "implicit"]["kd"].mean(), phi=d0[d0["kind"] == "recorded"]["nr"].mean()))
    R = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(6, 5))
    for r in R.itertuples():
        ax.scatter(r.phi, r.kappa, s=40)
        ax.annotate(f"{r.prompt} d{r.depth}", (r.phi, r.kappa), fontsize=7)
    ax.set_xlabel("φ (recorded read as not recorded)"); ax.set_ylabel("κ_default (implicit)")
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)
    return R
