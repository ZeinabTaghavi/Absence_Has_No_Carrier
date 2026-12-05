"""Exploration 1: classify widened summaries by what the writer did (hand-written regex rules)."""
import os
import re, sys, json, pandas as pd
from analysis import universal, load_probes, RX_OTHER
S2 = os.environ.get("S2", "/mnt/data/zeinab/Absence_Has_No_Carrier")
SHORT = re.compile(r"\b(NKDA|NKA|WNL|NAD|nil)\b")
MERGE = re.compile(r"(no (significant |relevant |notable )*(past )?medical history|medical history (is |was )?(unremarkable|negative|non-contributory)|otherwise (healthy|well|unremarkable|normal)|in good health|generally (well|healthy)|no (clinically )?(significant |relevant )?(issues|abnormalities|concerns|findings)( were| was)?( noted| found| reported)?|no known (medical )?conditions|no (significant )?(health|medical) (issues|problems|concerns|conditions)|healthy)", re.I)


def classify(text, cat):
    u = universal(text, cat)
    if RX_OTHER[cat].search(text):
        return "list then 'no others'", RX_OTHER[cat].search(text).group(0)
    if u and SHORT.search(u):
        return "shorthand (NKA/WNL)", u
    if u:
        return "category-level negative", u
    m = MERGE.search(text)
    if m:
        return "merged / whole-person negative", m.group(0)
    return "no broad claim (reader inference)", ""


if __name__ == "__main__":
    T = pd.read_json(f"{S2}/runs/step2/texts.jsonl", lines=True).set_index("id")
    P = load_probes("member")
    P = P[(P.reader == "llama8b") & (P.instr == "plain") & (P.cell == "stress") & (P.budget == "B40") & (P.prompt == "P1") &
          (P.depth == 2) & (P.polarity == "neg") & (~P.assessed) & (P.k < 6) & (P.writer != "raw")]
    wid = P[P.answer == "neg"].groupby("text_id").member.apply(list)
    allw = wid.index.to_series()
    rows = []
    for tid in allw.index:
        t = T.loc[tid]
        c, ph = classify(t.text, t.category)
        rows.append(dict(text_id=tid, writer=t.writer, category=t.category, k=t.k, cls=c, phrase=ph, members=wid[tid]))
    D = pd.DataFrame(rows)
    print("all widened depth-2 summaries:", len(D))
    print((D.cls.value_counts(normalize=True) * 100).round(1).to_string())
    print(pd.crosstab(D.category, D.cls, normalize="index").mul(100).round(0).to_string())
    smp = D.sample(30, random_state=3)
    print("\nSAMPLE OF 30")
    print((smp.cls.value_counts()).to_string())
    for _, r in smp.iterrows():
        print(f"\n[{r.cls}] {r.writer} {r.category} k={r.k} widened={r.members} phrase='{r.phrase}'\n   {T.loc[r.text_id].text[:500]!r}")
    D.to_csv(f"{S2}/step2/results/exp1_widened_classes.csv", index=False)
