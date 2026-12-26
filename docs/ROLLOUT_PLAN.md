# Rollout plan: from a method paper to a one-line diagnostic

This document records how the `four-gate-audit` package is being rolled out, using the
developer-tool launch pattern of `firecrawl/firecrawl` as a reference. It is a public
engineering plan, not a claim about any third-party project.

## 1. Diagnosis: which layer was missing

The method itself has an analytic threshold (`v_alpha` depending only on `(k, alpha)`),
a sample-size / effect-size relation (`lambda = m n Delta(q', q)`), a design-effect
correction (`DE = 1 + (m-1) rho`), and a real-data case (Milk Sad weak secp256k1 keys).
What was missing was **not** the method but the interface and distribution layers:

| Layer | Before | Target |
|---|---|---|
| Positioning | Internal terms: "four gates", "null misspecification", "denoising" | **Pre-flight null check for high-dimensional screening** |
| Minimal runnable entry | Five reproduction scripts plus manual data placement | `python -m vdiag <input.json>` (standard library only) |
| Machine-readable distribution | None | `llms.txt`, `SKILL.md`, `CITATION.cff` |
| Release cadence | One large report dropped at once | One small, self-contained unit per day |
| External calibration | Mixed into the public CLI | Private local G4 profile, never shipped |

The positioning change follows the same category logic as "crawler" -> "AI-ready data
layer": the old words suggest another heuristic rule of thumb, while the new words point
to an upstream gap every screening study has — *is the null `q` I assumed reliable?*

Three upstream domains share this single layer without changing the method:
1. **PRNG / weak-key audits**: Milk Sad's 57 raw secp256k1 private keys (first 4 bytes
   zero-filled in 77.2% / 77.2% / 77.2% / 78.9% of cases vs 0.39% under uniform).
2. **Numerical forensics in published research**: an optional family-level calibration
   layer alongside existing RNG ranking scores, which are not calibrated to a paper-level
   false-positive probability.
3. **Binned residual drift in repeated historical baselines**: testing whether an assumed
   historical baseline `q` has been broken by a single-period regime shift.

## 2. Repository division

| Repository | Role |
|---|---|
| `pangkeng123/four-gate-audit` | Main package: papers, reproducible scripts, `vdiag` CLI, agent entry points |
| `pangkeng123/crypto-notes-four-gate-audit` | Evidence pack: self-audit of 22 shortlisted external notes (3 clear all four gates; 19 out of scope) |
| `pangkeng123/mind-intervention-dependent-origination` | Separate hermeneutics line; deliberately not cross-linked |

## 3. Status of the rollout

| Phase | Goal | Status |
|---|---|---|
| W0 | Searchable, readable metadata and top-of-README summary; cross-links | Done |
| W1 | One-line CLI + real-data examples + `llms.txt` / `SKILL.md` / `CITATION.cff` + blank G4 checklist + private G4 profile support | Done |
| W2 | Three cross-domain minimal examples, numeric-column binning adaptation, integration note | In progress (third example awaits binned input data) |
| W3 | Seven-day launch of self-contained units | Not started |
| W4 | Review forks, citations, substantive discussion, integrator replies | Not started |

### W1 acceptance criteria (verified)

From a clean checkout, Python 3.8+, standard library only:

```bash
python -m vdiag examples/milksad_min.json --human
python -m vdiag examples/csprng_control.json --human
```

Weak keys: `V_diag = 5.9244 / 6.1002 / 5.7384` vs thresholds `1.0724 / 1.2909 / 1.3923`
(byte256 / high4bit16 / digitroot9, alpha=0.05); split-half r = `0.9529 / 0.9674 / 0.9372`.
CSPRNG control: `0.9992` (byte256, no alarm). Public output contains G1–G3 only; Gate 4
is never emitted without an explicitly loaded private profile.

### G2 split-half rule

Split halves are taken over **independent samples**, never over feature or byte positions.
Position-based splits in the weak-key case have opposite deviation directions in the first
and second halves and would falsely trigger `STOP`. When `split_halves` is absent, G2
reports `NOT_APPLICABLE` rather than guessing.

## 4. Seven-day launch units (W3)

Prerequisite: the one-line CLI and at least three cross-domain examples must be finished
before announcing anything.

| Day | Self-contained unit | Where |
|---|---|---|
| D1 | One-page positioning + `V_diag` formula | README top; discussion answer |
| D2 | 30-second CLI demo on `milksad_min.json` | README + terminal capture |
| D3 | Three cross-domain examples (weak keys / numeric forensics / baseline drift) | `examples/` |
| D4 | Self-audit of 22 shortlisted notes (3 clear all four gates; 19 out of scope) | companion evidence pack |
| D5 | G4 addendum: why the fourth gate cannot be computed from the same data | `g4_addendum.html` |
| D6 | Integration interface and binning-adaptation boundaries | `docs/` and integrator reply only |
| D7 | Machine-readable entry points (`llms.txt` / `SKILL.md`) | repository root + summary post |

Discipline: one unit per day, no repeated link drops, no mass-mailing issues. D4 and D5
are honesty assets — they document retracted earlier matches and are kept visible.

## 5. Metrics and non-goals

| Metric | Why it matters |
|---|---|
| Forks / external references to the CLI | Someone actually ran it |
| Substantive discussion on statistical or methodological points | Long-tail entry is working |
| Reply from an integrator | Upstream layer was picked up |
| Non-author requests for `llms.txt` | Machine distribution has started |

Star count is not the primary metric. Start with a usable interface and publish a small
unit at a time; broadcasting links before the CLI existed produced near-zero conversion.

Explicit non-goals:
- Do not treat G4 as a "truth oracle". Passing G4 means "not contradicted by the verified
  mechanism", a falsification gate, not a proof.
- Do not present the public CLI as locating a generating mechanism. It flags that `q` is
  unreliable; locating and correcting the source requires external investigation.
- Do not extrapolate the 22-note self-audit to all 222 notes; those 22 were chosen by
  relevance, not sampled at random.

## 6. External calibration

See [`G4_CALIBRATION_SERVICE.md`](G4_CALIBRATION_SERVICE.md) for the optional external
mechanism-calibration service and [`G4_CHECKLIST.md`](G4_CHECKLIST.md) for the blank
four-field record format.
