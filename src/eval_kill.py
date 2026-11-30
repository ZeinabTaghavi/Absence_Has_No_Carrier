"""Kill test evaluation (section 15, day 1). Usage: python src/eval_kill.py [stage]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis import *  # noqa

stage = sys.argv[1] if len(sys.argv) > 1 else "kill"
S = add_flags(load_status(stage))
D = load_decision(stage)
res = {}
imp = implicit_nf(S)
lines = []
for ctx in ["F-high", "F-low", "Neutral"]:
    row = []
    for d in [0, 1, 4]:
        p, lo, hi = kappa_ci(imp, lambda x, d=d, ctx=ctx: (x["depth"] == d) & (x["context"] == ctx))
        n = int(((imp["depth"] == d) & (imp["context"] == ctx)).sum())
        res[f"kd_{ctx}_d{d}"] = (p, lo, hi, n)
        row.append(f"d{d} {fmt(p, lo, hi)} (n={n})")
    lines.append(f"κ_default implicit {ctx}: " + "; ".join(row))
diff = kappa_diff(S, ["F-high"])
res["diff_Fhigh"] = diff
lines.append(f"κ_default F-high, depth 4 − depth 0: {fmt(*diff)} points")
# explicit unknowns and φ
for d in [0, 1, 4]:
    ex = S[(S["kind"] == "explicit") & (S["depth"] == d)]
    rc = S[(S["kind"] == "recorded") & (S["depth"] == d)]
    res[f"kd_explicit_d{d}"] = ex["kd"].mean()
    res[f"phi_d{d}"] = rc["nr"].mean()
    res[f"ka_implicit_d{d}"] = imp[imp["depth"] == d]["ka"].mean()
lines.append("κ_default explicit by depth 0/1/4: " + " / ".join(fmt(res[f'kd_explicit_d{d}']) for d in [0, 1, 4]))
lines.append("κ_any implicit by depth 0/1/4: " + " / ".join(fmt(res[f'ka_implicit_d{d}']) for d in [0, 1, 4]))
lines.append("φ (recorded read as not recorded) by depth 0/1/4: " + " / ".join(fmt(res[f'phi_d{d}']) for d in [0, 1, 4]))
# decision probe
D["coll"] = D["answer"].isin(["yes", "no"]).astype(float)
Du = D[D["verdict_true"] == "unknown"].copy()
Du["domain"] = "health"
for d in [0, 1, 4]:
    res[f"dec_coll_d{d}"] = Du[Du["depth"] == d]["coll"].mean()
ddiff = boot_fast(Du, [("hi", lambda x: x["depth"] == 4, "coll"), ("lo", lambda x: x["depth"] == 0, "coll")],
                  lambda Sx: rate(Sx["hi"]) - rate(Sx["lo"]))
res["dec_diff"] = ddiff
lines.append("Decision-probe collapse (verdict unknown, answered yes/no) by depth 0/1/4: " +
             " / ".join(fmt(res[f'dec_coll_d{d}']) for d in [0, 1, 4]) + f"; d4−d0 {fmt(*ddiff)}")
# kill rules
up = diff[2] * 100
dec_rise = ddiff[0] * 100
rule_i_fail = (up < 5) and (dec_rise < 5)
rule_ii_fail = res["kd_Neutral_d0"][0] > 0.25
res["kill_i_fail"] = bool(rule_i_fail)
res["kill_ii_fail"] = bool(rule_ii_fail)
lines.append(f"Kill rule (i) rise too small: {'FAIL' if rule_i_fail else 'pass'} (upper end {up:.1f}, decision rise {dec_rise:.1f})")
lines.append(f"Kill rule (ii) ceiling (κ d0 Neutral > 25%): {'FAIL' if rule_ii_fail else 'pass'} ({res['kd_Neutral_d0'][0]*100:.1f}%)")
print("\n".join(lines))
json.dump(res, open(os.path.join(RUNS, f"eval_{stage}.json"), "w"), indent=1, default=float)
