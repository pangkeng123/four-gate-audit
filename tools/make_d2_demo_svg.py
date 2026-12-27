"""Generate a 30-second terminal demo SVG from the real vdiag CLI output.

No hardcoded numbers: every result line is captured from
`python -m vdiag examples/milksad_min.json --human`, so the asset cannot drift
away from the reproducible command. Standard library only.
"""

import html
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CMD = [sys.executable, "-m", "vdiag", "examples/milksad_min.json", "--human"]
OUT = ROOT / "docs" / "assets" / "d2_cli_demo.svg"

KEEP_PREFIXES = (
    "Milk Sad",
    "LOW-ENTROPY",
    "  status",
    "  V_diag",
    "  G1 BH-FDR",
    "  G2 split r",
    "  G3 V_norm",
    "NOTE:",
    "the generating mechanism.",
)


def capture_lines():
    raw = subprocess.run(CMD, cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [line.rstrip() for line in raw.splitlines() if line.startswith(KEEP_PREFIXES)]


def build_svg(lines):
    width, height = 920, 540
    line_h, top = 21, 84
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" '
        'aria-label="Real terminal output of python -m vdiag examples/milksad_min.json --human">',
        "<style>",
        "  .bg { fill: #11151c; }",
        "  .bar { fill: #1c232e; }",
        "  .cmd { fill: #e6edf3; font: 600 15px ui-monospace, SFMono-Regular, Consolas, monospace; }",
        "  .out { fill: #c9d1d9; font: 13px ui-monospace, SFMono-Regular, Consolas, monospace; }",
        "  .hdr { fill: #8b949e; font: 12px ui-monospace, SFMono-Regular, Consolas, monospace; }",
        "  .alarm { fill: #ff7b72; }",
        "  .label { fill: #79c0ff; }",
        "</style>",
        f'<rect class="bg" width="{width}" height="{height}" rx="12"/>',
        f'<rect class="bar" width="{width}" height="44" rx="12"/>',
        f'<rect class="bar" x="0" y="32" width="{width}" height="12"/>',
        '<circle cx="20" cy="22" r="6" fill="#ff5f56"/>',
        '<circle cx="40" cy="22" r="6" fill="#ffbd2e"/>',
        '<circle cx="60" cy="22" r="6" fill="#27c93f"/>',
        '<text class="cmd" x="84" y="27">$ python -m vdiag examples/milksad_min.json --human</text>',
    ]
    for i, line in enumerate(lines):
        y = top + i * line_h
        cls = "out"
        if "NULL_MIS_SPECIFIED" in line or "EXCEEDS_THRESHOLD" in line:
            cls = "out alarm"
        elif "V_diag" in line:
            cls = "out label"
        elif line.startswith("Milk Sad") or line.startswith("LOW-ENTROPY"):
            cls = "hdr"
        parts.append(
            f'<text class="{cls}" x="22" y="{y}" xml:space="preserve">'
            f"{html.escape(line)}</text>"
        )
    parts.append(
        f'<text class="hdr" x="22" y="{height - 18}">'
        "Generated from live CLI output by tools/make_d2_demo_svg.py — no hardcoded numbers"
        "</text>"
    )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    lines = capture_lines()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_svg(lines), encoding="utf-8")
    print("WROTE", OUT.relative_to(ROOT), "lines:", len(lines))


if __name__ == "__main__":
    main()
