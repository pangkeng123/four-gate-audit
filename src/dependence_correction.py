"""
Dependence correction for the pooled diagnostic V_diag.

Question: Theorem 1 assumes independent tests. What happens under
equicorrelated tests (residual correlation rho), and how must the
level-alpha threshold be corrected?

Key result (design effect):
    Under equicorrelation rho, Var(R_i) is inflated by DE = 1 + (m-1) rho,
    so  chi2_pool / DE  =>  chi^2_{k-1}.
    Hence the corrected threshold is  v_alpha(rho) = sqrt(DE) * v_alpha.

rho is estimable from the data by split-half pooled-residual correlation c:
    c = h*rho / (h*rho + 1 - rho),   h = m/2
    => rho_hat = c / (h*(1-c) + c).

This script verifies both claims by residual-layer Gaussian simulation
(the same asymptotic regime as Theorem 1's proof). Seed fixed.
"""
import json
import math
import random
from pathlib import Path

K = 16
M = 30
R = 8000
SEED = 20261205
ALPHA = 0.05
CRIT = 24.9958  # chi^2_{15, 0.95}, the uncorrected chi2_pool critical value
RHOS = [0.0, 0.3, 0.6, 0.9]
H = M // 2


def proj(z):
    """Project onto the (k-1)-space orthogonal to sqrt(q), q uniform."""
    s = sum(z) / K
    return [zi - s for zi in z]


def chi2_pool(rho):
    pooled = [0.0] * K
    g = proj([rng.gauss(0, 1) for _ in range(K)])  # common factor
    for _ in range(M):
        e = proj([rng.gauss(0, 1) for _ in range(K)])
        for i in range(K):
            pooled[i] += math.sqrt(rho) * g[i] + math.sqrt(1 - rho) * e[i]
    Rvec = [x / math.sqrt(M) for x in pooled]
    return sum(v * v for v in Rvec)


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    da = sum((x - ma) ** 2 for x in a)
    db = sum((y - mb) ** 2 for y in b)
    return num / math.sqrt(da * db) if da > 0 and db > 0 else 0.0


def rho_from_c(c):
    """Invert c = h*rho/(h*rho + 1 - rho)."""
    denom = H * (1 - c) + c
    return c / denom if denom > 0 else 0.0


rng = random.Random(SEED)
results = []
for rho in RHOS:
    vals = [chi2_pool(rho) for _ in range(R)]
    de = 1 + (M - 1) * rho
    mean = sum(vals) / len(vals)
    fpr_raw = sum(1 for v in vals if v > CRIT) / R
    fpr_corr = sum(1 for v in vals if v > CRIT * de) / R
    # rho estimate via split-half pooled residual correlation
    ests = []
    for _ in range(1000):
        g = proj([rng.gauss(0, 1) for _ in range(K)])
        halfA = [0.0] * K
        halfB = [0.0] * K
        for j in range(M):
            e = proj([rng.gauss(0, 1) for _ in range(K)])
            r = [math.sqrt(rho) * g[i] + math.sqrt(1 - rho) * e[i] for i in range(K)]
            tgt = halfA if j < H else halfB
            for i in range(K):
                tgt[i] += r[i]
        ests.append(rho_from_c(pearson(halfA, halfB)))
    rho_hat = sum(ests) / len(ests)
    results.append({
        "rho": rho,
        "design_effect_pred": round(de, 4),
        "chi2_pool_mean": round(mean, 3),
        "chi2_pool_mean_pred": round(15 * de, 3),
        "fpr_raw": round(fpr_raw, 4),
        "fpr_corrected": round(fpr_corr, 4),
        "rho_hat_split_half": round(rho_hat, 4),
    })

out = {"k": K, "m": M, "alpha": ALPHA, "crit": CRIT, "seed": SEED,
       "results": results}
dest = Path(__file__).resolve().parents[1] / "results" / "dependence_correction_results.json"
dest.write_text(json.dumps(out, indent=2), encoding="utf-8")

print("rho | DE pred | chi2 mean (pred) | FPR raw | FPR corr | rho_hat")
for r in results:
    print("%.1f | %6.2f | %7.2f (%7.2f) | %.4f | %.4f | %.3f" % (
        r["rho"], r["design_effect_pred"], r["chi2_pool_mean"],
        r["chi2_pool_mean_pred"], r["fpr_raw"], r["fpr_corrected"],
        r["rho_hat_split_half"]))
print("saved ->", dest)
