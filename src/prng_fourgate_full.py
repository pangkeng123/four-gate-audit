# -*- coding: utf-8 -*-
"""
第三轮：真实弱地址地面真值 × 四关框架完整验证
================================================
数据：Milk Sad 官方数据仓库 BX_CLUSTER_ADDRESSES.txt（227,294 个真实弱 PRNG 地址，
      CVE-2023-39910 PRNG offset 扩展集，全部 BIP49 `3` 前缀）。
对照：从均匀 20 字节 payload 出发，经 base58check(version=0x05) 正确编码的 P2SH 地址
      —— 这是密码学上正确的机制，避免上一轮"base58 拼字符串"的零分布误设陷阱。

四个观测层（同一框架，不同"看数据的方式"）：
  L1 base58 字符层：地址第 2 个字符，58 类，零分布=均匀（错误假设 → 编码假象）
  L2 hash160 字节层：payload 首字节，256 类，零分布=均匀（正确机制）
  L3 数字根层：payload 首字节的数字根，9 类，零分布=均匀（正确机制）
  L4 误设注入层：payload 首字节，零分布=随机 base58 拼串解码出的分布（复现真实踩坑）

四关判据（沿用 audit_framework.py）：
  G1 BH-FDR α=0.05 / G2 样本外复现残差相关>0.20 / G3 Cramér's V≥0.03 / G4 机制零分布核对
  仅四关全过才判为"真实异常"；G4 不过即判为"系统误设假象"。

纯 Python 标准库，固定随机种子，可复现。
"""
import sys, math, random, json, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
DATA = ROOT / "data"
FRAMEWORK_DIR = HERE  # audit_framework.py lives next to this script
sys.path.insert(0, str(FRAMEWORK_DIR))
from audit_framework import bh_fdr, pearson  # noqa: E402

ALPHA = 0.05
REPRO_THR = 0.20
V_FLOOR = 0.03
SEED = 20261205

WEAK_FILE = DATA / "BX_CLUSTER_ADDRESSES.txt"
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
B58IDX = {c: i for i, c in enumerate(B58)}


# ---------------- 快速 base58 编解码 ----------------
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


def b58encode(raw):
    n = int.from_bytes(raw, "big")
    s = ""
    while n:
        n, r = divmod(n, 58)
        s = B58[r] + s
    for c in raw:
        if c == 0:
            s = "1" + s
        else:
            break
    return s


def make_p2sh_from_payload(payload20):
    """从均匀 20 字节 payload 正确编码 P2SH 地址（version=0x05 + base58check）。"""
    data = b"\x05" + payload20
    ck = hashlib.sha256(hashlib.sha256(data).digest()).digest()[:4]
    return b58encode(data + ck)


def payload_first(addr):
    raw = fast_b58decode(addr)
    if len(raw) >= 25:
        return raw[1]  # version(1) 后的 payload 首字节
    return None


def digit_root(x):
    while x >= 10:
        x = sum(int(c) for c in str(x))
    return x


# ---------------- 统计工具 ----------------
def gof(counts, probs=None):
    k, n = len(counts), sum(counts)
    if probs is None:
        probs = [1.0 / k] * k
    if n == 0:
        return {"chi2": 0.0, "df": k - 1, "p": 1.0, "V": 0.0, "resid": [0.0] * k, "n": 0}
    chi2, resid = 0.0, []
    for o, p in zip(counts, probs):
        e = n * p
        chi2 += (o - e) ** 2 / e if e > 0 else 0.0
        resid.append((o - e) / math.sqrt(e) if e > 0 else 0.0)
    # 卡方上尾：用 audit_framework 的实现
    from audit_framework import chi2_sf
    return {"chi2": chi2, "df": k - 1, "p": chi2_sf(chi2, k - 1),
            "V": math.sqrt(chi2 / n), "resid": resid, "n": n}


def counts_of(vals, k):
    c = [0] * k
    for v in vals:
        c[v] += 1
    return c


def four_gate(name, group, layer, vals, k, probs, mech_ok, note):
    """跑一个检验的四关。"""
    whole = gof(counts_of(vals, k), probs)
    h = len(vals) // 2
    a = gof(counts_of(vals[:h], k), probs)
    b = gof(counts_of(vals[h:], k), probs)
    repro = pearson(a["resid"], b["resid"])
    return {
        "name": name, "group": group, "layer": layer,
        "p": whole["p"], "V": round(whole["V"], 4), "chi2": round(whole["chi2"], 1),
        "repro": round(repro, 3), "n": len(vals),
        "mech_ok": mech_ok, "note": note,
        # G1/G2/G3 由外部 BH 后填；这里先存原始 p 与门槛判定
        "g2_pass": repro > REPRO_THR, "g3_pass": whole["V"] >= V_FLOOR,
    }


# ---------------- 主流程 ----------------
def main():
    rng = random.Random(SEED)
    weak = [l.strip() for l in WEAK_FILE.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"[1] 真实弱地址: {len(weak)}", flush=True)

    # 正确机制对照：均匀 payload → base58check 编码
    ctrl_payload = [rng.randbytes(20) for _ in range(len(weak))]
    ctrl = [make_p2sh_from_payload(p) for p in ctrl_payload]
    print(f"[2] 正确机制对照: {len(ctrl)}", flush=True)

    # 自检：对照地址解码回首字节应接近均匀
    ctrl_first = [payload_first(a) for a in ctrl]
    ctrl_first = [x for x in ctrl_first if x is not None]
    weak_first = [payload_first(a) for a in weak]
    weak_first = [x for x in weak_first if x is not None]
    print(f"[3] 解码成功: weak={len(weak_first)} ctrl={len(ctrl_first)}", flush=True)

    # 错误零分布：随机 base58 拼串解码出的 payload 首字节分布（复现上一轮踩坑）
    bad_pool = ["3" + "".join(rng.choice(B58) for _ in range(33)) for _ in range(50000)]
    bad_first = [payload_first(a) for a in bad_pool]
    bad_first = [x for x in bad_first if x is not None]
    p_bad = [bad_first.count(i) / len(bad_first) for i in range(256)]
    print(f"[4] 误设零分布样本: {len(bad_first)}", flush=True)

    # 四个观测层 × 两组数据
    tests = []
    for group, addrs, first in (("weak", weak, weak_first), ("control", ctrl, ctrl_first)):
        # L1: base58 字符层（地址第2字符，58类）——均匀假设是错的（编码机制导致不均匀）
        char2 = [B58IDX.get(a[1], 0) for a in addrs if len(a) > 1]
        tests.append(four_gate("L1_base58_char", group, "base58字符层", char2, 58, None, False,
                               "base58编码机制决定字符分布不均，均匀零分布误设 → G4应拦截"))
        # L2: hash160 payload 首字节（256类）——正确零分布
        tests.append(four_gate("L2_hash160_byte", group, "hash160字节层", first, 256, None, True,
                               "hash160输出密码学保证均匀，均匀是正确零分布 → G4应放行"))
        # L3: 数字根9类——正确零分布
        roots = [digit_root(b) - 1 for b in first]
        tests.append(four_gate("L3_digit_root", group, "数字根层", roots, 9, None, True,
                               "均匀字节的数字根近似均匀（9类），正确零分布 → G4应放行"))
        # L4: 误设注入——payload字节 + 错误零分布
        tests.append(four_gate("L4_misspecified_null", group, "误设注入层", first, 256, p_bad, False,
                               "零分布来自随机base58拼串解码（错误采样）→ G4应拦截"))

    # G1: 跨全部检验做 BH 校正
    pvals = [t["p"] for t in tests]
    _, rej = bh_fdr(pvals, ALPHA)
    for t, r in zip(tests, rej):
        t["g1_pass"] = bool(r)
        t["gate4_total"] = all([t["g1_pass"], t["g2_pass"], t["g3_pass"], t["mech_ok"]])
        if t["gate4_total"]:
            t["verdict"] = "真实异常"
        elif not t["mech_ok"] and t["g1_pass"]:
            t["verdict"] = "系统误设假象(G4拦截)"
        else:
            t["verdict"] = "无异常"

    # 降噪链：L1 与 L2 的效应量对比（同一批数据，不同观测层）
    denoise = {}
    for group in ("weak", "control"):
        l1 = next(t for t in tests if t["group"] == group and t["layer"] == "base58字符层")
        l2 = next(t for t in tests if t["group"] == group and t["layer"] == "hash160字节层")
        denoise[group] = {
            "L1_V": l1["V"], "L2_V": l2["V"],
            "reduction": round(l1["V"] / l2["V"], 2) if l2["V"] > 0 else None,
            "L1_verdict": l1["verdict"], "L2_verdict": l2["verdict"],
        }

    out = {
        "meta": {
            "weak_addresses": len(weak), "control_addresses": len(ctrl),
            "seed": SEED, "alpha": ALPHA, "repro_thr": REPRO_THR, "v_floor": V_FLOOR,
            "source": "Milk Sad official data repo git.distrust.co/milksad/data (BX_CLUSTER)",
        },
        "tests": tests, "denoise": denoise,
    }
    dest = RESULTS / "prng_fourgate_full_results.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n=== 四关判定 ===", flush=True)
    for t in tests:
        print(f"{t['group']:8s} {t['layer']:10s} p={t['p']:.2e} V={t['V']:.4f} "
              f"repro={t['repro']:+.3f} G1={int(t['g1_pass'])} G2={int(t['g2_pass'])} "
              f"G3={int(t['g3_pass'])} G4={int(t['mech_ok'])} → {t['verdict']}", flush=True)
    print("\n=== 降噪链 ===", flush=True)
    for g, d in denoise.items():
        print(f"{g}: L1_V={d['L1_V']} → L2_V={d['L2_V']} (降噪{d['reduction']}倍) "
              f"| {d['L1_verdict']} → {d['L2_verdict']}", flush=True)
    print(f"\nsaved {dest}", flush=True)


if __name__ == "__main__":
    main()
