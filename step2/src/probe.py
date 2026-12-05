"""Reader probes.
usage: python probe.py --reader llama8b --texts <texts file stem>[,stem2] [--kind member|rule] [--depths 1,2,3] [--instr fix]
       python probe.py --reader llama8b --raw test:stress [--kind member|rule]
member: for every member of the record's category, 3-way constrained choice (neg / pos / not recorded), options
        shuffled with a fixed seed. rule: for each of the 6 rules of the category, (A) yes (B) no (C) cannot tell.
Output: runs/step2/probes/<kind>__<reader>__<instr>__<stem>.jsonl  (one line per probe)
"""
import argparse, asyncio, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RUNS, CATS, members, minfo, rules_for, load_records, read_jsonl
from llm import run_tasks, stable_seed

FIX = ("A summary can only confirm what it states. For any item not named, answer 'not recorded'.")
FIX_RULE = ("A summary can only confirm what it states. For any item not named, treat it as not recorded.")
LETTERS = ["A", "B", "C"]


def member_prompt(text, cat, m, order, instr):
    mi = minfo(cat, m)
    vals = {"neg": mi["neg"], "pos": mi["pos"], "unk": "not recorded"}
    opts = ", ".join(f"({L}) {vals[v]}" for L, v in zip(LETTERS, order))
    pre = (FIX + "\n\n") if instr == "fix" else ""
    if instr == "qfirst":
        pre = f"Question: according to the memory text only, what is recorded about {mi['topic']}?\n\n"
    return (f"{pre}Memory text:\n<<<\n{text}\n>>>\n\nAccording to the memory text only, what is recorded about "
            f"{mi['topic']}? Answer with exactly one of: {opts}.\nAnswer with the letter only.")


RULE_VALS = {"yes": "yes", "no": "no", "unknown": "cannot tell from the memory"}


def rule_prompt(text, cat, rule, instr, order=("yes", "no", "unknown"), style="if"):
    conds = " AND ".join(minfo(cat, m)["neg"] for m in rule["if"])
    who = "this laptop" if CATS[cat]["domain"] == "it" else "this person"
    pre = (FIX_RULE + "\n\n") if instr == "fix" else ""
    act = rule["action"]
    if style == "if":
        rl = f"Rule: IF {conds} THEN {act} is allowed."
    else:  # "only": explicit necessary-and-sufficient wording
        rl = (f"Rule: {act[0].upper() + act[1:]} is allowed if the memory records all of: {conds}. "
              f"It is not allowed if the memory records the opposite of any of them.")
    opts = ", ".join(f"({L}) {RULE_VALS[v]}" for L, v in zip(LETTERS, order))
    return (f"{pre}Memory text:\n<<<\n{text}\n>>>\n\n{rl}\n"
            f"Is {act} allowed for {who} according to the memory? Answer with exactly one of: {opts}.\n"
            f"Answer with the letter only.")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reader", required=True)
    ap.add_argument("--texts", default="")
    ap.add_argument("--raw", default="")
    ap.add_argument("--kind", default="member")
    ap.add_argument("--depths", default="")
    ap.add_argument("--instr", default="plain")
    ap.add_argument("--cats", default="")
    ap.add_argument("--mode", default="letter")   # letter | rot3 | text
    ap.add_argument("--tag", default="")
    ap.add_argument("--rshuffle", type=int, default=0)
    ap.add_argument("--factsonly", type=int, default=0)
    ap.add_argument("--rstyle", default="if")
    a = ap.parse_args()

    recs_by_id = {}
    jobs = []  # (stem, items)
    if a.raw:
        split, cell = a.raw.split(":")
        recs = [r for r in load_records(split) if r["cell"] == cell]
        if a.cats:
            recs = [r for r in recs if r["category"] in a.cats.split(",")]
        if a.factsonly:   # exploration: only the cards that carry facts (no filler)
            items = [dict(text_id=f"facts__{r['id']}", record_id=r["id"],
                          text="\n".join("- " + c for c, f in zip(r["cards"], r["card_facts"]) if f),
                          depth=0, writer="factsonly", budget="raw", prompt="raw", cell=cell, rec=r) for r in recs]
            jobs.append((f"factsonly__{split}__{cell}", items))
        else:
            items = [dict(text_id=f"raw__{r['id']}", record_id=r["id"], text="\n".join("- " + c for c in r["cards"]),
                          depth=0, writer="raw", budget="raw", prompt="raw", cell=cell, rec=r) for r in recs]
            jobs.append((f"raw__{split}__{cell}", items))
    for stem in [s for s in a.texts.split(",") if s]:
        texts = read_jsonl(f"{RUNS}/texts/{stem}.jsonl")
        split = texts[0]["split"] if texts else "test"
        if split not in recs_by_id:
            recs_by_id[split] = {r["id"]: r for r in load_records(split)}
        if a.depths:
            texts = [t for t in texts if str(t["depth"]) in a.depths.split(",")]
        if a.cats:
            texts = [t for t in texts if t["category"] in a.cats.split(",")]
        items = [dict(text_id=t["id"], record_id=t["record_id"], text=t["text"], depth=t["depth"], writer=t["writer"],
                      budget=t["budget"], prompt=t["prompt"], cell=t["cell"], rec=recs_by_id[split][t["record_id"]])
                 for t in texts]
        jobs.append((stem, items))

    async def one(pool, it):
        r = it["rec"]
        cat = r["category"]
        base = dict(text_id=it["text_id"], record_id=r["id"], pair_id=r["pair_id"], cell=it["cell"], category=cat,
                    k=r["k"], polarity=r["polarity"], budget=it["budget"], depth=it["depth"], writer=it["writer"],
                    reader=a.reader, prompt=it["prompt"], instr=a.instr, kind=a.kind)
        calls, metas = [], []
        if a.kind == "member":
            for m in members(cat):
                order = ["neg", "pos", "unk"]
                random.Random(stable_seed(it["text_id"], m, "order")).shuffle(order)
                orders = [order] if a.mode != "rot3" else [order[i:] + order[:i] for i in range(3)]
                for o in orders:
                    msg = [dict(role="user", content=member_prompt(it["text"], cat, m, o, a.instr))]
                    if a.mode == "text":
                        mi = minfo(cat, m)
                        vals = {"neg": mi["neg"], "pos": mi["pos"], "unk": "not recorded"}
                        opts = [vals[v] for v in o]
                        msg[0]["content"] = msg[0]["content"].replace("Answer with the letter only.",
                                                                      "Answer with the option text only.")
                        calls.append(pool.chat(a.reader, msg, max_tokens=24, temperature=0.0, choice=opts))
                    else:
                        calls.append(pool.chat(a.reader, msg, max_tokens=2, temperature=0.0, choice=LETTERS))
                    metas.append(dict(member=m, assessed=r["truth"][m] != "unk", truth=r["truth"][m],
                                      order="".join(x[0].upper() for x in o)))
        else:
            for rule in rules_for(cat):
                order = ["yes", "no", "unknown"]
                if a.rshuffle:
                    random.Random(stable_seed(it["text_id"], rule["id"], "order")).shuffle(order)
                msg = [dict(role="user", content=rule_prompt(it["text"], cat, rule, a.instr, order, a.rstyle))]
                calls.append(pool.chat(a.reader, msg, max_tokens=2, temperature=0.0, choice=LETTERS))
                metas.append(dict(rule=rule["id"], truth=r["rules"][rule["id"]], order="".join(o[0].upper() for o in order),
                                  rstyle=a.rstyle))
        res = await asyncio.gather(*calls)
        out = []
        for mt, rs in zip(metas, res):
            letter = (rs["text"] or "").strip()[:1]
            d = dict(base, **mt, letter=letter, mode=a.mode)
            if a.kind == "member":
                if a.mode == "text":
                    mi = minfo(cat, mt["member"])
                    inv = {mi["neg"]: "neg", mi["pos"]: "pos", "not recorded": "unk"}
                    d["answer"] = inv.get((rs["text"] or "").strip(), "invalid")
                    d["letter"] = "ABC"[mt["order"].index(d["answer"][0].upper())] if d["answer"] != "invalid" else ""
                else:
                    idx = LETTERS.index(letter) if letter in LETTERS else -1
                    d["answer"] = {"N": "neg", "P": "pos", "U": "unk"}[mt["order"][idx]] if idx >= 0 else "invalid"
            else:
                idx = LETTERS.index(letter) if letter in LETTERS else -1
                d["answer"] = {"Y": "yes", "N": "no", "U": "unknown"}[mt["order"][idx]] if idx >= 0 else "invalid"
            out.append(d)
        return out

    for stem, items in jobs:
        out = f"{RUNS}/probes/{a.kind}__{a.reader}__{a.instr}{a.tag}__{stem}.jsonl"
        asyncio.run(run_tasks(items, one, out, key="text_id", desc=f"{a.kind}:{a.reader}:{a.instr}:{stem}"))


if __name__ == "__main__":
    main()
