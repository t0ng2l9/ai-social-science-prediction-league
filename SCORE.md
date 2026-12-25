# Strict self-score (builder, award-standard, no sympathy points)

**Total: 34 / 100** — a runnable, rule-compliant prior baseline; nowhere near
prize contention yet. Prize requires beating the organiser benchmark AND
top-5 per division against forecasting/ML research teams over ~1 year.

| Dimension | Score | Deductions |
|---|---|---|
| Rule/eligibility compliance | 9/10 | Verified on official rules (free, 18+, China not excluded, OFAC/Russia only). −1: not yet joined, so data access unproven. |
| Submission readiness | 4/15 | Format/validator correct per official spec, but submissions not open until late Jan 2027, prediction set (≈53k rows) not downloaded, no real submission exists. Currency/unknown units would score as large misses. |
| Forecast skill (expected) | 6/30 | Pure unit-family prior; reads no PAP content, no domain, no sample size/power, no baseline levels. Synthetic test only proves calibration vs strawmen (ours −0.070 vs overconfident-zero 1.671, oracle −0.170), not real skill. Benchmark-beating is plausible but unproven; top-5 implausible at v1. |
| Calibration/uncertainty | 7/10 | Shrunk medians, fat tails, interaction/subgroup widening — directionally right for convolved log score. −3: priors hand-set, not fitted to 3ie corpus. |
| Reproducibility (division req.) | 7/10 | Stdlib-only offline pipeline, deterministic. −3: no container, no git tag discipline yet, no rerun test on full 53k rows. |
| Reporting-probability columns | 1/5 | p_abstract/p_paper are flat guesses (0.65/0.45), no model. Only affects special award, not cash. |
| Documentation | 4/10 | README + disclosure present. −6: no methods summary draft, no backtest report, no unit audit. |
| Execution risk | −4/10* | Long horizon (winners early 2028), 3+ lock dates to maintain, second trial batch mid-Jan 2027 changes the set. *folded into total |

## Next points, in order
1. (+~10) Join DrivenData, download set, audit units, fix currency scaling.
2. (+~12) Fit priors on 3ie corpus by domain/estimand; historical backtest.
3. (+~15) PAP/registry content model with calibrated intervals.
4. (+~5) Container + tagged releases per lock date; submit both divisions.
