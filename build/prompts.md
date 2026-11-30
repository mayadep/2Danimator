# Frame generation prompts

How to use: for EACH section below, attach `concept.png` (the character reference) to the image AI and paste the prompt. Save the result as `raw/<name>.png` (name = section title) and run `python -m pipeline build`.

Tips: generate several times and keep the most consistent sheet; if one frame is bad, re-roll the whole sheet (single frames drift in style). If the AI will not respect the grid, ask for one frame per image and put them in `raw/<name>/` instead.

## idle  (6 frames, 8 fps, loop)

```
Using the attached character reference, draw a sprite animation sheet of exactly the same character (spiky purple-brown hair, silver plate armor, red scarf, dark tunic with red tabard, holds a bow): relaxed standing idle loop: subtle breathing (chest rises and falls 1-2 px), slight head and hair bob. Feet never move.

Layout: ONE horizontal strip of exactly 6 frames, left to right, in time order, equal-width cells, no borders, no text, no numbers, no labels.
Background: perfectly flat solid #FF00FF (magenta) in every cell, nothing else (no shadows, no ground, no gradients). Do not use magenta on the character.
Camera: side view, facing right, orthographic, identical in every frame.
Consistency: same character size, same proportions, same outfit, weapon and colours in every frame. The feet stand on the same baseline in every frame. The character occupies the same height in every cell and is centred in its cell with margin around it (limbs and weapon must not touch the cell edges).
Style: pixel art, crisp hard edges, no anti-aliasing, no gradients, no blur, limited palette.
```

`raw/manifest.json` entry: `"idle": {"source": "idle.png", "cols": 6, "rows": 1, "fps": 8, "loop": true}`

## walk  (8 frames, 12 fps, loop)

```
Using the attached character reference, draw a sprite animation sheet of exactly the same character (spiky purple-brown hair, silver plate armor, red scarf, dark tunic with red tabard, holds a bow): walk cycle loop, moving to the right: contact, down, passing, up for each leg (classic 8-frame cycle). Arms swing opposite to the legs.

Layout: ONE horizontal strip of exactly 8 frames, left to right, in time order, equal-width cells, no borders, no text, no numbers, no labels.
Background: perfectly flat solid #FF00FF (magenta) in every cell, nothing else (no shadows, no ground, no gradients). Do not use magenta on the character.
Camera: side view, facing right, orthographic, identical in every frame.
Consistency: same character size, same proportions, same outfit, weapon and colours in every frame. The feet stand on the same baseline in every frame. The character occupies the same height in every cell and is centred in its cell with margin around it (limbs and weapon must not touch the cell edges).
Style: pixel art, crisp hard edges, no anti-aliasing, no gradients, no blur, limited palette.
```

`raw/manifest.json` entry: `"walk": {"source": "walk.png", "cols": 8, "rows": 1, "fps": 12, "loop": true}`

## attack1  (8 frames, 14 fps, one-shot)

```
Using the attached character reference, draw a sprite animation sheet of exactly the same character (spiky purple-brown hair, silver plate armor, red scarf, dark tunic with red tabard, holds a bow): attack 1, ranged single shot with a bow: ready stance, raise the bow, aim, full draw, release, follow-through, recover to the ready stance.

Layout: ONE horizontal strip of exactly 8 frames, left to right, in time order, equal-width cells, no borders, no text, no numbers, no labels.
Background: perfectly flat solid #FF00FF (magenta) in every cell, nothing else (no shadows, no ground, no gradients). Do not use magenta on the character.
Camera: side view, facing right, orthographic, identical in every frame.
Consistency: same character size, same proportions, same outfit, weapon and colours in every frame. The feet stand on the same baseline in every frame. The character occupies the same height in every cell and is centred in its cell with margin around it (limbs and weapon must not touch the cell edges).
Style: pixel art, crisp hard edges, no anti-aliasing, no gradients, no blur, limited palette.
```

`raw/manifest.json` entry: `"attack1": {"source": "attack1.png", "cols": 8, "rows": 1, "fps": 14, "loop": false}`

## attack2  (8 frames, 14 fps, one-shot)

```
Using the attached character reference, draw a sprite animation sheet of exactly the same character (spiky purple-brown hair, silver plate armor, red scarf, dark tunic with red tabard, holds a bow): attack 2, melee bash with the bow: wind-up raising the bow overhead, fast downward swing, impact frame leaning forward, follow-through, recover.

Layout: ONE horizontal strip of exactly 8 frames, left to right, in time order, equal-width cells, no borders, no text, no numbers, no labels.
Background: perfectly flat solid #FF00FF (magenta) in every cell, nothing else (no shadows, no ground, no gradients). Do not use magenta on the character.
Camera: side view, facing right, orthographic, identical in every frame.
Consistency: same character size, same proportions, same outfit, weapon and colours in every frame. The feet stand on the same baseline in every frame. The character occupies the same height in every cell and is centred in its cell with margin around it (limbs and weapon must not touch the cell edges).
Style: pixel art, crisp hard edges, no anti-aliasing, no gradients, no blur, limited palette.
```

`raw/manifest.json` entry: `"attack2": {"source": "attack2.png", "cols": 8, "rows": 1, "fps": 14, "loop": false}`

## attack3  (10 frames, 14 fps, one-shot)

```
Using the attached character reference, draw a sprite animation sheet of exactly the same character (spiky purple-brown hair, silver plate armor, red scarf, dark tunic with red tabard, holds a bow): attack 3, rapid fire finisher with a bow: braced stance, three quick draw-and-release shots in a row, final strong release with recoil, recover.

Layout: ONE horizontal strip of exactly 10 frames, left to right, in time order, equal-width cells, no borders, no text, no numbers, no labels.
Background: perfectly flat solid #FF00FF (magenta) in every cell, nothing else (no shadows, no ground, no gradients). Do not use magenta on the character.
Camera: side view, facing right, orthographic, identical in every frame.
Consistency: same character size, same proportions, same outfit, weapon and colours in every frame. The feet stand on the same baseline in every frame. The character occupies the same height in every cell and is centred in its cell with margin around it (limbs and weapon must not touch the cell edges).
Style: pixel art, crisp hard edges, no anti-aliasing, no gradients, no blur, limited palette.
```

`raw/manifest.json` entry: `"attack3": {"source": "attack3.png", "cols": 10, "rows": 1, "fps": 14, "loop": false}`
