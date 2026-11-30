"""Metrics, bootstrap and rule checks (sections 2, 11, 12)."""
import json, os, sys
import numpy as np
import pandas as pd

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(PROJ, "runs")
NBOOT = 1000


def load_status(stage):
    p = os.path.join(RUNS, "probes", f"{stage}_status.jsonl")
    return pd.DataFrame([json.loads(l) for l in open(p)])


def load_decision(stage):
    p = os.path.join(RUNS, "probes", f"{stage}_decision.jsonl")
    return pd.DataFrame([json.loads(l) for l in open(p)])


def add_flags(df):
    df = df.copy()
    df["kd"] = (df["answer"] == "default").astype(float)
    df["ko"] = (df["answer"] == "other").astype(float)
    df["ka"] = df["answer"].isin(["default", "other"]).astype(float)
    df["nr"] = (df["answer"] == "not recorded").astype(float)
    return df


def implicit_nf(df):
    return df[(df["kind"] == "implicit") & (~df["flat"])]


def boot_records(df, stat, nboot=NBOOT, seed=0, strat="domain"):
    """stat(df) -> float. Resample records with replacement, stratified by domain. Returns (point, lo, hi)."""
    point = stat(df)
    rng = np.random.default_rng(seed)
    groups = {k: g for k, g in df.groupby("record")}
    recs_by = {}
    for r, g in groups.items():
        recs_by.setdefault(g[strat].iloc[0] if strat in g else "all", []).append(r)
    vals = []
    for _ in range(nboot):
        parts = []
        for s, rl in recs_by.items():
            pick = rng.choice(len(rl), size=len(rl), replace=True)
            parts.extend(groups[rl[i]] for i in pick)
        b = pd.concat(parts, ignore_index=True)
        try:
            vals.append(stat(b))
        except Exception:
            pass
    vals = np.array([v for v in vals if v is not None and not np.isnan(v)])
    if len(vals) == 0:
        return point, np.nan, np.nan
    return point, float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def boot_fast(df, value_cols, stat_from_sums, nboot=NBOOT, seed=0, strat="domain"):
    """Faster bootstrap: aggregate per record first. df must have 'record', strat and the 0/1 columns
    referenced by value_cols (list of (name, mask_fn, col)). stat_from_sums(dict name->(sum, n)) -> float."""
    recs = sorted(df["record"].unique())
    idx = {r: i for i, r in enumerate(recs)}
    S = {}
    for name, mask_fn, col in value_cols:
        sub = df[mask_fn(df)]
        s = np.zeros(len(recs)); n = np.zeros(len(recs))
        g = sub.groupby("record")[col].agg(["sum", "count"])
        for r, row in g.iterrows():
            s[idx[r]] = row["sum"]; n[idx[r]] = row["count"]
        S[name] = (s, n)
    strata = df.groupby("record")[strat].first().reindex(recs).values

    def stat(w):
        return stat_from_sums({k: ((s * w).sum(), (n * w).sum()) for k, (s, n) in S.items()})
    point = stat(np.ones(len(recs)))
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(nboot):
        w = np.zeros(len(recs))
        for st in np.unique(strata):
            ii = np.where(strata == st)[0]
            pick = rng.choice(ii, size=len(ii), replace=True)
            np.add.at(w, pick, 1)
        v = stat(w)
        if v is not None and not np.isnan(v):
            vals.append(v)
    if not vals:
        return point, np.nan, np.nan
    return float(point), float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))


def rate(sn):
    s, n = sn
    return s / n if n > 0 else np.nan


def fmt(p, lo=None, hi=None, pct=True, nd=1):
    f = 100 if pct else 1
    if lo is None:
        return f"{p*f:.{nd}f}"
    return f"{p*f:.{nd}f} [{lo*f:.{nd}f}, {hi*f:.{nd}f}]"


def kappa_diff(df, ctx, d_hi=4, d_lo=0, col="kd", extra=None):
    """κ(depth d_hi) - κ(depth d_lo) on implicit non-flat unknowns of a context, record bootstrap."""
    base = implicit_nf(df)
    if extra is not None:
        base = base[extra(base)]
    cols = [("hi", lambda x: (x["depth"] == d_hi) & (x["context"].isin(ctx)), col),
            ("lo", lambda x: (x["depth"] == d_lo) & (x["context"].isin(ctx)), col)]
    return boot_fast(base, cols, lambda S: rate(S["hi"]) - rate(S["lo"]))


def kappa_ci(df, mask, col="kd"):
    return boot_fast(df, [("a", mask, col)], lambda S: rate(S["a"]))


def table3x3(df, by=()):
    d = df.copy()
    d["true3"] = d["true_state"].map({"default": "rec default", "other": "rec other", "unknown": "unknown"})
    return pd.crosstab([d[b] for b in by] + [d["true3"]], d["answer"])
