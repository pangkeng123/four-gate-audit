---
name: four-gate-audit
description: Repository-level agent entry for the null-distribution misspecification self-check. This skill should be used before interpreting any high-dimensional screening, BH-FDR, split-half stability, chi-square residual, or binned-count result that relies on an assumed null q. It enforces ask-first, stop-at-first-failure discipline and treats the CLI as an optional numerical appendix.
agent_created: true
---

# Repository agent entry: checklist first, CLI last

This repository's deliverable is a discipline for deciding when to stop, not a detector
and not a pip package. Before running `python -m vdiag`, read and fill
[`docs/NULL_MISPECIFICATION_CHECKLIST.md`](docs/NULL_MISPECIFICATION_CHECKLIST.md)
([中文版](docs/NULL_MISPECIFICATION_CHECKLIST_ZH.md)) — §0 through G4 in order, stopping
at the first failed premise. Outcomes are `PROCEED` / `STOP` / `OUT OF SCOPE`, never
"the finding is true" and never "the data were fabricated". No mechanism-derived `q_M`
is needed to complete the checklist; `q_M` is only needed to make a mechanism claim.

For a self-contained, distributable agent skill (with bundled checklist, blank record
template and worked positive/negative cases), use
[`skills/null-misspecification-check/SKILL.md`](skills/null-misspecification-check/SKILL.md).
To install locally, copy that directory into `~/.workbuddy/skills/` or
`<project>/.workbuddy/skills/`. It has no Python dependency to install; the numerical
appendix uses the standard library only.

## Hard boundaries
- Never validate `q` using `q` itself or the same binned counts under test.
- Never run with a guessed uniform `1/k` and announce a discovery.
- An alarm means only "the assumed `q` is unreliable" — never a mechanism or misconduct claim.
- Public CLI emits G1–G3 only; external mechanism calibration (G4) stays in a gitignored
  private local profile (`python -m vdiag --init-profile`, blank template in
  [`docs/G4_CHECKLIST.md`](docs/G4_CHECKLIST.md)).

## Trust basis
Worked positive case (Milk Sad weak keys), deliberate-stop negative case (FSP1 *Nature*
audit), synthetic teaching case, and the public retraction of 19 of 22 earlier matches
are documented in
[`skills/null-misspecification-check/references/cases.md`](skills/null-misspecification-check/references/cases.md).
