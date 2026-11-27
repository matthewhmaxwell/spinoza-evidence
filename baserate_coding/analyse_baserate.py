#!/usr/bin/env python3
"""Base-rate analysis: Spinoza's letters (census) against his correspondents', same blind coding.

Reads codes_C1_chunk*.jsonl, codes_C2_chunk*.jsonl (and codes_C3_disagree.jsonl if present),
the key, and writes RESULTS_baserate.md plus disagreements.csv (passages needing a third coder).
"""
import json, glob, csv, os, collections, math

HERE = os.path.dirname(os.path.abspath(__file__))
key = json.load(open(os.path.join(HERE, "_key_baserate_DO_NOT_OPEN.json")))


def load(coder):
    out = {}
    for f in sorted(glob.glob(os.path.join(HERE, f"codes_{coder}_chunk*.jsonl"))) + \
             sorted(glob.glob(os.path.join(HERE, f"codes_{coder}_disagree.jsonl"))):
        for line in open(f):
            line = line.strip()
            if line:
                d = json.loads(line)
                out[d["code"]] = d
    return out


c1, c2, c3 = load("C1"), load("C2"), load("C3")
codes = sorted(set(c1) & set(c2))
missing = sorted(set(key) - set(codes))


def bel(d):
    return d.get("act") == "belittle"


def marked(d):
    return bel(d) and d.get("strength") == "marked"


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = collections.Counter(a), collections.Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


# agreement on belittle yes/no and on act
k_bel = kappa([bel(c1[c]) for c in codes], [bel(c2[c]) for c in codes])
k_act = kappa([c1[c]["act"] for c in codes], [c2[c]["act"] for c in codes])

# disagreements on belittle -> third coder
dis = [c for c in codes if bel(c1[c]) != bel(c2[c])]
with open(os.path.join(HERE, "disagreements.csv"), "w") as f:
    w = csv.writer(f)
    w.writerow(["code", "quote"])
    rows = {r["code"]: r["quote"] for r in csv.DictReader(open(os.path.join(HERE, "lines_masked_baserate.csv")))}
    for c in dis:
        w.writerow([c, rows[c]])


def final_bel(c):
    if bel(c1[c]) == bel(c2[c]):
        return bel(c1[c])
    if c in c3:
        return bel(c3[c])
    return None  # unresolved


def final_marked(c):
    votes = [marked(c1[c]), marked(c2[c])] + ([marked(c3[c])] if c in c3 else [])
    return sum(votes) >= 2


def final_target(c):
    ts = [d.get("target") for d in (c1[c], c2[c], c3.get(c)) if d and bel(d)]
    return collections.Counter(ts).most_common(1)[0][0] if ts else None


def group_of(c):
    k = key[c]
    return "Spinoza" if "spinoza" in str(k.get("author", "")).lower() else k.get("author", "?")


def ci(x, n):
    if n == 0:
        return (0, 0)
    p = x / n
    z = 1.96
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (100 * (c - h), 100 * (c + h))


def summarise(sel):
    sel = [c for c in sel if final_bel(c) is not None]
    n = len(sel)
    b = sum(final_bel(c) for c in sel)
    m = sum(final_marked(c) for c in sel)
    addr = sum(1 for c in sel if final_bel(c) and final_target(c) == "addressee")
    return n, b, m, addr


lines = ["# Base-rate coding: results", "",
         f"Passages coded by both coders: {len(codes)} of {len(key)} (missing: {len(missing)}).",
         f"Agreement (Cohen's kappa): belittle yes/no {k_bel:.2f}; act (all categories) {k_act:.2f}.",
         f"Disagreements on belittle: {len(dis)}; resolved by a third coder: {sum(1 for c in dis if c in c3)}.", "",
         "Coders were runs of one AI model (Claude Opus 5.5), blind to author and recipient; names, places and dates masked. "
         "The original 362-passage coding was done by a different model run in an earlier session, with names unmasked, so the two runs are compared only within this run (Spinoza's census vs his correspondents, and Spinoza's original 362 recoded here vs the rest of his letters).", "",
         "| Group | Passages | Belittle | % (95% CI) | Marked contempt | % | Aimed at addressee |",
         "|---|---|---|---|---|---|---|"]


def row(label, sel):
    n, b, m, a = summarise(sel)
    lo, hi = ci(b, n)
    lines.append(f"| {label} | {n} | {b} | {100*b/n:.1f} ({lo:.1f}–{hi:.1f}) | {m} | {100*m/n:.1f} | {a} |" if n else f"| {label} | 0 | | | | | |")


spin = [c for c in codes if group_of(c) == "Spinoza"]
others = [c for c in codes if group_of(c) != "Spinoza"]
row("Spinoza, all his letters (census)", spin)
row("Spinoza, the original 362 (recoded here)", [c for c in spin if key[c].get("in_existing_362")])
row("Spinoza, passages not in the 362", [c for c in spin if not key[c].get("in_existing_362")])
row("All correspondents", others)
row("Correspondents, ledger-selected passages", [c for c in others if key[c].get("ledger_id")])
for a, _ in collections.Counter(group_of(c) for c in others).most_common():
    row(f"  {a}", [c for c in others if group_of(c) == a])

# Spinoza by recipient
lines += ["", "## Spinoza's letters by recipient", "", "| Recipient | Passages | Belittle | % | Marked | Aimed at addressee |", "|---|---|---|---|---|---|"]
for r, _ in collections.Counter(key[c].get("recipient", "?") for c in spin).most_common():
    sel = [c for c in spin if key[c].get("recipient") == r]
    n, b, m, a = summarise(sel)
    if n:
        lines.append(f"| {r} | {n} | {b} | {100*b/n:.1f} | {m} | {a} |")

open(os.path.join(HERE, "RESULTS_baserate.md"), "w").write("\n".join(lines) + "\n")
print("\n".join(lines))
