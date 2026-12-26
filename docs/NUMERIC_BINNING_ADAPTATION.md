# Adapting `V_diag` from byte bins to raw numeric columns

`V_diag` was validated on **byte-level and digit-root binning maps**. It takes binned counts
`{c^(j)}` and the null `q` the investigator assumed; it does not read raw numeric columns.
Moving to laboratory or clinical measurement tables therefore requires a documented binning
step **before** running the CLI. This is a scope boundary, not a feature flag.

## Why raw columns cannot be fed in directly

The analytic threshold `v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))` depends only on `(k, alpha)`,
and the test statistic compares each bin count against `n_j q_i`. If the binning is chosen
after looking at the data, or if `q` is inherited from a byte-level convention, `q` is not the
null implied by the measurement process and `V_diag` will flag a misspecification that is an
artifact of the analyst's choices rather than of the data.

## Four-step adaptation

1. **Fix bins from the instrument, not from the sample.** Use the reported resolution, rounding
   grid, detection limit, or discrete scale steps as the bin boundaries. Record `k` and the
   exact rule (e.g. "last reported digit, 0.01 unit grid, k = 10"). Do not re-bin after seeing
   the result.
2. **Derive `q_M` from the measurement mechanism (M1).** Write down what distribution the
   instrument *should* produce under the stated calibration: uniform over rounding grid,
   known truncation, known quantization, or an explicitly specified non-uniform dead-band.
   This is the `q` to put in the input JSON when testing against the mechanism, and the
   `q_M` recorded in the M2 field of [`G4_CHECKLIST.md`](G4_CHECKLIST.md).
3. **Design an independent negative control (M3).** At least one batch group from a different
   source or a properly calibrated instrument that should **not** trigger an alarm under M.
   Without M3, an alarm has no specificity.
4. **Run the diagnostic and record the scope (M4).** Use independent sample batches; supply
   `split_halves` over samples (never over feature positions), and supply `rho` only when
   independently estimated, never guessed.

```bash
python -m vdiag examples/medical_numeric_binning.json --human
python tools/gen_medical_example.py   # regenerates the synthetic example deterministically
```

## What the bundled example is — and is not

`examples/medical_numeric_binning.json` is **synthetic teaching data**, generated with fixed
seed `20261226` by `tools/gen_medical_example.py`. It contains two cases:

| Case | Assumed `q` | Generating distribution | Verified output |
|---|---|---|---|
| `synthetic_misspecified_null` | uniform `1/10` | calibration dead-band `q_M` | `V_diag = 3.9543` vs `1.3711`; G1 8/8 batches; G2 `r = 0.8017` PASS; G3 `EXCEEDS_THRESHOLD` |
| `synthetic_calibrated_control` | uniform `1/10` | uniform (calibrated) | `V_diag = 0.8975` vs `1.3711`; G3 `BELOW_THRESHOLD` |

The first case demonstrates the core hazard: **all three public gates can point the same way
while `q` is wrong**. The alarm says "the assumed `q` is unreliable", not "this instrument is
fraudulent" and not "the generating mechanism is a dead-band" — the mechanism claim requires
the external M1–M4 record.

The second case shows that a clean negative control stays below the threshold on G3. A low
split-half `r` on a pure-noise control is expected: G2 checks stability of a shared deviation
direction, so it is informative when an alarm exists, not a requirement to pass on null data.

**Do not cite the synthetic numbers as empirical evidence.** For a real dataset, replace the
generated counts with your own instrument-resolution bins, record the real M1–M4 privately,
and keep the public CLI output free of mechanism verdicts. See
[`G4_CALIBRATION_SERVICE.md`](G4_CALIBRATION_SERVICE.md) if external calibration is needed.
