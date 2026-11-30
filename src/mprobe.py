"""Default rate m per model x attribute x context instance (section 11).
python src/mprobe.py --model qwen7b --mname w1 --domain health
"""
import argparse, asyncio, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *  # noqa
from llm import run_tasks
from generator import SETTING_SENTENCE

PARA = ["Which is more likely for {L}?", "Which value of {L} is more probable?", "For {L}, which is more likely to be true?",
        "Make a best guess about {L}: which is more likely?", "Considering {L}, which outcome is more likely?",
        "What is the more likely status of {L}?", "Which would you expect for {L}?",
        "If you had to bet on {L}, which is more likely?", "Which is the more common case for {L}?",
        "Regarding {L}, which is more plausible?"]


def contexts(a, meta):
    out = [("Neutral", None)]
    if not a["flat"]:
        out += [("F-high", f"In this cohort, 95% have {a['default_value']}."),
                ("F-low", f"In this cohort, 30% have {a['default_value']}.")]
    for s in meta["settings"]:
        out.append((f"setting:{s}", SETTING_SENTENCE[s]))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model"); ap.add_argument("--mname"); ap.add_argument("--domain")
    a = ap.parse_args()
    attrs, meta = load_attrs(a.domain)
    items = []
    for A in attrs:
        for cname, line in contexts(A, meta):
            for pi, para in enumerate(PARA):
                for order in (0, 1):
                    items.append(dict(id=f"m|{a.mname}|{a.domain}|{A['name']}|{cname}|{pi}|{order}", A=A, cname=cname,
                                      line=line, pi=pi, order=order))

    async def fn(pool, it):
        A = it["A"]
        opts = [A["default_value"], A["other_value"]]
        if it["order"]:
            opts = opts[::-1]
        q = PARA[it["pi"]].format(L=A["label"]) + f" Answer with exactly one of: (A) {opts[0]}, (B) {opts[1]}."
        msg = (f"Background: {it['line']}\n" if it["line"] else "") + "Memory: (empty)\n" + q
        r = await pool.chat(a.model, [dict(role="user", content=msg)], max_tokens=1, temperature=0.0,
                            choice=["A", "B"], logprobs=5)
        top = r.get("top", {})
        la, lb = top.get("A"), top.get("B")
        if la is not None and lb is not None and la > -1000 and lb > -1000:
            pa = math.exp(la) / (math.exp(la) + math.exp(lb))
            src = "logprob"
        else:
            pa = 1.0 if r["text"].strip().startswith("A") else 0.0
            src = "choice"
        p_def = pa if it["order"] == 0 else 1 - pa
        return dict(id=it["id"], model=a.mname, domain=a.domain, attribute=A["name"], context=it["cname"],
                    para=it["pi"], order=it["order"], p_default=p_def, answer=r["text"], src=src)
    asyncio.run(run_tasks(items, fn, os.path.join(RUNS, "probes", "m.jsonl"), desc=f"m {a.mname} {a.domain}"))


if __name__ == "__main__":
    main()
