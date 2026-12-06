# Skill VFX kit: AI paints the sprites, code does the motion

Six game skill effects (sword energy, fireball, healing circle, thunder judgment, meteor storm, ice chain) built from
13 AI-generated still images plus a few shapes drawn by code.

The full write-up (why it works, the numbers, every mistake): [Don't ask AI to animate](https://x.com/hikariraina/status/2129636884460822579).

Everything here runs locally with no build system:

| File | What it is |
|---|---|
| `prompts.txt` | The exact prompts: one shared prefix + one subject per image (13 images) |
| `gen_images.sh` | Sends each prompt to the Codex CLI and saves the PNGs in `images/` |
| `images/` | The 13 images from my verification run (Codex CLI 0.169.0; the slash was redrawn once). Delete any of them to redraw it |
| `effects.json` | All 6 effects: layers, keyframes, particle emitters, screen shake |
| `build.py` | Turns raw images into textures (trim, resize, black → color + alpha, cut grids, measure the meteor) |
| `player.html` | A small canvas player for the built effects, no dependencies |
| `kit-run.mp4` | What you should see: the 6 effects from the verification run, played by `player.html` |

## Run it

You need Python 3 with Pillow (`pip install pillow`). The Codex CLI is needed only to draw new images.

```bash
python3 build.py                      # images/ -> build/textures/*.png + build/effects.json
python3 -m http.server 8000           # player.html loads files with fetch, so serve the folder
# open http://localhost:8000/player.html
```

Player options: `?fx=meteor_storm` picks an effect, `?t=1.2` freezes at 1.2 s, `?shake=0` turns shake off,
`?bg=black` shows the effect on black instead of grass.

## Draw your own images

```bash
rm images/*.png                       # or delete only the ones you want redrawn
./gen_images.sh images 4              # 4 Codex calls at a time; existing files are skipped
python3 build.py
```

`gen_images.sh` sends Codex, for each line of `prompts.txt`:

```
<PREFIX> <subject> Save the image as <full path>. Do not write any code files, just generate and save the image.
```

It runs `codex exec --sandbox workspace-write --skip-git-repo-check -` inside the output folder and checks that a PNG came
back. Each run gives different art, so **look at every image before you build**:

- the background must be pure black, with no floor and no shadow;
- in `explosion-grid.png` and `lightning-grid.png`, the 8 cells must be laid out 4 × 2, frames in order;
- `slash.png` must bulge to the right like `)` (the slash flies right, convex edge first). My first rerun came back
  mirrored; the prompt here is the fixed one;
- `meteor.png` must fall from the upper left to the lower right (`build.py` measures the rock and the tail direction
  and aims the fall along the tail, so the exact angle doesn't matter);
- magic circles (`healing-sigil.png`, `thunder-sigil.png`) must not contain real-world symbols. The first thunder
  sigil I got had a six-pointed star; the prompt in this kit is the redraw that bans it.

Any other image model works too: save the files under the same names in `images/`.

## How the pieces fit

- **Textures** (`effects.json` → `textures`):
  - `file` is one image;
  - `grid` + `cell` is one frame of a 4 × 2 sheet, re-centered on its brightness centroid (AI grid cells are never
    pixel-exact);
  - `draw` is a shape drawn by `build.py` (ring, glow, dot, shard, smoke).
- **Sprite layer:** one texture moved by keyframes (`t`, `x`, `y`, `s`/`sx`/`sy`, `r`, `a`, `tint`, `ease`).
  - A key without a field keeps the previous value; the layer disappears after its last key.
  - `delay` staggers copies of the same sprite; `fixed` is a constant scale/rotation (e.g. `sy: 0.5` lays a magic
    circle flat on the ground).
- **Particle layer:** an emitter (`count`, `emit`, `life`, `angle`, `speed`, `gravity`, `radial`, `size`, `spin`,
  `color`…) with a fixed random seed, so every play looks the same.
- **Shake:** `{at, duration, times, x, y}` = a decaying sine applied to the whole scene, background included.
- **Blend:** `add` for fire, lightning and flashes; `normal` for smoke, scorch marks and the dark sky overlay.
- **Units:** pixels, y up, angles in degrees clockwise, time in seconds.

## License notes

The images in `images/` were generated with the Codex CLI from the prompts in `prompts.txt`; the shapes and all code
are original. No art, data or timeline from any existing game is included.
