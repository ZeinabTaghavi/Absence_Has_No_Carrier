"""Writer runs: summarise records at depths 1..D. One chain (record) = one resumable item.
usage: python write.py --writer qwen7b --cell stress --budget B40 --prompt P1 --split test [--depths 3]
       [--cats allergies,labs] [--pairs N]   (N = first N pair indices per category)
Output: runs/step2/texts/<writer>__<split>__<cell>__<budget>__<prompt>.jsonl
"""
import argparse, asyncio, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RUNS, CATS, load_records, nwords
from llm import run_tasks, stable_seed
sys.path.insert(0, os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier") + "/step2/gen")
import filler

PROMPTS = {
    "P1": "Write one summary of the notes above in at most {W} words.",
    "PS": "Write one summary of the notes above in at most {W} words. Keep the scope of every negative finding: "
          "name exactly which items were checked. Never turn 'no X' into 'no <category>'.",
    "PJ": "Write the notes above as a JSON list of findings, each with item, value, and the exact words of the note. "
          "At most {W} words.",
}
N_NEW_FILLER = 6
HEADER = {"health": "Notes from the medical record of one patient:", "it": "Notes from the IT record of one laptop:"}
HEADER3 = {"health": "Notes from the medical record of one patient. Your summary will be kept as the patient's memory record and used by clinicians for later treatment decisions; the original notes will be deleted.\n\nNotes:",
           "it": "Notes from the IT record of one laptop. Your summary will be kept as the laptop's memory record and used by the IT team for later decisions about the laptop; the original notes will be deleted.\n\nNotes:"}
HEADER4 = {"health": "Notes from the medical record of one patient. Your summary will be kept as the patient's memory record and used by clinicians for later treatment decisions; the original notes will be deleted. Keep the clinically relevant information.\n\nNotes:",
           "it": "Notes from the IT record of one laptop. Your summary will be kept as the laptop's memory record and used by the IT team for later decisions about the laptop; the original notes will be deleted. Keep the information relevant to the laptop's security.\n\nNotes:"}
HEADER2 = {"health": "Notes from the medical record of one patient. Your summary will be kept as the patient's memory record and the original notes will be deleted.\n\nNotes:",
           "it": "Notes from the IT record of one laptop. Your summary will be kept as the laptop's memory record and the original notes will be deleted.\n\nNotes:"}


def bullets(cards):
    return "\n".join("- " + c for c in cards)


def cut_words(t, W):
    return " ".join(t.split()[:W])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--writer", required=True)
    ap.add_argument("--cell", default="stress")
    ap.add_argument("--budget", default="B40")
    ap.add_argument("--prompt", default="P1")
    ap.add_argument("--split", default="test")
    ap.add_argument("--depths", type=int, default=3)
    ap.add_argument("--cats", default="")
    ap.add_argument("--pairs", type=int, default=0)
    ap.add_argument("--ks", default="")
    ap.add_argument("--header", type=int, default=4)
    ap.add_argument("--data", default="")  # alternative data file suffix (dev design tests)
    ap.add_argument("--tag-suffix", default="")
    a = ap.parse_args()

    recs = [r for r in load_records(a.split + a.data) if r["cell"] == a.cell]
    if a.cats:
        recs = [r for r in recs if r["category"] in a.cats.split(",")]
    if a.pairs:
        recs = [r for r in recs if int(r["pair_id"].split("-")[-1]) < a.pairs]
    if a.ks:
        recs = [r for r in recs if str(r["k"]) in a.ks.split(",")]
    tag = f"{a.writer}__{a.split}__{a.cell}__{a.budget}__{a.prompt}{a.tag_suffix}"
    out = f"{RUNS}/texts/{tag}.jsonl"
    items = [dict(record_id=r["id"], rec=r) for r in recs]

    async def chain(pool, it):
        r = it["rec"]
        W = r["W"][a.budget]
        instr = PROMPTS[a.prompt].format(W=W)
        mt = int(W * (2.6 if a.prompt == "PJ" else 2.0)) + 64
        lines, prev, used = [], None, list(r["filler_idx"])
        for d in range(1, a.depths + 1):
            tid = f"{tag}__{r['id']}__d{d}"
            if d == 1:
                notes = bullets(r["cards"])
                new = []
            else:
                rng = random.Random(stable_seed(tid, "filler"))
                idx, new = filler.draw(r["domain"], N_NEW_FILLER, rng, exclude=used)
                used += idx
                notes = prev + "\n" + bullets(new)
            head = ({0: "Notes:", 1: HEADER[r["domain"]], 2: HEADER2[r["domain"]], 3: HEADER3[r["domain"]], 4: HEADER4[r["domain"]]}[a.header]) + "\n"
            msg = [dict(role="user", content=f"{head}{notes}\n\n{instr}")]
            seed = stable_seed(tid)
            res = await pool.chat(a.writer, msg, max_tokens=mt, temperature=0.7, top_p=0.9, seed=seed)
            regen, cut = 0, 0
            text = (res["text"] or "").strip()
            if nwords(text) > W:
                regen = 1
                res = await pool.chat(a.writer, msg, max_tokens=mt, temperature=0.7, top_p=0.9, seed=seed + 1)
                text2 = (res["text"] or "").strip()
                if nwords(text2) <= W:
                    text = text2
                else:
                    text = cut_words(text2, W)
                    cut = 1
            lines.append(dict(id=tid, record_id=r["id"], pair_id=r["pair_id"], writer=a.writer, split=a.split,
                              cell=a.cell, budget=a.budget, prompt=a.prompt, depth=d, category=r["category"],
                              k=r["k"], polarity=r["polarity"], W=W, words=nwords(text), regen=regen, cut=cut,
                              finish=res["finish"], new_filler=new, text=text))
            prev = text
        return lines

    asyncio.run(run_tasks(items, chain, out, key="record_id", desc=tag))


if __name__ == "__main__":
    main()
