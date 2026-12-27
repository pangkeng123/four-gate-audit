# Oracle-free diagnostic for null-distribution misspecification

> **Start with the checklist, not the CLI.** The core deliverable here is a discipline
> for deciding when to stop — not a detector and not a pip package. Fill in the
> [Null-Distribution Misspecification Self-Check](docs/NULL_MISPECIFICATION_CHECKLIST.md)
> ([中文版](docs/NULL_MISPECIFICATION_CHECKLIST_ZH.md)) before running any command.
> It works **without** a mechanism-derived `q_M`; its outcomes are `PROCEED` / `STOP` /
> `OUT OF SCOPE`, never "the finding is true" or "the data were fabricated". The code
> below is an optional numerical appendix — running the CLI with a guessed `q` before
> answering the checklist is the exact misuse this project warns against.

> **Pre-flight null check for high-dimensional screening.** Given binned counts `c` and the null `q`
> you assumed, `V_diag` tells you whether your FDR is trustworthy **before** you run the screen.
> G1 (BH-FDR), G2 (split-half stability) and G3 (effect size) are all conditional on `q`; when `q`
> is wrong, all three can pass on a false signal. `V_diag` is an analytic, oracle-free warning on `q`,
> not a claim about the generating mechanism. The public CLI reports G1–G3 only; external mechanism
> calibration (G4) is kept in a private local profile, never shipped with this package.

**Why trust a checklist instead of a detector.** The discipline is backed by a worked
positive case (Milk Sad weak keys, real data, `V_diag = 5.9244 / 6.1002 / 5.7384` with
CSPRNG control `0.9992`), a deliberate-stop negative case (FSP1 *Nature* audit: no raw
tables, no mechanism `q_M` → no `V_diag` run rather than a forced alarm), a labelled
synthetic teaching case, and a public retraction of 19 of 22 earlier "matches" from our
own audit. See [`skills/null-misspecification-check/references/cases.md`](skills/null-misspecification-check/references/cases.md).
It is also packaged as a self-contained, zero-install
[agent skill](skills/null-misspecification-check/SKILL.md) (copy the directory into
`~/.workbuddy/skills/` or `<project>/.workbuddy/skills/`) so an AI assistant enforces
the stops automatically.

**30-second run (optional numerical appendix)** (Python 3.8+, standard library only, no install):

```bash
python -m vdiag examples/milksad_min.json --human
python -m vdiag examples/csprng_control.json --human
python -m vdiag examples/digitroot_drift.json --human
```

Weak Milk Sad secp256k1 keys: `V_diag = 5.9244 / 6.1002 / 5.7384` against analytic thresholds
`1.0724 / 1.2909 / 1.3923` (byte256 / high4bit16 / digitroot9, α=0.05); CSPRNG control `0.9992`,
no alarm. Machine-readable entry points: [`llms.txt`](llms.txt), [`SKILL.md`](SKILL.md),
[`CITATION.cff`](CITATION.cff). Before citing any alarm, record external mechanism facts in a
private local G4 profile (`python -m vdiag --init-profile`, template in
[`docs/G4_CHECKLIST.md`](docs/G4_CHECKLIST.md)); the public CLI never emits G4 verdicts.

**Worked audit / companion evidence pack:**
[pangkeng123/crypto-notes-four-gate-audit](https://github.com/pangkeng123/crypto-notes-four-gate-audit)
— applying the four gates to 22 shortlisted external notes (3 clear all four gates; 19 out of scope).

**Self-audit: earlier matches retracted.** Before this interface existed, an initial relevance
scan reported 19 of those 22 notes as "matching" the four-gate framework. Re-running the full
audit retracted that claim: **only 3 clear all four gates; the other 19 are out of scope** for
`V_diag` integration (mechanism not isomorphic, or no external M1 available). An earlier
three-track roadmap (A/B/C) was withdrawn at the same time. The retracted matches and the G4
addendum are kept visible in the companion evidence pack rather than quietly deleted — the
diagnostic is meant to falsify its own hits before claiming a hit on anyone else.

---

Reproduction package for two related manuscripts:

1. **Reformulated method paper** (current): *An oracle-free diagnostic for
   null-distribution misspecification in high-dimensional screening*. Files:
   `manuscript/oracle_free_diagnostic.tex` / `.pdf`, compiled with `article`
   (tectonic suffices), plus a double-blind version
   `manuscript/oracle_free_diagnostic_anonymous.tex` / `.pdf`. This paper
   reframes the earlier audit as a general, provable diagnostic, `V_diag`.
2. **Earlier audit paper** (background): *Where do false signals die? A
   four-gate audit of null-distribution misspecification in high-dimensional
   screening*. Files: `manuscript/manuscript.tex` / `.pdf`. The four-gate
   simulationscripts and figures remain here for reference.

## What the reformulated paper adds

A pooled, oracle-free diagnostic of null-distribution misspecification:

- Statistic: `r_i^(j) = (c_i^(j) - n q_i)/sqrt(n q_i)`,
  `R_i = (1/sqrt(m)) sum_j r_i^(j)`,
  `chi2_pool = sum_i R_i^2`, `V_diag = sqrt(chi2_pool/(k-1))`.
  It uses only the observed counts `{c^(j)}` and the null `{q^(j)}` the
  investigator assumed; the true generating mechanism is used only as a
  post-hoc validation label.
- **Theorem 1**: under the global null, `chi2_pool => chi2_{k-1}`, giving the
  analytic level-alpha threshold `v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))`
  (no simulation needed).
- **Theorem 2**: under a common alternative `q' != q`,
  `chi2_pool => chi2'_{k-1}(lambda)` with `lambda = m n Delta(q',q)`,
  `Delta(q',q) = sum_i (q'_i - q_i)^2 / q_i`, giving an explicit detection
  probability.
- **Corollary 5**: for equicorrelated tests, the design effect
  `DE = 1 + (m-1) rho` inflates the threshold to `sqrt(DE) v_alpha`, with
  `rho` estimable from split halves.

The level-alpha threshold depends only on `(k, alpha)`: at alpha 0.05 it is
1.0724 (k=256), 1.2909 (k=16), 1.3923 (k=9).

## Reproduction

For the **minimal one-line CLI** on pre-binned counts + assumed `q`, see the 30-second run at the
top (`python -m vdiag <input.json> --human`), input/output contract in [`llms.txt`](llms.txt),
and three cross-domain examples in `examples/` (weak-key byte bins, real odds-root bins,
and a labelled synthetic numeric-column case).

### Private G4 calibration (optional, outside the repository)

The public CLI emits G1–G3 only. Mechanism calibration and manual threshold knobs live in a
gitignored local profile (`~/.vdiag/g4_profile.json` by default):

```bash
python -m vdiag --init-profile
python -m vdiag <input.json> --profile ~/.vdiag/g4_profile.json
python -m vdiag <input.json> --profile ~/.vdiag/g4_profile.json --show-g4
```

`--profile` applies manual knobs (`alpha`, `g2_r_min`, `rho`, `v_alpha_multiplier`) and echoes
them under `manual_knobs` for auditability; `--show-g4` adds the verdict only;
`--include-private` adds M1–M4 text. No profile, no G4 output. See
[`docs/G4_CHECKLIST.md`](docs/G4_CHECKLIST.md).

Public engineering and service notes: [`docs/LAUNCH_WEEK.md`](docs/LAUNCH_WEEK.md)
(seven-day launch units, ready-to-paste copy and execution log),
[`docs/ROLLOUT_PLAN.md`](docs/ROLLOUT_PLAN.md)
(rollout plan and acceptance criteria) and
[`docs/G4_CALIBRATION_SERVICE.md`](docs/G4_CALIBRATION_SERVICE.md) (optional external
mechanism-calibration service, fees and payment rails; public CLI stays free and reproducible)
and [`docs/QUOTE_TEMPLATE.md`](docs/QUOTE_TEMPLATE.md) (bilingual EN/ZH quote and scope-confirmation
template). Self-check discipline (the main entry point):
[`docs/NULL_MISPECIFICATION_CHECKLIST.md`](docs/NULL_MISPECIFICATION_CHECKLIST.md) /
[`docs/NULL_MISPECIFICATION_CHECKLIST_ZH.md`](docs/NULL_MISPECIFICATION_CHECKLIST_ZH.md).
Domain adaptation and integration notes:
[`docs/NUMERIC_BINNING_ADAPTATION.md`](docs/NUMERIC_BINNING_ADAPTATION.md) (instrument-resolution
binning for numeric columns), [`docs/NOFAKE_INTERFACE.md`](docs/NOFAKE_INTERFACE.md) (optional
family-level sentinel alongside NoFake's RNG ranking score;
[`docs/NOFAKE_FSP1_NOTE_ZH.md`](docs/NOFAKE_FSP1_NOTE_ZH.md) carries the short Chinese note
on the FSP1 worked reference), and
[`docs/DIGITROOT_DRIFT.md`](docs/DIGITROOT_DRIFT.md) (baseline-drift case and CSV/JSON converter).

### How to fill in the quote template

1. Copy [`docs/QUOTE_TEMPLATE.md`](docs/QUOTE_TEMPLATE.md) into a new file so the original stays
   untouched. The English and Chinese halves have the same six sections; keep both or keep only
   the language you will correspond in.
2. Replace every `[ ]` field. The four that determine scope and price are: **dataset & domain**,
   **assumed null `q` and binning scheme**, **mechanism evidence available (M1)**, and
   **independent controls available (M3)**. If M1 or M3 is missing, say so — the engagement stops
   at a warning rather than inventing a finding.
3. Pick a tier: **L1** (US$450, you already have M1 and M3 and need the record written down),
   **L2** (from US$2,500, mechanism derivation, control design and binning adaptation from scratch),
   **L3** (US$600–1,000/month, multi-batch tracking and drift alerts). Add rush (+30%) or extra
   datasets / mechanism hypotheses (+US$200–300 each) only if needed; see
   [`docs/G4_CALIBRATION_SERVICE.md`](docs/G4_CALIBRATION_SERVICE.md) for full terms.
4. Fill in **Billing terms** and **Chosen rail** for the selected tier. USD can be settled by
   international wire to an overseas USD account or a mutually agreed USD rail; CNY by Alipay,
   WeChat Pay or domestic bank transfer at the spot rate on the invoice date. Exchange account
   details privately after scope is confirmed — **never put real account numbers, private
   profiles, or M1–M4 calibration values into a copy committed to GitHub.**
   GitHub Sponsors is not a payment channel for this service.
5. Section 6 has a ready-to-copy scoping note. You can also paste it into a
   [new issue](../../issues/new) in this repository to start the conversation before invoicing.
6. Both sides confirm scope, fee and turnaround in §5 before work starts. One revision round is
   included; fees are independent of the outcome and G4 is a falsification gate, not a guarantee
   of a passing verdict.

For the full paper reproduction: Python 3.8+, standard library only. All scripts use fixed seed `20261205`.
From the repository root:

```bash
python src/vn_feasibility.py           # V_diag feasibility: AUC, power, stress tests
python src/simulation_revised.py       # detection boundary vs four comparators
python src/dependence_correction.py    # design-effect correction, rho estimation
python src/realdata_vdiag_case.py      # end-to-end real-data case (Milk Sad keys)
python src/make_diagnostic_figure.py   # Figure 1 (vector PDF + SVG) from results JSON
```

Each analysis script writes its result JSON to `results/`. The last command
reads `results/realdata_vdiag_case_results.json` and
`results/vn_feasibility_results.json` and writes
`manuscript/fig1_vdiag_diagnostic.pdf` and `.svg` (optional `--png` preview
requires Pillow). On a fixed seed the re-running output is byte-for-byte
identical to the committed result; see
`manuscript/reproduction_report.html` for the verification record.

### Real-data case data layout

`src/realdata_vdiag_case.py` reads two input files relative to the workspace
root (`ROOT.parent/data/milksad_data_official/data/...`), where `ROOT` is this
repository directory. After cloning, place the two bundled files accordingly:

```
<parent-of-repo>/data/milksad_data_official/data/brainwallet/direct_others/
    brainwallet_victim_keys_brainwallet_other_raw_secp256k1_hex_sorted.txt
<parent-of-repo>/data/milksad_data_official/data/MT19937__bx_pattern/BIP39/256bit/
    victim_addresses_bitcoin_256bit_key_bloom2025_11_19__mt_bx_bip39_no_prng_offsets_sorted_collection.txt
```

Copies of both files are bundled under `data/milksad_data_official/` in this
repository; copy them to the layout above before running the real-data script.
The CSPRNG control is generated in-memory (`os.random.randbytes`), no data file
needed.

### Earlier four-gate simulation (background)

```bash
python src/exp1_g2_vs_replication.py      # E1: split-half vs independent replication
python src/exp2_v_calibration.py          # E2: V_norm threshold calibration
python src/exp3_dependence_robustness.py  # E3: dependence robustness (BH / BY / max-T)
python src/SC_figure2_points.py           # replay E1 random stream for Figure 2 points
python src/SC_build_figures.py            # rebuild Figures 2-3 as SVG
```

## Data

- `data/BX_CLUSTER_ADDRESSES.sample.txt`: 20,000-address head sample from the
  Milk Sad BX cluster (used by the earlier E3 dependence probe).
- `data/milksad_data_official/`: the two input files for the reformulated
  paper's real-data case, as described above.

For the full real-data check in the earlier paper, download the complete Milk
Sad dataset from `git.distrust.co/milksad/data` (227,294 addresses) and place
it in `data/BX_CLUSTER_ADDRESSES.txt`.

## License

MIT. See `LICENSE`.
