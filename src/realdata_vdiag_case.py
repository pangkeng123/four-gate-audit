# -*- coding: utf-8 -*-
"""
真实公开高维数据集案例：V_norm_diag 端到端流程演示
====================================================
目标（用户方案第五条）：在完全不知道真实生成机制的前提下，演示
  输入观测数据 -> 跑诊断流程 -> 输出风险标记
并证明：该方法只依赖【观测字节 + 研究者假设的零分布 q】，不依赖真实机制。

数据（全部公开，来自 milksad.info 官方披露资产，本地 data/milksad_data_official）：
  - 阳性: 真实弱私钥素材层（未哈希的 secp256k1 私钥 hex，57 个）
  - 阴性对照1: CSPRNG 模拟私钥（同样本量，真随机）
  - 阴性对照2: 真实链上地址 payload（hash160/witness，哈希后——应均匀）
  研究者假设 q = 均匀（这是"未察觉弱 PRNG"的分析者会采用的默认零分布）

高维结构：
  - 32 个字节位置 = 32 个"特征"(检验)
  - 每特征的类别空间 k: byte256(k=256) / high4bit(k=16) / digitroot(k=9)
  - 对每批样本，逐位置计算 V_norm(j)，并合并(pool)所有位置得到全局 V_diag

诊断统计量（无上帝视角；真实机制不进入统计量）：
  r_i^(j) = (c_i^(j) - n q_i) / sqrt(n q_i)
  V_norm_diag = sqrt( chi2_pool / (k-1) ),  chi2_pool = sum_i (sum_j r_i^(j))^2
  真实机制只用于【事后验证标签】，不参与计算。

阈值：level-alpha 规则（chi2 上 alpha 分位点反解），alpha=0.05。
  注：level-alpha 阈值随 k 变（byte256≈1.072 / high4bit≈1.291 / digitroot≈1.392），
  这是"固定阈值失效"的又一体现；方法章节的 Youden 校准阈值需按 k 分别标定。

输出风险标记：
  - 全局 V_diag > 阈值 -> "NULL MIS-SPECIFIED: 高维筛选的 FDR 不可靠"
  - 否则            -> "no systemic signal: 零分布与观测相容"
  并给出逐位置 V_norm，定位哪些字节位置贡献了系统性偏离（胖坑降噪的直观体现）。

纯 Python 标准库，固定随机种子，可复现。
"""
import sys, math, random, json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
DATA = ROOT.parent / "data" / "milksad_data_official" / "data"
sys.path.insert(0, str(HERE))
from audit_framework import chi2_sf  # noqa: E402
from prng_fourgate_real import addr_payload, digit_root  # noqa: E402

SEED = 20261205
ALPHA = 0.05
M_POS = 32  # 32 个字节位置

# 数据集路径
WEAK_HEX = DATA / "brainwallet" / "direct_others" / \
    "brainwallet_victim_keys_brainwallet_other_raw_secp256k1_hex_sorted.txt"
ADDR_FILE = DATA / "MT19937__bx_pattern" / "BIP39" / "256bit" / \
    "victim_addresses_bitcoin_256bit_key_bloom2025_11_19__mt_bx_bip39_no_prng_offsets_sorted_collection.txt"


def load_weak_private_keys():
    """真实弱私钥素材层（32 字节未哈希私钥）。"""
    rows = [l.strip() for l in WEAK_HEX.read_text(encoding="utf-8").splitlines() if l.strip()]
    keys = [bytes.fromhex(r) for r in rows if len(r) == 64]
    return keys


def load_csprng(n_keys, rng):
    """阴性对照：真随机 32 字节私钥。"""
    return [rng.randbytes(32) for _ in range(n_keys)]


def load_real_address_payload(n_keys, rng):
    """阴性对照：真实链上地址 payload（哈希后，理论均匀）。随机采样避免排序文件中相邻样本相似。"""
    lines = [l.strip() for l in ADDR_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    sample = rng.sample(lines, min(n_keys, len(lines)))
    payloads = []
    for a in sample:
        p, _ = addr_payload(a)
        if p:
            payloads.append(p)
    return payloads


# ---------------- 类别映射 ----------------
def map_byte256(b):
    return b


def map_high4bit(b):
    return b >> 4


def map_digitroot(b):
    # 标准数根 -> 0..8 索引：字节0 归入第9类(索引8)，其余 1+(b-1)%9
    dr = 9 if b == 0 else 1 + (b - 1) % 9
    return dr - 1


MAPS = {
    "byte256": (256, map_byte256),
    "high4bit16": (16, map_high4bit),
    "digitroot9": (9, map_digitroot),
}


# ---------------- 诊断量（无上帝视角） ----------------
def level_alpha_threshold(k, alpha=ALPHA):
    """chi2 分布上 alpha 分位点反解 -> V_norm 阈值 = sqrt(chi2_{1-alpha,df}/df)。"""
    df = k - 1
    lo, hi = 0.0, 2000.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if chi2_sf(mid, df) > alpha:
            lo = mid
        else:
            hi = mid
    return math.sqrt(((lo + hi) / 2) / df)


def diagnose(keys, k, mapfn, positions=M_POS, q_uniform=True):
    """
    输入: 一批 32 字节样本 + 类别映射
    q = 研究者假设的零分布（均匀 1/k）——不依赖真实机制
    输出: 逐位置 V_norm + pooled 全局 V_diag + 风险标记
    """
    n = len(keys)
    q = [1.0 / k] * k if q_uniform else None
    # 逐位置计数矩阵: pos_counts[j][i]
    pos_counts = []
    for j in range(positions):
        c = [0] * k
        for key in keys:
            if j < len(key):
                c[mapfn(key[j])] += 1
        pos_counts.append(c)

    def vnorm_of_counts(counts):
        nn = sum(counts)
        chi2 = 0.0
        for i in range(k):
            e = nn * q[i]
            if e > 0:
                chi2 += (counts[i] - e) ** 2 / e
        return math.sqrt(max(0.0, chi2) / (k - 1)), chi2

    v_per_pos, chi_per_pos = [], []
    for c in pos_counts:
        v, chi = vnorm_of_counts(c)
        v_per_pos.append(v)
        chi_per_pos.append(chi)

    # pooled: 合并所有位置的计数（真实机制不参与）
    pooled = [0] * k
    for c in pos_counts:
        for i in range(k):
            pooled[i] += c[i]
    chi_pool = 0.0
    N_pool = sum(pooled)
    for i in range(k):
        e = N_pool * q[i]
        if e > 0:
            chi_pool += (pooled[i] - e) ** 2 / e
    v_diag = math.sqrt(max(0.0, chi_pool) / (k - 1))

    thr = level_alpha_threshold(k)
    flagged = [j for j, v in enumerate(v_per_pos) if v > thr]
    return {
        "n_keys": n, "k": k, "positions": positions,
        "v_diag": round(v_diag, 4),
        "chi2_pool": round(chi_pool, 2),
        "threshold": round(thr, 4),
        "alarm": bool(v_diag > thr),
        "v_per_pos": [round(v, 3) for v in v_per_pos],
        "flagged_positions": flagged,
        "n_flagged": len(flagged),
        "risk_label": ("NULL MIS-SPECIFIED: high-dim screening FDR unreliable"
                       if v_diag > thr else "no systemic signal: q compatible with observations"),
    }


def split_half(keys, k, mapfn, rng):
    """split-half 稳定性：把样本随机对半，两次诊断是否一致。"""
    idx = list(range(len(keys)))
    rng.shuffle(idx)
    half = len(idx) // 2
    a = [keys[i] for i in idx[:half]]
    b = [keys[i] for i in idx[half:]]
    return diagnose(a, k, mapfn)["v_diag"], diagnose(b, k, mapfn)["v_diag"]


def main():
    rng = random.Random(SEED)
    weak = load_weak_private_keys()
    csprng = load_csprng(len(weak), rng)
    real_addr = load_real_address_payload(len(weak), rng)

    datasets = {
        "weak_private_keys": weak,          # 阳性：真实弱私钥素材层
        "csprng_control": csprng,           # 阴性对照1：真随机私钥
        "real_hashed_address": real_addr,   # 阴性对照2：真实哈希地址
    }

    report = {
        "meta": {
            "experiment": "real-data end-to-end case for V_norm_diag",
            "seed": SEED, "alpha": ALPHA, "positions": M_POS,
            "q_assumed": "uniform 1/k (the analyst's default null, no oracle)",
            "statistic": "V_norm_diag = sqrt(chi2_pool/(k-1))",
            "label_source": "true mechanism used ONLY for post-hoc validation, not in statistic",
            "data_sources": {
                "weak_private_keys": str(WEAK_HEX.relative_to(ROOT.parent)),
                "csprng_control": "os/random.randbytes(32), simulated",
                "real_hashed_address": str(ADDR_FILE.relative_to(ROOT.parent)),
            },
            "sample_sizes": {k: len(v) for k, v in datasets.items()},
        },
        "ground_truth_labels": {
            "weak_private_keys": "LOW-ENTROPY weak PRNG素材层 (verified by milksad disclosure)",
            "csprng_control": "CSPRNG (known uniform by construction)",
            "real_hashed_address": "hash160/witness output (uniform by cryptographic hashing)",
        },
        "results": {},
    }

    print("=" * 78)
    print("真实高维数据集案例：V_norm_diag 端到端流程")
    print("=" * 78)
    print(f"样本量: 弱私钥={len(weak)}  CSPRNG={len(csprng)}  真实哈希地址={len(real_addr)}")
    print()

    for mapname, (k, mapfn) in MAPS.items():
        thr = level_alpha_threshold(k)
        print(f"\n--- 类别映射 {mapname} (k={k}, level-alpha 阈值={thr:.3f}) ---")
        report["results"][mapname] = {"k": k, "threshold": round(thr, 4), "datasets": {}}
        for dname, keys in datasets.items():
            res = diagnose(keys, k, mapfn)
            report["results"][mapname]["datasets"][dname] = res
            flag = "*** ALARM ***" if res["alarm"] else "ok"
            print(f"  {dname:22s} V_diag={res['v_diag']:6.3f}  {flag:14s} "
                  f"逐位置报警={res['n_flagged']:2d}/{M_POS}  {res['risk_label']}")

    # split-half 稳定性（在 byte256 主映射上）
    k, mapfn = MAPS["byte256"]
    va, vb = split_half(weak, k, mapfn, rng)
    report["split_half_stability"] = {
        "mapping": "byte256",
        "weak_keys_halfA_vdiag": round(va, 4),
        "weak_keys_halfB_vdiag": round(vb, 4),
        "both_alarm": bool(va > level_alpha_threshold(k) and vb > level_alpha_threshold(k)),
        "meaning": "两个半样本都报警 -> 系统性偏离稳定，不是单次抽样噪声",
    }
    print(f"\n--- split-half 稳定性 (byte256) ---")
    print(f"  弱私钥 halfA V_diag={va:.3f}  halfB V_diag={vb:.3f}  "
          f"两次都报警={report['split_half_stability']['both_alarm']}")

    # 逐位置定位（byte256，弱私钥）—— 胖坑降噪的直观体现
    k, mapfn = MAPS["byte256"]
    weak_res = diagnose(weak, k, mapfn)
    report["position_diagnosis_weak"] = {
        "mapping": "byte256",
        "v_per_position": weak_res["v_per_pos"],
        "flagged_positions": weak_res["flagged_positions"],
        "interpretation": "高位字节位置(0-7)系统性偏离=低熵私钥的典型特征；"
                          "逐位置V_norm定位了偏离来源，合并后形成全局风险标记",
    }

    dest = RESULTS / "realdata_vdiag_case_results.json"
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nsaved {dest}")


if __name__ == "__main__":
    main()
