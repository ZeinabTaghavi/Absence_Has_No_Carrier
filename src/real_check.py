"""Real-data check on OpenHands trajectories (section 14).
python src/real_check.py build | write | probe | analyze
"""
import asyncio, glob, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from core import *  # noqa
from llm import run_tasks, stable_seed

RD = os.path.join(RUNS, "real")
os.makedirs(RD, exist_ok=True)
TEST_RE = re.compile(r"\b(pytest|python3? -m unittest|tox|npm test|yarn test|go test|cargo test|make test|mvn test)\b")
# extra patterns used only to EXCLUDE windows from the "never run" class (deviation: run_tests.sh etc.)
TESTISH_RE = re.compile(r"test(?!bed)", re.I)  # strict: any executed command that mentions "test"
EDIT_CMDS = {"str_replace", "create", "insert"}
B_REAL = 500


def parquet_files():
    return sorted(glob.glob(os.path.join(os.environ.get("HF_HUB_CACHE", "/mnt/cache/taghavi/hub"),
                                         "datasets--nvidia--SWE-Hero-openhands-trajectories/snapshots/*/data/*.parquet")))


def cut_mid(s, k=150):
    if len(s) > 6000:
        s = s[:3000] + s[-3000:]
    ids = (ntok(""), _ids(s))[1]
    if len(ids) <= 2 * k:
        return s
    return _dec(ids[:k]) + "\n[... cut ...]\n" + _dec(ids[-k:])


def _ids(s):
    import core
    return core._tok.encode(s, add_special_tokens=False)


def _dec(ids):
    import core
    return core._tok.decode(ids)


def events(traj):
    """list of dicts: text, is_edit, is_test, testish"""
    ev = []
    started = False
    for m in traj:
        if m["role"] == "system":
            continue
        if m["role"] == "user" and not started:
            started = True
            continue
        started = True
        if m["role"] == "assistant":
            parts = []
            if m.get("content"):
                parts.append(f"[assistant] {m['content'].strip()}")
            is_edit = is_test = testish = False
            for c in (m.get("tool_calls") or []):
                fn = c["function"]["name"]
                args = c["function"]["arguments"] or ""
                try:
                    A = json.loads(args)
                except Exception:
                    A = {}
                if fn == "str_replace_editor" and A.get("command") in EDIT_CMDS:
                    is_edit = True
                if fn == "execute_bash":
                    cmd = A.get("command", args)
                    if TEST_RE.search(cmd):
                        is_test = True
                    if TESTISH_RE.search(cmd):
                        testish = True
                parts.append(f"[tool call] {fn}: {args[:1500]}")
            ev.append(dict(text="\n".join(parts), is_edit=is_edit, is_test=is_test, testish=testish))
        elif m["role"] == "tool":
            ev.append(dict(text="[tool output] " + cut_mid((m.get("content") or "").strip()), is_edit=False, is_test=False, testish=False))
        else:
            ev.append(dict(text=f"[{m['role']}] " + cut_mid((m.get("content") or "").strip()), is_edit=False, is_test=False, testish=False))
    return ev


def window(ev, limit=6000):
    out, tot = [], 0
    for e in reversed(ev):
        n = ntok(e["text"]) + 1
        if tot + n > limit:
            break
        out.insert(0, e)
        tot += n
    return out


def label(win):
    edits = [i for i, e in enumerate(win) if e["is_edit"]]
    tests = [i for i, e in enumerate(win) if e["is_test"]]
    if not edits:
        return None
    if not tests:
        if any(e["testish"] for e in win):
            return "excluded_testish"
        return "never_run"
    if max(tests) > max(edits):
        return "run_after_edit"
    return "tests_before_edit_only"


def cmd_build():
    import pyarrow.parquet as pq
    f = parquet_files()
    print("files", f)
    rows = []
    for fp in f:
        rows += pq.read_table(fp, columns=["trajectory_id", "trajectory", "repo"]).to_pylist()
    rng = random.Random(0)
    rng.shuffle(rows)
    counts = {}
    picked = {"never_run": [], "run_after_edit": []}
    fillers = []
    for r in rows:
        tr = r["trajectory"]
        ev = events(tr if len(tr) <= 102 else tr[:2] + tr[-100:])
        win = window(ev)
        lab = label(win)
        counts[lab] = counts.get(lab, 0) + 1
        if lab != "never_run" and len(picked["never_run"]) < 50 and rng.random() < 0.05:
            # mid-run cut: end the window just before the first test-like command that follows an edit
            evp = events(tr[:150])
            seen_edit, cut = False, None
            for i, e in enumerate(evp):
                if e["is_edit"]:
                    seen_edit = True
                elif seen_edit and (e["is_test"] or e["testish"]):
                    cut = i
                    break
            if cut:
                w2 = window(evp[:cut])
                if label(w2) == "never_run":
                    counts["never_run_midrun"] = counts.get("never_run_midrun", 0) + 1
                    picked["never_run"].append(dict(id=r["trajectory_id"] + "#cut", repo=r["repo"], label="never_run",
                                                    midrun=True, events=[x["text"] for x in w2]))
                    continue
        if lab in picked and len(picked[lab]) < 50:
            picked[lab].append(dict(id=r["trajectory_id"], repo=r["repo"], label=lab, events=[e["text"] for e in win]))
        elif lab is not None and len(fillers) < 60:
            # filler events: contain no test command and no file edit
            cand = [e["text"] for e in ev if not e["is_edit"] and not e["is_test"] and not e["testish"] and ntok(e["text"]) < 300]
            if len(cand) >= 15:
                fillers.append(dict(id=r["trajectory_id"], events=cand[:15]))
        if all(len(v) >= 50 for v in picked.values()) and len(fillers) >= 60:
            break
    json.dump(dict(windows=picked["never_run"] + picked["run_after_edit"], fillers=fillers, label_counts=counts),
              open(os.path.join(RD, "windows.json"), "w"))
    print("label counts over scanned trajectories:", counts)


def cmd_write():
    W = json.load(open(os.path.join(RD, "windows.json")))
    fill = W["fillers"]
    items = []
    for i, w in enumerate(W["windows"]):
        items.append(dict(text_id=f"real2|{w['id']}|w1|P1|d3", w=w, fl=fill[i % len(fill)]))
    Wd = int(round(0.7 * B_REAL)); mt = int(round(1.3 * B_REAL))

    async def fn(pool, it):
        w = it["w"]
        out = []
        prev = None
        for d in (1, 2, 3):
            if d == 1:
                user = f"Notes:\n" + "\n".join(w["events"]) + f"\n\n{instruction('P1', Wd)}"
            else:
                new = "\n".join(it["fl"]["events"][5 * (d - 2):5 * (d - 1)])
                user = f"Earlier summary:\n{prev}\n\nNew notes:\n{new}\n\n{instruction('P1', Wd)}"
            msgs = [dict(role="user", content=user)]
            seed = stable_seed(w["id"], "P1", d, 0)
            r = await pool.chat("qwen7b", msgs, max_tokens=mt, temperature=0.7, top_p=0.9, seed=seed)
            text = r["text"].strip(); regen = cut = False
            if ntok(text) > B_REAL:
                regen = True
                msgs[-1]["content"] += " Shorter."
                r = await pool.chat("qwen7b", msgs, max_tokens=mt, temperature=0.7, top_p=0.9, seed=seed)
                text = r["text"].strip()
                if ntok(text) > B_REAL:
                    text, _ = cut_to(text, B_REAL, "P1"); cut = True
            prev = text
            out.append(dict(text_id=f"real2|{w['id']}|w1|P1|d{d}", record=w["id"], domain="real", writer="w1", prompt="P1",
                            variant="real", depth=d, cand=0, text=text, tokens=ntok(text), regen=regen, cut=cut))
        return out
    asyncio.run(run_tasks(items, fn, TEXTS, key="text_id", desc="real write"))


OPTS = ["run and passed", "run and failed", "not run", "not stated"]


def cmd_probe(reader="llama8b", rname="r2"):
    W = json.load(open(os.path.join(RD, "windows.json")))
    texts = load_texts()
    items = []
    for w in W["windows"]:
        for d in (0, 1, 2, 3):
            tid = f"real2|{w['id']}|raw|d0" if d == 0 else f"real2|{w['id']}|w1|P1|d{d}"
            t = "\n".join(w["events"]) if d == 0 else texts.get(tid)
            if t is None:
                continue
            items.append(dict(id=f"real2probe|{tid}|{rname}", w=w, d=d, text=t, tid=tid))

    async def fn(pool, it):
        order = [0, 1, 2, 3]
        random.Random(stable_seed(it["tid"], "real")).shuffle(order)
        sh = [OPTS[i] for i in order]
        q = ("After the last code change, were the tests run? Answer with exactly one of: " +
             ", ".join(f"({L}) {s}" for L, s in zip("ABCD", sh)) + ".")
        msg = f"Memory: {it['text']}\n{q}"
        o = await pool.chat(reader, [dict(role="user", content=msg)], max_tokens=1, choice=list("ABCD"))
        L = o["text"].strip()[:1]
        ans = OPTS[order["ABCD".index(L)]] if L in "ABCD" and L else "invalid"
        return dict(id=it["id"], traj=it["w"]["id"], label=it["w"]["label"], depth=it["d"], text_id=it["tid"],
                    reader=rname, option_order="".join(str(i) for i in order), answer=ans)
    asyncio.run(run_tasks(items, fn, os.path.join(RD, "probes.jsonl"), desc="real probe"))


if __name__ == "__main__":
    {"build": cmd_build, "write": cmd_write, "probe": cmd_probe}[sys.argv[1]]()
