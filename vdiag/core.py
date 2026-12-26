# -*- coding: utf-8 -*-
"""
V_diag core: oracle-free diagnostic of null-distribution misspecification.

Inputs are ONLY observed binned counts {c^(j)} and the null {q} assumed by the
investigator. The true generating mechanism never enters the statistic; it is
used only as an external post-hoc validation label (G4).

Statistic (matches oracle_free_diagnostic.tex Theorems 1-2, Corollary 5):
    r_i^(j) = (c_i^(j) - n_j q_i) / sqrt(n_j q_i)
    R_i     = (1 / sqrt(m)) sum_j r_i^(j)
    chi2_pool = sum_i R_i^2
    V_diag  = sqrt(chi2_pool / (k - 1))
Under the global null: chi2_pool => chi2_{k-1}, hence
    v_alpha = sqrt(chi2_{k-1, 1-alpha} / (k - 1))
Under a common alternative q' != q with equal batch sizes n:
    chi2_pool => chi2'_{k-1}(lambda), lambda = m n Delta(q', q),
    Delta(q', q) = sum_i (q'_i - q_i)^2 / q_i
For equicorrelated tests with design effect DE = 1 + (m-1) rho:
    threshold -> sqrt(DE) * v_alpha

Pure Python standard library. Uses the same chi2_sf / bh_fdr implementation
as src/audit_framework.py so results are numerically identical to the paper.
"""
import math
import sys
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
from audit_framework import bh_fdr, chi2_sf  # noqa: E402

G4_CHECKLIST = "docs/G4_CHECKLIST.md"
G2_R_MIN = 0.20


def level_alpha_threshold(k, alpha=0.05):
    """analytic level-alpha threshold v_alpha = sqrt(chi2_{k-1,1-alpha}/(k-1))."""
    if k < 2:
        raise ValueError("k must be >= 2")
    df = k - 1
    lo, hi = 0.0, 2000.0
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if chi2_sf(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return math.sqrt(((lo + hi) / 2.0) / df)


def _pearson(a, b):
    n = len(a)
    if n < 2:
        return None
    ma, mb = sum(a) / n, sum(b) / n
    va = sum((x - ma) ** 2 for x in a)
    vb = sum((y - mb) ** 2 for y in b)
    if va <= 0 or vb <= 0:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb)


def diagnose(case, alpha=None, rho=None, profile=None, show_g4=False, include_private=False):
    """Run V_diag on one case dict: {name, k, alpha?, q?, batches?, q_prime?, rho?}.

    Public mode (default): oracle-free, G1-G3 only, no Gate 4 field in output.
    Passing a private profile applies manual knobs; G4 verdict is emitted only
    when show_g4=True, and M1-M4 text only when include_private=True.
    """
    from .profile import g4_block, knobs, public_summary

    kn = knobs(profile)
    k = int(case["k"])
    a = float(alpha if alpha is not None else case.get("alpha", kn.get("alpha", 0.05)))
    batches = case["batches"]
    m = len(batches)
    if m < 1 or k < 2:
        raise ValueError("need at least 1 batch and k >= 2")

    q = case.get("q")
    if q is None:
        q = [1.0 / k] * k
    if len(q) != k or any(x <= 0 for x in q):
        raise ValueError("q must have length k with strictly positive entries")
    qs = sum(q)
    q = [x / qs for x in q]

    counts = []
    ns = []
    for b in batches:
        c = b["counts"] if isinstance(b, dict) else b
        if len(c) != k:
            raise ValueError("each batch must have length k")
        counts.append([float(x) for x in c])
        ns.append(sum(c))
    if any(n <= 0 for n in ns):
        raise ValueError("each batch must contain at least one observation")

    r = []
    pvals = []
    for c, n in zip(counts, ns):
        row = [(c[i] - n * q[i]) / math.sqrt(n * q[i]) for i in range(k)]
        r.append(row)
        chi2_j = sum(x * x for x in row)
        pvals.append(chi2_sf(chi2_j, k - 1))

    sqrt_m = math.sqrt(m)
    R = [sum(r[j][i] for j in range(m)) / sqrt_m for i in range(k)]
    chi2_pool = sum(x * x for x in R)
    v_diag = math.sqrt(max(0.0, chi2_pool) / (k - 1))
    v_alpha = level_alpha_threshold(k, a)

    # Design-effect correction; rho is never guessed, only applied when supplied.
    rho_raw = rho if rho is not None else case.get("rho", kn.get("rho"))
    rho_use = float(rho_raw) if rho_raw is not None else None
    mult = float(kn.get("v_alpha_multiplier", 1.0))
    de = None
    v_thr = mult * v_alpha
    if rho_use is not None:
        de = 1.0 + (m - 1) * rho_use
        v_thr = math.sqrt(max(de, 0.0)) * v_alpha

    # Optional effect size lambda = sum_j n_j * Delta(q', q), only with external q_prime.
    lam = None
    if case.get("q_prime") is not None:
        qp = case["q_prime"]
        if len(qp) != k:
            raise ValueError("q_prime must have length k")
        qps = sum(qp)
        qp = [x / qps for x in qp]
        delta = sum((qp[i] - q[i]) ** 2 / q[i] for i in range(k))
        lam = sum(ns) * delta

    # G1: BH-FDR over per-batch chi2 p-values, conditional on the assumed q.
    adj_p, rejected = bh_fdr(pvals, a)
    g1_rejected = sum(1 for x in rejected if x)

    # G2: split-half stability of residual direction. Splitting must be over
    # independent sample halves (not over feature/batch positions), so it is
    # computed only when caller supplies 'split_halves': {"A": batches, "B": batches}.
    def _pooled_R(batch_list):
        mm = len(batch_list)
        if mm < 1:
            return None
        acc = [0.0] * k
        for b in batch_list:
            c = b["counts"] if isinstance(b, dict) else b
            nn = sum(c)
            if nn <= 0:
                return None
            for i in range(k):
                acc[i] += (c[i] - nn * q[i]) / math.sqrt(nn * q[i])
        return [x / math.sqrt(mm) for x in acc]

    r_split = None
    sh = case.get("split_halves")
    if isinstance(sh, dict) and "A" in sh and "B" in sh:
        ra, rb = _pooled_R(sh["A"]), _pooled_R(sh["B"])
        if ra is not None and rb is not None:
            r_split = _pearson(ra, rb)
    g2_min = float(kn.get("g2_r_min", G2_R_MIN))
    g2_status = "NOT_APPLICABLE" if r_split is None else ("PASS" if r_split > g2_min else "STOP")

    # Top contributing bins by R_i^2 (observation-only localization hint).
    top = sorted(range(k), key=lambda i: R[i] * R[i], reverse=True)[:5]
    top_bins = [
        {"bin": i, "R": round(R[i], 4), "share_of_chi2_pool": round(R[i] ** 2 / chi2_pool, 4) if chi2_pool > 0 else 0.0}
        for i in top
    ]

    alarm = v_diag > v_thr
    gates = {
        "G1_BH_FDR": {"status": "CONDITIONAL_ON_Q", "rejected_batches": g1_rejected, "m_batches": m,
                      "note": "Only valid if q is the correct null; see Theorem 1 and V_diag first."},
        "G2_split_half_r": {"status": g2_status, "r": round(r_split, 4) if r_split is not None else None,
                            "threshold": g2_min},
        "G3_V_norm": {"status": "EXCEEDS_THRESHOLD" if alarm else "BELOW_THRESHOLD",
                      "V_diag": round(v_diag, 4), "threshold": round(v_thr, 4)},
    }
    out = {
        "name": case.get("name", "unnamed"),
        "status": "NULL_MIS_SPECIFIED" if alarm else "COMPATIBLE_WITH_Q",
        "V_diag": round(v_diag, 4),
        "v_alpha": round(v_alpha, 4),
        "DE": round(de, 4) if de is not None else None,
        "v_alpha_corrected": round(v_thr, 4),
        "chi2_pool": round(chi2_pool, 4),
        "lambda": round(lam, 4) if lam is not None else None,
        "k": k,
        "m_batches": m,
        "n_total": sum(ns),
        "alpha": a,
        "rho_supplied": rho_use,
        "top_contributing_bins": top_bins,
        "gates": gates,
    }
    if profile is not None:
        out["profile_attached"] = (profile.get("profile_id") or "local")
        out["manual_knobs"] = {
            "alpha": a,
            "g2_r_min": g2_min,
            "v_alpha_multiplier": mult,
            "rho": rho_use,
        }
        if show_g4:
            g = g4_block(profile)
            g4_out = {"status": g.get("verdict") or "INCONCLUSIVE",
                      "profile_id": public_summary(profile)["profile_id"]}
            if include_private:
                for key in ("M1_mechanism_facts", "M2_null_from_mechanism_q_M",
                            "M3_independent_controls", "M4_scope_and_failure_conditions",
                            "calibration_note"):
                    g4_out[key] = g.get(key, "")
            gates["G4_mechanism"] = g4_out
    return out
