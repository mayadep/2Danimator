"""Sanity checks on a build dir: RGBA+transparent frames, sheet JSON vs image, .tres references."""
import json, re, sys
from pathlib import Path
from PIL import Image
import numpy as np

out = Path(sys.argv[1] if len(sys.argv) > 1 else "build")
info = json.loads((out / "spritesheet.json").read_text(encoding="utf-8"))
sheet = Image.open(out / "spritesheet.png")
fw, fh = info["frame_size"]
ok = True
def check(c, msg):
    global ok
    print(("PASS " if c else "FAIL ") + msg); ok &= bool(c)

check(sheet.mode == "RGBA", f"sheet is RGBA {sheet.size}")
for name, a in info["animations"].items():
    files = sorted((out / "frames" / name).glob("*.png"))
    check(len(files) == a["frames"] == len(a["rects"]), f"{name}: {len(files)} frame files")
    for i, f in enumerate(files):
        im = Image.open(f); arr = np.asarray(im)
        x, y, w, h = a["rects"][i]
        if im.mode != "RGBA" or arr[0, 0, 3] != 0 or arr[..., 3].max() == 0:
            check(False, f"{f.name} not transparent RGBA"); continue
        if not np.array_equal(np.asarray(sheet.crop((x, y, x + w, y + h))), arr):
            check(False, f"{f.name} differs from sheet cell")
        # no part of the character may be clipped by the frame
        if arr[0, :, 3].max() or arr[-1, :, 3].max() or arr[:, 0, 3].max() or arr[:, -1, 3].max():
            check(False, f"{f.name} touches frame edge (clipped)")
tres = (out / "godot_project" / "character_frames.tres").read_text(encoding="utf-8")
subs = set(re.findall(r'\[sub_resource type="AtlasTexture" id="([^"]+)"', tres))
refs = set(re.findall(r'SubResource\("([^"]+)"\)', tres))
check(subs == refs and subs, f"tres: {len(subs)} atlas regions, all referenced")
check(all(a["loop"] == (f'"loop": true,\n"name": &"{n}"' in tres) for n, a in info["animations"].items()), "tres loop flags")
check((out / "godot_project/assets/spritesheet.png").exists() and (out / "godot_project/project.godot").exists(), "godot project files")
print("ALL OK" if ok else "FAILURES"); sys.exit(0 if ok else 1)
