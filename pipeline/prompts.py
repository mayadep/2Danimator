"""Writes build/prompts.md: copy-paste prompts for an external image AI, one per animation."""
from __future__ import annotations

from pathlib import Path

from .anims import DEFAULT_ANIMS

KEY_HEX = "#FF00FF"


def make_prompts(manifest_anims: dict, actions: dict[str, str], view: str = "side",
                 pixel_art: bool = True, description: str = "") -> str:
    facing = ("side view, facing right" if view == "side" else "front view, facing the camera")
    style = ("pixel art, crisp hard edges, no anti-aliasing, no gradients, no blur, limited palette"
             if pixel_art else "clean 2D game sprite, flat colours, consistent line weight")
    out = [
        "# Frame generation prompts",
        "",
        "How to use: for EACH section below, attach `concept.png` (the character reference) to the "
        "image AI and paste the prompt. Save the result as `raw/<name>.png` (name = section title) "
        "and run `python -m pipeline build`.",
        "",
        "Tips: generate several times and keep the most consistent sheet; if one frame is bad, "
        "re-roll the whole sheet (single frames drift in style). If the AI will not respect the "
        "grid, ask for one frame per image and put them in `raw/<name>/` instead.",
        "",
    ]
    for name, a in manifest_anims.items():
        n = a["frames"]
        action = actions.get(name, f"{name} animation")
        out += [
            f"## {name}  ({n} frames, {a['fps']} fps, {'loop' if a['loop'] else 'one-shot'})",
            "",
            "```",
            f"Using the attached character reference, draw a sprite animation sheet of exactly the "
            f"same character{(' (' + description + ')') if description else ''}: {action}",
            "",
            f"Layout: ONE horizontal strip of exactly {n} frames, left to right, in time order, "
            f"equal-width cells, no borders, no text, no numbers, no labels.",
            f"Background: perfectly flat solid {KEY_HEX} (magenta) in every cell, nothing else "
            "(no shadows, no ground, no gradients). Do not use magenta on the character.",
            f"Camera: {facing}, orthographic, identical in every frame.",
            "Consistency: same character size, same proportions, same outfit, weapon and colours "
            "in every frame. The feet stand on the same baseline in every frame. The character "
            "occupies the same height in every cell and is centred in its cell with margin "
            "around it (limbs and weapon must not touch the cell edges).",
            f"Style: {style}.",
            "```",
            "",
            f"`raw/manifest.json` entry: `\"{name}\": {{\"source\": \"{name}.png\", \"cols\": {n}, "
            f"\"rows\": 1, \"fps\": {a['fps']}, \"loop\": {str(a['loop']).lower()}}}`",
            "",
        ]
    return "\n".join(out)


def write_prompts(path: Path, **kw) -> Path:
    anims = kw.pop("anims", None) or DEFAULT_ANIMS
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(make_prompts(anims, **kw), encoding="utf-8")
    return path
