# Optional interface with NoFake's numerical forensics workflow

This document describes a possible, **optional** interface between `V_diag` and the
`LagouSage/NoFake` computer-generated-data detection workflow. It is an engineering note, not
a claim that NoFake has adopted or endorsed this package. Discussion is open in
[LagouSage/NoFake#1](https://github.com/LagouSage/NoFake/issues/1).

## What NoFake already does

NoFake's `计算机生成数据检测.md` separates four layers: RNG fingerprint nomination,
recomputation against the original files, seed/library substitution controls (`rng_decoy.py`),
and human qualitative determination. Its ranking score measures discriminability from rounding
spacing, tolerance and magnitude, penalises free parameters and search scope, and uses a
threshold of 16 (further reduced for batch displays). Crucially, the project states that the
score is **used to queue manual review, is not calibrated to a paper-level probability, and
must not borrow an external tool's false-positive rate**; distributional similarity is not
treated as evidence of a generating source.

That boundary is exactly where `V_diag` can attach without conflicting with it.

## Two possible attachment points

| # | Attachment | What `V_diag` adds | What it does **not** replace |
|---|---|---|---|
| 1 | **Family-level null-misspecification sentinel** | Given binned counts for a family of tests and the assumed null `q`, `V_diag` warns whether `q` is unreliable *before* ranking scores or FDR are interpreted. Single analytic threshold `v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))`; no oracle required. | RNG fingerprint nomination, original-file recomputation, `rng_decoy.py` seed/library substitution, human determination |
| 2 | **Four-field external record (G4)** | A blank M1–M4 template ([`G4_CHECKLIST.md`](G4_CHECKLIST.md)) to write down mechanism facts, the mechanism-derived `q_M`, independent negative controls, and scope/failure conditions. | Existing source-registration and "clues are clues, determination needs evidence" rules — it formalises them |

## Boundary conditions for the medical numeric setting

`V_diag` is validated on byte-level and digit-root binning maps. Applying it to raw numeric
columns in papers requires the adaptation in
[`NUMERIC_BINNING_ADAPTATION.md`](NUMERIC_BINNING_ADAPTATION.md):

- Define bins from the **instrument resolution / rounding grid / discrete scale**, not from the
  observed sample; fix `k` before running.
- Derive `q_M` from the stated experimental mechanism; do not inherit a byte-level uniform `q`.
- Supply at least one independent negative control from a different source (M3).
- Split halves over **independent samples**, never over feature positions; supply `rho` only
  when independently estimated, never guessed.

## Minimal integration check

```bash
python -m vdiag examples/medical_numeric_binning.json --human
python -m vdiag examples/csprng_control.json --human
```

The first command is a synthetic teaching example showing an alarm under a misspecified `q`
plus a clean calibrated control; the second is a real-data CSPRNG control. Both run with the
Python standard library only and emit G1–G3 — no mechanism verdict in public mode.

## Worked public reference: the FSP1 Nature paper audit

NoFake v0.1.2 (2026-12-25) publishes a concrete example of the **original-file adjudication
layer** on Bersuker et al., *Nature* (2019), FSP1 ferroptosis paper
([s41586-019-1705-2](https://www.nature.com/articles/s41586-019-1705-2)). Three findings
are documented with cell coordinates, recomputation and annotated evidence posters:

1. **Fig. 4d vs Fig. 4e**: the H460 Cas9 control and the H1703 empty-vector control are two
   different lung cancer lines, and 12 of 13 dose groups carry different labelled
   concentrations, yet **975 pairs of readings are identical cell by cell**
   (13 groups × 3 wells × 25 time points).
2. **Extended Data Fig. 6a**: a `***` significance bracket separates two `Cas9ctl`
   groups, but in source table `Fig E6a` the DMSO column (A) and the RSL3 column (C) are
   **identical row by row for all 34 cells**, giving `P = 1` on recomputation; the figure
   legend claims 45 RSL3-treated cells while the table lists 34.
3. **Fig. 2d vs Extended Data Fig. 3c**: an `FSP1(G2A)–GFP` lane and an `FSP1–GFP`
   (no emetine) lane are labelled as different conditions, but the blot strips match the
   **same original lane** after registration (`r = 0.9977`).

Why this belongs in an interface note: it shows the division of labour concretely. A
family-level `V_diag` sentinel can only report that a family of binned readings is
incompatible with its assumed `q` and therefore worth escalating; it cannot point to a
specific cell block, dose label or lane. The FSP1 findings become actionable only because
NoFake goes back to the original spreadsheets and uncropped blots, records exact
coordinates, recomputes the statistics, and publishes the poster plus a PubPeer comment
draft — while still stating that "clues are clues; determination needs evidence".

This is a **public reference to NoFake's work, not data used by this package**. Do not treat
its hits as a calibration of `V_diag`'s `v_alpha`, as an M3 control for G4, or as an external
false-positive rate. Neither tool endorses the other; the two layers only queue work to each
other.

## Explicit non-claims

- `V_diag` does **not** output a probability of fabrication, and does not license quoting an
  external tool's false-positive rate.
- An alarm means "the assumed `q` is unreliable"; it does not identify a generating mechanism.
- Distributional similarity or dissimilarity is never used to attribute a source.
- G4 is a falsification gate: passing it means "not contradicted by verified mechanism facts
  and controls", never a certificate of authenticity.
- No request is made to modify NoFake's ranking score or threshold; the sentinel would be an
  optional, separate check.

## Status

Issue #1 is open with no response at the time of writing. Do not bump or mass-post; if the
maintainers reply, continue the technical discussion there.
