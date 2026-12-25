"""Tests + synthetic calibration check. NOTE: synthetic ground truth only
validates the pipeline/scoring, it is NOT evidence of real leaderboard skill."""
import csv, math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from forecast import forecast_row, main as forecast_main
from score import convolved_log_score, quantiles_to_mean_sd, validate

HERE = os.path.dirname(__file__); EV = os.path.join(HERE, "..", "evidence")
os.makedirs(EV, exist_ok=True)

# 1) demo questions in official schema (incl. the official worked-example row)
demo = [
 dict(question_id="AEARCTR-0012345::Q-3F9A0C71B2E4", study_id="AEARCTR-0012345",
      question="What will the paper report as the intent-to-treat effect of the cash transfer on monthly household consumption per capita, in USD, 12 months after the first transfer?",
      unit="USD per month", outcome="Household consumption per capita",
      treatment_contrast="Cash transfer vs. control", population="All sampled households",
      follow_up="12 months", estimand="Intent-to-treat effect", supporting_definitions=""),
 dict(question_id="SYN::Q1", study_id="SYN", question="ITT effect on test scores",
      unit="standard deviations", outcome="Test score", treatment_contrast="Tutoring vs control",
      population="All sampled students", follow_up="6 months", estimand="Intent-to-treat effect", supporting_definitions=""),
 dict(question_id="SYN::Q2", study_id="SYN", question="Interaction effect by gender on attendance",
      unit="percentage points", outcome="Attendance", treatment_contrast="Grant vs control",
      population="Girls subgroup", follow_up="24 months", estimand="Interaction term", supporting_definitions=""),
 dict(question_id="SYN::Q3", study_id="SYN", question="Effect on employment",
      unit="proportion", outcome="Employed", treatment_contrast="Training vs control",
      population="All sampled adults", follow_up="12 months", estimand="Intent-to-treat effect", supporting_definitions=""),
]
qin = os.path.join(EV, "demo_questions.csv"); sout = os.path.join(EV, "demo_submission.csv")
with open(qin, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(demo[0])); w.writeheader(); w.writerows(demo)
forecast_main(qin, sout)
n = validate(sout, [d["question_id"] for d in demo]); print("validator OK rows=", n)

# 2) synthetic calibration: true standardized effects ~ mixture (70% small, 30% null-ish)
random.seed(42)
def trial(forecaster):
    tot = 0.0; N = 4000
    for _ in range(N):
        true = random.gauss(0.08, 0.22) if random.random() < 0.7 else random.gauss(0.0, 0.05)
        se = random.uniform(0.03, 0.12); reported = true + random.gauss(0, se)
        mean, sd = forecaster()
        tot += convolved_log_score(reported, se, mean, sd)
    return tot / N

fam, qs, pa, pp = forecast_row(demo[1]); ours = quantiles_to_mean_sd(qs)
res = {
 "ours_prior": trial(lambda: ours),
 "naive_zero_narrow_sd0.05": trial(lambda: (0.0, 0.05)),
 "naive_zero_wide_sd0.50": trial(lambda: (0.0, 0.50)),
 "oracle_mean0.056_sd0.20": trial(lambda: (0.056, 0.20)),
}
for k, v in res.items(): print(f"{k}: convolved_log_score={v:.4f} (lower=better)")
assert res["ours_prior"] < res["naive_zero_narrow_sd0.05"], "prior should beat overconfident zero"
with open(os.path.join(EV, "synthetic_calibration.txt"), "w") as f:
    f.write("Synthetic only (seed=42, N=4000, standardized effects). Lower=better.\n")
    for k, v in res.items(): f.write(f"{k}: {v:.4f}\n")
print("ALL TESTS PASSED")
