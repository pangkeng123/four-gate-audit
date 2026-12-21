# -*- coding: utf-8 -*-
"""
模拟实验重构：从「展示误设会出错」到「量化诊断量的检出边界并控制假阳性」
============================================================================
用户方案第四条要求：
  1. 目的改变：不是证明「误设会出错」（循环论证），而是证明诊断统计量能在
     不同程度、不同类型的误设下稳定检出风险，同时控制假阳性；
  2. 增加对照组：与现有残差诊断、稳定性筛选方法对比；
  3. 增加难度设置：混杂不同噪声水平，展示胖坑降噪带来的增益。

五个对照方法（分数越大=越倾向报警）：
  A) pooled V_diag  = sqrt(chi2_pool/(k-1))，chi2_pool 对合并计数 vs 假设 q
                     —— 本方案（common-mode / 胖坑降噪）
  B) max single V    = max_j V_norm_j —— 残差诊断：任一检验显著就报警
  C) frac significant= BH 前 p<0.05 的检验比例 —— 简单显著比例筛选
  D) split-half stab = 残差在两半间方向一致且显著的检验比例 —— 稳定性筛选(G2)
  E) BH-FDR reject   = BH 校正后至少拒绝一个 —— 高维筛选实践层

评价框架（对方法公平，直接对应「控假阳性前提下的检出」）：
  - 负类 = 零分布正确（含稀疏真信号干扰，方向平衡）：不应报警
  - 正类 = 零分布系统性误设：应报警
  - 在每个方法自己的负类分数上取 (1-0.05) 分位数作阈值 -> 负类 FPR≈0.05
  - 该阈值下正类 TPR = 检出率
  - 另算 AUC（rank-based，不依赖阈值网格）
  这样所有方法都在 FPR=0.05 的同一基线上比 TPR。

噪声维度：
  - 抽样噪声：样本量 n ∈ {200,500,1000,2000}（n 越小噪声越大）
  - 干扰信号：稀疏真信号比例 η ∈ {0,0.1,0.2,0.3}（方向平衡，合并时应相消）

误设类型（固定 n=1000, θ=0.10）：
  - systematic aligned : 全部检验同向误设（pooled 应检出）
  - heterogeneous      : 方向随检验随机（pooled 应检不出，符合边界）
  - partial (50%)      : 仅一半检验误设（pooled 部分检出）

强度梯度：θ ∈ {0.02,0.05,0.10,0.20}，看检出率随强度增长。

纯 Python 标准库，固定种子 20261205，可复现。
"""
import sys, math, random, json, statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(HERE))
from audit_framework import chi2_sf, bh_fdr, pearson  # noqa: E402

SEED = 20261205
K = 16
M = 30
R = 150          # 每场景重复次数（评价用分位数，150 足够稳定）
ALPHA = 0.05
Q = [1.0 / K] * K  # 研究者假设的零分布：均匀

SIG_THETA = 0.15           # 稀疏真信号强度
MIS_THETA = 0.10           # 主误设强度
N_GRID = [200, 600, 1200]
ETA_GRID = [0.0, 0.15, 0.3]
THETA_GRID = [0.02, 0.05, 0.10, 0.20]

METHODS = ["pooled_vdiag", "max_single_v", "frac_sig", "split_half_stab", "bh_reject"]


# ---------------- 分布构造 ----------------
def q_bias(theta, sign=+1):
    """方向稳定的类别偏差：前半类 (1+theta)/k，后半 (1-theta)/k。"""
    half = K // 2
    return [((1 + sign * theta) / K) if i < half else ((1 - sign * theta) / K)
            for i in range(K)]


def build_true_qs(scenario, rng, theta=MIS_THETA, eta=0.0, mis_type="systematic"):
    """
    返回长度 M 的列表，每个元素是该检验的真实 q。
    scenario: neg_clean / neg_signal / pos_misspec
    """
    n_sig = int(M * eta)
    sig_idx = set(rng.sample(range(M), n_sig)) if n_sig else set()
    qs = []
    for j in range(M):
        if scenario == "neg_clean":
            qs.append(Q)
        elif scenario == "neg_signal":
            # 稀疏真信号，方向正负平衡 —— 合并时相消
            qs.append(q_bias(SIG_THETA, sign=+1 if j % 2 == 0 else -1) if j in sig_idx else Q)
        elif scenario == "pos_misspec":
            if mis_type == "systematic":
                qs.append(q_bias(theta, sign=+1))
            elif mis_type == "heterogeneous":
                qs.append(q_bias(theta, sign=+1 if (j % 2 == 0) else -1))
            elif mis_type == "partial":
                qs.append(q_bias(theta, sign=+1) if j < M // 2 else Q)
            else:
                raise ValueError(mis_type)
            # 正类也允许叠加稀疏真信号（更真实）
            if j in sig_idx:
                base = qs[-1]
                s = +1 if j % 2 == 0 else -1
                qs[-1] = [max(1e-9, base[i] + s * SIG_THETA / K) for i in range(K)]
                tot = sum(qs[-1])
                qs[-1] = [x / tot for x in qs[-1]]
        else:
            raise ValueError(scenario)
    return qs


# ---------------- 抽样与诊断 ----------------
def sample_draws(q, n, rng):
    """返回 n 个类别索引（标准库 choices，C 层 bisect，供 split-half 复用同一次抽样）。"""
    return rng.choices(range(K), weights=q, k=n)


def chi2_against(counts, q, n):
    chi2 = 0.0
    for o, p in zip(counts, q):
        e = n * p
        if e > 0:
            chi2 += (o - e) ** 2 / e
    return chi2


def one_replicate(true_qs, n, rng):
    """返回一个 replicate 上五个方法的分数。"""
    pooled = [0] * K
    vlist, plist = [], []
    stab_counts = 0
    half = n // 2
    for q in true_qs:
        draws = sample_draws(q, n, rng)
        c = [0] * K
        for d in draws:
            c[d] += 1
        for i in range(K):
            pooled[i] += c[i]
        chi2 = chi2_against(c, Q, n)
        v = math.sqrt(max(0.0, chi2) / (K - 1))
        vlist.append(v)
        p = chi2_sf(chi2, K - 1)
        plist.append(p)
        # split-half 稳定性：复用同一次抽样的两半，残差方向是否一致且整体显著
        rng.shuffle(draws)
        ca = [0] * K; cb = [0] * K
        for d in draws[:half]:
            ca[d] += 1
        for d in draws[half:]:
            cb[d] += 1
        ra = [(ca[i] - half * Q[i]) / math.sqrt(half * Q[i]) for i in range(K)]
        rb = [(cb[i] - (n - half) * Q[i]) / math.sqrt((n - half) * Q[i]) for i in range(K)]
        rho = pearson(ra, rb)
        if p < ALPHA and rho > 0.20:
            stab_counts += 1

    # A) pooled V_diag
    chi_pool = 0.0
    for i in range(K):
        e = M * n * Q[i]
        chi_pool += (pooled[i] - e) ** 2 / e
    s_pooled = math.sqrt(max(0.0, chi_pool) / (K - 1))

    # B) max single V
    s_max = max(vlist)
    # C) fraction significant (BH 前)
    s_frac = sum(1 for p in plist if p < ALPHA) / M
    # D) split-half stability 筛选比例
    s_stab = stab_counts / M
    # E) BH-FDR 是否至少拒绝一个
    _, rej = bh_fdr(plist, ALPHA)
    s_bh = 1.0 if any(rej) else 0.0

    return {
        "pooled_vdiag": s_pooled,
        "max_single_v": s_max,
        "frac_sig": s_frac,
        "split_half_stab": s_stab,
        "bh_reject": s_bh,
    }


# ---------------- 评价 ----------------
def quantile(sorted_vals, q):
    """线性插值分位数，输入已排序。"""
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    pos = (len(sorted_vals) - 1) * q
    lo = int(math.floor(pos)); hi = int(math.ceil(pos))
    if lo == hi:
        return sorted_vals[lo]
    return sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (pos - lo)


def auc_rank(neg, pos):
    """rank-based AUC = P(pos>neg)+0.5P(tie)，不依赖阈值网格。"""
    nn, np_ = len(neg), len(pos)
    if nn == 0 or np_ == 0:
        return 0.0
    allv = [(v, 0) for v in neg] + [(v, 1) for v in pos]
    allv.sort(key=lambda x: x[0])
    rank_sum_pos = 0.0
    i = 0
    while i < len(allv):
        j = i
        while j < len(allv) and allv[j][0] == allv[i][0]:
            j += 1
        avg_rank = (i + 1 + j) / 2.0  # 1-based
        for k in range(i, j):
            if allv[k][1] == 1:
                rank_sum_pos += avg_rank
        i = j
    return (rank_sum_pos - np_ * (np_ + 1) / 2.0) / (nn * np_)


def evaluate(neg_scores, pos_scores, target_fpr=ALPHA):
    """负类标定阈值 -> FPR≈target；正类 TPR；AUC。"""
    out = {}
    for m in METHODS:
        nv = sorted(d[m] for d in neg_scores)
        pv = [d[m] for d in pos_scores]
        thr = quantile(nv, 1.0 - target_fpr)
        fpr = sum(1 for v in nv if v >= thr) / len(nv)
        tpr = sum(1 for v in pv if v >= thr) / len(pv) if pv else 0.0
        auc = auc_rank(nv, pv)
        out[m] = {
            "threshold": round(thr, 4),
            "FPR": round(fpr, 4),
            "TPR": round(tpr, 4),
            "AUC": round(auc, 4),
        }
    return out


# ---------------- 各实验 ----------------
def run_noise_experiment(rng):
    """主实验：抽样噪声 n × 干扰信号 eta，neg=clean+signal, pos=systematic misspec。"""
    grid = {}
    for n in N_GRID:
        for eta in ETA_GRID:
            neg, pos = [], []
            for _ in range(R):
                neg.append(one_replicate(build_true_qs("neg_clean", rng), n, rng))
                neg.append(one_replicate(build_true_qs("neg_signal", rng, eta=eta), n, rng))
                pos.append(one_replicate(build_true_qs("pos_misspec", rng, theta=MIS_THETA, eta=eta), n, rng))
            grid[f"n{n}_eta{eta}"] = evaluate(neg, pos)
    return grid


def run_type_experiment(rng):
    """误设类型：固定 n=1000, theta=0.10, eta=0。"""
    n = 1000
    out = {}
    neg = []
    for _ in range(R):
        neg.append(one_replicate(build_true_qs("neg_clean", rng), n, rng))
    for mis_type in ["systematic", "heterogeneous", "partial"]:
        pos = [one_replicate(build_true_qs("pos_misspec", rng, theta=MIS_THETA, mis_type=mis_type), n, rng)
               for _ in range(R)]
        out[mis_type] = evaluate(neg, pos)
    return out


def run_theta_experiment(rng):
    """强度梯度：固定 n=1000, eta=0.1，看 pooled 与各方法 TPR 随 theta 增长。"""
    n = 1000
    eta = 0.1
    neg = []
    for _ in range(R):
        neg.append(one_replicate(build_true_qs("neg_clean", rng), n, rng))
        neg.append(one_replicate(build_true_qs("neg_signal", rng, eta=eta), n, rng))
    out = {}
    for theta in THETA_GRID:
        pos = [one_replicate(build_true_qs("pos_misspec", rng, theta=theta, eta=eta), n, rng)
               for _ in range(R)]
        out[str(theta)] = evaluate(neg, pos)
    return out


def main():
    rng = random.Random(SEED)
    print("=" * 80)
    print("模拟实验重构：诊断量检出边界 + 假阳性控制 + 对照 + 噪声水平")
    print("=" * 80)
    print(f"K={K} M={M} R={R} seed={SEED} 目标FPR={ALPHA}")
    print()

    print("[1/3] 噪声水平网格 n × eta ...", flush=True)
    noise = run_noise_experiment(rng)
    print("  完成", len(noise), "个格子", flush=True)

    print("[2/3] 误设类型 ...", flush=True)
    types = run_type_experiment(rng)
    print("  完成", flush=True)

    print("[3/3] 强度梯度 ...", flush=True)
    theta = run_theta_experiment(rng)
    print("  完成", flush=True)

    result = {
        "meta": {
            "experiment": "revised simulation: detection boundary + FPR control + comparators + noise levels",
            "seed": SEED, "K": K, "M": M, "R": R, "alpha": ALPHA,
            "q_assumed": "uniform 1/k",
            "statistic_A": "V_diag = sqrt(chi2_pool/(k-1)), pooled counts vs assumed q",
            "evaluation": "threshold calibrated on negative class to FPR=alpha; TPR compared on positive class; AUC rank-based",
            "comparators": {
                "pooled_vdiag": "本方案 common-mode / 胖坑降噪",
                "max_single_v": "残差诊断：任一检验 V_norm 最大",
                "frac_sig": "BH 前 p<0.05 检验比例",
                "split_half_stab": "G2 稳定性筛选：残差两半方向一致且显著的比例",
                "bh_reject": "BH-FDR 至少拒绝一个（高维筛选实践层）",
            },
            "noise_dims": {"N_GRID": N_GRID, "ETA_GRID": ETA_GRID},
            "mis_types": ["systematic", "heterogeneous", "partial"],
            "theta_grid": THETA_GRID,
        },
        "noise_grid": noise,
        "misspec_types": types,
        "theta_gradient": theta,
    }
    dest = RESULTS / "simulation_revised_results.json"
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")

    # 摘要打印：噪声网格中 pooled vs 对照（FPR 都≈0.05，看 TPR/AUC）
    print("\n=== 摘要：噪声网格 (FPR 均≈0.05，列=TPR[AUC]) ===")
    print(f"{'格子':16s} {'pooled':>16s} {'maxV':>16s} {'fracSig':>16s} {'splitHalf':>16s} {'bhReject':>16s}")
    for key in ["n200_eta0.0", "n200_eta0.3", "n600_eta0.0",
                "n600_eta0.15", "n600_eta0.3", "n1200_eta0.0", "n1200_eta0.3"]:
        if key not in noise:
            continue
        cells = []
        for m in METHODS:
            d = noise[key][m]
            cells.append(f"{d['TPR']:.2f}[{d['AUC']:.2f}]".rjust(16))
        print(f"{key:16s} " + " ".join(cells))
    print("\n=== 误设类型 (n=1000, theta=0.10) pooled TPR ===")
    for t, d in types.items():
        print(f"  {t:14s} pooled TPR={d['pooled_vdiag']['TPR']:.3f} AUC={d['pooled_vdiag']['AUC']:.3f}")
    print("\n=== 强度梯度 pooled TPR ===")
    for th, d in theta.items():
        print(f"  theta={th:5s} pooled TPR={d['pooled_vdiag']['TPR']:.3f}  "
              f"fracSig TPR={d['frac_sig']['TPR']:.3f}  maxV TPR={d['max_single_v']['TPR']:.3f}")
    print("\nsaved", dest)


if __name__ == "__main__":
    main()
