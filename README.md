# Skill VFX kit: AI paints the sprites, code does the motion

![Don't ask AI to animate: 6 skill effects, 14 AI image calls, 0 artists](media/cover.png)

Nine game skill effects built from **28 AI-generated still images** (plus one AI-painted stone floor), a few shapes drawn
by code, and one JSON file.
No artist, no After Effects, no Spine: every effect is plain sprites moved by keyframes, plus particles and screen shake.

| | | |
|:---:|:---:|:---:|
| ![Sword Energy](media/sword-energy.gif) | ![Fireball](media/fireball.gif) | ![Healing Circle](media/healing-circle.gif) |
| **Sword Energy**<br>7 layers, 1 AI image | **Fireball**<br>16 layers, 8-frame explosion | **Healing Circle**<br>1 sigil, squashed flat + counter-rotated |
| ![Thunder Judgment](media/thunder-judgment.gif) | ![Meteor Storm](media/meteor-storm.gif) | ![Ice Chain](media/ice-chain.gif) |
| **Thunder Judgment**<br>33 layers, 2 strikes, screen shake | **Meteor Storm**<br>54 layers from 3 AI images | **Ice Chain**<br>7 clusters from 1 ice-spike sprite |

<sub>GIFs are 15 fps captures of `player.html` from this repo, on the stone arena floor. [`kit-run.mp4`](kit-run.mp4) is the full-quality capture of my first verification run (the first 6 effects, on the old grass backdrop).</sub>

### New: Heaven's Blades (effect 7)

![Heaven's Blades: 12 golden swords rain onto a sigil, then a giant one plunges into the center](media/heavens-blades.gif)

12 golden swords appear in an arc, aim, and rain onto the sigil one by one; then a giant sword plunges into the center:
8-frame light burst, shockwaves, cracks, a light pillar, 2 shakes. **96 layers from 4 AI images.** The 12 swords, their
ghost trails and the giant sword are all the **same sprite**: only scale, rotation, keyframes and timing differ.

![Effect 7 ingredients: 4 Codex calls, all usable on the first try](media/ingredients-round3.png)

### New: War Soul (effect 8)

![War Soul: a giant spirit warrior rises from a soul sigil and cleaves with soul fire](media/war-soul.gif)

A giant war spirit rises out of a soul sigil, its eyes light up, it winds up and cleaves: three soul-fire crescents
(one sprite, 0.06 s apart, each smaller), an 8-frame soul burst, two shockwaves and a hard shake, then it breaks into
wisps. **31 layers from 5 AI images.** The spirit is one image drawn twice (a violet echo a beat behind), and the ground
cracks are Heaven's Blades' golden cracks, re-tinted crimson: no new image needed.

![Effect 8 ingredients: 5 Codex calls, all usable on the first try](media/ingredients-round4.png)

### New: Dragon Rift (effect 9)

![Dragon Rift: a spear thrust births a jade spirit dragon that bites open a violet tear in space](media/dragon-rift.gif)

A spear thrust births a jade spirit dragon. A gold seal lights up on the floor and energy spirals into the spear tip
(0–0.35 s); the dragon shoots out and its jaws reach a hairline crack (0.35–0.55 s); then **everything freezes for
0.07 s** (hit-stop) before the crack tears open in violet: 8-frame burst, floor shockwaves, the seal shatters into gold
flakes and the dragon breaks into crystal shards. **36 layers from 6 AI images.** The dragon is one image that *grows*
out of the spear tip: its pivot is the tail, so scaling x from 0.08 to 1 stretches it forward. The hit-stop is just
two keys with the same values 0.07 s apart on the dragon, the seal and the crack, while the screen shake already starts. The ground
cracks are Heaven's Blades' golden cracks again.

All nine effects now play on an **AI-painted stone arena floor** (one more Codex call, `bg-tiles.png`) instead of grass:
dark ground makes additive light read the way it does in a real game.

![Effect 9 ingredients: 6 Codex calls + 1 for the floor, all usable on the first try](media/ingredients-round5.png)

The full write-up (why it works, the numbers, every mistake): [Don't ask AI to animate](https://x.com/hikariraina/status/2129636884460822579).

## The trick: AI draws stills, code animates them

Don't ask an image model for animation. Ask it for **single sprites on pure black**, then let keyframes do the motion.

![Ingredients: 5 Codex calls, all painted on pure black](media/ingredients-round1.png)

Each effect is a stack of simple layers. The sword energy is one slash sprite used three times, 0.07 s apart:

![Sword energy, layer by layer](media/layers-sword-energy.png)

The healing circle is one top-down sigil, squashed to 0.5 for perspective, plus a counter-rotating copy, a ring, a light pillar and particles:

![Healing circle, layer by layer](media/layers-healing-circle.png)

Animated parts come from **one grid image**, so every frame shares the same palette and style. `build.py` cuts the grid and re-centers each cell:

| Explosion flipbook | Lightning bolts |
|:---:|:---:|
| ![8 explosion frames from one grid](media/explosion-frames.png) | ![8 lightning bolts from one grid](media/lightning-grid.png) |

The three ultimates needed 9 more calls:

![Round 2 ingredients](media/ingredients-round2.png)

<sub>The ingredient sheets show the images used in the article. `images/` holds the images from my verification run, so a few of them (the slash, for one) look slightly different.</sub>

## What's inside

Everything here runs locally with no build system:

| File | What it is |
|---|---|
| `prompts.txt` | The exact prompts: one shared prefix + one subject per image (28 effect images), plus the floor prompt |
| `gen_images.sh` | Sends each prompt to the Codex CLI and saves the PNGs in `images/` |
| `images/` | 29 images: 13 from my verification run of the first 6 effects (Codex CLI 0.169.0; the slash was redrawn once) + 4 for Heaven's Blades + 5 for War Soul + 6 for Dragon Rift + the stone floor `bg-tiles.png`. Delete any of them to redraw it |
| `effects.json` | All 9 effects: layers, keyframes, particle emitters, screen shake; plus the floor image |
| `build.py` | Turns raw images into textures (trim, resize, black → color + alpha, cut grids, measure the meteor) and crops the floor |
| `player.html` | A small canvas player for the built effects, no dependencies |
| `media/` | The pictures and GIFs in this README (not needed to run anything) |
| `kit-run.mp4` | What you should see: the first 6 effects from the verification run, played by `player.html` |

## Run it

You need Python 3 with Pillow (`pip install pillow`). The Codex CLI is needed only to draw new images.

```bash
python3 build.py                      # images/ -> build/textures/*.png + build/effects.json
python3 -m http.server 8000           # player.html loads files with fetch, so serve the folder
# open http://localhost:8000/player.html
```

Player options: `?fx=meteor_storm` picks an effect, `?t=1.2` freezes at 1.2 s, `?shake=0` turns shake off,
`?bg=grass` or `?bg=black` swaps the stone floor for the old grass backdrop or plain black.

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
- in `explosion-grid.png`, `lightning-grid.png` and `light-burst-grid.png`, the 8 cells must be laid out 4 × 2, frames in order;
- `holy-sword.png` must point straight down with the tip at the bottom: the tip is the pivot every sword lands on;
- `war-soul.png` must be the upper body seen from the front, raising its weapon, dissolving into flames at the bottom edge: the bottom center is the pivot. The eye-glint and blade-glow layers of `war_soul` are placed for this drawing: move them if you redraw it;
- `jade-dragon.png` must fly to the right with the head at the right end and the tail at the lower left: the tail is the
  pivot the dragon grows from. The impact flash, burst and shards of `dragon_rift` sit where the jaws are in this drawing:
  move them if you redraw it;
- `bg-tiles.png` is the only image that is not on black: it is used as is, cover-cropped to 1000 × 580;
- `slash.png` must bulge to the right like `)` (the slash flies right, convex edge first). My first rerun came back
  mirrored; the prompt here is the fixed one;
- `meteor.png` must fall from the upper left to the lower right (`build.py` measures the rock and the tail direction
  and aims the fall along the tail, so the exact angle doesn't matter);
- magic circles (`healing-sigil.png`, `thunder-sigil.png`, `sword-sigil.png`, `soul-sigil.png`, `dragon-sigil.png`) must not contain real-world symbols. The first thunder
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
- **Floor:** `background` names the floor image; `build.py` writes `build/background.jpg` and the player draws it under
  every effect (it shakes with the scene).
- **Units:** pixels, y up, angles in degrees clockwise, time in seconds.

## License

[MIT](LICENSE): use, change and ship it, in commercial games too. Keep the copyright notice.

The images in `images/` were generated with the Codex CLI from the prompts in `prompts.txt`; the shapes and all code
are original. No art, data or timeline from any existing game is included.
