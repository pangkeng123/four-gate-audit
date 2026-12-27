---
name: null-misspecification-check
description: This skill should be used when a task involves high-dimensional screening, multiple testing, BH-FDR, split-half stability, chi-square or binned-count deviations, PRNG or randomness audits, or deciding whether an assumed null distribution q is trustworthy before relying on a screening result. It enforces a stop-at-first-failure checklist and never declares a finding true or data fabricated.
agent_created: true
---

# Null-distribution misspecification self-check

## Purpose

Enforce a pre-flight discipline before any high-dimensional screening conclusion is drawn.
G1 (BH-FDR), G2 (split-half stability) and G3 (effect size) are all conditional on the
assumed null `q`; when `q` is wrong, all three can pass on the same false signal. This
skill turns the four-gate checklist into agent behaviour: **ask first, stop at the first
failed premise, run the CLI last**. The deliverable is a decision — `PROCEED`, `STOP`, or
`OUT OF SCOPE` — never "the finding is true" and never "the data were fabricated".

## When to use

Apply this skill when the user asks whether a screening result, p-value ladder, FDR hit,
randomness test, or binned-count deviation is trustworthy, or before interpreting any
chi-square / residual / split-half analysis that relies on an assumed `q`. Also apply it
before running `python -m vdiag` in this repository.

## Procedure

1. **Load the checklist** from `references/checklist_en.md` (or
   `references/checklist_zh.md` when the user works in Chinese). Copy
   `assets/blank_record.md` into the working notes and fill it in order. Do not run any
   numerical command before §0 is complete.
2. **§0 — three pre-registered facts.** Record the binning rule and `k`; the assumed `q`
   and its independent source; batch count `m`, sample size `n`, and known correlation
   `rho`. If `q` was fitted on the same data under test, emit `STOP (G1)` immediately.
   A null written down after seeing the data is not a null.
3. **G1.** Verify `q` was fixed in advance and multiplicity was corrected (BH-FDR ≤ 0.05
   or equivalent). Distinguish "significant under `q`" from "significant regardless of
   `q`". Stop if the premise fails. Passing G1 does not validate `q`.
4. **G2.** Split over **independent samples**, never over feature positions, byte
   positions or time order. Check residual-vector Pearson `r > 0.20` and consistent
   direction. Stop if `r ≤ 0.20`. Do not lower the threshold.
5. **G3.** Compare `V_diag = sqrt(chi2_pool/(k-1))` with the analytic level-α threshold
   `v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))`. Verify equal batch sizes (or `n_j`
   weighting), inflate the threshold by `sqrt(DE)` with `DE = 1 + (m-1) rho` when
   equicorrelation applies, and confirm `q` has no unaccounted estimation error. Stop if
   `V_diag <= sqrt(DE) * v_alpha` (compatible with `q`, not proof of `q`) or if any
   premise is unmet.
6. **G4 — external yardstick.** Fill M1 (mechanism facts from raw records, generator
   code, instrument resolution or protocol), M2 (`q_M` derived from M1), M3 (independent
   negative controls), M4 (scope and failure conditions). Stop with `OUT OF SCOPE (G4)`
   if M1 or M3 is missing, or if M1–M4 were inferred from the same binned counts.
   G4 is a falsification gate, not a proof gate.
7. **Optional numerical appendix.** Only after §0–§3 are filled, run
   `python -m vdiag <input.json> --human --out result.json` (Python 3.8+, standard
   library only, no install). Include `split_halves` split over samples; pass `--rho`
   when known from the study design. Public CLI emits G1–G3 only — never a G4 verdict.
   Mechanism calibration lives in a gitignored private local profile created with
   `python -m vdiag --init-profile`; never commit it.
8. **Report one of the three outcome lines** from `references/checklist_en.md` §7 with
   the filled record attached. Keep `STOP` and retraction records visible.

## Hard refusals

- Never validate `q` using `q` itself or the same binned counts under test.
- Never run with uniform `1/k` as a silent default and then announce a discovery; uniform
  is an assumption, not a mechanism.
- Never phrase an alarm as "the generating mechanism is X", "the finding is true", or
  "the data were fabricated". An alarm means only "the assumed `q` is unreliable".
- Never borrow another tool's hit rate or false-positive rate as a G4 yardstick; the
  hypothesis layers differ. See `references/cases.md` for the FSP1 boundary.
- Never claim G4 from the same counts, and never locate a specific cell, row or lane from
  `V_diag` — source-record-level verification is a separate layer.

## Bundled resources

- `references/checklist_en.md` — full self-check (§0–§8, English, self-contained)
- `references/checklist_zh.md` — full self-check (§0–§8, Chinese, self-contained)
- `references/cases.md` — one positive case (Milk Sad), one negative case (FSP1 stop),
  one synthetic teaching case, and the public retraction record
- `assets/blank_record.md` — copy-and-fill record template

## Reference

Repository root: `README.md`, `docs/NULL_MISPECIFICATION_CHECKLIST.md`,
`docs/NUMERIC_BINNING_ADAPTATION.md`, `docs/NOFAKE_INTERFACE.md`,
`manuscript/oracle_free_diagnostic.tex`.
