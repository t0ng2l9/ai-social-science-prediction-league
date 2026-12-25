"""Reproducible-division forecaster for AI & Social Science Prediction League.

Offline, stdlib-only, no hosted APIs (Reproducible division rules).
Input : forecaster_questions.csv (official schema, ~53k rows / 300+ trials)
Output: submission.csv with q025,q10,q25,q50,q75,q90,q975,p_abstract,p_paper

Method (v1 baseline, deliberately honest/shrunk):
 1. Classify the question's unit into a scale family (standardized, proportion,
    percentage-points, currency, log-points, count/rate, unknown).
 2. Prior over true effects per family: median slightly >0 for main treatment
    effects (trials are designed around hoped-for effects), centred at 0 for
    interactions / heterogeneity / differences, which are empirically smaller
    and sign-ambiguous. Wide SDs: convolved log score punishes overconfidence.
 3. Widen for subgroup / interaction / long follow-up; shrink median toward 0
    for the same. Quantiles from a Student-t-like (normal approx with fat
    tails via scaled z) distribution, strictly increasing by construction.
This is a calibrated prior baseline to beat the organiser benchmark, NOT a
content model. Next step: condition on PAP text / registry fields and fit
priors on the 3ie training corpus (see README roadmap).
AI disclosure: code written with AI assistance; no competition data was sent
to any hosted model (we have not downloaded the prediction set yet).
"""
import csv, math, re, sys

Z = {0.025:-1.96, 0.10:-1.2816, 0.25:-0.6745, 0.50:0.0, 0.75:0.6745, 0.90:1.2816, 0.975:1.96}
TAIL = 1.25  # fatten outer quantiles vs normal (t-like)

# family: (median_main, sd_main) in the question's own unit
FAMILIES = [
    ("standardized", r"standard deviation|\bsd\b|z-score|standardised|standardized", (0.06, 0.28)),
    ("pct_points",   r"percentage point|percent(age)?\s*point|\bpp\b", (1.2, 6.0)),
    ("proportion",   r"proportion|probability|share \(0|fraction", (0.012, 0.06)),
    ("percent",      r"percent|%", (1.5, 9.0)),
    ("logpoints",    r"log point|log\(|natural log", (0.03, 0.18)),
    ("currency",     r"\busd\b|\$|dollar|eur|euro|inr|rupee|kes|shilling", None),  # scale-free below
    ("index",        r"index|score|scale", (0.05, 0.35)),
]
DEFAULT = (0.0, 1.0)  # unknown unit: centred, unit SD -- flagged in report

def classify(unit: str):
    u = (unit or "").lower()
    for name, pat, prior in FAMILIES:
        if re.search(pat, u):
            return name, prior
    return "unknown", DEFAULT

def forecast_row(row):
    unit = row.get("unit", "")
    text = " ".join(str(row.get(k, "")) for k in
                    ("question", "outcome", "treatment_contrast", "population", "estimand")).lower()
    family, prior = classify(unit)
    if family == "currency":
        # No level info in unit alone: use relative prior, median 0, wide.
        # TODO(content model): scale by baseline level parsed from PAP.
        median, sd = 0.0, 10.0
    else:
        median, sd = prior
    # interactions / heterogeneity / differences: smaller, sign-ambiguous
    if re.search(r"interaction|heterogen|difference (in|between)|subgroup|moderation", text):
        median *= 0.25; sd *= 0.8
    # named subgroup population (not whole sample): noisier
    pop = (row.get("population") or "").lower()
    if pop and not re.search(r"all|full sample|entire|overall|whole", pop):
        median *= 0.7; sd *= 1.15
    # long follow-up: effects decay / uncertainty grows
    fu = (row.get("follow_up") or "").lower()
    m = re.search(r"(\d+(?:\.\d+)?)\s*(year|month)", fu)
    if m:
        months = float(m.group(1)) * (12 if m.group(2) == "year" else 1)
        if months >= 24: median *= 0.7; sd *= 1.2
        elif months >= 12: sd *= 1.1
    qs = []
    for p in (0.025, 0.10, 0.25, 0.50, 0.75, 0.90, 0.975):
        z = Z[p] * (TAIL if p in (0.025, 0.975) else 1.0)
        qs.append(median + z * sd)
    # strict monotonicity guard
    for i in range(1, len(qs)):
        if qs[i] <= qs[i-1]: qs[i] = qs[i-1] + 1e-9
    # reporting probabilities: main effects likelier reported than interactions
    p_paper = 0.45 if re.search(r"interaction|heterogen|subgroup", text) else 0.65
    return family, qs, round(p_paper * 0.55, 3), p_paper

def main(inp, outp):
    with open(inp, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    counts = {}
    with open(outp, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["question_id","q025","q10","q25","q50","q75","q90","q975","p_abstract","p_paper"])
        for r in rows:
            fam, qs, pa, pp = forecast_row(r)
            counts[fam] = counts.get(fam, 0) + 1
            w.writerow([r["question_id"]] + [f"{q:.6g}" for q in qs] + [pa, pp])
    print(f"rows={len(rows)} families={counts} -> {outp}")
    if counts.get("unknown"):
        print(f"WARNING: {counts['unknown']} unknown-unit rows use centred unit-SD prior; "
              "inspect units before submitting.")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "forecaster_questions.csv",
         sys.argv[2] if len(sys.argv) > 2 else "submission.csv")
