"""Frames -> PNG files, spritesheet.png/.json, GIF previews."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image


def save_frames(frames: dict[str, list[Image.Image]], out: Path) -> None:
    for name, imgs in frames.items():
        d = out / "frames" / name
        d.mkdir(parents=True, exist_ok=True)
        for i, im in enumerate(imgs):
            im.save(d / f"{name}_{i:04d}.png")


def build_sheet(frames: dict[str, list[Image.Image]], meta: dict[str, dict], out: Path) -> dict:
    """One row per animation, one column per frame (cells = full frame size, so feet stay aligned)."""
    fw, fh = next(iter(frames.values()))[0].size
    cols = max(len(v) for v in frames.values())
    sheet = Image.new("RGBA", (cols * fw, len(frames) * fh), (0, 0, 0, 0))
    info = {"image": "spritesheet.png", "frame_size": [fw, fh], "animations": {}}
    for row, (name, imgs) in enumerate(frames.items()):
        rects = []
        for col, im in enumerate(imgs):
            sheet.paste(im, (col * fw, row * fh))
            rects.append([col * fw, row * fh, fw, fh])
        info["animations"][name] = {
            "row": row, "frames": len(imgs), "rects": rects,
            "fps": meta[name]["fps"], "loop": meta[name].get("loop", False),
        }
    sheet.save(out / "spritesheet.png")
    (out / "spritesheet.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    return info


def _on_bg(im: Image.Image, bg=(120, 128, 140)) -> Image.Image:
    base = Image.new("RGBA", im.size, bg + (255,))
    base.alpha_composite(im)
    return base.convert("RGB")


def save_previews(frames: dict[str, list[Image.Image]], meta: dict[str, dict], out: Path) -> None:
    d = out / "preview"
    d.mkdir(parents=True, exist_ok=True)
    for name, imgs in frames.items():
        rgb = [_on_bg(im) for im in imgs]
        dur = int(1000 / meta[name]["fps"])
        rgb[0].save(d / f"{name}.gif", save_all=True, append_images=rgb[1:], duration=dur, loop=0)
    # contact sheet on a flat background, for quick eyeballing
    fw, fh = next(iter(frames.values()))[0].size
    cols = max(len(v) for v in frames.values())
    sheet = Image.new("RGB", (cols * fw, len(frames) * fh), (120, 128, 140))
    for r, imgs in enumerate(frames.values()):
        for c, im in enumerate(imgs):
            sheet.paste(_on_bg(im), (c * fw, r * fh))
    sheet.save(d / "contact_sheet.png")
