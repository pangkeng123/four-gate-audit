# -*- coding: utf-8 -*-
"""
第二轮：真实链上地址 × 四关框架
================================
数据全部来自公开链上（milksad.info 披露页 + mempool.space/blockstream.info API）：
  - 7 个官方公开地址（3 接收 + 4 疑似攻击者）
  - 从 3 笔 2023-07-12 盗窃交易 vin 回溯的归集地址（高重复）
  - 从第三笔回溯的被扫地址候选（单次出现）

关键方法学设计（诚实标注）：
  真实链上地址 = hash160(pubkey) 或 witness_program，字节层面经过密码学哈希，
  必然均匀。所以：
    - 地址字节均匀性 / 数字根检验 → 预期全部不检出（正确行为，不是框架失效）
    - 这恰恰证明：地址层面无法识别弱 PRNG，哈希抹平了输入偏差
    - 弱 PRNG 检测必须在「生成素材」层面（私钥/nonce 字节）运行 —— 上一轮已证明
  因此本轮的真实数据结论是「边界验证」而非「检出验证」。

检验族：
  T1 hash160/witness 字节均匀性(256类)  —— 正确零分布=均匀，预期不检出
  T2 数字根均匀性(9类)                  —— 预期不检出
  T3 地址重复率(2类)                    —— 归集行为的真实信号（非 PRNG 缺陷）
  T4 零分布误设(2类)                    —— 植入假象，G4 必须拦截

四关判据沿用 audit_framework.py：BH alpha=0.05 / 复现>0.20 / V>=0.03 / G4 机制核对
纯 Python 标准库，固定随机种子，可复现。
"""
import sys, math, random, json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
FRAMEWORK_DIR = HERE  # audit_framework.py lives next to this script
sys.path.insert(0, str(FRAMEWORK_DIR))
from audit_framework import chi2_sf, bh_fdr, pearson  # noqa: E402

ALPHA = 0.05
REPRO_THR = 0.20
V_FLOOR = 0.03
SEED = 20261205

# ---------------- Base58Check / Bech32 解码 ----------------
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def b58decode(s):
    n = 0
    for c in s:
        n = n * 58 + B58.index(c)
    body = n.to_bytes((n.bit_length() + 7) // 8, "big")
    lead = 0
    for c in s:
        if c == "1":
            lead += 1
        else:
            break
    return b"\x00" * lead + body


def bech32_polymod(values):
    GEN = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = (chk & 0x1ffffff) << 5 ^ v
        for i in range(5):
            chk ^= GEN[i] if ((b >> i) & 1) else 0
    return chk


def bech32_decode(s):
    s = s.lower()
    pos = s.rfind("1")
    hrp, data = s[:pos], s[pos + 1:]
    vals = [CHARSET.index(c) for c in data]
    ok = bech32_polymod(
        [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp] + vals
    ) == 1
    return vals, ok


def convertbits(data, frombits, tobits, pad=True):
    acc, bits, ret = 0, 0, []
    maxv = (1 << tobits) - 1
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad and bits:
        ret.append((acc << (tobits - bits)) & maxv)
    return ret


def addr_payload(addr):
    """返回 (payload_bytes, type)。payload 即 hash160 或 witness program。"""
    if addr.startswith("bc1"):
        vals, ok = bech32_decode(addr)
        if not ok or len(vals) < 6:
            return None, "invalid"
        prog = bytes(convertbits(vals[1:-6], 5, 8, False))
        return prog, "P2WPKH" if len(prog) == 20 else "P2WSH"
    raw = b58decode(addr)
    # Base58Check: version(1) + payload(20) + checksum(4)
    if len(raw) == 25:
        version = raw[0]
        return raw[1:21], "P2PKH" if version == 0 else "P2SH"
    return None, "unknown"


# ---------------- 真实地址数据 ----------------
# 来源标注：milksad.info/disclosure.html + mempool.space/api + blockstream.info/api
PUB_RECV = [
    ("3GMQRwh8Yz1WVftLPiFr9PoYdqrizHcA9R", "接收1~5.05BTC", 1),
    ("3LwDzjA1xH8amCHuvU9YjWST6rsyfPmvmU", "接收2~9.74BTC", 1),
    ("3D2mKf28exn26v7BCVe9AXrrg4BY7qvYcv", "接收3~14.85BTC", 1),
]
PUB_SUSPECT = [
    ("bc1qdmpx2th8h7l4j0z93sxnrlpuaxfvkkfxlv7n2c", "疑似攻击者(0.1382BTC)", 41),
    ("bc1qpnq4q7dcgvpuz8z9dy3d3jp4vuumw0hte4d32n", "疑似攻击者(0.0700BTC)", 175),
    ("bc1qf9q85mt73sr0vzlqkvy75pyal3g5w2ca7zx3cv", "疑似攻击者(0.0045BTC)", 18),
    ("bc1q5rcm7gcl3n50q93xcwwz5una7xy89unlqhy075", "疑似攻击者(0.1147BTC)", 3),
]
COLLECTORS = [
    ("3NDidbzgH5rFVeHXPeGSsZ3sSxYbwzwWFM", "第一笔归集地址", 14),
    ("bc1q6zn3legxcazc4ad29npcl4sz25eyqyapmyy4qm", "第二笔归集地址", 167),
    ("bc1q9xttksn75mxst5rc4l42dt6pp7k2yq7jdczwjt", "第二笔归集地址", 26),
    ("bc1qkgdsauclu93qgnnhml4p3racms0m4yw846s8lh", "第二笔归集地址", 23),
    ("bc1qxs3ugdgda5ljt20uuqegljzlq8rnjcxnjrjj6h", "第三笔归集地址", 71),
]
SWEPT = [
    ("1Eedg3S7pnJbeiefP9sM3Fe4rLBF6kzH1s", 3),
    ("bc1qerj0r3tce4shn9aqx8q75cv95edgmrlyvt39lh", 5),
    ("bc1qqf3qwgwhj0vfrktkzt0gtax3k957hc2fczg3y8", 3),
    ("bc1q64xcjvp7gdt2jucqd2dhh84nu9m6htyh6xq5eh", 3),
    ("1EagDNGtAsMLELqNKPGRZJUHDp9Y4Z1Kmi", 2),
    ("bc1qtxyjvc70hvnezp3xtesrzkhqz2ty9x0cucwnd8", 2),
    ("bc1q4zf7s0p5v5j3kdkcyv34nc00yrs347rcmfcjde", 2),
    ("bc1q65gedtv3tcnjlnpv9y39mydnkmkel5aqme3c0n", 2),
    ("3D99UgDzf6qMZCmbPCM6M914TMECXHNTGC", 1),
    ("3LJYPwCeuQuo7XL57Y7fuo4ea2axiySN88", 1),
    ("38DrftfK8eLYfmVhm47EZz2wfqABESHcPu", 1),
    ("3CdtaJfhQN5FGduXSnRi8tsskP6eRbdupp", 1),
    ("32wPYsb37GeH86gYqemza9qK2UoLa2uMGT", 1),
    ("37FMn4RyNQjf2GovQ7mppeuuhFCpPBaVVH", 1),
    ("3ButKnkaBtTMmcy4D6c2aGTdT98RV94gew", 1),
    ("3ChL6oj6csa1LaDhCtMd8gyWBQu2R8MKnw", 1),
    ("3GvWuLUY4ikQ485L6AnBbXf874CPvdbQMo", 1),
    ("bc1qjdztgs9443k0ndruaf9d0pts4xk8gpqkx59u83", 1),
    ("bc1q2w9jh0k8ck94kq4m4sejltkyyr6eujjyxnveh9", 1),
    ("bc1qzptgeexug882rwwjghasustktvqtsqhj9rx0lx", 1),
    ("bc1qydjnmda3ertlxy6sh6ftnatwf6ktv3zsqzpl5s", 1),
    ("bc1qps4nzt2d84zspecddhn79tw6gtrhmyfrtrm97s", 1),
    ("bc1q0md9hhky9tzsnca8wypy7k7r0rxwskm0d2ejn0", 1),
    ("bc1qxg27h9rlzz6zw0d7z82arah56cqzhw7ufytzjl", 1),
    ("bc1q6lgdfudv2x8efwf8ytym6nutze32lsyccyursa", 1),
    ("bc1q86zn757w2gk8k4h6uear4w5akn9rfwd6g8mx77", 1),
    ("179goja27ZGXMVfJi4VFA9dFBX5zD65krw", 1),
    ("bc1q8u6p6szsmm5g3c9mltj539huzmk4wq9t3g23ud", 1),
]


def build_groups():
    """每组: list of (payload_bytes, label, vin_count)。"""
    groups = {}
    for key, data, desc in (
        ("pub_recv", PUB_REV if False else PUB_RECV, "7个公开地址-接收方"),
        ("pub_suspect", PUB_SUSPECT, "7个公开地址-疑似攻击者"),
        ("collectors", COLLECTORS, "盗窃交易归集地址"),
        ("swept", [(a, "被扫地址候选", c) for a, c in SWEPT], "第三笔被扫地址候选"),
    ):
        rows = []
        for addr, label, cnt in data:
            payload, typ = addr_payload(addr)
            if payload is not None:
                rows.append((payload, f"{typ}:{label}", cnt))
        groups[key] = {"desc": desc, "rows": rows}
    # CSPRNG 对照：模拟地址 payload（真随机 20 字节）
    rng = random.Random(SEED)
    groups["csprng"] = {
        "desc": "CSPRNG对照(随机20字节)",
        "rows": [(rng.randbytes(20), "CSPRNG", 0) for _ in range(200)],
    }
    return groups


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
    return {"chi2": chi2, "df": k - 1, "p": chi2_sf(chi2, k - 1),
            "V": math.sqrt(chi2 / n), "resid": resid, "n": n}


def digit_root(x):
    while x >= 10:
        x = sum(int(c) for c in str(x))
    return x


def make_tests(groups):
    tests = []
    for key, g in groups.items():
        rows = g["rows"]
        # 把每个地址的 payload 字节展开为一个观测流（标注：同地址字节非独立，见报告边界）
        stream = []
        for payload, label, cnt in rows:
            for b in payload:
                stream.append((b, label, cnt))

        def counts_of(maxv, idx_fn):
            c = [0] * (maxv + 1); ca = [0] * (maxv + 1); cb = [0] * (maxv + 1)
            for i, item in enumerate(stream):
                v = idx_fn(item)
                c[v] += 1
                (ca if i < len(stream) // 2 else cb)[v] += 1
            return c, ca, cb

        # T1: 字节均匀性（256类）—— 哈希输出，正确零分布=均匀，预期不检出
        c, ca, cb = counts_of(255, lambda it: it[0])
        tests.append({
            "name": f"{key}|byte_uniform256", "group": key,
            "whole": gof(c), "half_a": gof(ca), "half_b": gof(cb),
            "is_h1": False, "mech_ok": True,
            "note": "真实地址=hash160/witness输出，字节必然均匀；预期不检出（正确行为）",
        })

        # T2: 数字根（9类）
        c, ca, cb = counts_of(8, lambda it: digit_root(it[0]) - 1)
        tests.append({
            "name": f"{key}|byte_root9", "group": key,
            "whole": gof(c), "half_a": gof(ca), "half_b": gof(cb),
            "is_h1": False, "mech_ok": True,
            "note": "哈希输出的数字根应均匀；预期不检出",
        })

        # T3: 地址重复率（vin 出现次数 > 1）—— 归集行为的真实信号
        # 单位=地址（不是字节，字节会重复计数同一地址20次导致权重失真）
        # CSPRNG 对照是模拟 payload，无 vin 语义，跳过此检验
        if key != "csprng":
            vcounts = [it[2] for it in rows]
            dup = sum(1 for x in vcounts if x > 1)
            tot = len(vcounts)
            c = [dup, tot - dup]
            ca = [sum(1 for x in vcounts[:len(vcounts)//2] if x > 1), len(vcounts)//2]
            cb = [sum(1 for x in vcounts[len(vcounts)//2:] if x > 1), tot - len(vcounts)//2]
            # 机制零分布：一次性地址的重复率≈0（披露页：正常钱包地址极少被同法重复消费）
            # 用极小非零值避免除零；真实归集地址 dup/tot 远超此基线
            p_h0 = [1e-6, 1 - 1e-6]
            tests.append({
                "name": f"{key}|addr_repeat", "group": key,
                "whole": gof(c, p_h0), "half_a": gof(ca, p_h0), "half_b": gof(cb, p_h0),
                "is_h1": key in ("collectors", "pub_suspect"),
                "mech_ok": True,
                "note": f"归集行为：{dup}/{tot}个地址被vin重复消费；这是归集信号，非PRNG缺陷",
            })

        # T4: 零分布误设 —— G4 必须拦截
        c = [0, 0]; ca = [0, 0]; cb = [0, 0]
        for i, it in enumerate(stream):
            v = 0 if it[0] < 128 else 1
            c[v] += 1
            (ca if i < len(stream) // 2 else cb)[v] += 1
        tests.append({
            "name": f"{key}|half_domain_misspec", "group": key,
            "whole": gof(c, [0.9, 0.1]), "half_a": gof(ca, [0.9, 0.1]), "half_b": gof(cb, [0.9, 0.1]),
            "is_h1": False, "mech_ok": False,
            "mech_right": gof(c, [0.5, 0.5]),
            "note": "G4拦截：分析者用0.9/0.1零分布，真实机制0.5/0.5",
        })
    return tests


def run_fourgate(tests):
    pvals = [t["whole"]["p"] for t in tests]
    _, rejected = bh_fdr(pvals, ALPHA)
    results = []
    for i, t in enumerate(tests):
        w, ha, hb = t["whole"], t["half_a"], t["half_b"]
        repro = pearson(ha["resid"], hb["resid"])
        g1, g2 = bool(rejected[i]), repro > REPRO_THR
        g3, g4 = w["V"] >= V_FLOOR, t["mech_ok"]
        results.append({
            "name": t["name"], "group": t["group"],
            "p": w["p"], "chi2": w["chi2"], "df": w["df"], "V": w["V"], "repro": repro,
            "G1": g1, "G2": g2, "G3": g3, "G4": g4,
            "four": g1 and g2 and g3 and g4,
            "is_h1": t["is_h1"], "note": t["note"],
        })
    return results


def main():
    groups = build_groups()
    tests = make_tests(groups)
    results = run_fourgate(tests)

    # 解码器自检
    checks = []
    for addr, _, _ in PUB_RECV + PUB_SUSPECT:
        payload, typ = addr_payload(addr)
        checks.append({"addr": addr, "type": typ, "payload_len": len(payload) if payload else 0})
    expect_prefix = {"3": "P2SH", "bc1": "P2WPKH"}
    ok = all(c["payload_len"] == 20 for c in checks)
    print("decoder check:", "PASS" if ok else "FAIL")
    for c in checks:
        print("  ", c["addr"][:14], c["type"], c["payload_len"])

    payload = {
        "meta": {
            "date": "2026-12-05", "round": 2, "data_type": "real on-chain addresses",
            "sources": [
                "milksad.info/disclosure.html (官方披露页)",
                "mempool.space/api/address/:addr (余额/交易数)",
                "mempool.space/api/tx + blockstream.info/api/tx (vin回溯)",
            ],
            "thresholds": {"alpha": ALPHA, "repro": REPRO_THR, "V": V_FLOOR},
            "group_sizes": {k: len(v["rows"]) for k, v in groups.items()},
            "decoder_ok": ok,
        },
        "address_profiles": {
            "pub_recv": [{"addr": a, "label": l, "vin_repeat": c} for a, l, c in PUB_RECV],
            "pub_suspect": [{"addr": a, "label": l, "vin_repeat": c} for a, l, c in PUB_SUSPECT],
            "collectors": [{"addr": a, "label": l, "vin_repeat": c} for a, l, c in COLLECTORS],
            "swept_count": len(SWEPT),
        },
        "results": results,
    }
    out = RESULTS / "prng_fourgate_real_results.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nsaved {out}")
    print(f"\n{'test':38s} {'p':>9s} {'V':>7s} {'repro':>7s}  G1 G2 G3 G4 four H1")
    for r in results:
        print(f"{r['name']:38s} {r['p']:9.2e} {r['V']:7.3f} {r['repro']:7.3f}  "
              f"{int(r['G1'])}  {int(r['G2'])}  {int(r['G3'])}  {int(r['G4'])}  "
              f"{int(r['four'])}  {int(r['is_h1'])}")


if __name__ == "__main__":
    main()
