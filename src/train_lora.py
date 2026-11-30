"""LoRA on Qwen2.5-3B-Instruct (section 13).
python src/train_lora.py --data runs/sel/train_E.jsonl --out adapters/E
Each data line: {"messages": [system, user], "target": "..."}. Loss on target tokens only.
"""
import argparse, json, math, os, random, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model

BASE = "Qwen/Qwen2.5-3B-Instruct"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data"); ap.add_argument("--out")
    ap.add_argument("--epochs", type=int, default=4); ap.add_argument("--eff_batch", type=int, default=16)
    ap.add_argument("--micro", type=int, default=4); ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--max_len", type=int, default=4096)
    a = ap.parse_args()
    torch.manual_seed(0); random.seed(0)
    tok = AutoTokenizer.from_pretrained(BASE)
    rows = [json.loads(l) for l in open(a.data)]
    exs, ntrunc = [], 0
    for r in rows:
        prompt = tok.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True)
        p_ids = tok(prompt, add_special_tokens=False)["input_ids"]
        t_ids = tok(r["target"] + tok.eos_token, add_special_tokens=False)["input_ids"]
        ids = p_ids + t_ids
        if len(ids) > a.max_len:
            ntrunc += 1
            ids = ids[:a.max_len]
        labels = [-100] * len(p_ids) + t_ids
        exs.append((ids, labels[:len(ids)]))
    print(f"examples {len(exs)}, truncated {ntrunc}, max len {max(len(e[0]) for e in exs)}", flush=True)
    model = AutoModelForCausalLM.from_pretrained(BASE, dtype=torch.bfloat16).cuda()
    model.gradient_checkpointing_enable()
    model.enable_input_require_grads()
    cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
                     task_type="CAUSAL_LM")
    model = get_peft_model(model, cfg)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr, weight_decay=0.0)
    accum = a.eff_batch // a.micro
    steps_per_epoch = math.ceil(len(exs) / a.eff_batch)
    total = steps_per_epoch * a.epochs
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / 5) * max(0.0, 1 - s / total))
    print(f"steps {total}", flush=True)
    model.train()
    step = 0
    losses = []
    t0 = time.time()
    for ep in range(a.epochs):
        order = list(range(len(exs)))
        random.Random(ep).shuffle(order)
        for b0 in range(0, len(order), a.eff_batch):
            batch = order[b0:b0 + a.eff_batch]
            ntoks = sum(sum(1 for l in exs[i][1] if l != -100) for i in batch)
            tot = 0.0
            for m0 in range(0, len(batch), a.micro):
                mb = [exs[i] for i in batch[m0:m0 + a.micro]]
                L = max(len(e[0]) for e in mb)
                ids = torch.full((len(mb), L), tok.pad_token_id); lab = torch.full((len(mb), L), -100)
                att = torch.zeros((len(mb), L), dtype=torch.long)
                for j, (x, y) in enumerate(mb):
                    ids[j, :len(x)] = torch.tensor(x); lab[j, :len(y)] = torch.tensor(y); att[j, :len(x)] = 1
                out = model(input_ids=ids.cuda(), attention_mask=att.cuda())
                logits = out.logits[:, :-1].float()
                tgt = lab[:, 1:].cuda()
                loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.size(-1)), tgt.reshape(-1),
                                                         ignore_index=-100, reduction="sum") / ntoks
                loss.backward()
                tot += loss.item()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step(); sched.step(); opt.zero_grad()
            step += 1
            losses.append(tot)
            if step % 10 == 0 or step == 1:
                print(f"ep {ep} step {step}/{total} loss {tot:.4f} {time.time()-t0:.0f}s", flush=True)
    model.save_pretrained(a.out)
    json.dump(dict(losses=losses, steps=step, truncated=ntrunc, n=len(exs)), open(os.path.join(a.out, "train_log.json"), "w"))
    print("saved", a.out, "final loss", sum(losses[-10:]) / 10, flush=True)


if __name__ == "__main__":
    main()
