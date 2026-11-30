"""Consistency report for generated frames (so only the bad frames need re-rolling)."""
from __future__ import annotations

import statistics

import numpy as np
from PIL import Image


def mean_colour(img: Image.Image) -> np.ndarray:
    a = np.asarray(img)
    px = a[a[..., 3] > 200][:, :3].astype(np.float32)
    return px.mean(0) if len(px) else np.zeros(3, np.float32)


def report(prepared: dict[str, list], aligned: dict[str, list[Image.Image]],
           h_tol: float = 0.12, col_tol: float = 14.0) -> tuple[str, int]:
    """-> (text, number of warnings)."""
    lines, warn = [], 0
    for name, plist in prepared.items():
        hs = [p.src_h for p in plist]
        ws = [p.src_w for p in plist]
        mh = statistics.median(hs)
        cols = np.array([mean_colour(im) for im in aligned[name]])
        mc = np.median(cols, axis=0)
        lines.append(f"[{name}] {len(plist)} frames, median height {mh:.0f}px")
        for i, (p, c) in enumerate(zip(plist, cols)):
            dh = (p.src_h - mh) / mh
            dc = float(np.linalg.norm(c - mc))
            flags = []
            # tall/short outliers; attack poses legitimately change height, so only flag big jumps
            if abs(dh) > h_tol:
                flags.append(f"height {dh:+.0%}")
            if dc > col_tol:
                flags.append(f"colour drift {dc:.0f}")
            if flags:
                warn += 1
            lines.append(f"  frame {i:02d}: h={p.src_h:4d} w={p.src_w:4d}  "
                         + ("WARN " + ", ".join(flags) if flags else "ok"))
    lines.append("")
    lines.append(f"{warn} warning(s)" + ("  -> re-generate the flagged sheets/frames" if warn else ""))
    return "\n".join(lines), warn
