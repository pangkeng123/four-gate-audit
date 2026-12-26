# -*- coding: utf-8 -*-
"""Oracle-free diagnostic for null-distribution misspecification (V_diag)."""
from .core import diagnose, level_alpha_threshold  # noqa: F401

__all__ = ["diagnose", "level_alpha_threshold"]
