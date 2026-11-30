"""
python -m pipeline prompts --concept samples/archer2.png      -> build/prompts.md
python -m pipeline build --raw raw --concept samples/archer2.png --out build/archer --nearest
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

from PIL import Image

from . import align, qa
from .anims import DEFAULT_ANIMS, load_actions
from .export_godot import export_godot
from .export_sheet import build_sheet, save_frames, save_previews
from .prompts import write_prompts
from .segment import remove_background
from .slice import IMG_EXT, load_animation

ROOT = Path(__file__).resolve().parent.parent


def read_manifest(raw: Path) -> dict:
    mf = raw / "manifest.json"
    cfg = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}
    anims = cfg.get("animations", {})
    if not anims:  # auto-detect raw/<name>.<ext> or raw/<name>/ for the default animation set
        for name, d in DEFAULT_ANIMS.items():
            hit = next((p for p in [raw / name] + [raw / f"{name}{e}" for e in IMG_EXT]
                        if p.exists()), None)
            if hit:
                anims[name] = {"source": hit.name, "cols": d["frames"], "rows": 1}
    for name, a in anims.items():
        base = DEFAULT_ANIMS.get(name, {"fps": 12, "loop": False, "anchor": "feet", "frames": None})
        for k in ("fps", "loop", "anchor"):
            a.setdefault(k, base[k])
        a.setdefault("frames", a.get("cols") or base["frames"])
    return {"bg": cfg.get("bg", {}), "animations": anims}


def cmd_prompts(args) -> int:
    out = write_prompts(Path(args.out), anims=DEFAULT_ANIMS, actions=load_actions(args.actions),
                        view=args.view, pixel_art=not args.smooth, description=args.describe)
    print("wrote", out)
    return 0


def cmd_build(args) -> int:
    raw, out = Path(args.raw), Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    mf = read_manifest(raw)
    if not mf["animations"]:
        print(f"no animations found in {raw} (put <name>.png files there or write manifest.json)",
              file=sys.stderr)
        return 1
    bg = {"lo": 14.0, "hi": 48.0, "enclosed": None, **mf["bg"]}
    for key, val in (("lo", args.bg_lo), ("hi", args.bg_hi)):
        if val is not None:
            bg[key] = val
    if args.bg_enclosed:
        bg["enclosed"] = True

    trimmed = {}
    for name, spec in mf["animations"].items():
        cells = load_animation(raw, spec, bg)
        trimmed[name] = align.trim_all(cells)
        print(f"[load] {name}: {len(cells)} frames")
        if spec.get("frames") and len(cells) != spec["frames"]:
            print(f"  WARNING: expected {spec['frames']} frames", file=sys.stderr)

    ref_h = align.reference_height(trimmed)
    target = args.char_height or ref_h
    prepared = {}
    for name, spec in mf["animations"].items():
        scale = target / ref_h
        if args.match_height:
            # idle sets the reference; rescale others so the median frame height matches
            scale *= ref_h / statistics.median(bb[3] - bb[1] for _, bb in trimmed[name])
        prepared[name] = align.prepare(trimmed[name], spec["anchor"], scale, args.nearest)

    size = align.canvas_size([p for pl in prepared.values() for p in pl])
    palette = None
    if args.snap:
        if not args.concept:
            print("--snap needs --concept", file=sys.stderr)
            return 1
        palette = align.extract_palette(remove_background(Image.open(args.concept)), args.snap)
    frames = {}
    for name, pl in prepared.items():
        imgs = [align.place(p, size) for p in pl]
        if palette is not None:
            imgs = [align.snap_palette(i, palette) for i in imgs]
        frames[name] = imgs
    print(f"[align] canvas {size[0]}x{size[1]}, character height {ref_h:.0f}px -> {target:.0f}px")

    text, _ = qa.report(prepared, frames)
    (out / "qa.txt").write_text(text, encoding="utf-8")
    print(text)

    meta = {n: {"fps": s["fps"], "loop": s["loop"]} for n, s in mf["animations"].items()}
    save_frames(frames, out)
    info = build_sheet(frames, meta, out)
    save_previews(frames, meta, out)
    proj = export_godot(info, out / "spritesheet.png", out, align.PAD, pixel_art=args.nearest)
    print(f"[done] {out}: frames/ spritesheet.png/.json preview/ qa.txt {proj.name}/")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="pipeline", description="AI frames -> sprite sheet -> Godot")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("prompts", help="write copy-paste prompts for an external image AI")
    p.add_argument("--out", default=str(ROOT / "build" / "prompts.md"))
    p.add_argument("--actions", default=str(ROOT / "configs" / "actions.json"))
    p.add_argument("--view", choices=["side", "front"], default="side")
    p.add_argument("--smooth", action="store_true", help="not pixel art")
    p.add_argument("--describe", default="", help="short character description to add")
    p.set_defaults(fn=cmd_prompts)

    b = sub.add_parser("build", help="raw AI sheets/frames -> aligned frames, sheet, Godot project")
    b.add_argument("--raw", default=str(ROOT / "raw"))
    b.add_argument("--out", default=str(ROOT / "build" / "character"))
    b.add_argument("--concept", help="concept image (needed for --snap)")
    b.add_argument("--char-height", type=float, default=0, help="final character height in px (0 = keep)")
    b.add_argument("--nearest", action="store_true", help="pixel-art mode: no smoothing")
    b.add_argument("--snap", type=int, default=0, metavar="N", help="snap colours to an N-colour palette from the concept")
    b.add_argument("--match-height", action="store_true", help="rescale each animation so its median height equals idle's")
    b.add_argument("--bg-lo", type=float)
    b.add_argument("--bg-hi", type=float)
    b.add_argument("--bg-enclosed", action="store_true")
    b.set_defaults(fn=cmd_build)

    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
