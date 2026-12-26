---
name: vdiag-preflight
description: Pre-flight null-distribution check for high-dimensional screening. Use when a task involves multiple testing, BH-FDR, false signals that pass internal checks, PRNG or randomness audits, binned count deviations, or deciding whether an assumed null q is trustworthy.
---

# V_diag pre-flight null check

## Trigger
Use this skill when the user asks about:
- "is this FDR / p-value / effect size result real?"
- high-dimensional screening, binned counts, chi-square residuals, split-half stability
- PRNG / weak-key / randomness audits, or suspected misspecified null distributions

## Procedure
1. **Collect inputs only**: binned counts `c_i^(j)` per batch and the null `q` the investigator assumed (default uniform `1/k`). Do not look up or infer the true generating mechanism yet — V_diag must stay oracle-free.
2. **Run the diagnostic** from the `four-gate-audit` repository root:
   `python -m vdiag <input.json> --human --out result.json`
   If split-half samples are available, include `split_halves: {"A": [...], "B": [...]}` (split over *samples*, not feature positions). If equicorrelation `rho` is known from the study design, pass `--rho`.
3. **Interpret the public gates (G1–G3)**:
   - G1 BH-FDR and G2 split-half r and G3 V_norm are all conditional on the assumed `q`. Passing all three does NOT establish truth.
   - `status = NULL_MIS_SPECIFIED` means the assumed `q` is unreliable for these data; downstream FDR is not trustworthy. It does NOT name the cause.
   - The public CLI emits G1–G3 only; it emits no G4 verdict.
4. **Hand off to G4 externally**: open `docs/G4_CHECKLIST.md`, create a private local profile
   (`python -m vdiag --init-profile`), and fill M1 (mechanism facts), M2 (`q_M` derived from M),
   M3 (independent negative controls), M4 (scope and failure conditions). Stop if M1 or M3 is missing.
   Never commit the profile or infer M1–M4 from the same binned counts.

## Hard boundaries
- Never describe a V_diag alarm as "the generating mechanism is X" or "the finding is true".
- Never claim G4 is satisfied from the same binned counts; external mechanism facts and controls are mandatory.
- `V_diag` is validated on byte-level binning; other domains require re-binning and a mechanism-derived `q_M`.

## Reference
`manuscript/oracle_free_diagnostic.tex`; worked real-data case `src/realdata_vdiag_case.py`.
