# Where do false signals die?

Reproduction package for the manuscript *"Where do false signals die? A four-gate audit of null-distribution misspecification in high-dimensional screening"*, submitted as a **Short Communication** to *Statistical Science*.

## What this repository contains

A controlled simulation study of a single question: **when the null distribution is wrong, at which screening gate does a false signal stop?**

Four gates are applied in order of increasing cost:

| Gate | Name | Criterion |
|---|---|---|
| G1 | Statistical significance | BH-FDR ≤ 0.05 (BY / max-T reported under dependence) |
| G2 | Split-half stability | Pearson correlation of residual vectors from two halves of one sample, r > 0.20 |
| G3 | Substantive magnitude | V_norm = sqrt(χ²/(k−1)) ≥ calibrated threshold |
| G4 | Mechanism validity | the null distribution is derived from the correct data-generating mechanism |

**Main finding.** In 300 independent runs, a planted signal with a misspecified null passes G1–G3 and an independent-sample replication check in all runs; only G4 removes it. A fixed effect-size cutoff V = sqrt(χ²/n) = 0.03 is not a fixed yardstick: its null expectation is sqrt((k−1)/n), so it accepts 100% of pure noise at k=256 and rejects 100% at k=9 for large n. A standardized replacement is calibrated over 16 designs.

## Repository layout

```
src/       simulation and figure-generation scripts (pure Python standard library)
results/   published result JSON files for all experiments
figures/   the three submission figures, as SVG and vector PDF
manuscript/ the typeset submission PDF, its LaTeX source and figure PDFs, an early Markdown draft, and a detailed submission note
data/      a 20,000-address sample from the Milk Sad weak-PRNG dataset
tools/     SVG → vector PDF conversion helper
```

## Reproduction

Python 3.8+ with the standard library only for the simulations. From the repository root:

```bash
python src/exp1_g2_vs_replication.py      # E1: split-half vs independent replication
python src/exp2_v_calibration.py          # E2: V_norm threshold calibration
python src/exp3_dependence_robustness.py  # E3: dependence robustness (BH / BY / max-T)
python src/SC_figure2_points.py           # replay E1 random stream for Figure 2 points
python src/SC_build_figures.py            # rebuild Figures 2–3 as SVG
```

All simulations use fixed seed `20261205`; E1 and the figure rebuilds have been verified to reproduce the committed results byte-for-byte. E2 and E3 are heavier (E2 spans 16 designs with 30–200 null replications each) and take several minutes.

For the vector PDFs, install `svglib` and `reportlab`, then run `python tools/svg_to_pdf.py`.

The typeset submission is `manuscript/manuscript.pdf` (5 pages, IMS `imsart` class, `\documentclass[sts]{imsart}`). Its source is `manuscript/manuscript.tex`; recompiling requires `imsart.cls`/`imsart.sty` from the IMS Statistical Science template repository (`vtex-soft/texsupport.ims-sts`) placed alongside the source, plus a TeX engine such as tectonic. The three figure PDFs it includes are under `manuscript/figures/`. The `Statement on AI use` section is placed immediately before the bibliography, as required by the IMS policy effective 8 November 2026.

## Data

`data/BX_CLUSTER_ADDRESSES.sample.txt` contains 20,000 addresses (a head sample of the 227,294-address BX cluster). This is sufficient for the dependence probe in E3, which reads at most 20,000 addresses and falls back to the sample automatically.

To reproduce the full real-data check in Section 6 of the manuscript, download the complete Milk Sad dataset from `git.distrust.co/milksad/data` (`BX_CLUSTER_ADDRESSES.txt`, 227,294 addresses) and place it in `data/BX_CLUSTER_ADDRESSES.txt`. The script `src/prng_fourgate_full.py` uses the full file when present.

## License

MIT. See `LICENSE`.
