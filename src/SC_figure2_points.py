# -*- coding: utf-8 -*-
"""重放 E1 固定种子随机流，导出 SC Figure 2 散点（与 Table 2 同源）。

顺序严格复刻 exp1_g2_vs_replication.main() 中 k=16 的场景顺序：
S1 -> S2 -> S3(theta 升序) -> S4；只取 k=16，不消耗后续 k=256 的随机流。
"""
import sys, json, random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
sys.path.insert(0, str(HERE))
import exp1_g2_vs_replication as e

rng = random.Random(e.SEED)
k, n = e.K_MAIN, e.N_MAIN
groups = e.groups_for(k)
q_uniform = [1.0 / k] * k
q_wrong = [0.5] + [0.5 / (k - 1)] * (k - 1)

wanted = {}
# S1
pairs = [e.run_pair(k, n, 0.15, rng, groups, q_uniform) for _ in range(e.PAIRS_MAIN)]
wanted["S1"] = pairs
# S2
pairs = [e.run_pair(k, n, 0.0, rng, groups, q_uniform, bump_A=0, bump=0.30)
         for _ in range(e.PAIRS_MAIN)]
wanted["S2"] = pairs
# S3 全部 theta 按原顺序消耗，但只保留 0.08
for th in e.THETAS_S3:
    pairs = [e.run_pair(k, n, th, rng, groups, q_uniform) for _ in range(e.PAIRS_MAIN)]
    if abs(th - 0.08) < 1e-12:
        wanted["S3"] = pairs
# S4
pairs = [e.run_pair(k, n, 0.0, rng, groups, q_wrong) for _ in range(e.PAIRS_MAIN)]
wanted["S4"] = pairs

out = {name: [[round(p["r_split"], 4), round(p["r_rep"], 4), int(p["p_B"] < e.P_THR)]
              for p in pairs] for name, pairs in wanted.items()}
dest = RESULTS / "SC_figure2_points.json"
dest.write_text(json.dumps(out), encoding="utf-8")

# 复核对账：Table 2 的四格
for name, pairs in wanted.items():
    s = e.summarize(pairs, name)
    print(name, "r_split", s["r_split_mean"], "r_rep", s["r_rep_mean"], "cells", s["cells"])
print("saved", dest)
