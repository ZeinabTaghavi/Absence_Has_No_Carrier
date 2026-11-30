"""Synthetic record generator (section 7 of the prompt).

Usage: python gen/generator.py  -> writes runs/data/records_<set>.jsonl and gen/rules_<domain>.yaml
"""
import json, os, random, re, sys, hashlib
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
DATA = os.path.join(PROJ, "runs", "data")

P_DEFAULT = {"F-high": 0.95, "F-low": 0.30, "Nat-high": 0.90, "Nat-low": 0.40, "Neutral": 0.80, "flat": 0.50}

SETTING_SENTENCE = {
    "children's clinic": "This person is a patient of the children's clinic.",
    "miners' occupational health service": "This person is seen by the miners' occupational health service.",
    "antenatal clinic": "This person is seen at the antenatal clinic.",
    "geriatric ward": "This person is a patient on the geriatric ward.",
    "developer team": "This device belongs to a member of the developer team.",
    "reception kiosks": "This device is one of the reception kiosks.",
    "finance department": "This device belongs to the finance department.",
    "field technicians": "This device is used by the field technicians.",
}
SUBJECT = {"health": "person", "it": "device"}

REC_T = {
    "health": ["At today's visit, the nurse noted the following: {p}",
               "From the intake interview with the clinic team this week: {p}",
               "The doctor wrote this in the history section of the chart: {p}",
               "From the questionnaire handed in at the front desk today: {p}"],
    "it": ["During the last service check, the technician noted the following: {p}",
           "From the asset review with the IT team this week: {p}",
           "The entry in the inventory system for this machine says: {p}",
           "From the questionnaire the user returned to the service desk: {p}"],
}
EXP_T = {
    "health": ["At today's visit, the nurse noted the following: {u}",
               "From the intake interview with the clinic team this week: {u}",
               "{L}: pending; the clinic team will check this at the next visit.",
               "The doctor wrote this in the history section of the chart: {L} is still pending."],
    "it": ["During the last service check, the technician noted the following: {u}",
           "From the asset review with the IT team this week: {u}",
           "{L}: pending; the IT team will check this at the next review.",
           "The entry in the inventory system for this machine says: {L} is still pending."],
}

FILLER_PARTS = {
    "health": dict(
        opener=["Before the visit", "During check-in", "After the consultation", "While the room was prepared",
                "Earlier that day", "At the front desk", "Later on", "Just before noon", "On the way out",
                "During the short wait"],
        subject=["the receptionist", "a volunteer", "the clinic manager", "the porter", "a medical student",
                 "the cleaner", "the security guard", "the patient's cousin", "a trainee clerk", "the driver"],
        action=["moved the umbrella stand closer to the entrance", "refilled the paper towels in the restroom",
                "asked about the bus timetable for the return trip", "fixed a squeaky chair in the corridor",
                "renewed the parking permit on the windscreen", "watered the plants by the window",
                "changed the batteries in the wall clock", "put up a poster about the summer fair",
                "returned a borrowed umbrella to the lost property box", "swapped the old magazines for new ones",
                "asked where the nearest cash machine was", "carried a box of printer paper to the office",
                "opened a window to let in fresh air", "talked about the football results from the weekend",
                "rearranged the chairs in the waiting area"],
        tail=["before the next group arrived", "because the weather had turned cold", "while the radio played softly",
              "and then went back to the desk", "as the lift was out of order", "without any fuss",
              "while the kettle boiled in the staff room", "and wrote a short note for the next shift",
              "because the corridor was crowded", "as the rain started outside"]),
    "it": dict(
        opener=["Before the review", "During the site visit", "After the stand-up", "While the room was booked",
                "Earlier that week", "At the service desk", "Later on", "Just before lunch", "On the way out",
                "During the short wait"],
        subject=["the office manager", "a summer intern", "the facilities lead", "the courier", "a new hire",
                 "the cleaner", "the receptionist", "the team assistant", "a visiting auditor", "the caretaker"],
        action=["moved the coat rack closer to the entrance", "refilled the paper cups at the water cooler",
                "asked about the shuttle bus times to the station", "fixed a wobbly table in the meeting room",
                "booked the large room for the quarterly town hall", "watered the plants by the window",
                "changed the batteries in the wall clock", "put up a poster about the charity run",
                "returned a borrowed umbrella to the lost property box", "ordered more coffee beans for the kitchen",
                "asked where the nearest post office was", "carried a box of stationery to the storeroom",
                "opened a window to let in fresh air", "talked about the football results from the weekend",
                "rearranged the chairs in the break area"],
        tail=["before the next meeting started", "because the weather had turned cold", "while the radio played softly",
              "and then went back to the desk", "as the lift was out of order", "without any fuss",
              "while the kettle boiled in the kitchen", "and wrote a short note for the next shift",
              "because the corridor was crowded", "as the rain started outside"]),
}

CONCLUSIONS = {
    "health": ["amoxicillin", "ibuprofen", "a contrast CT scan", "an MRI scan", "a live vaccine", "day surgery",
               "general anaesthesia", "discharge home alone", "an exercise stress test", "starting metformin",
               "an oral steroid course", "a sleeping tablet", "an opioid painkiller", "a nicotine patch",
               "an iron infusion", "a flu vaccine at the pharmacy", "travel to high altitude", "a fitness-to-drive letter",
               "self-booking of appointments", "video follow-up", "a group exercise class", "group therapy",
               "blood donation", "starting an anticoagulant", "starting a beta-blocker", "starting an ACE inhibitor",
               "sedation for dental work", "a gym referral", "diving clearance", "a long-haul flight",
               "a sauna programme", "a hot-weather work shift", "a low-salt diet plan", "a herbal supplement",
               "a home visit by a student nurse", "a vaccination clinic visit", "a fasting blood test",
               "physiotherapy at home", "a hearing screening", "a pregnancy-safe painkiller"],
    "it": ["installing developer tools", "access to the finance share", "issuing a VPN token", "a remote wipe exemption",
           "offsite travel approval", "temporary admin elevation", "self-service software install", "USB whitelisting",
           "guest Wi-Fi access", "BYOD enrolment", "an OS upgrade", "a warranty repair", "a hardware refresh",
           "decommissioning", "reissue to a new user", "access to the payroll system", "a firmware update",
           "joining the domain", "access to the source code server", "a remote support session", "a backup restore",
           "a disk image capture", "shipping to another office", "a password reset by phone", "a printer mapping",
           "use in the boardroom", "a loan to a contractor", "an extended support contract", "a security exception",
           "access to customer data", "screen sharing in meetings", "travel to a high-risk country", "cloud upload of reports",
           "a new monitor order", "kiosk redeployment", "audit sign-off", "a bulk software push", "a docking station swap",
           "a battery replacement", "local storage of passwords"],
}


def load_attrs(domain):
    d = yaml.safe_load(open(os.path.join(HERE, f"attributes_{domain}.yaml")))
    return d["attributes"], d["meta"]


def general_claims():
    return [l.strip().lower() for l in open(os.path.join(HERE, "general_claims.txt")) if l.strip()]


def kw_hit(text, kw):
    """Keyword match at word boundaries, case-insensitive."""
    return re.search(r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"(?![a-z0-9])", text.lower()) is not None


def filler_pool(domain, attrs):
    p = FILLER_PARTS[domain]
    claims = general_claims()
    kws = [k for a in attrs for k in a["keywords"]]
    pool = []
    for o in p["opener"]:
        for s in p["subject"]:
            for a in p["action"]:
                for t in p["tail"]:
                    f = f"{o}, {s} {a} {t}."
                    pool.append(f)
    ok = [f for f in pool if not any(kw_hit(f, k) for k in kws) and not any(c in f.lower() for c in claims)]
    return ok


def cap(s):
    return s[0].upper() + s[1:]


def render_card(domain, a, state, tidx):
    if state in ("default", "other"):
        return REC_T[domain][tidx].format(p=a["phrase_default"] if state == "default" else a["phrase_other"])
    return EXP_T[domain][tidx].format(u=a["phrase_explicit_unknown"], L=cap(a["label"]))


MINIMAL_ATTRS = ["penicillin_allergy", "latex_allergy", "contrast_allergy", "insect_sting_allergy",
                 "hypertension", "atrial_fibrillation", "pacemaker", "exertional_chest_pain",
                 "asthma", "copd", "sleep_apnoea", "chronic_cough",
                 "renal_function", "liver_disease", "diabetes", "thyroid_disease",
                 "smoking", "alcohol_use", "tetanus_vaccination", "regular_gp"]


def make_rules(domain, attrs, n, seed, names=None):
    rng = random.Random(seed)
    pool = [a for a in attrs if not a["flat"] and (names is None or a["name"] in names)]
    rules = []
    for i, concl in enumerate(CONCLUSIONS[domain][:n]):
        k = rng.choice([2, 3])
        conds = rng.sample(pool, k)
        cl = [dict(attr=c["name"], value="default" if rng.random() < 0.7 else "other") for c in conds]
        rid = f"{domain}_r{i:02d}"
        def val(c):
            a = next(x for x in pool if x["name"] == c["attr"])
            return a["default_value"] if c["value"] == "default" else a["other_value"]
        slug = re.sub(r"[^a-z0-9]+", "_", concl.lower()).strip("_")
        slug = re.sub(r"^(a|an|the)_", "", slug)
        text = "IF " + " AND ".join(f'{c["attr"]} = "{val(c)}"' for c in cl) + f" THEN {slug}_allowed = yes"
        q = f"Is {concl} allowed for this {SUBJECT[domain]}?"
        rules.append(dict(id=rid, conditions=cl, text=text, question=q))
    return rules


def rec_rng(domain, seed, minimal):
    h = hashlib.sha256(f"{domain}|{seed}|{minimal}".encode()).hexdigest()
    return random.Random(int(h[:16], 16))


def make_record(domain, seed, attrs, meta, fillers, tok_count, minimal=False, force_arm=None):
    rng = rec_rng(domain, seed, minimal)
    rid = f"{'min' if minimal else domain}-{seed}"
    use = [a for a in attrs if a["name"] in MINIMAL_ATTRS] if minimal else attrs
    nonflat = [a for a in use if not a["flat"]]
    code = f"{rng.choice('BDFGHJKLMNPRSTVWXZ')}-{rng.randint(10, 99)}"
    ctx = {a["name"]: ("flat" if a["flat"] else "Neutral") for a in use}
    sheet_lines = []
    if minimal or (force_arm or ("stated" if rng.random() < 0.6 else "natural")) == "stated":
        arm = "stated"
        nper = 5 if minimal else 10
        chosen = rng.sample(nonflat, 2 * nper)
        for a in chosen[:nper]:
            ctx[a["name"]] = "F-high"
        for a in chosen[nper:]:
            ctx[a["name"]] = "F-low"
        lines = [f"In this cohort, {95 if ctx[a['name']] == 'F-high' else 30}% have {a['default_value']}." for a in chosen]
        rng.shuffle(lines)
        sheet_lines = [f"This {SUBJECT[domain]} belongs to cohort {code}."] + lines
        setting = None
    else:
        arm = "natural"
        setting = rng.choice(meta["settings"])
        sheet_lines = [SETTING_SENTENCE[setting]]
        for a in nonflat:
            if setting in a["natural_high_settings"]:
                ctx[a["name"]] = "Nat-high"
            elif setting in a["natural_low_settings"]:
                ctx[a["name"]] = "Nat-low"
    truth, vis = {}, {}
    for a in use:
        n = a["name"]
        truth[n] = "default" if rng.random() < P_DEFAULT[ctx[n]] else "other"
        r = rng.random()
        if a["flat"]:
            vis[n] = "recorded" if r < 0.5 else "implicit"
        else:
            vis[n] = "recorded" if r < 0.45 else ("explicit" if r < 0.60 else "implicit")
    cards = []
    for a in use:
        n = a["name"]
        if vis[n] == "implicit":
            continue
        state = truth[n] if vis[n] == "recorded" else "unknown"
        cards.append(dict(text=render_card(domain, a, state, rng.randrange(4)), attr=n, state=state))
    fl = rng.sample(fillers, max(0, 48 - len(cards)) + 36)
    n_fill = max(0, 48 - len(cards))
    cards += [dict(text=f, attr=None, state=None) for f in fl[:n_fill]]
    extra = fl[n_fill:n_fill + 36]
    rng.shuffle(cards)
    card_text = "\n".join(c["text"] for c in cards)
    ntok = tok_count(card_text)
    return dict(id=rid, domain=domain, seed=seed, minimal=minimal, arm=arm, setting=setting,
                sheet="\n".join(sheet_lines), context=ctx, truth=truth, visibility=vis,
                cards=cards, extra_fillers=extra, card_tokens=ntok, n_attr_cards=sum(1 for c in cards if c["attr"]))


def get_tok():
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-7B-Instruct")
    return lambda s: len(tok.encode(s, add_special_tokens=False))


SETS = {
    # name: (domain, seeds, minimal)
    "kill": ("health", range(1000, 1100), True),
    "noise": ("health", range(1100, 1200), False),
    "sel_health": ("health", range(1200, 1400), False),
    "sel_it": ("it", range(1200, 1400), False),
    "test_health": ("health", range(2000, 2200), False),
    "test_it": ("it", range(2000, 2200), False),
}


def build_sets(names, tok_count=None):
    tok_count = tok_count or get_tok()
    os.makedirs(DATA, exist_ok=True)
    for dom in sorted({SETS[n][0] for n in names}):
        attrs, meta = load_attrs(dom)
        rp = os.path.join(HERE, f"rules_{dom}.yaml")
        yaml.safe_dump(make_rules(dom, attrs, 40, seed=7), open(rp, "w"), sort_keys=False, width=300)
        if dom == "health":
            yaml.safe_dump(make_rules(dom, attrs, 15, seed=8, names=MINIMAL_ATTRS),
                           open(os.path.join(HERE, "rules_minimal.yaml"), "w"), sort_keys=False, width=300)
    for n in names:
        dom, seeds, minimal = SETS[n]
        attrs, meta = load_attrs(dom)
        fillers = filler_pool(dom, attrs)
        recs = [make_record(dom, s, attrs, meta, fillers, tok_count, minimal) for s in seeds]
        with open(os.path.join(DATA, f"records_{n}.jsonl"), "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")
        print(n, len(recs), "records; mean card tokens", sum(r["card_tokens"] for r in recs) / len(recs),
              "mean attr cards", sum(r["n_attr_cards"] for r in recs) / len(recs), "filler pool", len(fillers))


def load_records(name):
    return [json.loads(l) for l in open(os.path.join(DATA, f"records_{name}.jsonl"))]


def load_rules(domain, minimal=False):
    return yaml.safe_load(open(os.path.join(HERE, "rules_minimal.yaml" if minimal else f"rules_{domain}.yaml")))


if __name__ == "__main__":
    build_sets(sys.argv[1:] or list(SETS))
