# G4 mechanism checklist (blank template)

`V_diag` is a **falsification gate**, not a proof of truth. It answers one question only:
*is the null distribution `q` assumed by the investigator reliable for this dataset?*
It never identifies the generating mechanism.

The public CLI (`python -m vdiag`) is oracle-free and reports G1–G3 only. Gate 4 is an
**external** mechanism judgment: the analyst records mechanism facts that no internal
statistic can supply, in a private local profile (`python -m vdiag --init-profile`,
default `~/.vdiag/g4_profile.json`). Private profiles are gitignored and never shipped
with this repository.

Fill all four rows **before** citing a `V_diag` alarm as evidence about a real system.
Format follows the "mechanism — assumptions — scope of validity" discipline of
`pangkeng123/crypto-notes-four-gate-audit` (note 000011).

| # | Field | What to write |
|---|---|---|
| M1 | **Mechanism facts M** | Independent evidence of how the data were generated: source code, disclosure, physical process, measurement instrument. No inference from the same binned counts. |
| M2 | **Null derived from M, `q_M`** | The null implied by M, and how `Δ(q_M, q)` aligns with the direction of the `V_diag` alarm. If no `q_M` can be derived, stop. |
| M3 | **Independent controls** | At least one negative control that should NOT be flagged under M, from a different source than the positive sample. |
| M4 | **Scope & failure conditions** | Where the check applies, what binning was used, and what would invalidate the conclusion. |

## Stop rules

- **No M1 → no claim.** A `V_diag` alarm without mechanism facts is a warning only, not a finding.
- **No M3 → no specificity.** A flagged sample with no clean negative control cannot rule out a broken binning scheme.
- **G1–G3 passing does not substitute for G4.** G1 (BH-FDR), G2 (split-half r), and G3 (`V_norm`) are all conditional on the assumed `q`; under a misspecified `q` they can fail together.
- **Recursion terminates at raw data.** When citing an external paper or note as mechanism evidence, that citation's own mechanism assumptions must also clear G4; the chain ends at raw data, source code, and controls, not at an authority.

## Private calibration workflow

```bash
python -m vdiag --init-profile
# edit ~/.vdiag/g4_profile.json: fill M1-M4, verdict, and manual knobs
python -m vdiag <input.json> --profile ~/.vdiag/g4_profile.json
python -m vdiag <input.json> --profile ~/.vdiag/g4_profile.json --show-g4
python -m vdiag <input.json> --profile ~/.vdiag/g4_profile.json --show-g4 --include-private
```

Manual knobs (`alpha`, `g2_r_min`, `rho`, `v_alpha_multiplier`) are echoed in every
profile-based result under `manual_knobs` so that any manual adjustment is auditable.
The analytic formula itself is never modified.

## Cross-reference

- Method and analytic thresholds: `manuscript/oracle_free_diagnostic.tex`
- Public real-data counts and V_diag results: `src/realdata_vdiag_case.py`, `results/realdata_vdiag_case_results.json`
- Worked self-audit of 22 external candidates: `https://github.com/pangkeng123/crypto-notes-four-gate-audit`
