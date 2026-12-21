# -*- coding: utf-8 -*-
"""
V_norm 最小可行性验证：去掉「上帝视角」的诊断统计量
====================================================
核心问题（主编批评2）：
  G4 依赖知道真实数据生成机制才能判断零分布是否误设——真实场景拿不到，
  因此「没有通用程序」。

本实验要回答的最小问题：
  能否只用【观测数据 + 研究者实际采用的候选零分布 q】构造一个诊断量，
  在没有真实机制的前提下，就可靠地预警「零分布误设」？
  （真实机制只在验证阶段用来打标签，不进入统计量本身。）

诊断统计量（无上帝视角）：
  合并 m 个特征的计数 -> pooled counts c_pool
  chi2_pool = sum_i (c_pool_i - m*n*q_i)^2 / (m*n*q_i)   （q = 研究者假设的零分布）
  V_norm_diag = sqrt(chi2_pool / (k-1))
  原理：稀疏真实信号在合并时方向相消、被平均掉；系统性零分布误设对所有特征
  同向作用、在合并后累积放大。故 V_norm_diag 高 = 系统性偏差风险高。

四个场景（q_assumed 恒为均匀 1/k，即研究者的假设）：
  S0 clean        : 真实 q = 均匀（q_assumed 正确），无信号         -> 负类
  S1 sparse-signal: 真实 q = 均匀，10% 特征有真实偏差（方向平衡）   -> 负类（不应误报）
  S2 misspec      : 真实 q = q_mis(theta)，全部特征（q_assumed 错） -> 正类
  S3 misspec+signal: 真实 q_mis(theta) + 稀疏真实信号                -> 正类

对照方法（体现「胖坑降噪」的增益）：
  A) V_norm_diag  （合并 / common-mode，本方案）
  B) 特征显著比例  fraction of features with p<0.05（BH 前）
  C) 朴素规则      max_j V_norm_j（任一特征显著就报警 —— 会被真实信号带偏）

评价指标：ROC / AUC / Youden J，FPR 在负类(S0+S1)上算，TPR 在正类(S2+S3)上算。

纯 Python 标准库，固定种子 20261205，可复现。
"""
import sys, math, random, json, statistics
from pathlib import Path
from collections import Counter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(HERE))
from audit_framework import chi2_sf  # noqa: E402

SEED = 20261205
K = 16
M = 30          # 特征数
N = 1000        # 每特征样本数
R = 200         # 每场景重复次数
ALPHA = 0.05
SIG_FRAC = 0.10  # 稀疏信号占比
SIG_THETA = 0.15  # 稀疏信号强度
MIS_THETA = 0.10  # 零分布误设强度（主评估点）
MIS_GRID = [0.05, 0.10, 0.20]  # 功效曲线

Q_ASSUMED = [1.0 / K] * K  # 研究者假设的零分布：均匀


def q_bias(theta, sign=+1):
    """方向稳定的类别偏差：前半类概率 (1+theta)/k，后半 (1-theta)/k。"""
    half = K // 2
    q = [0.0] * K
    for i in range(K):
        s = sign if i < half else -sign
        q[i] = (1.0 + s * theta) / K
    return q


def sample_counts(q, n, rng):
    draws = rng.choices(range(K), weights=q, k=n)
    c = [0] * K
    for d in draws:
        c[d] += 1
    return c


def chi2_against(counts, q):
    n = sum(counts)
    chi2 = 0.0
    for o, p in zip(counts, q):
        e = n * p
        if e > 0:
            chi2 += (o - e) ** 2 / e
    return chi2


def one_replicate(true_qs, rng):
    """true_qs: 长度 M 的列表，每个特征一个真实 q。返回三个诊断量。"""
    pooled = [0] * K
    frac_sig = 0.0
    max_vn = 0.0
    for q_true in true_qs:
        c = sample_counts(q_true, N, rng)
        for i in range(K):
            pooled[i] += c[i]
        chi2 = chi2_against(c, Q_ASSUMED)
        p = chi2_sf(chi2, K - 1)
        if p < ALPHA:
            frac_sig += 1.0 / M
        vn = math.sqrt(max(0.0, chi2) / (K - 1))
        if vn > max_vn:
            max_vn = vn
    chi2_pool = chi2_against(pooled, Q_ASSUMED)
    vn_diag = math.sqrt(max(0.0, chi2_pool) / (K - 1))
    return {"vn_diag": vn_diag, "frac_sig": frac_sig, "max_vn": max_vn}


def build_true_qs(scenario, rng, theta=MIS_THETA):
    qs = []
    n_sig = int(M * SIG_FRAC)
    sig_idx = set(rng.sample(range(M), n_sig)) if n_sig else set()
    for j in range(M):
        if scenario == "S0":
            qs.append(Q_ASSUMED)
        elif scenario == "S1":
            # 稀疏真实信号：方向正负平衡，合并时相消
            if j in sig_idx:
                qs.append(q_bias(SIG_THETA, sign=+1 if j % 2 == 0 else -1))
            else:
                qs.append(Q_ASSUMED)
        elif scenario == "S2":
            qs.append(q_bias(theta, sign=+1))
        elif scenario == "S3":
            if j in sig_idx:
                qs.append(q_bias(theta + SIG_THETA, sign=+1 if j % 2 == 0 else -1))
            else:
                qs.append(q_bias(theta, sign=+1))
    return qs


def roc(neg, pos, key, lo, hi, steps=200):
    """neg/pos: 诊断量字典列表；key: 取哪个量；大 = 报警。返回 AUC 与曲线。"""
    nv = [d[key] for d in neg]
    pv = [d[key] for d in pos]
    if not nv or not pv:
        return {"AUC": 0.0, "curve": []}
    thr_list = [lo + (hi - lo) * i / (steps - 1) for i in range(steps)]
    pts = []
    for thr in thr_list:
        fpr = sum(1 for v in nv if v >= thr) / len(nv)
        tpr = sum(1 for v in pv if v >= thr) / len(pv)
        pts.append((fpr, tpr, thr))
    # AUC via trapezoidal over sorted FPR (monotone as thr increases)
    auc = 0.0
    for i in range(1, len(pts)):
        f0, t0, _ = pts[i - 1]
        f1, t1, _ = pts[i]
        auc += (f0 - f1) * (t0 + t1) / 2.0  # FPR 随 thr 增大而减小 -> f0>=f1
    best = max(pts, key=lambda x: x[1] - x[0])
    curve = [{"thr": round(t, 4), "FPR": round(f, 4), "TPR": round(p, 4)}
             for f, p, t in pts]
    return {"AUC": round(auc, 4),
            "best": {"thr": round(best[2], 4), "FPR": round(best[0], 4),
                     "TPR": round(best[1], 4), "J": round(best[1] - best[0], 4)},
            "curve": curve}


def main():
    rng = random.Random(SEED)
    scenarios = {}

    # 主评估场景
    for sc in ["S0", "S1", "S2", "S3"]:
        vals = []
        for _ in range(R):
            vals.append(one_replicate(build_true_qs(sc, rng), rng))
        scenarios[sc] = vals
        vn_mean = statistics.mean(d["vn_diag"] for d in vals)
        print(f"[{sc}] vn_diag mean={vn_mean:.3f}  "
              f"frac_sig={statistics.mean(d['frac_sig'] for d in vals):.3f}  "
              f"max_vn={statistics.mean(d['max_vn'] for d in vals):.3f}", flush=True)

    neg = scenarios["S0"] + scenarios["S1"]   # 零分布正确（含真实信号）
    pos = scenarios["S2"] + scenarios["S3"]   # 零分布误设

    roc_vn = roc(neg, pos, "vn_diag", 0.5, 6.0)
    roc_frac = roc(neg, pos, "frac_sig", 0.0, 1.0)
    roc_max = roc(neg, pos, "max_vn", 0.5, 8.0)

    # 功效曲线：不同误设强度下的检出率（阈值取 vn_diag 的 Youden 阈值）
    thr_star = roc_vn["best"]["thr"]
    power = []
    for th in MIS_GRID:
        vals = [one_replicate(build_true_qs("S2", rng, theta=th), rng)
                for _ in range(R)]
        detect = sum(1 for d in vals if d["vn_diag"] >= thr_star) / R
        power.append({"theta": th, "detect_rate": round(detect, 4)})
        print(f"[power] theta={th:.2f} detect={detect:.3f}", flush=True)

    # S1 误报率（真实信号场景下被误判为误设的比例）
    fpr_s1 = sum(1 for d in scenarios["S1"] if d["vn_diag"] >= thr_star) / R
    fpr_s0 = sum(1 for d in scenarios["S0"] if d["vn_diag"] >= thr_star) / R

    # ---- 压力测试：界定识别边界 ----
    # S1b: 稀疏真实信号方向【一致】（全部 +theta）。此时信号在合并时不再相消，
    #      检验诊断量是否会误报。这是「真系统效应 vs 零分布误设」的信息论极限。
    def build_true_qs_unidir(rng):
        qs = []
        n_sig = int(M * SIG_FRAC)
        sig_idx = set(rng.sample(range(M), n_sig))
        for j in range(M):
            qs.append(q_bias(SIG_THETA, sign=+1) if j in sig_idx else Q_ASSUMED)
        return qs
    s1b = [one_replicate(build_true_qs_unidir(rng), rng) for _ in range(R)]
    fpr_s1b = sum(1 for d in s1b if d["vn_diag"] >= thr_star) / R
    vn_s1b = statistics.mean(d["vn_diag"] for d in s1b)
    print(f"[stress S1b 同向稀疏信号] vn_diag mean={vn_s1b:.3f}  "
          f"误报率={fpr_s1b:.3f}", flush=True)

    # S2b: 误设方向在特征间【随机】（每个特征随机 +theta 或 -theta）。
    #      检验当偏离异质、相消时，合并诊断量是否失效（应失效，符合预期）。
    def build_true_qs_randmis(rng):
        return [q_bias(MIS_THETA, sign=+1 if rng.random() < 0.5 else -1)
                for _ in range(M)]
    s2b = [one_replicate(build_true_qs_randmis(rng), rng) for _ in range(R)]
    detect_s2b = sum(1 for d in s2b if d["vn_diag"] >= thr_star) / R
    vn_s2b = statistics.mean(d["vn_diag"] for d in s2b)
    print(f"[stress S2b 异质误设] vn_diag mean={vn_s2b:.3f}  "
          f"检出率={detect_s2b:.3f}", flush=True)

    result = {
        "meta": {
            "experiment": "V_norm minimal feasibility (oracle-free diagnostic)",
            "seed": SEED, "K": K, "M": M, "N": N, "R": R,
            "q_assumed": "uniform 1/k", "mis_theta": MIS_THETA,
            "sig_frac": SIG_FRAC, "sig_theta": SIG_THETA,
            "statistic": "V_norm_diag = sqrt(chi2_pool/(k-1)), chi2 vs q_assumed",
            "label_source": "simulation ground truth (validation only, not in statistic)",
        },
        "scenario_summary": {
            sc: {
                "vn_diag_mean": round(statistics.mean(d["vn_diag"] for d in vals), 4),
                "vn_diag_sd": round(statistics.pstdev(d["vn_diag"] for d in vals), 4),
                "frac_sig_mean": round(statistics.mean(d["frac_sig"] for d in vals), 4),
                "max_vn_mean": round(statistics.mean(d["max_vn"] for d in vals), 4),
            }
            for sc, vals in scenarios.items()
        },
        "roc": {
            "A_pooled_Vnorm": roc_vn,
            "B_frac_significant": roc_frac,
            "C_naive_maxVnorm": roc_max,
        },
        "power_curve": power,
        "fpr_at_thr_star": {"S0": round(fpr_s0, 4), "S1": round(fpr_s1, 4)},
        "stress_tests": {
            "S1b_unidirectional_signal": {
                "vn_diag_mean": round(vn_s1b, 4), "false_alarm_rate": round(fpr_s1b, 4),
                "meaning": "真系统效应与零分布误设在观测层不可区分 -> 方法会误报，需领域知识裁定"},
            "S2b_heterogeneous_misspec": {
                "vn_diag_mean": round(vn_s2b, 4), "detect_rate": round(detect_s2b, 4),
                "meaning": "异质/相消的偏离不构成系统性 FDR 失效 -> 方法检不出，符合预期"},
        },
        "thr_star": thr_star,
        "verdict_inputs": {
            "AUC_A": roc_vn["AUC"], "AUC_B": roc_frac["AUC"], "AUC_C": roc_max["AUC"],
            "FPR_S1_A": round(fpr_s1, 4),
        },
    }
    dest = RESULTS / "vn_feasibility_results.json"
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("\n=== 摘要 ===", flush=True)
    print(f"AUC  A(合并Vnorm)={roc_vn['AUC']}  B(显著比例)={roc_frac['AUC']}  "
          f"C(朴素max)={roc_max['AUC']}", flush=True)
    print(f"Youden 最优阈值 thr*={thr_star}  J={roc_vn['best']['J']}  "
          f"FPR@S0={fpr_s0:.3f}  FPR@S1={fpr_s1:.3f}", flush=True)
    print("saved", dest, flush=True)


if __name__ == "__main__":
    main()
