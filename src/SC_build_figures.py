# -*- coding: utf-8 -*-
"""生成 SC 投稿稿的 Figure 2（E1 散点）与 Figure 3（E2 校准曲线）。

纯标准库输出 SVG；数据与 exp1/exp2 原始结果同源。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
FONT = "Helvetica,Arial"
RED, GREEN, BLUE, ORANGE = "#c62828", "#2e7d32", "#1565c0", "#ef6c00"
GRID, DARK, MUTED = "#e5e5e5", "#333333", "#666666"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def txt(x, y, s, size=11, fill=DARK, anchor="start", weight="normal"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" '
            f'font-family="{FONT}" font-size="{size}" fill="{fill}" '
            f'font-weight="{weight}">{esc(s)}</text>')


def line(x1, y1, x2, y2, color=GRID, width=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}"{d}/>')


def rect(x, y, w, h, fill="none", stroke="none", opacity=1):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'fill="{fill}" stroke="{stroke}" opacity="{opacity}"/>')


# ---------------------------------------------------------------- Figure 2
def figure2():
    pts = json.loads((RESULTS / "SC_figure2_points.json").read_text(encoding="utf-8"))
    W, H = 780, 650
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         rect(0, 0, W, H, "#ffffff"),
         txt(W / 2, 26, "Split-half stability versus independent replication",
             15, "#111", "middle", "bold"),
         txt(W / 2, 45, "E1, 300 pairs per scenario, k=16, n=2000; dashed lines mark the 0.20 cutoffs",
             11, MUTED, "middle")]

    panels = [
        ("S1  true deviation", "S1", GREEN, "296 pass / 4 fail"),
        ("S2  batch effect", "S2", BLUE, "183 split-pass, rep-fail"),
        ("S3  small effect (theta=0.08)", "S3", ORANGE, "54 split-fail, rep-pass"),
        ("S4  null misspecification", "S4", RED, "300/300 both pass"),
    ]
    for i, (title, key, color, note) in enumerate(panels):
        col, row = i % 2, i // 2
        x0 = 55 + col * 365
        y0 = 70 + row * 285
        px, py, pw, ph = x0 + 48, y0 + 30, 268, 182
        lo, hi = -0.35, 1.05
        def X(v): return px + (v - lo) / (hi - lo) * pw
        def Y(v): return py + ph - (v - lo) / (hi - lo) * ph

        o.append(txt(x0 + 8, y0 + 14, title, 11, "#222", "start", "bold"))
        o.append(rect(px, py, pw, ph, "#ffffff", "#bbbbbb"))
        # 两种分歧象限的淡色底（高度必须为正，否则 SVG rect 会反向溢出面板）
        o.append(rect(X(0.20), Y(hi), X(hi) - X(0.20), Y(0.20) - Y(hi), "#ffebee", opacity=0.75))
        o.append(rect(X(lo), Y(hi), X(0.20) - X(lo), Y(0.20) - Y(hi), "#fff3e0", opacity=0.75))
        for v in (-0.2, 0.0, 0.4, 0.6, 0.8, 1.0):
            o.append(line(px, Y(v), px + pw, Y(v), GRID))
            o.append(line(X(v), py, X(v), py + ph, GRID))
        o.append(line(X(0.20), py, X(0.20), py + ph, "#444444", 1.2, "5 4"))
        o.append(line(px, Y(0.20), px + pw, Y(0.20), "#444444", 1.2, "5 4"))
        o.append(txt(X(0.20) - 4, py + ph + 14, "0.20", 9, MUTED, "end"))
        o.append(txt(px - 5, Y(0.20) + 3, "0.20", 9, MUTED, "end"))
        o.append(txt(px + pw / 2, py + ph + 28, "r_split (same sample, two halves)", 10, MUTED, "middle"))
        o.append(txt(x0 + 6, py + ph / 2, "r_rep", 10, MUTED, "middle"))

        for rs, rr, _p in pts[key]:
            o.append(f'<circle cx="{X(rs):.1f}" cy="{Y(rr):.1f}" r="2.4" fill="{color}" opacity="0.55"/>')
        if key == "S4":
            # 300 点全部聚在右上角，注释移到左下空区，避免压在散点上
            o.append(txt(px + 6, py + ph - 8, note, 9, color, "start", "bold"))
        else:
            o.append(txt(px + pw - 6, py + 11, note, 9, color, "end", "bold"))
        o.append(txt(X(0.99), Y(-0.22), "split pass / rep fail", 8, "#c62828", "end"))
        o.append(txt(X(-0.30), Y(0.97), "rep pass / split fail", 8, "#e65100"))

    o.append(txt(W / 2, H - 12,
                 "Shaded quadrants are the two failure modes of the split-half screen; S4 lies entirely in the upper-right (both pass) and is rejected only by G4.",
                 10, MUTED, "middle"))
    o.append("</svg>")
    dest = FIGURES / "SC_figure2_split_vs_replication.svg"
    dest.write_text("\n".join(o), encoding="utf-8")
    print("wrote", dest)


# ---------------------------------------------------------------- Figure 3
def figure3():
    d = json.loads((RESULTS / "exp2_v_calibration_results.json").read_text(encoding="utf-8"))
    grids = {(g["k"], g["n"]): g for g in d["grids"]}
    cells = {(c["k"], c["n"]): c for c in d["cells"]}
    ks = d["meta"]["KS"]
    ns = d["meta"]["NS"]
    W, H = 780, 450
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         rect(0, 0, W, H, "#ffffff"),
         txt(W / 2, 26, "Calibrating the effect-size gate", 15, "#111", "middle", "bold"),
         txt(W / 2, 45, "Left: ROC curves for V_norm under two designs. Right: null acceptance of the fixed 0.03 rule across 16 designs.",
             11, MUTED, "middle")]

    # --- Panel A: ROC
    px, py, pw, ph = 62, 70, 270, 250
    o.append(txt(px, py - 12, "A  V_norm ROC (TPR vs FPR)", 12, "#222", "start", "bold"))
    o.append(rect(px, py, pw, ph, "#ffffff", "#bbbbbb"))
    o.append(line(px, py + ph, px + pw, py, "#999999", 1, "5 4"))
    for v in (0.0, 0.25, 0.5, 0.75, 1.0):
        yy = py + ph - v * ph
        xx = px + v * pw
        o.append(line(px, yy, px + pw, yy, GRID))
        o.append(line(xx, py, xx, py + ph, GRID))
        o.append(txt(px - 6, yy + 4, f"{v:.2f}", 9, MUTED, "end"))
        o.append(txt(xx, py + ph + 14, f"{v:.2f}", 9, MUTED, "middle"))
    o.append(txt(px + pw / 2, py + ph + 30, "false positive rate (FPR)", 10, MUTED, "middle"))

    designs = [((9, 800), RED, "solid"), ((256, 227294), BLUE, "dash")]
    for (kk, nn), color, _style in designs:
        g = grids[(kk, nn)]
        curve = g["VN_curve"]
        # FPR 单调化后画折线：按 FPR 排序，同 FPR 取最高 TPR
        best = {}
        for p in curve:
            f = round(p["FPR"], 4)
            if f not in best or p["TPR"] > best[f]:
                best[f] = p["TPR"]
        seq = sorted(best.items())
        dash = "" if _style == "solid" else ' stroke-dasharray="6 4"'
        points = " ".join(f"{px + f * pw:.1f},{py + ph - t * ph:.1f}" for f, t in seq)
        o.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.4"{dash}/>')
        b = g["best_VN"]
        bx, by = px + b["FPR"] * pw, py + ph - b["TPR"] * ph
        o.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4.5" fill="{color}"/>')
        label = f"k={kk}, n={nn}: V*={b['thr']:.2f}"
        lw = len(label) * 5.1 + 6
        o.append(rect(bx + 4, by - 17, lw, 13, "#ffffff", opacity=0.88))
        o.append(txt(bx + 6, by - 7, label, 9, color))

    # 固定 0.03 在极端设计的操作点 (1,1)
    o.append(f'<path d="M {px+pw-9:.1f} {py+9:.1f} l 10 10 M {px+pw+1:.1f} {py+9:.1f} l -10 10" '
             f'stroke="{RED}" stroke-width="2.2" fill="none"/>')
    o.append(rect(px + pw - 128, py + 18, 126, 30, "#ffffff", opacity=0.88))
    o.append(txt(px + pw - 8, py + 30, "fixed 0.03", 9, RED, "end", "bold"))
    o.append(txt(px + pw - 8, py + 43, "(FPR=TPR=1, J=0)", 8, RED, "end"))

    # --- Panel B: 4x4 热图
    hx, hy, cw, ch = 445, 88, 62, 52
    o.append(txt(hx - 12, py - 12, "B  Fixed 0.03: null acceptance rate", 12, "#222", "start", "bold"))
    short_n = {800: "800", 5000: "5k", 50000: "50k", 227294: "227k"}
    for j, nn in enumerate(ns):
        o.append(txt(hx + j * cw + cw / 2, hy - 8, short_n[nn], 10, MUTED, "middle"))
    o.append(txt(hx + 2 * cw, hy - 24, "n", 10, MUTED, "middle"))
    for i, kk in enumerate(ks):
        o.append(txt(hx - 8, hy + i * ch + ch / 2 + 4, f"k={kk}", 10, MUTED, "end"))
        for j, nn in enumerate(ns):
            rate = cells[(kk, nn)]["fixed003_H0_pass_rate"]
            # 白 -> 红 的颜色插值
            r, g, b = 255, int(255 - 197 * rate), int(255 - 197 * rate)
            x, y = hx + j * cw, hy + i * ch
            o.append(rect(x, y, cw - 3, ch - 3, f"rgb({r},{g},{b})", "#dddddd"))
            col = "#ffffff" if rate >= 0.6 else "#222222"
            o.append(txt(x + (cw - 3) / 2, y + (ch - 3) / 2 + 4, f"{rate:.0%}", 12, col, "middle", "bold"))
    o.append(txt(hx + 2 * cw, hy + 4 * ch + 26, "0% = all noise rejected; 100% = all noise accepted", 10, MUTED, "middle"))

    o.append(txt(W / 2, H - 16,
                 "V_norm = sqrt(chi2/(k-1)) has null mean 0.976--1.007 across all 16 designs; Youden-optimal cutoffs 1.04--1.66.",
                 10, MUTED, "middle"))
    o.append("</svg>")
    dest = FIGURES / "SC_figure3_calibration.svg"
    dest.write_text("\n".join(o), encoding="utf-8")
    print("wrote", dest)
    print("fixed 0.03 rates by (k,n):")
    for kk in ks:
        print(" k=", kk, [cells[(kk, nn)]["fixed003_H0_pass_rate"] for nn in ns])


if __name__ == "__main__":
    figure2()
    figure3()
