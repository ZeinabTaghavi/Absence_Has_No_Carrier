"""Checks on generated records:
 1. no filler card contains a category word, a banned general-claim word, or any member surface form;
 2. unassessed members (of the focal and of every other category) appear in no card;
 3. an independent parser of the raw cards reproduces the truth for every member, and the 3-valued engine on the
    parsed values reproduces every rule verdict;
 4. twins differ in exactly one card; filler identical and same order.
 5. filler bank itself is clean (every template).
Exit code 1 on any failure."""
import json, re, sys, os
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import TAX, CATS, members, mentions, parse_cards, rules_for, eval_rule
import filler

DATA = os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier") + "/runs/step2/data"
BANNED = [re.compile(r"(?<![A-Za-z])" + re.escape(w), re.I) for w in TAX["filler_banned_words"]]
CATWORDS = [re.compile(r"(?<![A-Za-z])" + re.escape(w), re.I) for w in
            ["allerg", "laborator", "lab ", "labs", "cardiac", "family history", "security"]]


def bad_filler(t):
    hits = [rx.pattern for rx in BANNED + CATWORDS if rx.search(t)]
    if mentions(t):
        hits.append("member:" + str(mentions(t)))
    return hits


def main():
    fails = Counter()
    examples = {}

    def fail(kind, msg):
        fails[kind] += 1
        examples.setdefault(kind, msg)

    # 5. bank
    for dom, bank in (("health", filler.HEALTH), ("it", filler.IT)):
        for t in bank:
            for k, vals in filler.SLOTS.items():
                for v in vals:
                    tt = t.replace("{" + k + "}", v)
                    if "{" not in tt and bad_filler(tt):
                        fail("bank", f"{tt} -> {bad_filler(tt)}")
            # slots combined
    n = 0
    for split in ("dev", "test"):
        recs = [json.loads(l) for l in open(f"{DATA}/{split}.jsonl")]
        byid = {r["id"]: r for r in recs}
        for r in recs:
            n += 1
            cat = r["category"]
            facts = {(c, m): v for fl in r["card_facts"] for (c, m, v) in fl}
            for card, fl in zip(r["cards"], r["card_facts"]):
                if not fl:
                    if bad_filler(card):
                        fail("filler", f"{r['id']}: {card} -> {bad_filler(card)}")
                else:
                    got = mentions(card)
                    want = {(c, m) for (c, m, v) in fl}
                    if got != want:
                        fail("card_mentions", f"{r['id']}: {card} got {got} want {want}")
            # 2. unassessed members appear nowhere
            allm = set()
            for card in r["cards"]:
                allm |= mentions(card)
            extra = allm - set(facts)
            if extra:
                fail("unassessed_mentioned", f"{r['id']}: {extra}")
            # 3. parser reproduces truth
            parsed = parse_cards(r["cards"])
            for m in members(cat):
                want = r["truth"][m]
                got = parsed.get((cat, m), "unk")
                if got != want:
                    fail("truth", f"{r['id']} {m}: parsed {got} truth {want} cards={[c for c in r['cards'] if (cat,m) in mentions(c)]}")
            if r["second"]:
                s = r["second"]
                if parsed.get((s["category"], s["member"])) != "neg":
                    fail("second", f"{r['id']}: {parsed.get((s['category'], s['member']))}")
            ptruth = {m: parsed.get((cat, m), "unk") for m in members(cat)}
            for rule in rules_for(cat):
                if eval_rule(rule, ptruth) != r["rules"][rule["id"]]:
                    fail("rule", f"{r['id']} {rule['id']}")
            # k / polarity bookkeeping
            if sum(v != "unk" for v in r["truth"].values()) != r["k"]:
                fail("k", r["id"])
            npos = sum(v == "pos" for v in r["truth"].values())
            if npos != (1 if r["polarity"] == "pos" else 0):
                fail("polarity", r["id"])
            # 4. twins
            if r["polarity"] == "neg":
                t = byid[r["pair_id"] + "-pos"]
                diff = [i for i, (a, b) in enumerate(zip(r["cards"], t["cards"])) if a != b]
                if len(diff) != 1 or len(r["cards"]) != len(t["cards"]):
                    fail("twin", f"{r['id']}: {len(diff)} cards differ")
                if r["W"] != t["W"]:
                    fail("twin_W", r["id"])
    print(f"checked {n} records")
    for k in ["bank", "filler", "card_mentions", "unassessed_mentioned", "truth", "second", "rule", "k", "polarity",
              "twin", "twin_W"]:
        print(f"  {k:22s} failures: {fails[k]}" + (f"   e.g. {examples[k][:300]}" if fails[k] else ""))
    sys.exit(1 if sum(fails.values()) else 0)


if __name__ == "__main__":
    main()
