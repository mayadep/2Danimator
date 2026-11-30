"""Reads raw AI output (a sheet image or a folder of single frames) into a list of RGBA cells."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

from .segment import remove_background

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def _runs(mask: np.ndarray, min_gap: int):
    """Spans of True separated by at least min_gap False values."""
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return []
    runs, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > min_gap:
            runs.append((start, prev + 1))
            start = i
        prev = i
    runs.append((start, prev + 1))
    return runs


def split_sheet(rgba: Image.Image, cols: int | None, rows: int, expected: int | None):
    """Cut a keyed sheet into cells. Equal cells when cols is given; otherwise find the
    frames from the gaps between them (falls back to equal cells if the count differs)."""
    w, h = rgba.size
    if cols:
        cw, ch = w / cols, h / rows
        return [rgba.crop((round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch)))
                for r in range(rows) for c in range(cols)]
    alpha = np.asarray(rgba)[..., 3] > 8
    runs = _runs(alpha.any(0), max(2, w // 200))
    if expected and len(runs) != expected:
        print(f"  WARNING: found {len(runs)} frames by gaps, expected {expected}; "
              f"set cols explicitly in manifest.json", file=sys.stderr)
        if expected:
            return split_sheet(rgba, expected, 1, None)
    # equal-width cells centred on each run keeps wide poses from being cut
    cw = max(b - a for a, b in runs) + 8
    out = []
    for a, b in runs:
        cx = (a + b) // 2
        x0 = max(0, cx - cw // 2)
        out.append(rgba.crop((x0, 0, min(w, x0 + cw), h)))
    return out


def load_animation(raw_dir: Path, spec: dict, bg: dict) -> list[Image.Image]:
    """-> list of full-cell RGBA images (background removed)."""
    src = raw_dir / spec["source"]
    if src.is_dir():
        files = sorted(p for p in src.iterdir() if p.suffix.lower() in IMG_EXT)
        return [remove_background(Image.open(p), **bg) for p in files]
    sheet = remove_background(Image.open(src), **bg)
    return split_sheet(sheet, spec.get("cols"), spec.get("rows", 1), spec.get("frames"))
