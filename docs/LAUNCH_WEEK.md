# Launch Week (W3): seven self-contained units

Start date: 2026-12-27. Prerequisites (W0–W2) are complete: one-line CLI, three
cross-domain examples, `llms.txt` / `SKILL.md` / `CITATION.cff`, and all domain
adaptation notes are live.

**Discipline:** one unit per day; never re-drop the same link on consecutive days;
no mass-mailing issues; no @-mentions or pressure on upstream authors. D4 and D5
are honesty assets — keep the retracted matches visible.

**Standing caveat (copy into every external post):**
> `V_diag` flags that the assumed null `q` is unreliable. It does not identify the
> generating mechanism and does not prove a finding. G4 is an external falsification
> gate, never computed from the same binned counts.

---

## D1 — Positioning + `V_diag` formula (2026-12-27)

**Unit:** one-page positioning statement and the analytic statistic.
**Where:** README top (already live), GitHub Release `v0.1.0-launch-d1`, and one
external answer/post using the text below.

**English, ready to paste (X / HN / GitHub):**

> Pre-flight null check for high-dimensional screening. Given binned counts `c` and the
> null `q` you assumed, `V_diag = sqrt(chi2_pool/(k-1))` with analytic threshold
> `v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))` tells you whether your FDR is trustworthy
> *before* you run the screen. G1 (BH-FDR), G2 (split-half stability) and G3 (effect
> size) all pass on a false signal when `q` is wrong. Oracle-free, standard library only:
> `python -m vdiag examples/milksad_min.json --human`
> https://github.com/pangkeng123/four-gate-audit

**中文，可直接贴（知乎回答末尾 / 想法）：**

> 高维筛查里有个上游缺口：FDR、分半稳定、效应量这三道内部检验，全都建立在「你假设的零分布 q 是对的」这个前提上；q 一旦设错，它们会一起通过同一个假信号。我做了一个起飞前检查 `V_diag`：只用观测分箱和假设的 q，不偷看真实生成机制，解析阈值 `v_α = √(χ²_{k−1,1−α}/(k−1))` 只由 (k, α) 决定，一行 `python -m vdiag` 就能跑，纯标准库、零依赖。它只报「q 不可靠」，不定性来源；机制核对（G4）必须靠外部证据，不能从同一批数据里自证。
> https://github.com/pangkeng123/four-gate-audit

**Asset:** [`README.md`](../README.md) top section (checklist first, CLI as optional
appendix); [`docs/NULL_MISPECIFICATION_CHECKLIST.md`](NULL_MISPECIFICATION_CHECKLIST.md)
/ [`中文版`](NULL_MISPECIFICATION_CHECKLIST_ZH.md); formula derivation in
`manuscript/oracle_free_diagnostic.tex` (Theorem 1 / Theorem 2 / Corollary 5).

---

## D2 — 30-second CLI demo (2026-12-28)

**Unit:** one command, real output, no install.
**Where:** README + terminal capture [`docs/assets/d2_cli_demo.svg`](assets/d2_cli_demo.svg).

```bash
python -m vdiag examples/milksad_min.json --human
```

Real output on 57 Milk Sad weak secp256k1 keys (32 byte positions, k = 256/16/9,
alpha = 0.05): `V_diag = 5.9244 / 6.1002 / 5.7384` against thresholds
`1.0724 / 1.2909 / 1.3923`; split-half `r = 0.9529 / 0.9674 / 0.9372`.
CSPRNG control (same sample size): `0.9992 / 1.1793 / 1.3415`, no alarm.

**English, ready to paste:**

> 30 seconds, zero dependencies: `python -m vdiag examples/milksad_min.json --human`.
> Weak keys: V_diag 5.9244 / 6.1002 / 5.7384 vs analytic thresholds 1.0724 / 1.2909 /
> 1.3923. True-random control: 0.9992, no alarm. Public CLI emits G1–G3 only; the
> mechanism gate stays in a private local profile and is never shipped.
> https://github.com/pangkeng123/four-gate-audit

**中文，可直接贴：**

> 一行命令、零依赖跑出真实数据判词：`python -m vdiag examples/milksad_min.json --human`。57 个弱私钥在三种分箱下 V_diag = 5.9244 / 6.1002 / 5.7384，解析阈值 1.0724 / 1.2909 / 1.3923，全部报警；同样本量的真随机对照 0.9992 不报。公开 CLI 只出 G1–G3，涉及外部机制的第 4 门留在本地私有 profile，不随包发布。
> https://github.com/pangkeng123/four-gate-audit

**Asset provenance:** SVG generated from live CLI stdout by
[`tools/make_d2_demo_svg.py`](../tools/make_d2_demo_svg.py) — no hardcoded numbers.

---

## D3 — Three cross-domain examples (2026-12-29)

**Unit:** the same diagnostic on three unrelated domains, proving this is an upstream
layer rather than a vertical trick.

| Case | File | Data | Result |
|---|---|---|---|
| Weak keys | `examples/milksad_min.json` | Real, 57 secp256k1 keys | `5.9244 / 6.1002 / 5.7384`, alarm |
| Numeric column | `examples/medical_numeric_binning.json` | **Labelled synthetic** (seed `20261226`) | Misspecified `q`: `3.9543` vs `1.3711`; calibrated control `0.8975` |
| Baseline drift | `examples/digitroot_drift.json` | Real, 309 settled matches / 24 dates | Holdout compatible (`0.5625` / `0.8995`); single-day alarm (`1.6148` / `1.4268`) |

**English, ready to paste:**

> Same null check, three domains: weak secp256k1 keys (real), instrument-resolution
> numeric columns (labelled synthetic, showing G1–G3 all pass while `q` is still wrong),
> and 24-day odds-root baselines (real: multi-day aggregates stay compatible while
> single-day regime shifts break `q`). One CLI, one analytic threshold.
> https://github.com/pangkeng123/four-gate-audit/tree/main/examples

**中文，可直接贴：**

> 同一个 `V_diag`，横跨三个领域：① 57 个弱私钥（真实数据，全报警）；② 按仪器分辨率分箱的数值列（明确标注合成教学样例，演示 G1–G3 全过但 q 仍错）；③ 24 个开奖日的赔率数字根（真实数据，多日聚合与历史基线兼容，但单日风格切换能打穿 q）。这证明它是筛查上游的一层，不是某个垂直行业的经验口诀。
> https://github.com/pangkeng123/four-gate-audit/tree/main/examples

**Assets:** `examples/`; adaptation notes
[`docs/NUMERIC_BINNING_ADAPTATION.md`](NUMERIC_BINNING_ADAPTATION.md) and
[`docs/DIGITROOT_DRIFT.md`](DIGITROOT_DRIFT.md). Keep the synthetic label visible.

---

## D4 — Self-audit of 22 shortlisted notes (2026-12-30)

**Unit:** honesty asset — retracting my own earlier matches.
**Where:** companion evidence pack
[pangkeng123/crypto-notes-four-gate-audit](https://github.com/pangkeng123/crypto-notes-four-gate-audit)
and one external answer.

**Standing wording:** `out of scope` / 「不适用（机制不同构）」, never `fail` / 「不通过」.
Scope: 22 notes shortlisted by relevance from 222; not a random sample, no
extrapolation to the full repository, no judgement on the notes' theorems.

**Result:** all 22 clear G1; 3 clear all four gates (000037, 000011, 000131);
1 stops at G2 (000090); 16 at G3; 2 at G4 (000091, 000201). Follow-up G4 stress
test on the 16: 16/16 still out of scope; 2 retain limited citing value.
Earlier 19/22 "matches" and the A/B/C routes are **retracted**, not quietly deleted.

**English, ready to paste:**

> I shortlisted 22 notes to improve my diagnostic. My own four gates rejected 19 of
> them — as out of scope for integration, not as wrong. All 22 pass G1; 3 clear all
> four gates and none adds a runnable statistic. My earlier 19/22 match claim and
> three integration routes are retracted and kept visible.
> https://github.com/pangkeng123/crypto-notes-four-gate-audit

**中文，可直接贴：**

> 我从 222 篇里按相关性挑了 22 篇，想给自己诊断量补零件；拿自己的四道门扫完，G1 全过，四门全过只有 3 篇，19 篇不适用（机制不同构，不是判人家定理错）。我上一轮写下的 19 篇匹配和三条落地路线全部撤回，撤回记录留在仓库里，没有偷偷删掉。
> https://github.com/pangkeng123/crypto-notes-four-gate-audit

---

## D5 — G4 addendum: why the fourth gate cannot be self-computed (2026-12-31)

**Unit:** the most frequently questioned point, addressed head-on.
**Where:** [`g4_addendum.html`](https://github.com/pangkeng123/crypto-notes-four-gate-audit/blob/main/g4_addendum.html)
in the evidence pack + external discussion reply only.

**Core:** G4 asks whether `q` comes from the correct data-generating mechanism M.
Using the same `q` or the same binned counts to certify `q` is circular. G4 therefore
needs M1 (mechanism facts), M2 (`q_M` derived from M), M3 (independent negative
controls), M4 (scope and failure conditions) — written down in a private local
profile, never inferred from the counts being tested. G4 is a falsification gate:
passing means "not contradicted by verified mechanism", not "true". Recursion
terminates at raw data, generator code and controls, not at a citation.

**English, ready to paste:**

> You cannot validate a null distribution using the null itself. G1–G3 are all
> conditional on `q`; G4 is the external falsification gate, recorded as
> mechanism facts → `q_M` → independent controls → scope and failure conditions.
> It is human-set and revisable, so the record is mandatory — otherwise it
> degenerates into "I say so". Blank checklist:
> https://github.com/pangkeng123/four-gate-audit/blob/main/docs/G4_CHECKLIST.md

**中文，可直接贴：**

> 零分布对不对，没法靠零分布自己证明，也不能拿同一批分箱数据自证。前 3 门都是「给定 q 之后」的内部检验；第 4 门要的是外部机制事实，按「机制事实 → 由机制导出的 q_M → 独立阴性对照 → 有效范围与失效条件」四栏写下来留痕。它是证伪门不是证实门，可以随新证据改，但不能随心情改。
> https://github.com/pangkeng123/four-gate-audit/blob/main/docs/G4_CHECKLIST.md

---

## D6 — Integration interface and binning-adaptation boundaries (2027-01-01)

**Unit:** how another tool can use `V_diag` without overclaiming.
**Where:** [`docs/NOFAKE_INTERFACE.md`](NOFAKE_INTERFACE.md),
[`docs/NUMERIC_BINNING_ADAPTATION.md`](NUMERIC_BINNING_ADAPTATION.md);
integrator reply only if there is an actual reply — no mass posting.

**Boundary headline:** `V_diag` is a family-level sentinel before原件级 review.
It cannot locate a specific cell, row or lane; deterministic cell-by-cell copies
and image registration need original-source verification. Conversely, non-cellwise
hand-smoothed anomalies that match no common PRNG are `V_diag`'s coverage area —
only when a mechanism-derived `q_M` and independent controls exist. No tool
endorses the other; never borrow an upstream hit rate as a G4 yardstick.

**English, ready to paste:**

> A null check belongs upstream of source-record-level forensics: `V_diag` flags
> "this family of binned counts is incompatible with the assumed `q`" and prioritises
> review; it cannot name the cell or lane that was copied. Numeric columns need
> instrument-resolution binning and a mechanism-derived `q_M`, plus independent
> negative controls. No endorsements between tools, no borrowed false-positive rates.
> https://github.com/pangkeng123/four-gate-audit/blob/main/docs/NOFAKE_INTERFACE.md

**中文，可直接贴：**

> 分布哨兵和原件级终审是前后手：V_diag 只能报「这一族分箱与假设的 q 不兼容」，定位不到具体哪一格、哪条泳道被复制；原件逐格复算靠坐标和复算定性。反过来，非逐格重复、也匹配不上常见 PRNG 的分布异常是 V_diag 的覆盖区，但前提是能导出机制 q_M 并有独立阴性对照。两者互不背书，不能互借误报率。
> https://github.com/pangkeng123/four-gate-audit/blob/main/docs/NOFAKE_INTERFACE.md

---

## D7 — Machine-readable entry points + summary post (2027-01-02)

**Unit:** `llms.txt` / `SKILL.md` / `CITATION.cff` and one consolidated recap.
**Where:** repository root + a single summary post (do not repeat the D1–D6 text).

**English, ready to paste:**

> Seven days, one unit a day: positioning and analytic threshold, 30-second CLI
> demo, three cross-domain examples, retraction of my own 22-note shortlist, the
> external-mechanism gate, integration boundaries, and machine-readable entry points
> (`llms.txt`, `SKILL.md`, `CITATION.cff`) so coding agents can pick up the
> pre-flight check directly. Public CLI stays free, reproducible and standard-library
> only; optional external calibration is documented separately.
> https://github.com/pangkeng123/four-gate-audit

**中文，可直接贴：**

> 七天连发收尾：一句话定位与解析阈值 → 30 秒 CLI 演示 → 三个跨领域样例 → 撤回自己 22 篇候选的留痕 → 为什么第 4 门不能用数据自证 → 与原件级核查的接口边界 → `llms.txt` / `SKILL.md` / `CITATION.cff` 机器可读入口，让 AI 编程助手能直接调用这个起飞前检查。公开 CLI 永久免费、纯标准库可复现；外部机制标定是另一条可选服务，不混进代码。
> https://github.com/pangkeng123/four-gate-audit

---

## Execution log

| Day | Date | Status | External anchor |
|---|---|---|---|
| D1 | 2026-12-27 | Published | Release `v0.1.0-launch-d1` |
| D2 | 2026-12-28 | Prepared | `docs/assets/d2_cli_demo.svg` |
| D3 | 2026-12-29 | Prepared | `examples/` (3 cases) |
| D4 | 2026-12-30 | Prepared | evidence pack |
| D5 | 2026-12-31 | Prepared | `g4_addendum.html` |
| D6 | 2027-01-01 | Prepared | `docs/NOFAKE_INTERFACE.md` |
| D7 | 2027-01-02 | Prepared | root entry points |
