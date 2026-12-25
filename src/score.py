"""Convolved log score (official metric, provisional) + submission validator."""
import csv, math

def convolved_log_score(theta_hat, se, mean, sd):
    v = sd * sd + se * se
    return 0.5 * math.log(2 * math.pi * v) + (theta_hat - mean) ** 2 / (2 * v)

def quantiles_to_mean_sd(qs):
    # qs: q025..q975 ; mean~median, sd from IQR and 80% interval, averaged
    sd_iqr = (qs[4] - qs[2]) / (2 * 0.6745)
    sd_80 = (qs[5] - qs[1]) / (2 * 1.2816)
    return qs[3], max((sd_iqr + sd_80) / 2, 1e-9)

def validate(path, expected_ids=None):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows, "empty submission"
    for r in rows:
        qs = [float(r[k]) for k in ("q025","q10","q25","q50","q75","q90","q975")]
        assert all(qs[i] < qs[i+1] for i in range(6)), f"non-monotonic {r['question_id']}"
        for k in ("p_abstract", "p_paper"):
            if r.get(k) not in ("", None):
                assert 0.0 <= float(r[k]) <= 1.0
    if expected_ids is not None:
        assert {r["question_id"] for r in rows} == set(expected_ids), "id set mismatch"
    return len(rows)

if __name__ == "__main__":
    import sys
    print("valid rows:", validate(sys.argv[1]))
