"""Default animation set + per-frame action beats used by the prompt generator."""
from __future__ import annotations

import json
from pathlib import Path

# name: frames, fps, loop, anchor ("feet" = pin feet, "centroid" = pin body centre, "none" = keep drift)
DEFAULT_ANIMS = {
    "idle":    {"frames": 6, "fps": 8,  "loop": True,  "anchor": "feet"},
    "walk":    {"frames": 8, "fps": 12, "loop": True,  "anchor": "feet"},
    "attack1": {"frames": 8, "fps": 14, "loop": False, "anchor": "feet"},
    "attack2": {"frames": 8, "fps": 14, "loop": False, "anchor": "feet"},
    "attack3": {"frames": 10, "fps": 14, "loop": False, "anchor": "feet"},
}

# Editable: configs/actions.json overrides these descriptions.
DEFAULT_ACTIONS = {
    "idle": "relaxed standing idle loop: subtle breathing (chest rises and falls 1-2 px), "
            "slight head and hair bob. Feet never move.",
    "walk": "walk cycle loop, moving to the right: contact, down, passing, up for each leg "
            "(classic 8-frame cycle). Arms swing opposite to the legs.",
    "attack1": "attack 1, ranged single shot: ready stance, raise the weapon, aim, full draw, "
               "release, follow-through, recover to the ready stance.",
    "attack2": "attack 2, melee strike: wind-up (raise the weapon overhead), fast downward swing, "
               "impact frame with the body leaning forward, follow-through, recover.",
    "attack3": "attack 3, rapid fire finisher: braced stance, three quick draw-and-release shots "
               "in a row, final strong release with recoil, recover.",
}


def load_actions(path: str | Path | None) -> dict[str, str]:
    actions = dict(DEFAULT_ACTIONS)
    if path and Path(path).exists():
        actions.update(json.loads(Path(path).read_text(encoding="utf-8")))
    return actions
