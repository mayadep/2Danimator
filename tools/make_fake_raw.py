"""Builds fake 'AI output' sheets from an existing frames/ folder, to test the pipeline:
magenta background, random scale/offset jitter per frame, one strip per animation.

python tools/make_fake_raw.py build/archer2 raw_test
"""
import json
import random
import sys
from pathlib import Path

from PIL import Image

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
dst.mkdir(parents=True, exist_ok=True)
random.seed(7)
CELL = 400
manifest = {"animations": {}}
for adir in sorted((src / "frames").iterdir()):
    files = sorted(adir.glob("*.png"))
    sheet = Image.new("RGB", (CELL * len(files), CELL), (255, 0, 255))
    for i, f in enumerate(files):
        im = Image.open(f).convert("RGBA")
        s = random.uniform(0.9, 1.1)
        im = im.resize((round(im.width * s), round(im.height * s)), Image.NEAREST)
        x = i * CELL + (CELL - im.width) // 2 + random.randint(-14, 14)
        y = CELL - im.height - 20 + random.randint(-10, 10)
        sheet.paste(im, (x, y), im)
    sheet.save(dst / f"{adir.name}.png")
    manifest["animations"][adir.name] = {"source": f"{adir.name}.png", "cols": len(files), "rows": 1}
(dst / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
print("wrote", dst, list(manifest["animations"]))
