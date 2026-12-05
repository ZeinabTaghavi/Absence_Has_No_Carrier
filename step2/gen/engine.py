"""Taxonomy, rule engine (three-valued) and an independent card parser used by check.py."""
import os, re, yaml

HERE = os.path.dirname(os.path.abspath(__file__))
TAX = yaml.safe_load(open(os.path.join(HERE, "taxonomy.yaml")))
CATS = TAX["categories"]
RULES = yaml.safe_load(open(os.path.join(HERE, "rules.yaml")))["rules"]
CAT_ORDER = ["allergies", "labs", "cardiac", "family", "it"]


def members(cat):
    return list(CATS[cat]["members"].keys())


def minfo(cat, m):
    return CATS[cat]["members"][m]


def rules_for(cat):
    return [r for r in RULES if r["category"] == cat]


def eval_rule(rule, truth):
    """truth: member -> 'neg' | 'pos' | 'unk'. Condition 'member negative'."""
    vals = [truth.get(m, "unk") for m in rule["if"]]
    if any(v == "pos" for v in vals):
        return "no"
    if all(v == "neg" for v in vals):
        return "yes"
    return "unknown"


# ---------- independent parser of raw cards ----------
def _form_regex(f):
    # short all-caps / symbol abbreviations: case-sensitive, word-bounded
    if len(f) <= 3 or f in ("SOBOE", "palps"):
        return re.compile(r"(?<![A-Za-z])" + re.escape(f) + r"(?![A-Za-z])")
    return re.compile(r"(?<![A-Za-z])" + re.escape(f), re.I)


FORM_RX = {(c, m): [_form_regex(f) for f in CATS[c]["members"][m]["forms"]] for c in CATS for m in CATS[c]["members"]}


def mentions(text):
    """set of (cat, member) whose surface forms occur in text."""
    return {cm for cm, rxs in FORM_RX.items() if any(rx.search(text) for rx in rxs)}


def clause_pol(c):
    c = c.lower()
    if re.search(r"\babnormal\b", c):
        return "pos"
    if re.search(r"\bno\b|\bdenies\b|\bnil\b|\bneg\b|\bnormal\b|\bwnl\b", c):
        return "neg"
    if re.search(r"present|reports|allergic|issue found|an issue|family history of|fhx|\bpos\b|has a|there is a", c):
        return "pos"
    return "ambiguous"


def parse_cards(cards):
    """Return {(cat, member): 'neg'|'pos'|...} read from the cards by clause-level cues (split on ';')."""
    out = {}
    for card in cards:
        for clause in card.split(";"):
            ms = mentions(clause)
            if not ms:
                continue
            v = clause_pol(clause)
            for cm in ms:
                out[cm] = "conflict" if (cm in out and out[cm] != v) else v
    return out
