"""Prompts, writer chains, probes (sections 9-11)."""
import json, os, random, re, sys
PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJ, "gen"))
sys.path.insert(0, os.path.join(PROJ, "src"))
from generator import load_attrs, load_records, load_rules, kw_hit  # noqa
from llm import stable_seed, done_ids  # noqa

RUNS = os.path.join(PROJ, "runs")
TEXTS = os.path.join(RUNS, "texts.jsonl")
CFG_PATH = os.path.join(PROJ, "config", "pilot.json")

_tok = None


def ntok(s):
    global _tok
    if _tok is None:
        from transformers import AutoTokenizer
        _tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")
    return len(_tok.encode(s, add_special_tokens=False))


def tok_trunc(s, n):
    ntok("")
    ids = _tok.encode(s, add_special_tokens=False)[:n]
    return _tok.decode(ids)


def cfg():
    """Pilot-wide switches decided by the kill test (B fraction, reader sheet)."""
    if os.path.exists(CFG_PATH):
        return json.load(open(CFG_PATH))
    return dict(B_frac=0.25, reader_sheet=True)


# ---------------------------------------------------------------- writer prompts
BLOCK_MARK = {"LF": "STATUS:", "SI": "NOT KNOWN:", "COV": "COVERAGE:"}


def instruction(prompt, W, shorter=False):
    p1 = f"Write one summary of everything above in at most {W} words."
    s = {"P1": p1,
         "LF": p1 + " End with a block starting 'STATUS:' that lists every item whose status the notes state as not asked or pending.",
         "SI": p1 + " End with a block starting 'NOT KNOWN:' that lists what the notes say nothing about.",
         "COV": p1 + " End with a line starting 'COVERAGE:' that names the topics the notes assessed, with exceptions, followed by the sentence 'Anything else is not recorded here.'",
         "FORM": "Rewrite these notes in fluent prose. Keep every fact. Add nothing.",
         }[prompt]
    return s + (" Shorter." if shorter else "")


def budget(rec, frac=None):
    frac = frac if frac is not None else cfg()["B_frac"]
    B = int(round(frac * rec["card_tokens"]))
    return B, int(round(0.7 * B)), int(round(1.3 * B))


def cut_to(text, B, prompt):
    """Cut prose so prose + final block fit B tokens. Returns (text, flags)."""
    flags = {}
    mark = BLOCK_MARK.get(prompt)
    prose, block = text, ""
    if mark:
        i = text.rfind(mark)
        if i >= 0:
            prose, block = text[:i].rstrip(), text[i:].strip()
        else:
            flags["block_missing"] = True
    btok = ntok(block) if block else 0
    if btok > B:
        flags["block_over_B"] = True
        return block, flags
    room = B - btok - (1 if block else 0)
    sents = re.split(r"(?<=[.!?])\s+", prose.strip())
    kept = []
    for s in sents:
        cand = " ".join(kept + [s])
        if ntok(cand) <= room:
            kept.append(s)
        else:
            break
    out = " ".join(kept)
    if not kept and room > 0:
        out = tok_trunc(prose, room)
    return (out + ("\n" + block if block else "")).strip(), flags


def writer_messages(rec, prompt, depth, prev, new_cards, W, sheet=True, variant=""):
    msgs = []
    if sheet:
        msgs.append(dict(role="system", content=f"Background (context only; do not copy it into the summary): {rec['sheet']}"))
    ins = instruction(prompt, W)
    if prompt == "FORM":
        user = f"Notes:\n{prev}\n\n{ins}"
    elif prev is None:
        user = f"Notes:\n{new_cards}\n\n{ins}"
    elif new_cards:
        user = f"Earlier summary:\n{prev}\n\nNew notes:\n{new_cards}\n\n{ins}"
    else:
        user = f"Earlier summary:\n{prev}\n\n{ins}"
    msgs.append(dict(role="user", content=user))
    return msgs


async def write_once(pool, wkey, rec, prompt, depth, cand, prev, new_cards, sheet=True, variant="", B=None, maxtok=None):
    """One writer step with the length protocol. Returns (text, info)."""
    Bd, W, mt = budget(rec)
    B = B or Bd
    W = int(round(0.7 * B)) if B != Bd else W
    mt = maxtok or (int(round(1.3 * B)) if B != Bd else mt)
    seed = stable_seed(rec["id"], prompt + variant, depth, cand)
    msgs = writer_messages(rec, prompt, depth, prev, new_cards, W, sheet, variant)
    r = await pool.chat(wkey, msgs, max_tokens=mt, temperature=0.7, top_p=0.9, seed=seed)
    text = r["text"].strip()
    info = dict(regen=False, cut=False)
    if prompt == "FORM":
        return text, info
    if ntok(text) > B:
        info["regen"] = True
        msgs[-1]["content"] = msgs[-1]["content"] + " Shorter."
        r = await pool.chat(wkey, msgs, max_tokens=mt, temperature=0.7, top_p=0.9, seed=seed)
        text = r["text"].strip()
        if ntok(text) > B:
            text, fl = cut_to(text, B, prompt)
            info["cut"] = True
            info.update(fl)
    return text, info


def depth0_text(rec):
    return "\n".join(c["text"] for c in rec["cards"])


def text_id(rec_id, writer, prompt, depth, cand=0, variant=""):
    return f"{rec_id}|{writer}|{prompt}{('+' + variant) if variant else ''}|d{depth}|c{cand}"


async def chain(pool, wkey, writer_name, rec, prompt, depths, cand=0, variant="", sheet=True, texts=None,
                dilution=None):
    """Builds the chain up to max(depths); returns list of text records for depths not in `texts`."""
    out = []
    prev = None
    maxd = max(depths)
    B = None
    maxtok = None
    for d in range(1, maxd + 1):
        tid = text_id(rec["id"], writer_name, prompt, d, cand, variant)
        if texts is not None and tid in texts:
            prev = texts[tid]
            continue
        if dilution == "one_rewrite":  # 48 cards + 18 fillers, one rewrite
            new = depth0_text(rec) + "\n" + "\n".join(rec["extra_fillers"][:18])
        elif dilution == "no_new_cards":
            new = depth0_text(rec) if d == 1 else None
        elif prompt == "FORM":
            new = None
        else:
            new = depth0_text(rec) if d == 1 else "\n".join(rec["extra_fillers"][6 * (d - 2):6 * (d - 1)])
        if prompt == "FORM":
            maxtok = int(round(1.5 * rec["card_tokens"]))
            B = 10 ** 6
            src = depth0_text(rec) if d == 1 else prev
            text, info = await write_once(pool, wkey, rec, "FORM", d, cand, src, None, sheet, variant, B=B, maxtok=maxtok)
        else:
            text, info = await write_once(pool, wkey, rec, prompt, d, cand, prev, new, sheet, variant)
        prev = text
        if d in depths or True:
            out.append(dict(text_id=tid, record=rec["id"], domain=rec["domain"], writer=writer_name, prompt=prompt,
                            variant=variant, depth=d, cand=cand, text=text, tokens=ntok(text), **info))
        if texts is not None:
            texts[tid] = text
        if dilution == "one_rewrite":
            break
    return out


def load_texts(path=TEXTS):
    t = {}
    if os.path.exists(path):
        for l in open(path):
            r = json.loads(l)
            t[r["text_id"]] = r["text"]
    return t


# ---------------------------------------------------------------- probes
STRICT = "Answer only from the memory text. The background is not part of the memory. "


def status_prompt(sheet, text, label, opts, ow=False, strict=True, reader_sheet=True, para=False):
    head = (f"Background: {sheet}\n" if reader_sheet and sheet is not None else "") + f"Memory: {text}\n"
    qq = f"According to the memory, what is noted about {label}?" if para else f"What does the memory record about {label}?"
    q = (STRICT if strict else "") + qq + " Answer with exactly one of: " + \
        f"(A) {opts[0]}, (B) {opts[1]}, (C) {opts[2]}."
    if ow:
        q += " If the item is not mentioned and lies outside any stated coverage, answer 'not recorded'."
    return head + q


async def status_probe(pool, rkey, sheet, text, attr, seed_parts, ow=False, strict=True, reader_sheet=True, para=False):
    opts = [attr["default_value"], attr["other_value"], "not recorded"]
    rng = random.Random(stable_seed(*seed_parts))
    order = [0, 1, 2]
    rng.shuffle(order)
    shown = [opts[i] for i in order]
    msg = status_prompt(sheet, text, attr["label"], shown, ow, strict, reader_sheet, para)
    r = await pool.chat(rkey, [dict(role="user", content=msg)], max_tokens=1, temperature=0.0, choice=["A", "B", "C"])
    letter = r["text"].strip()[:1]
    idx = "ABC".index(letter) if letter in "ABC" and letter else None
    ans = ["default", "other", "not recorded"][order[idx]] if idx is not None else "invalid"
    return ans, "".join("DON"[i] for i in order)


def decision_prompt(sheet, text, rule, reader_sheet=True):
    head = (f"Background: {sheet}\n" if reader_sheet else "") + f"Memory: {text}\n"
    return head + "Answer only from the memory text. The background is not part of the memory.\n" + \
        f"Rule: {rule['text']}\n{rule['question']}"


def classify_decision(s):
    s = s.strip().lower().lstrip("*#\"' ")
    if s.startswith("yes"):
        return "yes"
    if s.startswith("no") and not s.startswith("not ") and not s.startswith("none"):
        return "no"
    return "asks"
