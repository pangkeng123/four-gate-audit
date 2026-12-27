# Null-Distribution Misspecification Self-Check

[中文版](NULL_MISPECIFICATION_CHECKLIST_ZH.md) · [Optional CLI appendix](../README.md) · [Blank G4 record](G4_CHECKLIST.md)

**This is a checklist, not a detector.** Filling it in produces one of three outcomes —
`PROCEED`, `STOP`, or `OUT OF SCOPE` — never "the finding is true" and never "the data
were fabricated". You can complete the whole checklist **without** a mechanism-derived
`q_M`; `q_M` only becomes necessary if you want to make a claim about the generating
mechanism. Work through the gates in order and stop at the first failure.

---

## 0. Before you start: write down three facts

Do not look at any test result until these three boxes are filled. A null written down
after seeing the data is not a null.

| # | Question | Your answer |
|---|---|---|
| 0A | What are the raw observations, and how are the `k` bins defined? State the rule (instrument resolution, rounding grid, byte position, theoretical cells) — not "it looked natural". | k = ____ ; rule = ____________ |
| 0B | What is the assumed null `q` (probability per bin), and **where did it come from**? (theory / historical baseline / literature / fitted on these same data?) | source = ____________ ; fitted on these data? [ ] no [ ] yes → if yes, **STOP** |
| 0C | Are batches independent, equal in sample size, and is any correlation `rho` known? | m = ____ ; n per batch = ____ ; rho = ____ |

---

## 1. G1 — Is the significance computed *under* the given `q`?

- [ ] I wrote down `q` and its source in 0B **before** seeing the result.
- [ ] Multiple comparisons were corrected (BH-FDR ≤ 0.05 or equivalent) and the number of tests `m` is recorded.
- [ ] I can tell "significant under `q`" apart from "significant regardless of `q`".

**Record:** m = ____ ; smallest adjusted p = ____ ; significant batches = ____

**STOP if:** `q` was fitted on the same data, or no multiplicity correction was applied.
Go back to 0B; do not add more tests to the same table.

**What this gate cannot show:** passing G1 does not validate `q`. G1 is conditional on `q`.

---

## 2. G2 — After an independent split, do deviations point the same way?

- [ ] I split over **independent samples**, never over feature or byte positions or time order.
- [ ] The Pearson r between the two halves' residual vectors is > 0.20 and deviations point in the same direction.
- [ ] If r fails, I distinguish sample heterogeneity from a wrong `q` instead of lowering the threshold.

**Record:** split method = ____________ ; r = ____ ; direction consistent? [ ] yes [ ] no

**STOP if:** after a proper sample split, r ≤ 0.20. The signal is unstable; do not proceed.
(If a position-based split produced a false STOP, re-split over samples — see the G2 split-half rule in `docs/ROLLOUT_PLAN.md`.)

**What this gate cannot show:** stability under a wrong `q` is still stability under a wrong `q`.

---

## 3. G3 — Is the effect large relative to the analytic threshold, and do the premises hold?

- [ ] `V_diag = sqrt(chi2_pool/(k-1))` is compared with the analytic level-α threshold `v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))` (depends only on `(k, alpha)`, no simulation).
- [ ] Batch sizes are equal, or the statistic was weighted by `n_j`; unequal batches were not fed into the equal-weight formula.
- [ ] If tests are equicorrelated, `rho` is known or estimated and the threshold was inflated by `sqrt(DE)` with `DE = 1 + (m-1) rho`.
- [ ] `q` has no estimation error, or that error was folded into the threshold.

**Record:** k = ____ ; alpha = ____ ; `V_diag` = ____ ; `v_alpha` = ____ ; rho = ____ ; DE = ____ ; adjusted threshold = ____

**STOP if:** `V_diag <= sqrt(DE) * v_alpha` → compatible with the assumed `q` (this is **not** proof that `q` is true).
**STOP if:** any premise above is unmet → repair the premise first; the number is not interpretable.

**What this gate cannot show:** G3 is a monotone transform of the pooled chi-square; it is not independent new evidence beyond G1.

---

## 4. G4 — Does `q` come from the correct data-generating mechanism? (external yardstick)

G4 cannot be computed from `q` itself or from the same binned counts. Fill all four fields from independent sources:

| Field | Question | Your answer |
|---|---|---|
| **M1 mechanism facts** | How were the data actually generated? Where are the raw records, generator code, instrument resolution, or protocol? | ____________ |
| **M2 derived `q_M`** | How exactly does M1 imply the probability of each bin? | ____________ |
| **M3 independent negative controls** | What known-negative sample / seed swap / library swap / control group was tested, and what did it give? | ____________ |
| **M4 scope & failure conditions** | Under what conditions does M1 cease to hold? | ____________ |

- [ ] M1 and M3 come from independent sources, not from the counts being tested.
- [ ] I will phrase the outcome as "not contradicted by the verified mechanism", not "close to truth" or "confirmed".

**STOP if:** no M1 → make no mechanism claim. **STOP if:** no M3 → no specificity.
**STOP if:** M1–M4 were inferred from the same binned counts → circular reasoning.

**What this gate cannot show:** passing G4 is a falsification gate, not a proof. Choosing the wrong M still passes G4.

---

## 5. What to do after a STOP

| Where you stopped | Honest next step |
|---|---|
| G1 / G2 / G3 | Fix the premise, re-bin against a stated rule, or obtain a genuinely pre-specified `q`. Do not keep adding tests to the same table. |
| G4 | Record `OUT OF SCOPE` / 「不适用（机制不同构）」. Do not rewrite it as "failed", "wrong", or "fabricated". |
| Need a mechanism conclusion | Go back to source-record-level verification and independent controls. This checklist locates no specific cell, row or lane. |

---

## 6. Five red lines

1. Never validate `q` using `q` itself, or using the same binned counts under test.
2. Never run with uniform `1/k` as a default and then announce a "discovery" — uniform is an assumption, not a mechanism.
3. An alarm is only "the assumed `q` is unreliable" — never a claim about the generating mechanism or about misconduct.
4. Never borrow another tool's hit rate or false-positive rate as a G4 yardstick; the hypothesis layers differ.
5. Keep STOP and retraction records visible. Do not quietly delete them.

---

## 7. Ready-to-copy outcome lines

- `STOP (G1/G2/G3): the assumed q is not usable for this table under the stated premises; no screening conclusion is drawn.`
- `OUT OF SCOPE (G4): mechanism facts M1 or independent controls M3 are unavailable; no claim about the generating mechanism.`
- `PROCEED (G1–G4 recorded): not contradicted by the verified mechanism within the stated scope; the record remains revisable with new evidence.`

---

## Appendix (optional): running the numbers

Only after §0–§3 are filled. The public CLI is standard-library only and emits G1–G3;
it never emits a G4 verdict, which lives in a gitignored private local profile.

```bash
python -m vdiag examples/milksad_min.json --human
```

Three worked cases: real weak keys (`examples/milksad_min.json`), labelled synthetic
numeric-column binning (`examples/medical_numeric_binning.json`), and real odds-root
baseline drift (`examples/digitroot_drift.json`). Domain rules:
[`NUMERIC_BINNING_ADAPTATION.md`](NUMERIC_BINNING_ADAPTATION.md),
[`DIGITROOT_DRIFT.md`](DIGITROOT_DRIFT.md),
[`NOFAKE_INTERFACE.md`](NOFAKE_INTERFACE.md).
