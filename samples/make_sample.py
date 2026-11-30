"""Draws a test concept image (front-view knight with a sword) on a flat background.

Usage: python samples/make_sample.py   ->  samples/concept.png
The matching rig (pixel coordinates) lives in samples/sample_rig.json.
"""
from pathlib import Path

from PIL import Image, ImageDraw

W, H, SS = 512, 768, 3
BG = (205, 220, 205)
OUT = (28, 30, 42)
SKIN = (236, 192, 152)
ARMOR = (72, 112, 176)
ARMOR_D = (44, 72, 128)
BOOT = (96, 64, 44)
BELT = (156, 104, 52)
STEEL = (206, 211, 222)
GOLD = (214, 172, 60)
PLUME = (190, 50, 50)


def main():
    img = Image.new("RGB", (W * SS, H * SS), BG)
    d = ImageDraw.Draw(img)
    lw = 2 * SS

    def s(*v):
        return [c * SS for c in v]

    def rrect(x0, y0, x1, y1, r, fill):
        d.rounded_rectangle(s(x0, y0, x1, y1), radius=r * SS, fill=fill, outline=OUT, width=lw)

    def circle(cx, cy, r, fill):
        d.ellipse(s(cx - r, cy - r, cx + r, cy + r), fill=fill, outline=OUT, width=lw)

    # legs + boots
    for x0, x1, bx0, bx1 in ((190, 229, 184, 229), (232, 271, 232, 277)):
        rrect(x0, 358, x1, 478, 8, ARMOR_D)          # thigh
        rrect(x0, 468, x1, 590, 8, ARMOR)            # shin
        rrect(bx0, 578, bx1, 605, 9, BOOT)           # boot
    # torso + belt
    rrect(185, 196, 275, 364, 16, ARMOR)
    rrect(185, 336, 275, 364, 6, BELT)
    d.rectangle(s(221, 338, 239, 362), fill=GOLD, outline=OUT, width=lw)
    # arms (image-left arm, image-right arm holding sword)
    for x0, x1 in ((152, 184), (276, 308)):
        rrect(x0, 204, x1, 304, 14, ARMOR_D)         # upper arm
        rrect(x0, 296, x1, 388, 12, ARMOR)           # forearm
        circle((x0 + x1) / 2, 396, 16, SKIN)         # hand
    # neck + head
    d.rectangle(s(218, 188, 242, 204), fill=SKIN, outline=OUT, width=lw)
    circle(230, 150, 42, SKIN)
    d.pieslice(s(188, 108, 272, 192), 180, 360, fill=(150, 155, 168), outline=OUT, width=lw)  # helmet
    d.rectangle(s(190, 148, 270, 156), fill=(150, 155, 168), outline=OUT, width=lw)
    d.polygon(s(222, 110, 238, 110, 246, 84, 214, 90), fill=PLUME, outline=OUT)
    for ex in (214, 246):
        d.ellipse(s(ex - 4, 164, ex + 4, 174), fill=OUT)
    # sword (held blade-up beside the right forearm)
    d.polygon(s(314, 384, 314, 168, 320, 150, 326, 168, 326, 384), fill=STEEL, outline=OUT)
    d.line(s(320, 170, 320, 382), fill=(160, 166, 180), width=SS)
    d.rounded_rectangle(s(308, 384, 332, 394), radius=4 * SS, fill=GOLD, outline=OUT, width=lw)
    d.rounded_rectangle(s(316, 394, 324, 418), radius=3 * SS, fill=BELT, outline=OUT, width=lw)
    circle(320, 424, 6, GOLD)

    out = Path(__file__).with_name("concept.png")
    img.resize((W, H), Image.LANCZOS).save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
