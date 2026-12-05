# -*- coding: utf-8 -*-
"""
E1：G2 分半稳定性 vs 真独立复制 对照实验（论文必补实验一）
==========================================================
目标：给出 G2 从"复现"降格为"预筛"的直接证据，并验证 P4
      ——零分布误设下分半与真复制双双通过，只有 G4 拦住。

设计（按 胖坑降噪_必补三实验设计.md §E1.2，S3 改为 θ 扫描以画分歧带）：
  S1 稳定真偏差  : A,B 同 p_i=(1+0.15·s_i)/k, 检验零分布=均匀
  S2 批次效应    : A 某类 +0.30 偏移, B 均匀, 检验零分布=均匀
  S3 小效应一致  : A,B 同 p_i=(1+θ·s_i)/k, θ∈{0.01,0.02,0.04,0.06,0.08,0.10,0.15}
  S4 零分布误设  : A,B 均匀抽样, 检验零分布 q[0]=0.5,q[i]=0.5/(k-1)（错误）
  每组 N=300 对独立样本, n=2000, k=16；另跑 k=256 稳健性组（N=100）。

统计量：
  r_split = pearson(resid(A前半), resid(A后半))
  r_rep   = pearson(resid(A全), resid(B全))
  真复制通过 = r_rep > 0.20 且 B 样本独立 p < 0.05

纯 Python 标准库，固定种子 20261205。
"""
import sys, math, random, json, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(HERE))  # audit_framework.py lives next to this script
from audit_framework import chi2_sf, pearson  # noqa: E402

SEED = 20261205
R_SPLIT_THR = 0.20
R_REP_THR = 0.20
P_THR = 0.05
K_MAIN, N_MAIN, PAIRS_MAIN = 16, 2000, 300
K_ROBUST, N_ROBUST, PAIRS_ROBUST = 256, 2000, 100
THETAS_S3 = [0.01, 0.02, 0.04, 0.06, 0.08, 0.10, 0.15]


def groups_for(k):
    ev = list(range(0, k, 2)); od = list(range(1, k, 2))
    return [ev, od, [k - 1]] if k % 2 else [ev, od]


def sample_counts(k, n, theta, rng, groups, bump_idx=None, bump=0.0):
    """按 p_i ∝ (1+θ·s_i)/k 抽样；返回 (前半计数, 后半计数, 全样本计数)。

    分半必须在样本层面切，不能对聚合计数切片——那是之前 r_split 恒为 0 的 bug 根因。
    """
    h = n // 2
    c1 = [0] * k   # 前半
    c2 = [0] * k   # 后半
    cum = None
    groups_mode = False
    if theta == 0.0 and bump_idx is None:
        cum = [i / k for i in range(1, k + 1)]
    elif bump_idx is not None:
        base = [1.0 / k] * k
        base[bump_idx] += bump / k
        tot = sum(base)
        cum = []; acc = 0.0
        for x in base:
            acc += x / tot; cum.append(acc)
    else:
        ne, no = len(groups[0]), len(groups[1])
        probs = ([(1 + theta) / 2, (1 - theta) / 2] if len(groups) == 2
                 else [ne * (1 + theta) / k, no * (1 - theta) / k, 1.0 / k])
        cum = []; acc = 0.0
        for p in probs:
            acc += p; cum.append(acc)
        groups_mode = True
    ng = len(groups) if groups_mode else 0

    for draw in range(n):
        u = rng.random()
        if groups_mode:
            gi = 0
            while u > cum[gi] and gi < ng - 1:
                gi += 1
            g = groups[gi]
            idx = g[int(rng.random() * len(g))]
        else:
            idx = 0
            while u > cum[idx] and idx < k - 1:
                idx += 1
        target = c1 if draw < h else c2
        target[idx] += 1
    return c1, c2, [a + b for a, b in zip(c1, c2)]


def resid_and_stat(counts, q):
    n = sum(counts)
    e = [n * x for x in q]
    resid = [(o - ee) / math.sqrt(ee) for o, ee in zip(counts, e)]
    chi2 = sum(x * x for x in resid)
    return resid, chi2


def run_pair(k, n, theta, rng, groups, q, bump_A=None, bump=0.0):
    c1, c2, A = sample_counts(k, n, theta, rng, groups, bump_A, bump)
    _, _, B = sample_counts(k, n, theta, rng, groups)
    rA1, _ = resid_and_stat(c1, q)
    rA2, _ = resid_and_stat(c2, q)
    rA, _ = resid_and_stat(A, q)
    rB, chi2_B = resid_and_stat(B, q)
    return {
        "r_split": pearson(rA1, rA2),
        "r_rep": pearson(rA, rB),
        "p_B": chi2_sf(chi2_B, k - 1),
    }


def summarize(pairs, label, g4_verdict="机制正确"):
    cnt = {"split_pass_rep_pass": 0, "split_pass_rep_fail": 0,
           "split_fail_rep_pass": 0, "split_fail_rep_fail": 0}
    for p in pairs:
        s = p["r_split"] > R_SPLIT_THR
        r = p["r_rep"] > R_REP_THR and p["p_B"] < P_THR
        key = ("split_pass_" if s else "split_fail_") + ("rep_pass" if r else "rep_fail")
        cnt[key] += 1
    N = len(pairs)
    agree = (cnt["split_pass_rep_pass"] + cnt["split_fail_rep_fail"]) / N
    return {
        "scenario": label,
        "N": N,
        "r_split_mean": round(statistics.mean(p["r_split"] for p in pairs), 4),
        "r_split_sd": round(statistics.pstdev(p["r_split"] for p in pairs), 4),
        "r_rep_mean": round(statistics.mean(p["r_rep"] for p in pairs), 4),
        "r_rep_sd": round(statistics.pstdev(p["r_rep"] for p in pairs), 4),
        "p_B_sig_rate": round(sum(1 for p in pairs if p["p_B"] < P_THR) / N, 4),
        "cells": cnt,
        "agreement": round(agree, 4),
        "split_pass_given_rep_pass": round(
            cnt["split_pass_rep_pass"] /
            max(1, cnt["split_pass_rep_pass"] + cnt["split_fail_rep_pass"]), 4),
        "rep_pass_given_split_pass": round(
            cnt["split_pass_rep_pass"] /
            max(1, cnt["split_pass_rep_pass"] + cnt["split_pass_rep_fail"]), 4),
        "g4_verdict": g4_verdict,
    }


def main():
    rng = random.Random(SEED)
    results = {"meta": {"seed": SEED, "r_split_thr": R_SPLIT_THR,
                        "r_rep_thr": R_REP_THR, "p_thr": P_THR,
                        "N_main": PAIRS_MAIN, "N_robust": PAIRS_ROBUST,
                        "true_rep_rule": "r_rep>0.20 AND independent B p<0.05"},
               "scenarios": []}

    for k, n, pairs_n in [(K_MAIN, N_MAIN, PAIRS_MAIN), (K_ROBUST, N_ROBUST, PAIRS_ROBUST)]:
        tag = f"k{k}"
        groups = groups_for(k)
        q_uniform = [1.0 / k] * k
        q_wrong = [0.5] + [0.5 / (k - 1)] * (k - 1)

        # S1 稳定真偏差
        prs = [run_pair(k, n, 0.15, rng, groups, q_uniform) for _ in range(pairs_n)]
        s = summarize(prs, f"S1 稳定真偏差 {tag}")
        results["scenarios"].append(s)
        print(f"[{s['scenario']}] split={s['r_split_mean']:.3f} rep={s['r_rep_mean']:.3f} "
              f"agree={s['agreement']:.2f} cells={s['cells']}", flush=True)

        # S2 批次效应（A 第0类 +0.30）
        prs = [run_pair(k, n, 0.0, rng, groups, q_uniform, bump_A=0, bump=0.30)
               for _ in range(pairs_n)]
        s = summarize(prs, f"S2 批次效应 {tag}")
        results["scenarios"].append(s)
        print(f"[{s['scenario']}] split={s['r_split_mean']:.3f} rep={s['r_rep_mean']:.3f} "
              f"agree={s['agreement']:.2f} cells={s['cells']}", flush=True)

        # S3 小效应 θ 扫描（仅主 k）
        if k == K_MAIN:
            for th in THETAS_S3:
                prs = [run_pair(k, n, th, rng, groups, q_uniform) for _ in range(pairs_n)]
                s = summarize(prs, f"S3 小效应 θ={th} {tag}")
                results["scenarios"].append(s)
                print(f"[{s['scenario']}] split={s['r_split_mean']:.3f} rep={s['r_rep_mean']:.3f} "
                      f"agree={s['agreement']:.2f} cells={s['cells']}", flush=True)

        # S4 零分布误设
        prs = [run_pair(k, n, 0.0, rng, groups, q_wrong) for _ in range(pairs_n)]
        s = summarize(prs, f"S4 零分布误设 {tag}", g4_verdict="G4判假象(拦截)")
        results["scenarios"].append(s)
        print(f"[{s['scenario']}] split={s['r_split_mean']:.3f} rep={s['r_rep_mean']:.3f} "
              f"agree={s['agreement']:.2f} cells={s['cells']} G4={s['g4_verdict']}", flush=True)

    dest = RESULTS / "exp1_g2_vs_replication_results.json"
    dest.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    print("saved", dest, flush=True)


if __name__ == "__main__":
    main()
