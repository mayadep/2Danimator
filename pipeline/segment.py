"""Background removal for concept images and AI-generated frame sheets."""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def remove_background(img: Image.Image, lo: float = 14.0, hi: float = 48.0,
                      enclosed: bool | None = None) -> Image.Image:
    """Return RGBA. Uses existing alpha if the image has any transparency,
    otherwise flood-fills the border-connected background colour."""
    if img.mode in ("RGBA", "LA") or "transparency" in img.info:
        rgba = img.convert("RGBA")
        if np.asarray(rgba)[..., 3].min() < 250:
            return rgba

    rgb = np.asarray(img.convert("RGB")).astype(np.float32)
    h, w, _ = rgb.shape
    border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    bg = np.median(border, axis=0)
    dist = np.sqrt(((rgb - bg) ** 2).sum(-1))

    cand = Image.fromarray(((dist < lo) * 255).astype(np.uint8)).copy()  # copy: fromarray buffer is read-only
    seeds = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)]
    seeds += [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    for pt in seeds:
        if cand.getpixel(pt) == 255:
            ImageDraw.floodfill(cand, pt, 128)
    bg_mask = np.asarray(cand) == 128
    magenta_key = bool(bg[0] > 200 and bg[2] > 200 and bg[1] < 80)
    if enclosed is None:   # a chroma-key background never legitimately appears inside the art
        enclosed = magenta_key
    if enclosed:  # also drop background pixels not connected to the border (e.g. inside a bow)
        bg_mask |= dist < lo

    # anti-aliased band just outside the flood-filled background
    band = np.asarray(
        Image.fromarray((bg_mask * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    ) > 0
    band &= ~bg_mask
    soft = np.clip((dist - lo) / (hi - lo), 0.0, 1.0)
    alpha = np.where(bg_mask, 0.0, 1.0)
    alpha = np.where(band, soft, alpha)

    # remove the background colour mixed into edge pixels
    a = np.maximum(alpha, 1e-3)[..., None]
    col = np.where(alpha[..., None] < 0.99, (rgb - bg * (1 - a)) / a, rgb)
    col = np.clip(col, 0, 255)
    out = np.dstack([col, alpha * 255]).astype(np.uint8)
    if magenta_key:
        out = _despill_magenta(out)
    return Image.fromarray(out)


def alpha_bbox(img: Image.Image, thresh: int = 8):
    a = np.asarray(img)[..., 3]
    ys, xs = np.where(a > thresh)
    if len(xs) == 0:
        raise ValueError("concept image has no foreground")
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def _despill_magenta(a: np.ndarray, width: int = 5) -> np.ndarray:
    """Remove the pink fringe the keyed background leaves on the outline (edge pixels only,
    so legitimately purple/magenta art inside the character is untouched)."""
    transparent = Image.fromarray(((a[..., 3] < 8) * 255).astype(np.uint8))
    near = np.asarray(transparent.filter(ImageFilter.MaxFilter(width))) > 0
    edge = near & (a[..., 3] >= 8)
    rgb = a[..., :3].astype(np.int32)
    e = np.maximum(0, np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1])
    e = np.where(edge, e, 0)
    rgb[..., 0] -= e
    rgb[..., 2] -= e
    out = a.copy()
    out[..., :3] = np.clip(rgb, 0, 255)
    return out
