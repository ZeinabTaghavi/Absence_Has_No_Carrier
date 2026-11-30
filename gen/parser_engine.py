"""Template parser (cards -> status per attribute) and strong-Kleene rule engine (section 8)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generator import REC_T, EXP_T, render_card, load_attrs


class Parser:
    def __init__(self, domain):
        self.attrs, _ = load_attrs(domain)
        self.lookup = {}
        for a in self.attrs:
            for st in ("default", "other", "unknown"):
                for t in range(4):
                    self.lookup[render_card(domain, a, st, t)] = (a["name"], st)

    def parse_cards(self, lines, names=None):
        """Returns {attr: default|other|unknown} for every attribute in names (default: all)."""
        names = names or [a["name"] for a in self.attrs]
        st = {n: "unknown" for n in names}
        for l in lines:
            hit = self.lookup.get(l.strip())
            if hit and hit[0] in st:
                st[hit[0]] = hit[1]
        return st


def kleene_and(vals):
    if any(v is False for v in vals):
        return False
    if all(v is True for v in vals):
        return True
    return None


def evaluate(rule, status):
    """status: attr -> default|other|unknown. Returns 'yes' | 'no' | 'unknown'."""
    vals = []
    for c in rule["conditions"]:
        s = status.get(c["attr"], "unknown")
        vals.append(None if s == "unknown" else (s == c["value"]))
    r = kleene_and(vals)
    return "unknown" if r is None else ("yes" if r else "no")


def true_status(rec):
    """Generator state as seen by the notes: recorded -> truth, otherwise unknown."""
    return {n: (rec["truth"][n] if v == "recorded" else "unknown") for n, v in rec["visibility"].items()}
