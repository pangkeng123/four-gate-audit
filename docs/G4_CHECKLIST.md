# G4 mechanism checklist

`V_diag` is a **falsification gate**, not a proof of truth. It answers one question only:
*is the null distribution `q` assumed by the investigator reliable for this dataset?*
It never identifies the generating mechanism. Gate 4 (G4) is where the analyst records
the external mechanism facts that no internal statistic can supply.

Fill all four rows **before** citing a `V_diag` alarm as evidence about a real system.
Format follows the "mechanism — assumptions — scope of validity" discipline of
`pangkeng123/crypto-notes-four-gate-audit` (note 000011).

| # | Field | What to write | Worked example: Milk Sad weak secp256k1 keys |
|---|---|---|---|
| M1 | **Mechanism facts M** | Independent evidence of how the data were generated: source code, disclosure, physical process, measurement instrument. No inference from the same binned counts. | milksad.info disclosure of weak PRNG / low-entropy material; 57 raw secp256k1 private keys, first 4 bytes zero-filled in 77.2% / 77.2% / 77.2% / 78.9% of cases vs 0.39% under uniform. |
| M2 | **Null derived from M, `q_M`** | The null implied by M, and how `Δ(q_M, q)` aligns with the direction of the `V_diag` alarm. If no `q_M` can be derived, stop. | `q_M` concentrated on low byte values; `V_diag = 5.9244 / 6.1002 / 5.7384` vs level-α thresholds `1.0724 / 1.2909 / 1.3923` (byte256 / high4bit16 / digitroot9), same direction as the zero excess. |
| M3 | **Independent controls** | At least one negative control that should NOT be flagged under M, from a different source than the positive sample. | CSPRNG simulated keys (`V_diag = 0.9992`, no alarm at k=256) and real hashed address payload (`V_diag = 1.0337`, no alarm at k=256); both generated/verified independently of the weak key layer. |
| M4 | **Scope & failure conditions** | Where the check applies, what binning was used, and what would invalidate the conclusion. | Valid for byte-level binning of 32-byte key material under assumed uniform `q`. **Not** plug-and-play for medical raw numeric columns: binning must be redone against instrument resolution/discrete scale, and `q_M` must be derived from the experimental mechanism. |

## Stop rules

- **No M1 → no claim.** A `V_diag` alarm without mechanism facts is a warning only, not a finding.
- **No M3 → no specificity.** A flagged sample with no clean negative control cannot rule out a broken binning scheme.
- **G1–G3 passing does not substitute for G4.** G1 (BH-FDR), G2 (split-half r), and G3 (`V_norm`) are all conditional on the assumed `q`; under a misspecified `q` they can fail together.
- **Recursion terminates at raw data.** When citing an external paper or note as mechanism evidence, that citation's own mechanism assumptions must also clear G4; the chain ends at raw data, source code, and controls, not at an authority.

## Cross-reference

- Method and analytic thresholds: `manuscript/oracle_free_diagnostic.tex`
- Real-data end-to-end case: `src/realdata_vdiag_case.py`, `results/realdata_vdiag_case_results.json`
- Worked self-audit of 22 external candidates: `https://github.com/pangkeng123/crypto-notes-four-gate-audit`
