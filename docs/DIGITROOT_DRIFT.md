# Digit-root baseline drift (real odds-root bins)

This is the third cross-domain case alongside `examples/milksad_min.json` (weak-key byte bins)
and `examples/medical_numeric_binning.json` (labelled synthetic instrument-resolution bins).
Unlike the medical example, **all counts here are real**: 309 football match results with
settled score and total-goals odds, spanning 24 draw dates (2026-11-20 to 2026-12-13).

## Convention and provenance

- Digital root is taken **on the odds** (`dr(odds)`): remove the decimal point, sum digits to a
  single digit, bins 1..9. This is the unified odds-root convention, not the older score-digit
  convention.
- Each batch is one draw date; `k = 9`, `alpha = 0.05`, analytic threshold
  `v_alpha = 1.3923`.
- Baseline `q` is estimated **only from the earlier 18 dates (231 matches)**; the last 6 dates
  (78 matches) are held out for testing, so the tested periods do not contribute to `q`.
- Source data: `data/all_results_1120_1213.json` in the author's results archive. The binned
  counts are embedded in `examples/digitroot_drift.json`, so the CLI results are reproducible
  from this repository alone.

```bash
python -m vdiag examples/digitroot_drift.json --human
# Regenerate from the per-match results JSON (when available locally):
python tools/make_digitroot_example.py --from-results <results.json> --holdout-days 6
```

## Verified results

| Case | Baseline q | Tested counts | `V_diag` vs `1.3923` | Status |
|---|---|---|---|---|
| `score_odds_root_holdout6` | 18 earlier dates, score odds | last 6 dates, 78 matches | **0.5625** | `COMPATIBLE_WITH_Q` |
| `goal_odds_root_holdout6` | 18 earlier dates, goals odds | last 6 dates, 78 matches | **0.8995** | `COMPATIBLE_WITH_Q` |
| `single_day_shift_score_2026-12-04` | same score baseline | 2026-12-04, 10 matches | **1.6148** | `NULL_MIS_SPECIFIED` |
| `single_day_shift_goal_2026-11-23` | same goal baseline | 2026-11-23, 6 matches | **1.4268** | `NULL_MIS_SPECIFIED` |

The result is the point of the example: **the six-day aggregate is compatible with the
historical baseline, while individual days can break it**. Daily root-heat drift is real, but
it is not predictable in advance from the baseline — consistent with the author's finding that
digit roots are useful as a filter rather than as a forward predictor.

## Reading the output and scope

- `status: NULL_MIS_SPECIFIED` means the assumed baseline `q` is unreliable for the tested
  period(s), not that a root will appear in the next period.
- `top_contributing_bins` localises which root bins contribute most to `chi2_pool`;
  it is an observation-only hint.
- With one batch (single-day cases), G2 split-half is `NOT_APPLICABLE` because there are no
  independent sample halves to compare; G1/G3 remain valid under the assumed `q`.
- Supply `rho` only when independently estimated; never guess it.
- Fix the binning definition before running: one root convention (`dr(odds)`), one target
  (score odds or goals odds), consistent date grouping. Do not switch conventions after
  seeing an alarm.
- An alarm does not identify the generating mechanism; that requires the external M1–M4
  record in [`G4_CHECKLIST.md`](G4_CHECKLIST.md).
