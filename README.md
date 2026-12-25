# AI & Social Science Prediction League — entry (Reproducible division)

Forecast treatment effects of 300+ forthcoming social-science RCTs
(~53,000 questions) as 7 quantiles per question; scored by convolved log
score (lower = better), averaged within trial then across trials.

- Official: https://www.drivendata.org/competitions/317/ai-social-scienc/
- Rules: https://www.drivendata.org/competitions/317/ai-social-science-prediction-league/rules/
- Prize pool $500,000 (Open + Reproducible, $80k/$50k/$40k/$30k/$20k overall
  per division + $10k × 3 rounds per division). Must beat organiser benchmark.
- Submissions open late Jan 2027; first lock 2027-03-01 23:59:59 UTC
  (= 2027-03-02 07:59:59 Beijing). Winners early 2028.
- Free entry ("no purchase or donation necessary"); 18+; Territory = anywhere
  not OFAC-designated; Russian Federation residents prize-ineligible.
  China is not excluded. Trial authors / organiser staff prize-ineligible.

## Run
```bash
python3 src/forecast.py forecaster_questions.csv submission.csv
python3 src/score.py submission.csv          # format validator
python3 tests/run_tests.py                    # pipeline + synthetic calibration
```
Stdlib only, fully offline — satisfies Reproducible division (open data only,
no hosted APIs, ≤8 GPUs/24h is far above this CPU pipeline's needs).
Winners in Reproducible must release code/weights under MIT or Apache-2.0
and pass a rerun; keep version-control tags at each lock date.

## Method v1 (baseline, honest limits)
Unit-family priors (standardized / percentage-points / proportion / percent /
log-points / currency / index), shrunk toward 0 for interactions,
heterogeneity, subgroups and long follow-ups; fat outer tails.
**Not yet a content model**: it does not read PAPs, registry fields, or the
3ie training corpus, and currency questions get a scale-free wide prior —
the single biggest known weakness. Prediction set not yet downloaded
(needs DrivenData join; `forecaster_questions.csv` ≈130 MB,
`supplied_sources.zip` ≈170 MB per official problem description).

## Roadmap to be competitive
1. Join on DrivenData, download prediction set; audit unit distribution,
   fix unknown/currency scaling from PAP baseline levels.
2. Fit empirical priors from 3ie training corpus (>1,600 papers, manifest-
   listed only) by outcome domain × estimand.
3. Content model: PAP/registry features → effect-size regression with
   calibrated uncertainty; backtest on historical RCTs (time-split).
4. Submit to both divisions once submissions open (late Jan 2027);
   Reproducible entry also competes for Open prizes per rules summary.

## AI disclosure
Code and docs written with AI assistance. No competition data has been sent
to any hosted model. Do NOT seek/use prediction-set trial results before
organisers mark them closed (prize-disqualifying leakage rule).
