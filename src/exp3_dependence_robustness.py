# -*- coding: utf-8 -*-
"""
E3：依赖结构稳健性实验（论文必补实验三）
=========================================
目标：检验 BH 在检验不独立时是否失效，比较 BH / BY / max-T 置换三方法，
      并用 Efron/Storey 经验零估计 π0，测试 G4 自动化可行性。

设计（按 胖坑降噪_必补三实验设计.md §E3.2/E3.3）：
  模拟：等相关 Gaussian copula，z_j = sqrt(ρ)·u + sqrt(1−ρ)·e_j
        m ∈ {25, 100, 1000}, ρ ∈ {0, 0.3, 0.6, 0.9}, π1 ∈ {0, 0.05, 0.20}
        H1 植入：部分检验 z 加 δ=2.5；p = erfc(|z|/sqrt(2))
  BH  : bh_fdr(p, 0.05)
  BY  : bh_fdr(p, 0.05/H_m), H_m = Σ1/i
  maxT: 置换零分布 max|z| 的 (1−α) 分位作为统一门槛（FWER 校正）
  π0  : Storey λ=0.5, pi0_hat = #{p>0.5}/(m·0.5)

  真实结构：从 227,294 个真实弱地址解码，估 L1(base58字符) / L2(hash160字节)
            / L3(数字根) 三观测层残差向量的两两相关，给 ρ_hat 参考值。

纯 Python 标准库，固定种子 20261205。
"""
import sys, math, random, json, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
DATA = ROOT / "data"
sys.path.insert(0, str(HERE))  # audit_framework.py lives next to this script
from audit_framework import bh_fdr, pearson, chi2_sf  # noqa: E402

SEED = 20261205
ALPHA = 0.05
MS = [25, 100, 1000]
RHOS = [0.0, 0.3, 0.6, 0.9]
PI1S = [0.0, 0.05, 0.20]
DELTA = 2.5
B_PERM = 1000
N_REP = {25: 500, 100: 500, 1000: 200}
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58IDX = {c: i for i, c in enumerate(B58)}


def harmonic(m):
    return sum(1.0 / i for i in range(1, m + 1))


def p_from_z(z):
    return math.erfc(abs(z) / math.sqrt(2))


def gen_z_vector(m, rho, rng, n_signal, delta=DELTA):
    """等相关 copula: z_j = sqrt(rho)*u + sqrt(1-rho)*e_j。前 n_signal 个加 delta。"""
    u = rng.gauss(0, 1)
    a, b = math.sqrt(rho), math.sqrt(1 - rho)
    z = [a * u + b * rng.gauss(0, 1) for _ in range(m)]
    for j in range(n_signal):
        z[j] += delta
    return z


def build_maxT_null(m, rho, rng):
    """置换零分布：B_PERM 组 H0 z 向量的 max|z|，取 (1−α) 分位。"""
    maxima = []
    for _ in range(B_PERM):
        u = rng.gauss(0, 1)
        a, b = math.sqrt(rho), math.sqrt(1 - rho)
        mx = 0.0
        for _ in range(m):
            v = abs(a * u + b * rng.gauss(0, 1))
            if v > mx:
                mx = v
        maxima.append(mx)
    maxima.sort()
    idx = min(B_PERM - 1, int((1 - ALPHA) * B_PERM))
    return maxima[idx]


def run_config(m, rho, pi1, rng, maxT_thr):
    Hm = harmonic(m)
    n_signal = int(round(pi1 * m))
    n_null = m - n_signal
    fpr = {"BH": 0.0, "BY": 0.0, "maxT": 0.0}
    tpr = {"BH": 0.0, "BY": 0.0, "maxT": 0.0}
    pi0_hats = []
    reps = N_REP[m]

    for _ in range(reps):
        z = gen_z_vector(m, rho, rng, n_signal)
        p = [p_from_z(v) for v in z]
        truth = [j < n_signal for j in range(m)]

        _, rej_bh = bh_fdr(p, ALPHA)
        _, rej_by = bh_fdr(p, ALPHA / Hm)
        rej_mt = [abs(v) >= maxT_thr for v in z]

        for method, rej in (("BH", rej_bh), ("BY", rej_by), ("maxT", rej_mt)):
            fp = sum(1 for j in range(m) if rej[j] and not truth[j])
            tp = sum(1 for j in range(m) if rej[j] and truth[j])
            fpr[method] += fp / max(1, n_null)
            tpr[method] += tp / max(1, n_signal)
        pi0_hat = sum(1 for x in p if x > 0.5) / (m * 0.5)
        pi0_hats.append(min(1.0, pi0_hat))

    for method in fpr:
        fpr[method] = round(fpr[method] / reps, 4)
        tpr[method] = round(tpr[method] / reps, 4)
    return {
        "m": m, "rho": rho, "pi1": pi1, "reps": reps,
        "n_signal": n_signal, "H_m": round(Hm, 3),
        "maxT_threshold": round(maxT_thr, 4),
        "FPR": fpr, "TPR": tpr,
        "pi0_hat_mean": round(statistics.mean(pi0_hats), 4),
        "pi0_hat_sd": round(statistics.pstdev(pi0_hats), 4),
    }


def fast_b58decode(s):
    n = 0
    for c in s:
        n = n * 58 + B58IDX[c]
    body = n.to_bytes((n.bit_length() + 7) // 8, "big")
    lead = 0
    for c in s:
        if c == "1":
            lead += 1
        else:
            break
    return b"\x00" * lead + body


def digit_root(x):
    while x >= 10:
        x = sum(int(c) for c in str(x))
    return x


def real_correlation_probe(max_addr=20000):
    """从真实弱地址估三观测层残差的两两相关（每地址取 1 个观测）。"""
    path = DATA / "BX_CLUSTER_ADDRESSES.txt"
    if not path.exists():
        path = DATA / "BX_CLUSTER_ADDRESSES.sample.txt"
    addrs = [l.strip() for l in path.read_text(encoding="utf-8").splitlines() if l.strip()][:max_addr]
    c1 = [0] * 58   # base58 字符层（地址第2字符）
    c2 = [0] * 256  # hash160 首字节层
    c3 = [0] * 9    # 数字根层
    for a in addrs:
        c1[B58IDX[a[1]]] += 1
        raw = fast_b58decode(a)
        if len(raw) >= 25:
            b = raw[1]
            c2[b] += 1
            c3[digit_root(b) - 1] += 1

    def resid(c, probs=None):
        n = sum(c); k = len(c)
        if probs is None:
            probs = [1.0 / k] * k
        return [((o - n * p) / math.sqrt(n * p)) for o, p in zip(c, probs)]

    # L1 用 base58 均匀零分布（错误机制），L2/L3 用正确均匀零分布
    r1, r2, r3 = resid(c1), resid(c2), resid(c3)
    # 残差维数不同，取前 9 维对齐（L2 取前9类）做示意相关
    r2_9 = resid(c2[:9] + [0] * 247)[:9] if False else None
    # 更稳妥：在三观测层各取"按类别排序的前9类"残差，维度统一
    def first9(c, k):
        n = sum(c)
        return [((c[i] - n / k) / math.sqrt(n / k)) for i in range(9)]
    a1, a2, a3 = first9(c1, 58), first9(c2, 256), first9(c3, 9)
    return {
        "n_addr": len(addrs),
        "r_L1_L2": round(pearson(a1, a2), 4),
        "r_L1_L3": round(pearson(a1, a3), 4),
        "r_L2_L3": round(pearson(a2, a3), 4),
        "note": "L1 用错误零分布(均匀 base58 字符)故与 L2/L3 的偏差方向相关无机制意义；仅作依赖结构参考",
    }


def main():
    rng = random.Random(SEED)
    rows = []
    print("building max-T nulls ...", flush=True)
    nulls = {}
    for m in MS:
        for rho in RHOS:
            nulls[(m, rho)] = build_maxT_null(m, rho, rng)
            print(f"  m={m:4d} rho={rho:.1f} thr={nulls[(m,rho)]:.3f}", flush=True)

    for m in MS:
        for rho in RHOS:
            for pi1 in PI1S:
                r = run_config(m, rho, pi1, rng, nulls[(m, rho)])
                rows.append(r)
                print(f"[cfg] m={m:4d} rho={rho:.1f} pi1={pi1:.2f} "
                      f"FPR(BH/BY/mT)={r['FPR']['BH']:.3f}/{r['FPR']['BY']:.3f}/{r['FPR']['maxT']:.3f} "
                      f"TPR={r['TPR']['BH']:.3f}/{r['TPR']['BY']:.3f}/{r['TPR']['maxT']:.3f} "
                      f"pi0hat={r['pi0_hat_mean']:.3f}", flush=True)

    probe = real_correlation_probe()
    result = {
        "meta": {"seed": SEED, "alpha": ALPHA, "m": MS, "rho": RHOS, "pi1": PI1S,
                 "delta": DELTA, "B_perm": B_PERM, "N_rep": N_REP,
                 "pi0_estimator": "Storey lambda=0.5"},
        "configs": rows,
        "real_correlation_probe": probe,
    }
    dest = RESULTS / "exp3_dependence_robustness_results.json"
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", dest, flush=True)
    print("real probe:", probe, flush=True)

    # 核心结论摘要
    print("\n=== G4可自动化性：误设场景 π0 估计 ===")
    for r in rows:
        if r["pi1"] == 0.0:
            print(f"m={r['m']:4d} rho={r['rho']:.1f} pi0_hat={r['pi0_hat_mean']:.3f}")


if __name__ == "__main__":
    main()
