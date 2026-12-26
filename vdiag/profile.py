# -*- coding: utf-8 -*-
"""Private G4 calibration profile (never committed, never auto-disclosed).

The public CLI is oracle-free: it reads only binned counts and the assumed null q.
Gate 4 is an *external* mechanism judgment. This module lets the analyst keep the
mechanism facts, the derived q_M, control design, verdict and manual threshold
knobs in a local file outside the repository, and opt in to loading them with
`--profile PATH`.

Design rules:
- No profile file -> no G4 field anywhere in output (JSON or --human).
- A profile never alters the analytic core formula; manual knobs only adjust
  decision thresholds and are echoed as `manual_knobs` when a profile is used.
- The private block is emitted ONLY when `--profile` is explicitly passed and
  `--include-private` is set for `--out`; default `--out` writes public fields only.
"""
import json
import os
from pathlib import Path

DEFAULT_PROFILE_PATH = str(Path.home() / ".vdiag" / "g4_profile.json")

TEMPLATE = {
    "_comment": "PRIVATE - do not commit. G4 external mechanism calibration and manual knobs.",
    "profile_id": "local-calibration-01",
    "subject": "describe the dataset / domain here",
    "knobs": {
        "alpha": 0.05,
        "g2_r_min": 0.20,
        "rho": None,
        "v_alpha_multiplier": 1.0,
        "note": "manual adjustments applied on top of the analytic public computation"
    },
    "g4": {
        "M1_mechanism_facts": "",
        "M2_null_from_mechanism_q_M": "",
        "M3_independent_controls": "",
        "M4_scope_and_failure_conditions": "",
        "verdict": "INCONCLUSIVE",
        "calibration_note": ""
    }
}


def init_profile(path=None):
    """Write a blank private template to path (default ~/.vdiag/g4_profile.json)."""
    target = Path(path or DEFAULT_PROFILE_PATH).expanduser()
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return str(target), False
    with open(target, "w", encoding="utf-8") as f:
        json.dump(TEMPLATE, f, ensure_ascii=False, indent=2)
    return str(target), True


def load_profile(path):
    """Load a private profile dict; raises ValueError on malformed JSON."""
    with open(Path(path).expanduser(), encoding="utf-8") as f:
        d = json.load(f)
    if not isinstance(d, dict):
        raise ValueError("profile must be a JSON object")
    return d


def knobs(profile):
    return (profile or {}).get("knobs") or {}


def g4_block(profile):
    return (profile or {}).get("g4") or {}


def public_summary(profile):
    """Safe metadata that may be shown when a profile is attached."""
    g = g4_block(profile)
    return {
        "profile_id": (profile or {}).get("profile_id"),
        "verdict": g.get("verdict") or "INCONCLUSIVE",
        "calibration_note": g.get("calibration_note", ""),
    }
