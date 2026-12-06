# Where do false signals die? A four-gate audit of null-distribution misspecification in high-dimensional screening

**Short Communication — submission draft for *Statistical Science***

> Target section: Short Communications (upper bound 10 pages including references).
> Author: Ling Zhang (张玲), Independent Scholar (独立学者).
> Correspondence: 123533586@qq.com.
> Word count and page estimate: see `StatisticalScience_SC_投稿说明.md`.

---

## Abstract

Multiple-testing correction, effect-size thresholds and independent replication are widely treated as a sequence of guarantees against false discovery. We ask what happens when the null distribution itself is wrong. In a controlled experiment we plant a signal whose null distribution is misspecified and follow it through four screening gates. The signal passes false-discovery-rate correction, a within-sample stability check and a standardized effect-size threshold with probabilities near one; more surprisingly, it also passes an independent-sample replication check in 300 of 300 runs. Only an explicit check of the mechanism generating the null distribution removes it. We further show that the common effect-size rule $V=\sqrt{\chi^2/n}$ is not a fixed yardstick: under the null its expectation is $\sqrt{(k-1)/n}$, so a fixed cutoff of 0.03 admits 100% of pure noise when $k=256$ and rejects 100% of it when $k=9$ at large $n$. A standardized version, $V_{\mathrm{norm}}=\sqrt{\chi^2/(k-1)}$, has null mean 0.976--1.007 across 16 designs. We conclude that mechanism checking is not an optional refinement but the only gate that fails a "perfect-looking" false signal, and that within-sample stability must be named and used as a low-cost screen rather than as a substitute for replication.

**Key words:** false discovery rate; null distribution; misspecification; replication; robustness screening; multiple testing.

---

## 1. Introduction

In high-dimensional screening, statistical significance is not the same as a real signal. Multiple testing inflates false positives, effect sizes shrink out of sample, and null distributions are frequently assumed rather than verified. A decade of meta-science has produced a broadly shared response: no single filter is sufficient; reliability should be assessed by an ordered sequence of checks [[1](#ref1), [2](#ref2)].

The sequence matters because the checks have very different costs. Replicating a study in a new sample is expensive; checking the internal consistency of reported statistics is nearly free. Nuijten's four-step robustness check exploit this ordering, placing replication last and cheap screens first [[3](#ref3)]. Harvey, Sancetta and Zhao argue that valid inference in factor screening must clear three barriers—dependence across tests, correct specification of the null, and sample-selection bias—and show that treating 29,314 correlated candidates as independent raises the estimated proportion of true signals from about 5% to about 41% [[4](#ref4)].

What these frameworks share is a premise: the null distribution is a known yardstick against which data are measured. We study the case in which the yardstick is wrong. Our question is deliberately narrow: *if a false signal is generated under mechanism A but evaluated against the null of mechanism B, at which gate does it die?*

We report three findings. First, in 300 independent runs such a signal passes BH-FDR correction, a within-sample stability screen and a standardized effect-size threshold essentially always, and passes a genuine independent-sample replication check in all 300 runs; it is stopped only by checking where the null came from. Second, the effect-size rule used in our earlier framework is not a fixed scale: under the null its expectation grows as $\sqrt{(k-1)/n}$, so a fixed cutoff changes from always rejecting to always accepting depending only on $k$ and $n$. Third, the cheap stability screen is genuinely cheap but genuinely fallible: under a batch effect it passes while independent replication fails in 183 of 300 runs, and under small effects it fails while replication passes in up to 54 of 300.

We do not propose a new test. The four components—BH correction, split-half stability, a standardized effect size and a mechanism check—are all existing tools. Our contribution is the empirical order in which a false signal survives them, and the resulting claim that the last gate is indispensable.

---

## 2. A four-gate screen

We consider $m$ simultaneous goodness-of-fit tests on categorical counts, with $k$ cells and $n$ observations per test. Each test is passed through four gates in order; failure stops the sequence, and the gate at which a claim stops is reported.

| Gate | Name | Criterion | Cost |
|---|---|---|---|
| G1 | Statistical significance | BH-FDR $\le q$ ($q=0.05$); BY or max-T reported in parallel under dependence | very low |
| G2 | Split-half stability | Pearson correlation of residual vectors from two random halves of the same sample, $r>0.20$ | low |
| G3 | Substantive magnitude | $V_{\mathrm{norm}}=\sqrt{\chi^2/(k-1)}\ge V_{\mathrm{norm}}^{*}$, threshold from calibration | low |
| G4 | Mechanism validity | The null distribution is derived from the correct data-generating mechanism | high |

**Table 1.** The four gates, in increasing order of cost. Failure at any gate stops the screen.

Two features of this ordering require explicit comment.

**G2 is a reliability screen, not a replication.** It splits one sample into two halves and asks whether the pattern of deviations is internally consistent. Under the terminology of reproducibility, replicability and analytical robustness [[5](#ref5)], this is neither a re-analysis of the same data nor a test on a new sample; it is split-half reliability. We therefore write

> *This gate assesses the internal consistency of the deviation pattern across two random halves of the same sample; it is a low-cost reliability screen, not an independent replication.*

Its role is to discard unstable claims before replication resources are spent, mirroring the motivation of Nuijten's first step [[3](#ref3)]. Section 3 shows that this role has both a false-positive and a false-negative boundary.

**G3 is an effect-size threshold, not independent evidence.** $V_{\mathrm{norm}}$ is a monotone transform of the same $\chi^2$ statistic that supplies the G1 p-value, so G1 and G3 are not independent confirmations. G3 is retained because a p-value can be extremely small while the underlying deviation is practically negligible, a situation that arises routinely at large $n$. We state this redundancy explicitly rather than presenting G3 as additional evidence.

Finally, the family of candidate tests must be fixed before looking at the data. Otherwise the screen itself becomes a new forking path [[6](#ref6)]; a preregistered family list accompanies the simulations.

---

## 3. Experiment 1: can a misspecified signal survive replication?

### 3.1 Design

We simulate counts on $k=16$ cells, $n=2000$ observations per sample, and 300 independent replications per scenario. Four scenarios are contrasted.

- **S1, stable true deviation.** Sampling probabilities are $p_i\propto(1+\theta s_i)$ with $s_i=\pm1$ on alternating cells and $\theta=0.15$; the null is uniform and therefore correctly specifies the mechanism.
- **S2, batch effect.** Two independent samples are drawn with opposite deviation directions. The pooled sample shows a consistent pattern, but the mechanism is not reproducible in a new sample.
- **S3, small true deviation.** As S1 with $\theta\in\{0.01,0.02,0.04,0.06,0.08,0.10,0.15\}$, to locate the range where G2 and replication disagree.
- **S4, null misspecification.** Observations are drawn from mechanism A (a two-group probability vector), while the null is set to mechanism B (uniform). No real deviation exists under the stated null; every "signal" is an artefact of the wrong yardstick.

For every replication we compute (i) split-half correlation $r_{\text{split}}$ from two halves of sample A, (ii) replication correlation $r_{\text{rep}}$ between independent samples A and B, and (iii) a chi-square p-value for sample B. Following Nosek and Errington [[5](#ref5)], we require a replication to satisfy both $r_{\text{rep}}>0.20$ and $p_B<0.05$; otherwise S4 would pass automatically and the experiment could not demonstrate the necessity of G4.

### 3.2 Results

| Scenario | split pass / rep pass | split pass / rep fail | split fail / rep pass | split fail / rep fail | agreement |
|---|---|---|---|---|---|
| S1 stable true deviation | 296 | 0 | 4 | 0 | 0.987 |
| S2 batch effect | 2 | **183** | 1 | 114 | 0.387 |
| S3 small effect, $\theta=0.08$ | 112 | 93 | **54** | 41 | 0.510 |
| S4 null misspecification | **300** | 0 | 0 | 0 | 1.000 |

**Table 2.** Cross-classification of the split-half screen (G2) against independent replication, 300 runs per scenario. Bold entries are the two failure modes of G2 and the decisive S4 result.

**Figure 1.** Pass rates at the four gates under S4 (solid) and S1 (dashed). The misspecified signal passes G1--G3 in 300/300 runs and is removed only by G4; the true deviation passes all four.

**Figure 2.** Split-half correlation $r_{\text{split}}$ against independent replication correlation $r_{\text{rep}}$, one point per run, 300 runs per panel. Dashed lines are the 0.20 cutoffs; shaded quadrants are the two failure modes of G2. S2 places 183 runs in the upper-left quadrant (split-half passes, replication fails); S3 places 54 in the lower-right; S4 places all 300 in the upper-right, and G4 rejects all of them.

Figure 2 shows the geometry behind Table 2: the S2 cloud straddles the vertical cutoff with 183 runs above it but almost no correlation across samples, while the S4 cloud is tight in the upper-right corner. A screen cannot separate that cloud from a genuine effect using within-sample information alone.

Three conclusions follow.

*G2 can be fooled by structure that is real but local.* Under S2, 183 of 300 runs pass the split-half screen yet fail independent replication: the two halves of one sample share a batch artefact that a new sample does not. The split-half correlation is 0.238, above the 0.20 cutoff, while the replication correlation is $-0.021$.

*G2 can also reject a replicable effect.* Along the S3 gradient, runs with independent replication passing but split-half failing rise from 2/300 at $\theta=0.01$ to 54/300 at $\theta=0.08$, before disappearing at $\theta=0.15$. The screen is a trade-off, not a conservative lower bound on replication.

*Misspecification passes everything except G4.* In S4, split-half correlation is 0.956 and replication correlation is 0.977; all 300 runs pass both, and all 300 also pass G1 and G3. Adding a 256-cell variant with 100 runs reproduces the result (100/100 double passes). Independent replication, the strongest and most expensive gate in common practice, is not a defence against a wrongly specified null. Checking the mechanism is: once the null is replaced by the distribution generated by mechanism A, all 300 signals vanish.

This is the central finding of the paper. The result is not that a particular test is weak, but that a null distribution shared by every stage of a screening sequence can make all stages agree on a fiction.

---

## 4. Experiment 2: calibrating the effect-size gate

Our earlier framework used $V=\sqrt{\chi^2/n}$ with a fixed cutoff of 0.03. Under the null, $E[\chi^2]\approx k-1$, so $E[V]\approx\sqrt{(k-1)/n}$: the statistic drifts with both the number of cells and the sample size and is not a fixed scale. We simulated 16 designs, $k\in\{9,16,58,256\}$ and $n\in\{800,5000,50000,227294\}$, with 30--200 null replications each, and planted deviations of six strengths to obtain FPR--TPR curves.

The fixed cutoff behaves as follows. At $k=9$, $n=227294$, its null acceptance rate is 0%; at $k=256$, $n=800$, it is 100%. At $k=256$, $n=227294$, pure noise has $V\approx0.0334$ and therefore passes the 0.03 rule essentially always; the corresponding Youden $J$ is zero, so the rule has no discriminating power in that design.

The normalized statistic $V_{\mathrm{norm}}=\sqrt{\chi^2/(k-1)}$ has null mean between 0.976 and 1.007 across all 16 designs, independent of $n$ and $k$. Youden-optimal thresholds range from 1.04 to 1.66, increasing slowly with $k$ and stable in $n$. We therefore replace the fixed rule by $V_{\mathrm{norm}}\ge V_{\mathrm{norm}}^{*}$, with $V_{\mathrm{norm}}^{*}$ read from the calibration curve for the design at hand.

**Figure 3.** (A) ROC curves of $V_{\mathrm{norm}}$ for two contrasting designs; circles mark Youden-optimal operating points and the cross marks the fixed 0.03 rule in the $k=256$, $n=227294$ design (FPR = TPR = 1, $J=0$). (B) Null acceptance rate of the fixed 0.03 rule in all 16 $(k,n)$ designs: red means pure noise is always accepted, white means it is always rejected.

Figure 3B makes the failure of the fixed yardstick visible as a design-dependent pattern: along the $k=256$ row the rule accepts 100% of null samples at every sample size, while along the $k=9$ row it accepts 100% at $n=800$ and 0% at $n\ge 50000$. The ROC curves in Figure 3A retain useful discrimination in the same designs once the statistic is normalized.

One consequence is worth recording because it corrects an earlier reading of our own data. In a 227,294-address study, a layer we described as "just above the effect-size threshold" had $V=0.0335$; this value is in fact the null expectation for $k=256$ at that sample size. That layer was rejected by G1 ($p=0.487$), not by G3. The overall screen was unaffected, but the attribution matters.

---

## 5. Experiment 3: dependence between tests

The gates are applied to families of tests that are not independent. Using a equicorrelated Gaussian copula we varied $\rho\in\{0,0.3,0.6,0.9\}$ and the number of tests $m\in\{25,100,1000\}$, and compared BH [[7](#ref7)], Benjamini--Yekutieli (BY) [[8](#ref8)] and a max-T permutation rule. An empirical probe on 20,000 real addresses gave residual correlations of 0.670, 0.700 and 0.723 among the three observation layers, confirming that dependence is substantive.

At $\rho=0.9$, $m=1000$, under the global null, false-positive rates were 0.0211 (BH), 0.0000 (BY) and 0.0030 (max-T); with $\pi_1=0.20$, the corresponding true-positive rates were 0.345, 0.158 and 0.370. Under all three corrections the qualitative conclusion of Experiment 1 is unchanged: a misspecified signal is stopped only by G4. Automated versions of G4 based on an empirical null remain out of reach for now: the Storey estimate $\hat\pi_0$ [[9](#ref9)] was contaminated to 0.65 under $\rho=0.9$ where it should be near one, so an off-the-shelf empirical-null estimate cannot be inserted into G4 without a dependence-corrected version.

---

## 6. A real-data check

As a limited illustration we applied the screen to 227,294 published weak-PRNG Bitcoin addresses and to an equal number of controls generated from uniform 20-byte payloads with correct base58check encoding. At the base58 character layer both groups produced apparent signals, which G4 identified as an artefact of the encoding: character frequencies are not uniform. At the decoded hash160 byte layer both groups were indistinguishable ($p=0.487$ and $0.749$; $V=0.0335$ and $0.0325$), and the effect size fell by a factor of 36 between layers. The practical implication is narrow but concrete: entropy defects in key generation are erased by hashing, so key quality cannot be audited from on-chain addresses. We report this case only to show that the gates behave as intended on real data; the controlled experiments above carry the argument.

---

## 7. Discussion

The ordering of the gates is now empirically grounded. Multiple-testing correction, internal stability and effect size all reduce false positives in ordinary settings, and our earlier simulations show a fall from 7.14% under naive $p<0.05$ to 1.61% under the full screen with detection unchanged. But when the null is misspecified, all three agree with the false signal, and independent replication agrees as well. Harvey, Sancetta and Zhao place null specification among the first barriers to valid inference [[4](#ref4)]; our result supports a complementary placement: because it is costly and requires knowledge of the generating mechanism, mechanism checking is best used as the final gate, and it cannot be omitted.

Three limitations should be stated. G2 measures split-half reliability and must not be reported as replication; Experiment 1 quantifies both of its error modes. G3 shares its underlying statistic with G1 and contributes a substantive threshold, not an independent confirmation. G4 currently requires a human judgement about where the null came from; automation via empirical nulls [[10](#ref10)], conformal p-values or SENS-type procedures is a natural next step, but Experiment 3 shows why a naive empirical null is unsafe under strong dependence.

Finally, the screen is designed for high-dimensional screening where replication is expensive and the family of tests can be registered in advance. It is not intended for low-powered exploratory studies with small test families, where specification curves and preregistration are more appropriate [[6](#ref6)]. A framework is falsifiable: if a misspecified signal is found that passes G4 under a correctly identified generating mechanism, the central claim of this paper is wrong.

---

## References

<a id="ref1"></a>[1] Ioannidis, J. P. A. (2005). Why most published research findings are false. *PLoS Medicine* 2(8): e124.

<a id="ref2"></a>[2] Goeman, J. J. and Solari, A. (2011). Multiple testing for exploratory research. *Statistical Science* 26(4): 584--597.

<a id="ref3"></a>[3] Nuijten, M. B. (2020). *Four-Step Robustness Check*. NWO Veni project description; see also metascience presentation "Checking Robustness in 4 Steps" (2019).

<a id="ref4"></a>[4] Harvey, C. R., Sancetta, A. and Zhao, Y. (2026). *What threshold should be applied to tests of factor models?* NBER Working Paper 34898.

<a id="ref5"></a>[5] Nosek, B. A. and Errington, T. M. (2020). What is replication? *PLoS Biology* 18(3): e3000691.

<a id="ref6"></a>[6] Simonsohn, U., Simmons, J. P. and Nelson, L. D. (2020). Specification curve analysis. *Nature Human Behaviour* 4: 1208--1214.

<a id="ref7"></a>[7] Benjamini, Y. and Hochberg, Y. (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society, Series B* 57(1): 289--300.

<a id="ref8"></a>[8] Benjamini, Y. and Yekutieli, D. (2001). The control of the false discovery rate in multiple testing under dependency. *Annals of Statistics* 29(4): 1165--1188.

<a id="ref9"></a>[9] Storey, J. D. (2002). A direct approach to false discovery rates. *Journal of the Royal Statistical Society, Series B* 64(3): 479--498.

<a id="ref10"></a>[10] Efron, B. (2004). Large-scale simultaneous hypothesis testing: the choice of a null hypothesis. *Journal of the American Statistical Association* 99(465): 96--104.

<a id="ref11"></a>[11] Hemerik, J. and Koning, A. (2026). Choosing alpha post hoc: the danger of multiple standard significance thresholds. *Statistical Science* 41(1): 222. Short Communications.

<a id="ref12"></a>[12] Cramér, H. (1946). *Mathematical Methods of Statistics*. Princeton University Press.

---

**Data and code availability.** All simulations are reproducible with fixed seed 20261205. Scripts and results: `exp1_g2_vs_replication.py`, `exp2_v_calibration.py`, `exp3_dependence_robustness.py`, `SC_figure2_points.py`, `SC_build_figures.py` and corresponding JSON/SVG files, deposited at https://github.com/pangkeng123/four-gate-audit. Figure 2 replays the E1 random stream and reproduces the counts in Table 2 exactly; Figure 3 is drawn directly from the E2 calibration output. The weak-address dataset is from the Milk Sad team's public repository, `git.distrust.co/milksad/data`.
