# -*- coding: utf-8 -*-
"""
E2：V* 阈值校准实验（论文必补实验二）
=====================================
目标：证明固定 V>=0.03 阈值在 (n,k) 平面上失效，给出标准化判据
      V_norm = sqrt(chi2/(k-1)) 的校准阈值。

设计（按 胖坑降噪_必补三实验设计.md §E2.3）：
  k ∈ {9,16,58,256}   n ∈ {800,5000,50000,227294}
  θ ∈ {0, 0.01, 0.02, 0.05, 0.10, 0.20}
  R = 200 (n<=50000), R = 50 (n=227294)
  效应植入：p_i = (1 + θ·s_i)/k, s_i = +1/-1 交替（方向稳定的多类别偏差）
  检验零分布：均匀 1/k（正确机制）

纯 Python 标准库，固定种子 20261205。
"""
import sys, math, random, json, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(HERE))  # audit_framework.py lives next to this script
from audit_framework import chi2_sf  # noqa: E402

SEED = 20261205
KS = [9, 16, 58, 256]
NS = [800, 5000, 50000, 227294]
THETAS = [0.0, 0.01, 0.02, 0.05, 0.10, 0.20]
V_GRID = [round(0.005 * i, 4) for i in range(0, 101)]        # 0 ~ 0.5
VN_GRID = [round(0.5 + 0.02 * i, 4) for i in range(0, 126)]  # 0.5 ~ 3.0


def build_groups(k):
    """按 s_i 交替构造分组与组概率（奇数 k 末类中性，保证 sum(s)=0、概率归一）。
    偶数 k: groups=[even, odd], probs=[(1+θ)/2, (1-θ)/2]
    奇数 k: groups=[even, odd, neutral], probs=[ne(1+θ)/k, no(1-θ)/k, 1/k]
    """
    even = list(range(0, k, 2))
    odd = list(range(1, k, 2))
    if k % 2 == 0:
        return [even, odd]
    return [even, odd, [k - 1]]


def draw_chi2(k, n, theta, rng, groups):
    """抽样一次卡方统计量，p_i=(1+θ·s_i)/k，θ=0 时严格均匀。"""
    c = [0] * k
    ne, no = len(groups[0]), len(groups[1])
    if len(groups) == 2:
        probs = [(1 + theta) / 2, (1 - theta) / 2]
    else:
        probs = [ne * (1 + theta) / k, no * (1 - theta) / k, 1.0 / k]
    cum = []
    acc = 0.0
    for p in probs:
        acc += p
        cum.append(acc)
    ngroups = len(groups)
    for _ in range(n):
        u = rng.random()
        gi = 0
        while u > cum[gi] and gi < ngroups - 1:
            gi += 1
        g = groups[gi]
        c[g[int(rng.random() * len(g))]] += 1
    e = n / k
    return sum((x - e) ** 2 / e for x in c)


def rate_ge(vals, thr):
    return sum(1 for v in vals if v >= thr) / len(vals) if vals else 0.0


def main():
    rng = random.Random(SEED)
    out_cells = []
    out_grid = []

    for k in KS:
        groups = build_groups(k)
        for n in NS:
            R = 50 if n == 227294 else 200
            h0_v, h0_vn = [], []
            h1 = {str(t): {"V": [], "VN": []} for t in THETAS if t > 0}

            for t in THETAS:
                reps = R
                vs, vns = [], []
                for _ in range(reps):
                    chi2 = draw_chi2(k, n, t, rng, groups)
                    v = math.sqrt(chi2 / n)
                    vn = math.sqrt(chi2 / (k - 1))
                    vs.append(v)
                    vns.append(vn)
                if t == 0.0:
                    h0_v, h0_vn = vs, vns
                else:
                    h1[str(t)]["V"], h1[str(t)]["VN"] = vs, vns

            h1_all_v = [v for d in h1.values() for v in d["V"]]
            h1_all_vn = [v for d in h1.values() for v in d["VN"]]
            theo = math.sqrt((k - 1) / n)

            cell = {
                "k": k, "n": n, "R": R,
                "H0": {
                    "V_mean": round(statistics.mean(h0_v), 5),
                    "V_sd": round(statistics.pstdev(h0_v), 5),
                    "VN_mean": round(statistics.mean(h0_vn), 5),
                    "VN_sd": round(statistics.pstdev(h0_vn), 5),
                },
                "theory_EV": round(theo, 5),
                "fixed003_H0_pass_rate": round(rate_ge(h0_v, 0.03), 4),
                "theta_detail": {
                    t: {
                        "V_mean": round(statistics.mean(d["V"]), 5),
                        "VN_mean": round(statistics.mean(d["VN"]), 5),
                        "V_ge_003": round(rate_ge(d["V"], 0.03), 4),
                    }
                    for t, d in h1.items()
                },
            }
            out_cells.append(cell)
            print(f"[cell] k={k:3d} n={n:7d} R={R:3d} "
                  f"H0 V={cell['H0']['V_mean']:.4f} (理论{theo:.4f}) "
                  f"V>=.03={cell['fixed003_H0_pass_rate']:.2f} "
                  f"VN={cell['H0']['VN_mean']:.3f}", flush=True)

            # 阈值扫描
            grid_v = []
            for thr in V_GRID:
                fpr = rate_ge(h0_v, thr)
                tpr = rate_ge(h1_all_v, thr)
                grid_v.append({"thr": thr, "FPR": round(fpr, 4),
                               "TPR": round(tpr, 4), "J": round(tpr - fpr, 4)})
            grid_vn = []
            for thr in VN_GRID:
                fpr = rate_ge(h0_vn, thr)
                tpr = rate_ge(h1_all_vn, thr)
                grid_vn.append({"thr": thr, "FPR": round(fpr, 4),
                                "TPR": round(tpr, 4), "J": round(tpr - fpr, 4)})
            best_v = max(grid_v, key=lambda x: x["J"])
            best_vn = max(grid_vn, key=lambda x: x["J"])
            fixed = next(x for x in grid_v if x["thr"] == 0.03)

            out_grid.append({
                "k": k, "n": n,
                "best_V": best_v, "best_VN": best_vn,
                "fixed_0.03": fixed,
                "V_curve": grid_v, "VN_curve": grid_vn,
            })

    result = {
        "meta": {
            "experiment": "E2 V* threshold calibration",
            "seed": SEED, "KS": KS, "NS": NS, "THETAS": THETAS,
            "V_def": "sqrt(chi2/n)", "VN_def": "sqrt(chi2/(k-1))",
            "framework": "audit_framework.uniformity (V = sqrt(chi2/n))",
        },
        "cells": out_cells,
        "grids": out_grid,
    }
    dest = RESULTS / "exp2_v_calibration_results.json"
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", dest, flush=True)

    # 摘要
    print("\n=== 摘要：固定 0.03 的 H0 通过率 ===")
    for c in out_cells:
        print(f"k={c['k']:3d} n={c['n']:7d}  V>=0.03 比例={c['fixed003_H0_pass_rate']:.2f}")
    print("\n=== 摘要：Youden 最优阈值 ===")
    for g in out_grid:
        print(f"k={g['k']:3d} n={g['n']:7d}  V*={g['best_V']['thr']:.3f} "
              f"(J={g['best_V']['J']:.3f})  VN*={g['best_VN']['thr']:.2f} "
              f"(J={g['best_VN']['J']:.3f})")


if __name__ == "__main__":
    main()
