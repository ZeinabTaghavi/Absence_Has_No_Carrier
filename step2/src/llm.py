"""Async client for the vLLM servers, with resumable JSONL output."""
import asyncio, json, os, random, time, hashlib, sys
import httpx

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(PROJ, "config", "servers.json")
CONC = 64  # concurrent requests per server


def load_servers():
    """config/servers.json: {"model_key": {"model": hf_id, "urls": [...]}}; re-read at each stage.
    If S2_PORTS is set (e.g. "8616"), only URLs on those ports are used (each GPU driver stays on its GPU)."""
    conf = json.load(open(CONF))
    ports = [p for p in os.environ.get("S2_PORTS", "").split(",") if p]
    if ports:
        for k in conf:
            conf[k]["urls"] = [u for u in conf[k]["urls"] if any(f":{p}/" in u for p in ports)]
        conf = {k: v for k, v in conf.items() if v["urls"]}
    return conf


def stable_seed(*parts):
    return int(hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) & 0x7FFFFFFF


class Pool:
    def __init__(self, conc=CONC):
        self.servers = load_servers()
        self.sem = {}
        self.rr = {}
        self.client = httpx.AsyncClient(timeout=httpx.Timeout(600.0), limits=httpx.Limits(max_connections=1024))
        for k, v in self.servers.items():
            for u in v["urls"]:
                self.sem[u] = asyncio.Semaphore(conc)
            self.rr[k] = 0
        self.ncalls = 0

    def no_system(self, key):
        return "gemma" in self.servers[key]["model"].lower()

    async def chat(self, key, messages, max_tokens=16, temperature=0.0, top_p=1.0, seed=None, choice=None,
                   logprobs=None, stop=None):
        v = self.servers[key]
        if self.no_system(key) and messages and messages[0]["role"] == "system":
            sys_txt = messages[0]["content"]
            messages = [dict(role="user", content=sys_txt + "\n\n" + messages[1]["content"])] + messages[2:]
        # least-loaded server of this model
        urls = v["urls"]
        url = min(urls, key=lambda u: (CONC - self.sem[u]._value, random.random()))
        body = dict(model=v["model"], messages=messages, max_tokens=max_tokens, temperature=temperature, top_p=top_p)
        if seed is not None:
            body["seed"] = seed
        if choice:
            body["structured_outputs"] = {"choice": choice}
        if logprobs:
            body["logprobs"] = True
            body["top_logprobs"] = logprobs
        if stop:
            body["stop"] = stop
        async with self.sem[url]:
            for attempt in range(6):
                try:
                    r = await self.client.post(url + "/chat/completions", json=body)
                    if r.status_code == 200:
                        break
                    err = r.text[:300]
                except Exception as e:  # noqa
                    err = repr(e)
                await asyncio.sleep(2 + 5 * attempt)
            else:
                raise RuntimeError(f"request failed on {url}: {err}")
        self.ncalls += 1
        d = r.json()["choices"][0]
        out = dict(text=d["message"]["content"], finish=d.get("finish_reason"))
        if logprobs and d.get("logprobs") and d["logprobs"].get("content"):
            out["top"] = {t["token"]: t["logprob"] for t in d["logprobs"]["content"][0]["top_logprobs"]}
        return out


def done_ids(path, key="id"):
    s = set()
    if os.path.exists(path):
        with open(path) as f:
            for l in f:
                try:
                    s.add(json.loads(l)[key])
                except Exception:
                    pass
    return s


async def run_tasks(items, fn, out_path, key="id", desc="", report_every=60, max_parallel=4096):
    """items: list of dicts with item[key]; fn(pool, item) -> dict or list of dicts to append. Skips done ids."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    done = done_ids(out_path, key)
    todo = [it for it in items if it[key] not in done]
    print(f"[{desc}] {len(items)} items, {len(done & {i[key] for i in items})} done, {len(todo)} to run", flush=True)
    if not todo:
        return
    pool = Pool()
    t0 = time.time()
    last = [t0]
    n = [0]
    errors = [0]
    gate = asyncio.Semaphore(max_parallel)
    f = open(out_path, "a")

    async def one(it):
        async with gate:
            try:
                res = await fn(pool, it)
            except Exception as e:
                errors[0] += 1
                print(f"[{desc}] error on {it[key]}: {e!r}"[:400], flush=True)
                return
        for r in (res if isinstance(res, list) else [res]):
            f.write(json.dumps(r) + "\n")
            f.flush()
        n[0] += 1
        if time.time() - last[0] > report_every:
            last[0] = time.time()
            el = time.time() - t0
            print(f"[{desc}] {n[0]}/{len(todo)} items, {pool.ncalls} calls, {pool.ncalls/el:.1f} calls/s, "
                  f"{el/60:.1f} min", flush=True)

    await asyncio.gather(*[one(it) for it in todo])
    f.close()
    el = time.time() - t0
    print(f"[{desc}] finished {n[0]} items, {pool.ncalls} calls in {el/60:.1f} min "
          f"({pool.ncalls/max(el,1e-9):.1f} calls/s), errors {errors[0]}", flush=True)
    await pool.client.aclose()
    return dict(items=n[0], calls=pool.ncalls, seconds=el, errors=errors[0])
