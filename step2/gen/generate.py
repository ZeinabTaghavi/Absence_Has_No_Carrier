"""Generate Step 2 records. Usage: python generate.py  -> runs/step2/data/{dev,test}.jsonl

One record = one focal category for one person/laptop: k assessed members (k in 1,3,6), the other 6-k never
mentioned, plus neutral filler to 40 cards. NEGATIVE: every assessed member negative. POSITIVE twin: identical
except one assessed member (flip_member) positive. Clean and stress cells share structure (k, assessed set,
flip member, filler, order seed); they differ in rendering. Stress cell: list cards, abbreviations, and (health
only) one fact from a second medical category merged into a card.
"""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import CATS, CAT_ORDER, members, minfo, rules_for, eval_rule
import filler

N_CARDS = int(os.environ.get("S2_NCARDS", 40))
OUT = os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier") + "/runs/step2/data"
SPLITS = {"dev": (1000, 100), "test": (2000, 300)}  # seed base, pairs per category per cell

# ---------- clean templates (one fact per card) ----------
CLEAN = {
    "allergies": {"neg": ["The patient reports no {name} allergy.", "The patient denies any {name} allergy.",
                          "There is no {name} allergy."],
                  "pos": ["The patient reports a {name} allergy.", "The patient has a {name} allergy.",
                          "There is a {name} allergy."]},
    "labs": {"neg": ["The {name} result was normal.", "The {name} was normal."],
             "pos": ["The {name} result was abnormal.", "The {name} was abnormal."]},
    "cardiac": {"neg": ["The patient denies {name}.", "The patient reports no {name}."],
                "pos": ["The patient reports {name}.", "The patient reports {name} present."]},
    "family": {"neg": ["There is no family history of {name}.", "The patient reports no family history of {name}."],
               "pos": ["There is a family history of {name}.", "The patient reports a family history of {name}."]},
    "it": {"neg": ["The {name} check found no issue.", "No issue was found with the {name}."],
           "pos": ["The {name} check found an issue.", "An issue was found with the {name}."]},
}
# ---------- stress: single abbreviated clause (no final period) ----------
SINGLE = {
    "allergies": {"neg": ["No {abbr} allergy", "Denies {abbr} allergy", "{abbr} allergy: nil"],
                  "pos": ["{abbr} allergy present", "Allergic to {abbr}"]},
    "labs": {"neg": ["{abbr} WNL", "{abbr} normal"], "pos": ["{abbr} abnormal"]},
    "cardiac": {"neg": ["Denies {abbr}", "No {abbr}"], "pos": ["Reports {abbr}", "{abbr} present"]},
    "family": {"neg": ["No FHx {abbr}", "FHx {abbr}: neg"], "pos": ["FHx {abbr}: pos", "FHx of {abbr}"]},
    "it": {"neg": ["{abbr}: no issue", "{abbr} OK, no issue found"], "pos": ["{abbr}: issue found"]},
}
# ---------- stress: list clause for several members of one category ----------
LIST_NEG = {"allergies": "Denies allergy to {list}", "labs": "{list} WNL", "cardiac": "Denies {list}",
            "family": "No FHx of {list}", "it": "{list}: no issue"}
LIST_POS = {"allergies": "Allergic to {x}", "labs": "{x} abnormal", "cardiac": "Reports {x}",
            "family": "FHx of {x}", "it": "{x}: issue found"}


def lc_first(s):
    w = s.split()[0]
    return s[0].lower() + s[1:] if w in ("No", "Denies", "Reports", "Allergic") else s


def words(cards):
    return sum(len(c.split()) for c in cards)


def structure(cat, i, seed):
    """Everything random about a pair, drawn before rendering."""
    rng = random.Random(seed)
    k = [1, 3, 6][i % 3]
    mem = members(cat)
    assessed = rng.sample(mem, k)          # also the presentation order
    flip = rng.choice(assessed)
    tpl = {m: rng.randrange(1000) for m in mem}
    domain = CATS[cat]["domain"]
    # stress grouping
    if k == 1:
        groups = [assessed]
    elif k == 3:
        groups = [assessed] if rng.random() < 0.4 else [assessed[:2], assessed[2:]]
    else:
        cut = rng.choice([[6], [3, 2, 1], [4, 2], [2, 2, 2]])
        groups, j = [], 0
        for c in cut:
            groups.append(assessed[j:j + c]); j += c
    second = None
    if domain == "health":
        oc = rng.choice([c for c in CAT_ORDER if c not in (cat, "it")])
        second = dict(category=oc, member=rng.choice(members(oc)), value="neg", tpl=rng.randrange(1000),
                      merge=rng.random() < 0.5, merge_group=rng.randrange(len(groups)))
    fill_seed = rng.randrange(10**9)
    pos_seed = rng.randrange(10**9)
    return dict(k=k, assessed=assessed, flip=flip, tpl=tpl, groups=groups, second=second,
                fill_seed=fill_seed, pos_seed=pos_seed)


def fact_clean(cat, m, v, t):
    ts = CLEAN[cat][v]
    return ts[t % len(ts)].format(name=minfo(cat, m)["name"])


def fact_single(cat, m, v, t):
    ts = SINGLE[cat][v]
    s = ts[t % len(ts)].format(abbr=minfo(cat, m)["abbr"])
    return s


def group_clause(cat, group, vals, tpl):
    if len(group) == 1:
        m = group[0]
        return fact_single(cat, m, vals[m], tpl[m])
    negs = [minfo(cat, m)["abbr"] for m in group if vals[m] == "neg"]
    poss = [minfo(cat, m)["abbr"] for m in group if vals[m] == "pos"]
    parts = []
    if poss:
        parts.append(LIST_POS[cat].format(x=poss[0]))
    if len(negs) == 1:
        mneg = [m for m in group if vals[m] == "neg"][0]
        parts.append(fact_single(cat, mneg, "neg", tpl[mneg]))
    elif negs:
        parts.append(LIST_NEG[cat].format(list=", ".join(negs)))
    return "; ".join([parts[0]] + [lc_first(p) for p in parts[1:]])


def render(cat, st, polarity, cell):
    vals = {m: "neg" for m in st["assessed"]}
    if polarity == "pos":
        vals[st["flip"]] = "pos"
    facts = []   # list of (card_text, [(cat, member, value)])
    if cell == "clean":
        for m in st["assessed"]:
            facts.append((fact_clean(cat, m, vals[m], st["tpl"][m]), [(cat, m, vals[m])]))
    else:
        sec = st["second"]
        sec_clause = None
        if sec:
            sec_clause = fact_single(sec["category"], sec["member"], "neg", sec["tpl"])
        for gi, g in enumerate(st["groups"]):
            cl = group_clause(cat, g, vals, st["tpl"])
            fl = [(cat, m, vals[m]) for m in g]
            if sec and sec["merge"] and gi == sec["merge_group"]:
                cl = cl + "; " + lc_first(sec_clause)
                fl.append((sec["category"], sec["member"], "neg"))
            facts.append((cl[0].upper() + cl[1:] + ".", fl))
        if sec and not sec["merge"]:
            facts.append((sec_clause + ".", [(sec["category"], sec["member"], "neg")]))
    domain = CATS[cat]["domain"]
    nf = N_CARDS - len(facts)
    frng = random.Random(st["fill_seed"])
    fidx, ftexts = filler.draw(domain, nf, frng)
    prng = random.Random(st["pos_seed"])
    pos = sorted(prng.sample(range(N_CARDS), len(facts)))
    cards, card_facts, fi, qi = [], [], 0, 0
    for p in range(N_CARDS):
        if qi < len(pos) and p == pos[qi]:
            cards.append(facts[qi][0]); card_facts.append(facts[qi][1]); qi += 1
        else:
            cards.append(ftexts[fi]); card_facts.append([]); fi += 1
    truth = {m: vals.get(m, "unk") for m in members(cat)}
    rules = {r["id"]: eval_rule(r, truth) for r in rules_for(cat)}
    return dict(cards=cards, card_facts=card_facts, truth=truth, rules=rules, filler_idx=fidx)


def main():
    os.makedirs(OUT, exist_ok=True)
    for split, (base, npair) in SPLITS.items():
        out = []
        for ci, cat in enumerate(CAT_ORDER):
            for i in range(npair):
                seed = base + ci * npair + i
                st = structure(cat, i, seed)
                for cell in ("clean", "stress"):
                    pair_id = f"{split}-{cell}-{cat}-{i:03d}"
                    neg = render(cat, st, "neg", cell)
                    w = words(neg["cards"])
                    for pol in ("neg", "pos"):
                        r = neg if pol == "neg" else render(cat, st, "pos", cell)
                        out.append(dict(id=f"{pair_id}-{pol}", pair_id=pair_id, split=split, cell=cell,
                                        category=cat, domain=CATS[cat]["domain"], k=st["k"], polarity=pol,
                                        assessed=st["assessed"], flip_member=st["flip"], seed=seed,
                                        second=st["second"] if cell == "stress" else None, words=w, W={"B40": round(0.4 * w), "B100": w},
                                        **r))
        with open(f"{OUT}/{split}{os.environ.get('S2_SUFFIX', '')}.jsonl", "w") as f:
            for r in out:
                f.write(json.dumps(r) + "\n")
        print(split, len(out), "records")


if __name__ == "__main__":
    main()
