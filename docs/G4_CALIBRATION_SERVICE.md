# External G4 calibration service

`V_diag` is an analytic, oracle-free warning that the null distribution `q` assumed by an
investigator is unreliable for a given dataset. It does **not** identify the generating
mechanism, and it cannot be turned into a mechanism verdict from the same binned counts.

Gate 4 (G4) is where the analyst records the external mechanism facts that no internal
statistic can supply:

| # | Field | Content |
|---|---|---|
| M1 | Mechanism facts M | Independent evidence of how the data were generated (source code, disclosure, physical process, measurement instrument) |
| M2 | Null derived from M, `q_M` | The null implied by M, and whether `Delta(q_M, q)` aligns with the direction of the `V_diag` alarm |
| M3 | Independent controls | At least one negative control from a different source that should NOT be flagged under M |
| M4 | Scope & failure conditions | Where the check applies, what binning was used, and what would invalidate the conclusion |

The blank record format is in [`G4_CHECKLIST.md`](G4_CHECKLIST.md). An optional, fee-based
calibration engagement helps produce that record for a specific dataset and rewrite the
binning scheme when moving out of the validated byte-level setting.

## What is provided

| Tier | Deliverable | Fit |
|---|---|---|
| **L1 — Calibration review** | A completed M1–M4 private profile for one dataset, one annotated diagnostic run, and a short written justification | The client already has mechanism facts and independent controls and needs the record written down |
| **L2 — Full external calibration** | Mechanism fact gathering; derivation of `q_M` and direction check against `Delta(q_M, q)`; negative-control design and calibration; domain-specific binning adaptation (e.g. instrument resolution for raw numeric columns); minimal breaking test vectors; private profile and auditable result | Medical numeric forensics, PRNG / weak-key audits, experimental data integrity checks |
| **L3 — Ongoing monitoring** | Multi-batch `V_diag` tracking, versioned G4 records, drift alerts on new batches, and a change log for any manual threshold adjustment | Data pipelines or research programs requiring longitudinal checks |

## Fees

List prices are in **USD**; fixed scope, fixed fee, **not hourly**. For clients settling in
mainland China, the CNY equivalent is calculated at the spot rate on the invoice date.

| Tier | Fee | Turnaround | Billing terms |
|---|---|---|---|
| **L1 — Calibration review** | **US$450** / dataset | 2–3 business days | Invoiced on delivery (no deposit) |
| **L2 — Full external calibration** | **from US$2,500** / engagement | 3–5 business days | 50% deposit, 50% on delivery |
| **L3 — Ongoing monitoring** | **US$600–1,000 / month** | rolling, quarterly commitment | Monthly in advance |

Add-ons, agreed in writing before work starts:

- Rush delivery (**+30%**): compressed turnaround or weekend work.
- Additional dataset or additional mechanism hypothesis: **US$200–300** each.
- One revision round is included per deliverable; scope extensions are quoted separately.
- L2 is quoted "from" because binning adaptation and control design depend on the
  instrument resolution and dataset structure; the final fixed fee is confirmed after a
  short scoping note.

**What the fee does not buy.** The fee is independent of the outcome. G4 is a falsification
gate, so an engagement may legitimately end at "M1 unavailable" or "no specificity without
M3" and is billed the same. No tier guarantees a passing verdict, changes the analytic
formula, or hides a switch that would make a public result look different.

## Payment

Payment rails are agreed per engagement; no account details are published in this repository.

- **USD settlement:** international bank transfer / wire to an overseas USD account, or
  another mutually agreed USD rail (for example PayPal or Payoneer). The maintainer can
  receive USD directly; preferred rail and invoicing details are exchanged privately after
  scope is confirmed.
- **CNY settlement:** Alipay, WeChat Pay, or domestic bank transfer at the spot rate on the
  invoice date.
- **GitHub Sponsors is not a payment channel for this service.** GitHub is used for
  scoping and issues only; sponsor buttons are not enabled for receiving these fees.

Before invoicing, send a short scoping note covering the dataset, the assumed null `q`,
what independent mechanism evidence is already available, and the desired turnaround.

## Contact

Open an issue in this repository or reach the maintainer via GitHub (`pangkeng123`), with
a one-paragraph description of the dataset, the assumed null `q`, and what independent
mechanism evidence is already available.

## Boundaries and integrity rules

- **The public CLI and the paper numbers stay free and independently reproducible.**
  No paid tier changes the analytic formula or hides a switch that would make a public
  result look different.
- **This is a calibration and documentation service, not a verdict service.** Passing G4
  means "not contradicted by the verified mechanism and controls" — a falsification gate,
  not a certificate of truth. No tier guarantees a particular outcome.
- **No M1 -> no claim; no M3 -> no specificity.** If mechanism facts or independent
  controls are unavailable, the engagement stops at a warning rather than producing a
  finding.
- **Manual threshold adjustments are always echoed as `manual_knobs`** in profile-based
  runs, so any human adjustment is auditable. Private profiles are gitignored and never
  shipped with this package.
- **Recursion terminates at raw data.** When an external paper or note is used as
  mechanism evidence, that source's own mechanism assumptions must also clear G4; the
  chain ends at raw data, source code, and controls, not at an authority.

See [`ROLLOUT_PLAN.md`](ROLLOUT_PLAN.md) for the public release plan and
[`G4_CHECKLIST.md`](G4_CHECKLIST.md) for the blank template.
