# Skill VFX kit: AI paints the sprites, code does the motion

![Don't ask AI to animate: 9 skill effects, 30 AI image calls, 0 artists](media/cover.png)

Seventeen game skill effects built from **57 AI-generated still images**, three painted floors and code.
The browser player combines keyframed sprites, particles, camera shake and projected geometry.

| | | |
|:---:|:---:|:---:|
| ![Sword Energy](media/sword-energy.gif) | ![Fireball](media/fireball.gif) | ![Healing Circle](media/healing-circle.gif) |
| **Sword Energy**<br>7 layers, 1 AI image | **Fireball**<br>16 layers, 8-frame explosion | **Healing Circle**<br>1 sigil, squashed flat + counter-rotated |
| ![Thunder Judgment](media/thunder-judgment.gif) | ![Meteor Storm](media/meteor-storm.gif) | ![Ice Chain](media/ice-chain.gif) |
| **Thunder Judgment**<br>33 layers, 2 strikes, screen shake | **Meteor Storm**<br>54 layers from 3 AI images | **Ice Chain**<br>7 clusters from 1 ice-spike sprite |

<sub>The original [showreel](kit-run.mp4) covers effects 1–9 at 30 fps. Effects 10–17 have individual 60 fps clips below.</sub>

### Meteorfall (effect 17)

[![A fractured basalt meteor hits a red magic circle in a torchlit courtyard](meteorfall/qa/canvas/floor-1.80.png)](media/meteorfall.mp4)

The meteor accelerates into the seal and holds for five frames. Slabs of stone lift off the floor before a ring of fire spreads across the courtyard.

[Watch the three-second cast](media/meteorfall.mp4) · [Watch the version that opens on impact](media/meteorfall-x.mp4) · [Art, timing and playback](meteorfall/README.md)

### Astral Orrery (effect 16)

![Three brass rings lock above a constellation chart and release a silver star](media/astral-orrery-x.gif)

A floating grimoire opens as stars trace the floor. The rings lock with a metallic chime, hold for 150 ms and release a shaft of starlight. The impact unfolds into an eight-point compass rose.

[Watch the three-second cast](media/astral-orrery.mp4) · [Share the version that opens on impact](media/astral-orrery-x.mp4) · [Art, timing and playback](astral_orrery/README.md)

### Crimson Lotus Eruption (effect 15)

![A crimson bud opens in three waves, then burns from the tips down to a glowing lotus imprint](media/crimson-lotus-eruption.gif)

A fire lotus pulls sparks into a closed bud. Fifteen petals unfold in three tiers, nine frames apart. At 1.95 s the low front petals sweep across the stone beneath a white-gold heart. Turn on sound in the player to hear each release.

[Watch at 60 fps](media/crimson-lotus-eruption.mp4) · [Watch at half speed](media/crimson-lotus-eruption-slow.mp4) · [Play offline and inspect the timing](crimson_lotus_eruption/README.md)

### Celestial Seal (effect 14)

![A mountain of black jade descends onto a square gold seal and lifts two rings of stone](media/celestial-seal.gif)

A gold inscription spreads across the floor. The jade stamp lands at 1.60 s. Two rings of stone rise 0.15 s apart, then the mountain breaks into glowing fragments. Select **Sound off** in the player to hear the bell, impact and cracking stone.

[Watch with sound at 60 fps](media/celestial-seal.mp4) · [Watch at half speed](media/celestial-seal-slow.mp4) · [Play offline and inspect the timing](celestial_seal/README.md)

### Heavenly Sword Fan (effect 13)

![A fan of silver spirits turns in place and converges in a gold flash that lifts fragments of stone](media/heavenly-sword-fan.gif)

A hundred spirits open into a fan. Each rank turns in place, holds for a tenth of a second and flies straight to the same point. The central impact sends slate fragments into the air and two ripples across the floor.

[Watch at 60 fps](media/heavenly-sword-fan.mp4) · [Watch at half speed](media/heavenly-sword-fan-slow.mp4) · [Play offline and verify the paths](heavenly_sword_fan/README.md)

### Ten Thousand Swords Return (effect 12)

![Three ranks of silver swords turn together, pause and sweep into a gold flash on the stone](media/ten-thousand-swords-return.gif)

Three rings hold 102 spirit swords around a single lead sword. The ranks turn in a ripple and pause
before the caster sends them forward. Each trail follows its own curved path. Two thin shockwaves
cross the floor as the last swords converge on the glowing cracks.

[Watch at 60 fps](media/ten-thousand-swords-return.mp4) · [Watch at half speed](media/ten-thousand-swords-return-slow.mp4) · [Play offline and edit the formation](ten_thousand_swords_return/README.md)

### Tidebreaker Leviathan (effect 11)

![A water whale dives through a rotating gate, throws up a crown of spray and dissolves into surf](media/tidebreaker-leviathan.gif)

A whirlpool marks the landing spot. The whale passes between the two halves of a spinning gate and hits
the stone at 0.93 s. The crown rises around the whale before its body dissolves into foam. The surf recedes by 2.20 s.
Seven painted sprites and three procedural textures make up the 35 layers. Add `&caster=0` to hide the mage.

[Watch the 60 fps clip](media/tidebreaker-leviathan.mp4) · [Play offline and inspect the frames](tidebreaker_leviathan/README.md)

### Lunar Judgment (effect 10)

![A violet eclipse opens, splits along a silver crescent and sheds eight rune arcs](media/lunar-judgment.gif)

A single crescent crosses the moon. The main sprites hold from 0.40 to 0.45 s while the camera and particles keep moving.
Eight arcs then leave the orbit independently. The last traces fade by 1.20 s.
The effect uses seven painted sprites, an opaque disk mask and four procedural textures across 37 layers.

[Watch the 60 fps clip](media/lunar-judgment.mp4) · [Run the effect and inspect the captures](lunar_judgment/README.md)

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

The original nine effects introduced an **AI-painted stone arena floor** (one more Codex call, `bg-tiles.png`):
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

## 3D branch: the same stills in a real 3D scene

![Healing Circle, Fireball, Thunder Judgment, Meteor Storm, Ice Chain and Toon Explosion in 3D, the camera orbiting](media/3d-run.gif)

[`3d/`](3d/README.md) puts the same AI textures into a Three.js scene, so the camera can orbit. A sigil that the 2D
player squashes flat becomes a plane lying on the floor. A bolt or a pillar becomes an upright plane that turns to face
the camera. A fireball becomes a sprite that flies through space and carries a real light, which lights the floor under
it. Six sample effects are included: Healing Circle, Fireball, Thunder Judgment, Meteor Storm, Ice Chain and Toon
Explosion. They reuse the 2D textures, except for a top-down floor and the six toon stills of Toon Explosion.
Three.js is vendored, so there is nothing to install. See [3d/README.md](3d/README.md).

## What's inside

Everything here runs locally with no build system:

| File | What it is |
|---|---|
| `prompts.txt` | Prompts for the first 28 effect images and the floor. Additional prompts live under [Lunar Judgment](lunar_judgment/prompts.txt), [Tidebreaker Leviathan](tidebreaker_leviathan/prompts.txt), [Ten Thousand Swords Return](ten_thousand_swords_return/prompts.txt), [Heavenly Sword Fan](heavenly_sword_fan/prompts.txt), [Celestial Seal](celestial_seal/prompts.txt), [Crimson Lotus Eruption](crimson_lotus_eruption/prompts.txt), [Astral Orrery](astral_orrery/prompts.txt) and [Meteorfall](meteorfall/prompts.txt) |
| `gen_images.sh` | Sends each prompt to the Codex CLI and saves the PNGs in `images/` |
| `images/` | 57 painted effect images, three stone floors and one generated disk mask |
| `effects.json` | Layers, keyframes, particle emitters, camera shake and stage settings for all 17 effects |
| `preview.cjs` | Bundles standalone players and exports frames for Tidebreaker Leviathan, Ten Thousand Swords Return, Heavenly Sword Fan, Celestial Seal, Crimson Lotus Eruption, Astral Orrery and Meteorfall |
| `build.py` | Turns raw images into textures (trim, resize, black → color + alpha, cut grids, measure the meteor) and crops the floor |
| `player.html` | A small canvas player for the built effects, no dependencies |
| `3d/` | The 3D player (Three.js, vendored), `make_effects3d.py` and six sample effects in 3D |
| `media/` | The pictures, videos and GIFs in this README (not needed to run anything) |
| `kit-run.mp4` | Original reel with the first 9 effects back to back (21.5 s), played by `player.html` on the stone floor |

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
# Move aside only the images you want to redraw. Keep the originals for comparison.
./gen_images.sh images 4              # skips existing artwork across all prompt lists
python3 lunar_judgment/make_mask.py .     # recreate the geometric disk if missing
python3 build.py
```

`gen_images.sh` sends each subject to Codex using this format.
Set `LUNAR_REFERENCE`, `TIDEBREAKER_REFERENCE`, `CELESTIAL_REFERENCE`, `FAN_REFERENCE`, `SEAL_REFERENCE`, `LOTUS_REFERENCE`, `ORRERY_REFERENCE` or `METEORFALL_REFERENCE` to an image path to attach the corresponding concept.

```
<PREFIX> <subject> Save the image as <full path>. Do not write any code files, just generate and save the image.
```

It runs `codex exec --sandbox workspace-write --skip-git-repo-check -` inside the output folder and checks that a PNG came
back. Each run gives different art, so **look at every image before you build**:

- use pure black behind light effects and omit the floor and shadows. Preserve PNG transparency for `tidebreaker-whale.png`, `tidebreaker-mage.png`, `heavenly-sword.png`, the three `celestial-*` sprites, the five `seal-*` sprites and `lotus-caster.png` so their dark areas stay opaque.
- in `explosion-grid.png`, `lightning-grid.png` and `light-burst-grid.png`, the 8 cells must be laid out 4 × 2, frames in order;
- `holy-sword.png` must point straight down with the tip at the bottom: the tip is the pivot every sword lands on;
- `war-soul.png` must be the upper body seen from the front, raising its weapon, dissolving into flames at the bottom edge: the bottom center is the pivot. The eye-glint and blade-glow layers of `war_soul` are placed for this drawing: move them if you redraw it;
- `jade-dragon.png` must fly to the right with the head at the right end and the tail at the lower left: the tail is the
  pivot the dragon grows from. The impact flash, burst and shards of `dragon_rift` sit where the jaws are in this drawing:
  move them if you redraw it;
- the builder crops the painted floor in `bg-tiles.png` to 1000 × 580.
- `slash.png` must bulge to the right like `)` (the slash flies right, convex edge first). My first rerun came back
  mirrored; the prompt here is the fixed one;
- `meteor.png` must fall from the upper left to the lower right (`build.py` measures the rock and the tail direction
  and aims the fall along the tail, so the exact angle doesn't matter);
- magic circles (`healing-sigil.png`, `thunder-sigil.png`, `sword-sigil.png`, `soul-sigil.png`, `dragon-sigil.png`) must not contain real-world symbols. The first thunder
  sigil I got had a six-pointed star; the prompt in this kit is the redraw that bans it.

Any other image model works too: save the files under the same names in `images/`.

## How the pieces fit

- **Textures** (`effects.json` → `textures`):
  - `file` is one image. Set `"alpha": "source"` to keep its PNG opacity. By default the brightest channel determines opacity.
  - `grid` + `cell` is one frame of a 4 × 2 sheet, re-centered on its brightness centroid (AI grid cells are never
    pixel-exact);
  - `draw` is a shape drawn by `build.py` (ring, glow, dot, shard, smoke).
- **Sprite layer:** one texture moved by keyframes (`t`, `x`, `y`, `s`/`sx`/`sy`, `r`, `a`, `tint`, `ease`).
  - A key without a field keeps the previous value; the layer disappears after its last key.
  - Animate `wash` from 0 to 1 to dissolve the sprite into streaks of foam. Set `breakup` to `descending` for a gold dissolve from the top down.
  - Set `clipSide` to `left` or `right` to show half of a rotating sprite. Place another layer between the halves for depth.
  - Mark optional character layers with `"role": "caster"`. Hide them with `?caster=0` or `{caster:false}` in `window.renderAt`.
  - A `trail` follows recent position keys. Set its start time, duration in `seconds`, width and color. The player reconstructs the path when seeking.
  - A `paths` layer draws local polylines with a glowing stroke. Animate `trace` from 0 to 1 to reveal the segments in order.
  - An `ellipse` layer takes two radii in pixels and uses sprite keys for position, scale, rotation, opacity and tint. It keeps the outline thin even at shallow angles.
  - Set `arc` to a pair of angles in radians to draw part of an ellipse. A `ray` draws a fading line from the layer origin to a local endpoint.
  - `delay` staggers copies of the same sprite; `fixed` is a constant scale/rotation (e.g. `sy: 0.5` lays a magic
    circle flat on the ground).
- The builder expands `swordFormation` into [curved paths](ten_thousand_swords_return/formation.py) and `swordFan` into [straight paths](heavenly_sword_fan/formation.py).
- The builder expands `mountainSeal` into the [stamp, inscription and two rock rings](celestial_seal/animation.py). The gold outline uses the same source and pivot as the opaque jade.
- The builder expands `fireLotus` into [hinged petals and three pressure waves](crimson_lotus_eruption/animation.py). The `petal` breakup curls the burning edge toward the root as `wash` increases.
- An optional `sound` path enables audio during playback. The player starts muted. The standalone preview embeds the WAV.
- **Particle layer:** an emitter (`count`, `emit`, `life`, `angle`, `speed`, `gravity`, `radial`, `size`, `spin`,
  `color`…) with a fixed random seed, so every play looks the same.
- **Shake:** `{at, duration, times, x, y}` = a decaying sine applied to the whole scene, background included.
- **Blend:** `add` for fire, lightning and flashes; `normal` for smoke, scorch marks and the dark sky overlay.
- **Floor:** `background` names the floor image; `build.py` writes `build/background.jpg` and the player draws it under
  every effect (it shakes with the scene).
- **Units:** pixels, y up, angles in degrees clockwise, time in seconds.

## Contributing

Use English for effect names, file and folder names, code identifiers, comments, prompts, player text,
documentation and commit messages. Choose a short English name and use it consistently across the kit.
For example, **Lunar Judgment** uses the effect ID `lunar_judgment` and the preview filename
`lunar-judgment.mp4`.

## License

[MIT](LICENSE): use, change and ship it, in commercial games too. Keep the copyright notice.

The original artwork came from Codex CLI image generation. Lunar Judgment, Tidebreaker Leviathan, Ten Thousand Swords Return, Heavenly Sword Fan, Celestial Seal and Crimson Lotus Eruption use their respective concept images as references. The disk mask is generated by `lunar_judgment/make_mask.py`. The Celestial Seal audio cue is synthesized by [sound.py](celestial_seal/sound.py).
