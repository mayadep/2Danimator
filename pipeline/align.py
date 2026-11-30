"""Normalises AI frames: common scale per animation, feet pinned to one baseline, one canvas size."""
from __future__ import annotations

import statistics
from dataclasses import dataclass

import numpy as np
from PIL import Image

PAD = 8


@dataclass
class Prepared:
    img: Image.Image          # trimmed to the character, scaled
    anchor_x: float           # x (in img) that gets pinned to the canvas centre
    src_h: int                # original trimmed height (for QA)
    src_w: int
    src_feet_y: int           # bottom of the character inside its source cell (for QA)
    cell_h: int


def _bbox(img: Image.Image, thresh: int = 8):
    a = np.asarray(img)[..., 3]
    ys, xs = np.where(a > thresh)
    if len(xs) == 0:
        return None
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def trim_all(cells: list[Image.Image]):
    out = []
    for c in cells:
        bb = _bbox(c)
        if bb is None:
            raise ValueError("an empty frame was found (nothing but background) - check the cols/rows")
        out.append((c, bb))
    return out


def reference_height(anims_trimmed: dict[str, list], ref_anim: str = "idle") -> float:
    pool = anims_trimmed.get(ref_anim) or next(iter(anims_trimmed.values()))
    return float(statistics.median(bb[3] - bb[1] for _, bb in pool))


def prepare(trimmed, anchor: str, scale: float, nearest: bool) -> list[Prepared]:
    res = Image.NEAREST if nearest else Image.LANCZOS
    out = []
    for cell, (x0, y0, x1, y1) in trimmed:
        im = cell.crop((x0, y0, x1, y1))
        w, h = im.size
        if scale != 1.0:
            im = im.resize((max(1, round(w * scale)), max(1, round(h * scale))), res)
        a = np.asarray(im)[..., 3] > 8
        if anchor == "centroid":
            xs = np.where(a.any(0))[0]
            ax = float((a.sum(0) * np.arange(a.shape[1])).sum() / max(1, a.sum()))
        elif anchor == "none":
            ax = (cell.width / 2 - x0) * scale
        else:  # feet: centre of the lowest 8% of the character
            band = a[max(0, a.shape[0] - max(2, a.shape[0] // 12)):]
            xs = np.where(band.any(0))[0]
            ax = float(xs.mean()) if len(xs) else im.width / 2
        out.append(Prepared(im, ax, h, w, y1, cell.height))
    return out


def canvas_size(all_prepared: list[Prepared]) -> tuple[int, int]:
    left = max(p.anchor_x for p in all_prepared)
    right = max(p.img.width - p.anchor_x for p in all_prepared)
    height = max(p.img.height for p in all_prepared)
    w = int(2 * max(left, right)) + 2 * PAD
    h = height + 2 * PAD
    return (w + 3) // 4 * 4, (h + 3) // 4 * 4


def place(p: Prepared, size: tuple[int, int]) -> Image.Image:
    W, H = size
    canvas = Image.new("RGBA", size, (0, 0, 0, 0))
    canvas.alpha_composite(p.img, (round(W / 2 - p.anchor_x), H - PAD - p.img.height))
    return canvas


def snap_palette(img: Image.Image, palette: np.ndarray) -> Image.Image:
    """Hard-threshold alpha and snap every colour to the nearest palette entry (pixel art)."""
    a = np.asarray(img).copy()
    flat = a[..., :3].reshape(-1, 3).astype(np.int32)
    d = ((flat[:, None, :] - palette[None, :, :].astype(np.int32)) ** 2).sum(-1)
    a[..., :3] = palette[d.argmin(1)].reshape(a.shape[0], a.shape[1], 3)
    a[..., 3] = np.where(a[..., 3] > 127, 255, 0)
    a[a[..., 3] == 0] = 0
    return Image.fromarray(a)


def extract_palette(concept_rgba: Image.Image, n: int) -> np.ndarray:
    a = np.asarray(concept_rgba)
    px = a[a[..., 3] > 200][:, :3]
    img = Image.fromarray(px.reshape(1, -1, 3).astype(np.uint8))
    q = img.quantize(colors=n, method=Image.Quantize.MEDIANCUT)
    pal = np.array(q.getpalette()[: n * 3], np.uint8).reshape(-1, 3)
    return pal
