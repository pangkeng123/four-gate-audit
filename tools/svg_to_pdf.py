# -*- coding: utf-8 -*-
"""Convert the three submission figures from SVG to vector PDF.

Requires: svglib, reportlab  (pip install svglib reportlab)
Usage:    python tools/svg_to_pdf.py
"""
from pathlib import Path
from svglib.svglib import svg2rlg
from reportlab.graphics import renderPDF
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
# All three SVGs are authored at 780 px wide except Figure 1 (720 px);
# map them to the same 585 pt physical width used in the submission.
TARGET_WIDTH_PT = 585.0

for name in (
    "SC_figure1_penetration",
    "SC_figure2_split_vs_replication",
    "SC_figure3_calibration",
):
    src = FIGURES / f"{name}.svg"
    drawing = svg2rlg(str(src))
    scale = TARGET_WIDTH_PT / drawing.width
    drawing.width *= scale
    drawing.height *= scale
    drawing.scale(scale, scale)
    out = FIGURES / f"{name}.pdf"
    c = canvas.Canvas(str(out), pagesize=(drawing.width, drawing.height))
    renderPDF.draw(drawing, c, 0, 0)
    c.save()
    print(f"wrote {out.name}: {drawing.width:.1f} x {drawing.height:.1f} pt")
