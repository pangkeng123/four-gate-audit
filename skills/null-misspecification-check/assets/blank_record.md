# Null-distribution misspecification record (copy and fill)

## §0 Pre-registered facts (fill before any test result)

| # | Question | Answer |
|---|---|---|
| 0A | Raw observations and binning rule (instrument resolution / rounding grid / byte position / theoretical cells); k = | k = ____ ; rule = ____________ |
| 0B | Assumed null q per bin and its independent source; fitted on these data? | source = ____________ ; fitted on these data? [ ] no [ ] yes → **STOP (G1)** |
| 0C | Batch count m, sample size n per batch, known correlation rho | m = ____ ; n = ____ ; rho = ____ |

## §1 G1 — significance under the given q

- [ ] q and its source written down in 0B before seeing results
- [ ] multiplicity corrected (BH-FDR <= 0.05 or equivalent); m recorded
- [ ] "significant under q" distinguished from "significant regardless of q"

Record: m = ____ ; smallest adjusted p = ____ ; significant batches = ____
STOP if: q fitted on these data, or no multiplicity correction.

## §2 G2 — independent split-half stability

- [ ] split over independent samples (never positions or time order)
- [ ] Pearson r of residual vectors > 0.20, same direction

Record: split method = ____________ ; r = ____ ; direction consistent? [ ] yes [ ] no
STOP if: r <= 0.20.

## §3 G3 — effect size and premises

- [ ] V_diag = sqrt(chi2_pool/(k-1)) compared with v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))
- [ ] equal batch sizes, or weighted by n_j
- [ ] DE = 1 + (m-1) rho applied when equicorrelation applies
- [ ] q estimation error accounted for, or absent

Record: k = ____ ; alpha = ____ ; V_diag = ____ ; v_alpha = ____ ; rho = ____ ; DE = ____ ; adjusted threshold = ____
STOP if: V_diag <= sqrt(DE) * v_alpha (compatible with q, not proof of q), or any premise unmet.

## §4 G4 — external mechanism yardstick (only for mechanism claims)

| Field | Question | Answer |
|---|---|---|
| M1 mechanism facts | raw records / generator code / instrument resolution / protocol | ____________ |
| M2 derived q_M | how M1 implies each bin probability | ____________ |
| M3 independent negative controls | known-negative sample / seed swap / library swap / control group | ____________ |
| M4 scope & failure conditions | when M1 ceases to hold | ____________ |

STOP with OUT OF SCOPE (G4) if: no M1, no M3, or M1–M4 inferred from the same counts.

## §5 Outcome (choose exactly one)

- [ ] `STOP (G1/G2/G3): the assumed q is not usable for this table under the stated premises; no screening conclusion is drawn.`
- [ ] `OUT OF SCOPE (G4): mechanism facts M1 or independent controls M3 are unavailable; no claim about the generating mechanism.`
- [ ] `PROCEED (G1–G4 recorded): not contradicted by the verified mechanism within the stated scope; the record remains revisable with new evidence.`

Optional numerical appendix (only after §0–§3 are filled): `python -m vdiag <input.json> --human --out result.json`
