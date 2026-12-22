# -*- coding: utf-8 -*-
"""Generate the two-panel diagnostic figure directly from committed result JSONs.

Standard library only (Python 3.8+). Produces a vector PDF for LaTeX and an
SVG for visual inspection; both backends draw from the same primitive list.

Inputs (committed, seed 20261205):
  results/realdata_vdiag_case_results.json
  results/vn_feasibility_results.json

Outputs:
  manuscript/fig1_vdiag_diagnostic.pdf
  manuscript/fig1_vdiag_diagnostic.svg
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # four-gate-audit
RESULTS = os.path.join(ROOT, "results")
MANUSCRIPT = os.path.join(ROOT, "manuscript")
W, H = 520.0, 250.0


class Canvas(object):
    """Minimal vector drawing surface emitting both PDF and SVG."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.ops = []

    def line(self, x1, y1, x2, y2, width=0.8, gray=0.0, dash=None):
        self.ops.append(("line", x1, y1, x2, y2, width, gray, dash))

    def rect(self, x, y, w, h, fill=1.0, stroke=None, width=0.6):
        self.ops.append(("rect", x, y, w, h, fill, stroke, width))

    def circle(self, cx, cy, r, fill=0.0, stroke=0.0, width=0.8):
        self.ops.append(("circle", cx, cy, r, fill, stroke, width))

    def poly(self, pts, width=1.0, gray=0.0, dash=None):
        self.ops.append(("poly", list(pts), width, gray, dash))

    def text(self, x, y, s, size=8.0, gray=0.0, bold=False, align="left", italic=False):
        self.ops.append(("text", x, y, str(s), size, gray, bold, align, italic))

    def to_svg(self):
        out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" '
               'viewBox="0 0 %g %g">' % (self.w, self.h, self.w, self.h)]
        out.append('<rect x="0" y="0" width="%g" height="%g" fill="white"/>' % (self.w, self.h))
        for op in self.ops:
            kind = op[0]
            if kind == "line":
                _, x1, y1, x2, y2, wd, gr, dash = op
                d = ' stroke-dasharray="%s"' % ",".join(str(v) for v in dash) if dash else ""
                out.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="rgb(%d,%d,%d)" '
                           'stroke-width="%.2f"%s/>' % (x1, y1, x2, y2, gr * 255, gr * 255, gr * 255, wd, d))
            elif kind == "rect":
                _, x, y, ww, hh, fill, stroke, wd = op
                st = ('stroke="rgb(%d,%d,%d)" stroke-width="%.2f"' %
                      (stroke * 255, stroke * 255, stroke * 255, wd)) if stroke is not None else 'stroke="none"'
                out.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="rgb(%d,%d,%d)" %s/>'
                           % (x, y, ww, hh, fill * 255, fill * 255, fill * 255, st))
            elif kind == "circle":
                _, cx, cy, r, fill, stroke, wd = op
                out.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="rgb(%d,%d,%d)" '
                           'stroke="rgb(%d,%d,%d)" stroke-width="%.2f"/>'
                           % (cx, cy, r, fill * 255, fill * 255, fill * 255,
                              stroke * 255, stroke * 255, stroke * 255, wd))
            elif kind == "poly":
                _, pts, wd, gr, dash = op
                d = ' stroke-dasharray="%s"' % ",".join(str(v) for v in dash) if dash else ""
                p = " ".join("%.2f,%.2f" % (x, y) for x, y in pts)
                out.append('<polyline points="%s" fill="none" stroke="rgb(%d,%d,%d)" '
                           'stroke-width="%.2f"%s/>' % (p, gr * 255, gr * 255, gr * 255, wd, d))
            elif kind == "text":
                _, x, y, s, size, gr, bold, align, italic = op
                anchor = {"left": "start", "center": "middle", "right": "end"}[align]
                style = "font-weight:bold;" if bold else ""
                style += "font-style:italic;" if italic else ""
                txt = (s.replace("&", "&amp;").replace("<", "&lt;")
                       .replace(">", "&gt;").replace('"', "&quot;"))
                out.append('<text x="%.2f" y="%.2f" font-family="Helvetica,Arial,sans-serif" '
                           'font-size="%.2f" fill="rgb(%d,%d,%d)" text-anchor="%s" style="%s">%s</text>'
                           % (x, y + size * 0.78, size, gr * 255, gr * 255, gr * 255, anchor, style, txt))
        out.append("</svg>")
        return "\n".join(out) + "\n"

    def to_png(self, path, scale=3):
        """Raster preview using Pillow (optional; PDF is the vector deliverable)."""
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new("RGB", (int(self.w * scale), int(self.h * scale)), "white")
        dr = ImageDraw.Draw(img)
        font_path = "C:/Windows/Fonts/arial.ttf"
        bold_path = "C:/Windows/Fonts/arialbd.ttf"
        italic_path = "C:/Windows/Fonts/ariali.ttf"

        def font(sz, bold, italic):
            fp = bold_path if bold else (italic_path if italic else font_path)
            px = max(8, int(round(sz * scale)))
            try:
                return ImageFont.truetype(fp, px)
            except OSError:
                return ImageFont.load_default()

        def pt(x, y):
            return (x * scale, y * scale)

        def rgb(gr):
            v = int(round(gr * 255))
            return (v, v, v)

        for op in self.ops:
            kind = op[0]
            if kind == "line":
                _, x1, y1, x2, y2, wd, gr, dash = op
                if dash:
                    dist = math.hypot(x2 - x1, y2 - y1)
                    pos = 0.0
                    period = sum(dash)
                    while pos < dist:
                        for seg in dash:
                            a = min(pos, dist)
                            b = min(pos + seg, dist)
                            if b > a:
                                t1, t2 = a / dist, b / dist
                                dr.line([pt(x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1),
                                         pt(x1 + (x2 - x1) * t2, y1 + (y2 - y1) * t2)],
                                        fill=rgb(gr), width=max(1, int(round(wd * scale))))
                            pos += seg
                else:
                    dr.line([pt(x1, y1), pt(x2, y2)], fill=rgb(gr), width=max(1, int(round(wd * scale))))
            elif kind == "rect":
                _, x, y, ww, hh, fill, stroke, wd = op
                ax, ay = pt(x, y)
                bx, by = pt(x + ww, y + hh)
                dr.rectangle([min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)], fill=rgb(fill),
                             outline=rgb(stroke) if stroke is not None else None,
                             width=max(1, int(round(wd * scale))) if stroke is not None else 1)
            elif kind == "circle":
                _, cx, cy, r, fill, stroke, wd = op
                dr.ellipse([pt(cx - r, cy - r), pt(cx + r, cy + r)], fill=rgb(fill),
                           outline=rgb(stroke), width=max(1, int(round(wd * scale))))
            elif kind == "poly":
                _, pts, wd, gr, dash = op
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    if dash:
                        total = math.hypot(bx - ax, by - ay)
                        pos = 0.0
                        while pos < total:
                            for seg in dash:
                                a, b = min(pos, total), min(pos + seg, total)
                                if b > a:
                                    t1, t2 = a / total, b / total
                                    dr.line([pt(ax + (bx - ax) * t1, ay + (by - ay) * t1),
                                             pt(ax + (bx - ax) * t2, ay + (by - ay) * t2)],
                                            fill=rgb(gr), width=max(1, int(round(wd * scale))))
                                pos += seg
                    else:
                        dr.line([pt(ax, ay), pt(bx, by)], fill=rgb(gr), width=max(1, int(round(wd * scale))))
            elif kind == "text":
                _, x, y, s, size, gr, bold, align, italic = op
                f = font(size, bold, italic)
                bb = dr.textbbox((0, 0), s, font=f)
                tw = bb[2] - bb[0]
                tx = x - tw / 2 if align == "center" else (x - tw if align == "right" else x)
                dr.text(pt(tx, y), s, fill=rgb(gr), font=f)
        img.save(path)

    def to_pdf(self):
        s = []
        s.append("0.75 0.75 0.75 RG 0.5 w %.2f %.2f %.2f %.2f re S" % (0.5, 0.5, self.w - 1, self.h - 1))
        for op in self.ops:
            kind = op[0]
            if kind == "line":
                _, x1, y1, x2, y2, wd, gr, dash = op
                if dash:
                    s.append("[%s] 0 d" % " ".join(str(v) for v in dash))
                else:
                    s.append("[] 0 d")
                s.append("%.3f G %.2f w %.2f %.2f m %.2f %.2f l S" %
                         (gr, wd, x1, self.h - y1, x2, self.h - y2))
            elif kind == "rect":
                _, x, y, ww, hh, fill, stroke, wd = op
                s.append("%.3f g %.2f %.2f %.2f %.2f re f" %
                         (fill, x, self.h - y - hh, ww, hh))
                if stroke is not None:
                    s.append("%.3f G %.2f w %.2f %.2f %.2f %.2f re S" %
                             (stroke, wd, x, self.h - y - hh, ww, hh))
            elif kind == "circle":
                _, cx, cy, r, fill, stroke, wd = op
                # cubic Bezier approximation of a circle
                k = 0.55228475 * r
                x, y = cx, self.h - cy
                s.append("%.3f g %.3f G %.2f w" % (fill, stroke, wd))
                s.append("%.2f %.2f m %.2f %.2f %.2f %.2f %.2f %.2f c" %
                         (x + r, y, x + r, y + k, x + k, y + r, x, y + r))
                s.append("%.2f %.2f %.2f %.2f %.2f %.2f c" %
                         (x - k, y + r, x - r, y + k, x - r, y))
                s.append("%.2f %.2f %.2f %.2f %.2f %.2f c" %
                         (x - r, y - k, x - k, y - r, x, y - r))
                s.append("%.2f %.2f %.2f %.2f %.2f %.2f c f" %
                         (x + k, y - r, x + r, y - k, x + r, y))
            elif kind == "poly":
                _, pts, wd, gr, dash = op
                if dash:
                    s.append("[%s] 0 d" % " ".join(str(v) for v in dash))
                else:
                    s.append("[] 0 d")
                s.append("%.3f G %.2f w" % (gr, wd))
                for idx, (x, y) in enumerate(pts):
                    s.append("%.2f %.2f %s" % (x, self.h - y, "m" if idx == 0 else "l"))
                s.append("S")
            elif kind == "text":
                _, x, y, t, size, gr, bold, align, italic = op
                font = "/F2" if bold else ("/F3" if italic else "/F1")
                t = t.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
                # approximate text width for alignment (Helvetica average ~0.52 em)
                tw = len(t) * size * 0.50
                tx = x - tw / 2 if align == "center" else (x - tw if align == "right" else x)
                s.append("BT %s %.2f Tf %.3f g %.2f %.2f Td (%s) Tj ET" %
                         (font, size, gr, tx, self.h - y - size * 0.78, t))
        stream = ("\n".join(s) + "\n").encode("latin-1")
        objs = []
        objs.append(b"<< /Type /Catalog /Pages 2 0 R >>")
        objs.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
        objs.append(("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 %.2f %.2f] "
                     "/Resources << /Font << /F1 5 0 R /F2 6 0 R /F3 7 0 R >> >> /Contents 4 0 R >>"
                     % (self.w, self.h)).encode("latin-1"))
        objs.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"endstream")
        objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
        objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>")
        objs.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Oblique /Encoding /WinAnsiEncoding >>")
        out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = [0]
        for i, obj in enumerate(objs, 1):
            offsets.append(len(out))
            out += ("%d 0 obj\n" % i).encode("ascii") + obj + b"\nendobj\n"
        xref = len(out)
        out += ("xref\n0 %d\n" % (len(objs) + 1)).encode("ascii")
        out += b"0000000000 65535 f \n"
        for off in offsets[1:]:
            out += ("%010d 00000 n \n" % off).encode("ascii")
        out += ("trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n"
                % (len(objs) + 1, xref)).encode("ascii")
        return bytes(out)


def axes(c, x0, ytop, x1, ybot, xmax, ymax, xticks, yticks, xlabel, ylabel):
    """Canvas uses top-left origin; ytop < ybot, data value 0 sits at ybot."""
    c.line(x0, ybot, x1, ybot, 0.9, 0.0)
    c.line(x0, ytop, x0, ybot, 0.9, 0.0)
    for t in xticks:
        xx = x0 + (x1 - x0) * t / xmax
        c.line(xx, ybot, xx, ybot + 3, 0.7, 0.0)
        c.text(xx, ybot + 6, "%g" % t, 7.0, 0.0, align="center")
    for t in yticks:
        yy = ybot - (ybot - ytop) * t / ymax
        c.line(x0 - 3, yy, x0, yy, 0.7, 0.0)
        c.text(x0 - 5, yy, "%g" % t, 7.0, 0.0, align="right")
    c.text((x0 + x1) / 2, ybot + 19, xlabel, 8.0, 0.0, align="center")
    c.text(x0, ytop - 4, ylabel, 8.0, 0.0, align="left")


def main():
    real = json.load(open(os.path.join(RESULTS, "realdata_vdiag_case_results.json"), encoding="utf-8"))
    feas = json.load(open(os.path.join(RESULTS, "vn_feasibility_results.json"), encoding="utf-8"))
    b = real["results"]["byte256"]["datasets"]
    weak = b["weak_private_keys"]["v_per_pos"]
    csprng = b["csprng_control"]["v_per_pos"]
    hashed = b["real_hashed_address"]["v_per_pos"]
    thr_b = b["weak_private_keys"]["threshold"]
    sc = feas["scenario_summary"]
    thr_k16 = 1.2909  # analytic level-0.05 threshold, Corollary 2 (k=16)
    thr_cal = round(feas["thr_star"], 2)

    c = Canvas(W, H)
    # ---- Panel (a): real-data localization ----
    x0, ytop, x1, ybot = 46.0, 48.0, 248.0, 198.0
    axes(c, x0, ytop, x1, ybot, 31, 6.5, [0, 5, 10, 15, 20, 25, 30],
         [0, 1, 2, 3, 4, 5, 6], "Byte position j", "V_norm")
    c.text(x0, 22, "(a) Real data: per-position V_norm (k = 256, n = 57)", 8.0, 0.0, bold=True)

    def px(j):
        return x0 + (x1 - x0) * j / 31.0

    def py(v):
        return ybot - (ybot - ytop) * v / 6.5

    yy = py(thr_b)
    c.line(x0, yy, x1, yy, 0.9, 0.25, [4, 2])
    c.text(x1 - 2, yy - 3, "v0.05 = 1.0724", 7.0, 0.25, align="right")
    # hashed-address control has only 20 non-empty byte positions (positions 20-31 are empty)
    c.poly([(px(j), py(v)) for j, v in enumerate(hashed[:20])], 0.9, 0.55, [1, 2])
    for j in range(0, 20, 4):
        c.circle(px(j), py(hashed[j]), 1.6, 1.0, 0.55, 0.7)
    c.poly([(px(j), py(v)) for j, v in enumerate(csprng)], 1.0, 0.35, [4, 2])
    for j in range(0, 32, 4):
        c.rect(px(j) - 1.6, py(csprng[j]) - 1.6, 3.2, 3.2, 1.0, 0.35, 0.7)
    c.poly([(px(j), py(v)) for j, v in enumerate(weak)], 1.4, 0.0)
    for j, v in enumerate(weak):
        c.circle(px(j), py(v), 1.8, 0.0, 0.0, 0.6)
    # legend (upper-right, clear of the weak-key curve)
    lx, ly = x1 - 178, ytop + 10
    c.line(lx, ly, lx + 12, ly, 1.4, 0.0)
    c.circle(lx + 6, ly, 1.8, 0.0, 0.0, 0.6)
    c.text(lx + 16, ly, "weak keys", 7.0, 0.0)
    c.line(lx + 68, ly, lx + 80, ly, 1.0, 0.35, [4, 2])
    c.text(lx + 84, ly, "CSPRNG", 7.0, 0.35)
    c.line(lx + 128, ly, lx + 140, ly, 0.9, 0.55, [1, 2])
    c.text(lx + 144, ly, "hashed (0-19)", 7.0, 0.55)

    # ---- Panel (b): simulation scenario separation ----
    x0, ytop, x1, ybot = 310.0, 48.0, 502.0, 198.0
    axes(c, x0, ytop, x1, ybot, 4, 5.5, [], [0, 1, 2, 3, 4, 5], "Scenario", "V_diag")
    c.text(x0, 22, "(b) Simulation: mean V_diag (k = 16, m = 30)", 8.0, 0.0, bold=True)
    for t, lab in enumerate(["S0", "S1", "S2", "S3"]):
        c.text(x0 + (x1 - x0) * (t + 0.5) / 4, ybot + 6, lab, 7.5, 0.0, align="center")

    def pyb(v):
        return ybot - (ybot - ytop) * v / 5.5

    for val, gray, dash in [(thr_k16, 0.15, [4, 2]), (thr_cal, 0.45, [1, 2])]:
        c.line(x0, pyb(val), x1, pyb(val), 0.9, gray, dash)
    # threshold key at top-left of panel (b), clear of the tall S2/S3 bars
    c.line(x0 + 6, ytop + 9, x0 + 20, ytop + 9, 0.9, 0.15, [4, 2])
    c.text(x0 + 24, ytop + 9, "analytic v0.05 = 1.2909", 6.8, 0.15)
    c.line(x0 + 6, ytop + 18, x0 + 20, ytop + 18, 0.9, 0.45, [1, 2])
    c.text(x0 + 24, ytop + 18, "calibrated V* = 1.83", 6.8, 0.45)
    for t, key in enumerate(["S0", "S1", "S2", "S3"]):
        mean = sc[key]["vn_diag_mean"]
        sd = sc[key]["vn_diag_sd"]
        cx = x0 + (x1 - x0) * (t + 0.5) / 4
        ym = pyb(mean)
        yhi = pyb(mean + sd)
        ylo = pyb(mean - sd)
        c.rect(cx - 11, ym, 22, ybot - ym, 0.88)
        c.line(cx, yhi, cx, ylo, 0.9, 0.0)
        c.line(cx - 4, yhi, cx + 4, yhi, 0.9, 0.0)
        c.line(cx - 4, ylo, cx + 4, ylo, 0.9, 0.0)
        c.text(cx, yhi - 3, "%.2f" % mean, 7.0, 0.0, align="center")
    c.text(406, 236, "Error bars: +/-1 SD (R = 200). S0/S1: correct null; S2/S3: aligned misspecification.",
           6.8, 0.25, align="center")

    os.makedirs(MANUSCRIPT, exist_ok=True)
    svg_path = os.path.join(MANUSCRIPT, "fig1_vdiag_diagnostic.svg")
    pdf_path = os.path.join(MANUSCRIPT, "fig1_vdiag_diagnostic.pdf")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(c.to_svg())
    with open(pdf_path, "wb") as f:
        f.write(c.to_pdf())
    print("wrote", svg_path)
    print("wrote", pdf_path)
    if "--png" in sys.argv:  # optional raster preview (requires Pillow)
        png_path = os.path.join(MANUSCRIPT, "fig1_vdiag_diagnostic_preview.png")
        c.to_png(png_path)
        print("wrote", png_path)


if __name__ == "__main__":
    main()
