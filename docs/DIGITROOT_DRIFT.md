# Digit-root baseline drift example

This example tests whether an assumed **historical digit-root baseline `q`** has been broken
by a change in regime across later periods. It is the third cross-domain case alongside
`examples/milksad_min.json` (weak-key byte bins) and
`examples/medical_numeric_binning.json` (synthetic instrument-resolution bins).

The file `examples/digitroot_drift.json` is generated from the user's binned history by
`tools/make_digitroot_example.py`; it is **not committed with invented counts**. Until real
binned input is supplied, the tool and this format specification are the deliverable.

## Input format

CSV — one period per row, first column is the period label, remaining columns are counts for
the `k` bins in fixed order:

```csv
period,1,2,3,4,5,6,7,8,9
2026-11-20,0,1,0,0,1,0,0,3,2
2026-11-21,0,0,5,4,0,0,0,0,0
```

Or JSON:

```json
{"periods": [{"label": "2026-11-20", "counts": [0,1,0,0,1,0,0,3,2]}],
 "baseline": [optional k counts or probabilities]}
```

## Generate and run

```bash
# Recommended: estimate baseline from earlier periods, test the last 20 as holdout
python tools/make_digitroot_example.py --input my_100_periods.csv --holdout 20
python -m vdiag examples/digitroot_drift.json --human

# Or supply an external baseline (e.g. a fixed 100-period reference table)
python tools/make_digitroot_example.py --input my_100_periods.csv --baseline baseline.json
```

`--holdout N` is preferred over the default in-sample baseline: when the tested periods also
contribute to `q`, the baseline partly contains the deviation being measured. The tool prints
which baseline derivation was used and records it in the output JSON.

## Reading the output

- `status: NULL_MIS_SPECIFIED` means the assumed baseline `q` is unreliable for the tested
  periods, i.e. `V_diag > v_alpha` (for `k = 9`, `alpha = 0.05`, `v_alpha = 1.3923`).
- `top_contributing_bins` localises which root bins contribute most to `chi2_pool`; it is an
  observation-only hint, not a prediction of the next period.
- `split_halves` splits the test batches **by period order**, never by bin position; G2 checks
  whether the deviation direction is stable across independent period halves.
- Supply `rho` only when independently estimated; never guess it.

## Scope and non-claims

- Fix the binning definition **before** running: one root convention (e.g. 1–9), one target
  (score root or goal root), consistent period length. Do not switch conventions after seeing
  an alarm.
- `V_diag` is a pre-flight check on `q`, not a forecasting model. It does not predict the next
  period's root and is not betting advice.
- An alarm does not identify the generating mechanism; that requires the external M1–M4
  record in [`G4_CHECKLIST.md`](G4_CHECKLIST.md).
- Consistency with prior empirical findings is expected: single-period root heat drifts, so
  the baseline is useful as a filter, not as a forward predictor.
