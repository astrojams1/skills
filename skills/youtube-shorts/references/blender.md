# Shorts built in Blender

Blender renders a Short as a real 3D scene: depth, a moving camera, focus blur, motion blur, light and physics
(James, 2026-11-16). It runs as experiment E7 in `app-shorts/ledger/experiments.md`, and that experiment's verdict
keeps or retires it.

## When it fits

Use Blender when depth or physics is the idea:

- the product's own picture breaks apart, folds, stacks or flies;
- a game's world becomes a diorama the camera moves through;
- a real object (a card, a page, a lunchbox, a badge) does something physical.

The rules that bind every Short still bind a Blender one. The product's own visuals are the spectacle
(`app-shorts/references/creative.md`), and the owner's verdicts in `app-shorts/ledger/verdicts.md` still hold.

- **Not a phone turntable.** A rendered iPhone body spinning on a studio floor is the "stock product-video template"
  the panel and the owner rejected (importron-easy-v3, importron-trend-v4).
- **No mascots, scoreboards, slot machines or parody sets,** however good they look in 3D (2026-11-12).
- **The product's picture stays exact.** Put screens, game art and recordings on unlit (emission) surfaces, and render
  with the Standard view transform. The kit does both; AgX or Filmic would wash out an app's colours.

### Starting points per product (check the product first; never a template)

| Product | A 3D moment |
|---|---|
| Data Center | the valley's own art breaks into tiles and lands as the campus grows (`scripts/blender/tiles-assemble.py`); a slow camera through the valley as a diorama |
| Space Worms | the arena's frame peels off as a sheet and the giant worm's kill plays across it; a near miss frozen in 3D as the camera orbits |
| Newsworthy | the day's top story as a printed card that drops onto a stack, its 1–10 score stamped on it |
| Füd | the lunchbox's foods fall into a box (rigid-body physics) and land as the app's own entries |
| Hanzi Cards | a character's strokes rise from the card as extruded ink, in stroke order |
| Importron | a synthetic lab PDF folds itself into Apple Health's lab result card |
| LOB | the shot's arc drawn as a ribbon in space over the real game frame |
| Vegas Microworks | the tool's result as a physical object on a desk; no gambling imagery, ever |

## The kit

Build the scene with `scripts/blender/shortkit.py`, starting from the worked example
`scripts/blender/tiles-assemble.py`. Render it with `scripts/blender-short.sh` (run it with no arguments for its usage).
Blender is installed on the Mac (`/Applications/Blender.app`); cloud containers do not have it. A full 8 s render takes
about four minutes, so iterate with `--check-only`, `--still <s>` and `--preview`, then render the full cut once.

- **Place by frame pixels** with `at_pixel`, against `assets/zones.json`, exactly as for a 2D cut.
- **Mark what must be read** with `safe=True` (`text` does by default; pass it to `screen` for a product screen that
  must show whole). The render stops when one leaves the safe box or something hides it.
- **Keep captions near the lens** (2 to 4 m) and parent them to the camera when the camera moves, so the push moves the
  picture, not the words.
- **Loop it.** Key the last state at `scene.frame_end + 1` equal to frame 1; the render stops one frame short, so the
  loop has no repeated frame.
- **Record a screen recording at the Short's 30 fps;** `screen` plays it as a texture.
- **Lit objects** (paper, a box, a floor) use `surface_material` and an area `light`. Pictures stay unlit.

After the render, the cut is checked and scored like any other: `safe-zone.mjs --every 0.5`, `legibility.swift`, the
rules checklist and the reviewer panel (`app-shorts`). `render.mp4` has no sound. Score it and mix it on afterwards:

```bash
ffmpeg -i render.mp4 -i score.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest cut.mp4
```

## Test the kit

Run `bin/test youtube-shorts` after changing `shortkit.py` or updating Blender. It runs the kit's self-test where
Blender is installed.

## Gotchas

- **A new camera's `matrix_world` is stale (2026-11-16)** until the view layer updates. Place by `at_pixel`, which
  updates it first.
- **Blender 5 has layered actions (2026-11-16).** `action.fcurves` is gone. Use `key(...)` and `fcurves(obj)`.
- **Text centres on its line, not its ink.** A caption's box sits about 8 px off the point given (descenders count).
  Leave margin inside the safe box; the check measures the real box.
- **Ease the fly-in gently.** With EXPO ease-out, 136 tiles all looked landed by 1.2 s; QUART spreads the arrival.
