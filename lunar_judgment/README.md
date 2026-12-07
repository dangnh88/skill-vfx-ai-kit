# Lunar Judgment

A silver crescent cuts across a dark moon. Eight pieces of the rune ring spin away as the moon contracts and shards of violet glass drift over the ground seal.

[Watch at 60 fps](../media/lunar-judgment.mp4) · [View the 37 layers](layer-index.txt) · [Read the sprite prompts](prompts.txt)

![A silver crescent splits an eclipse and scatters violet glass](../media/lunar-judgment.gif)

## Play the effect

Run these commands from the repository root with Python 3 and [Pillow](https://pillow.readthedocs.io/) installed.

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Open [Lunar Judgment in the player](http://127.0.0.1:8000/player.html?fx=lunar_judgment&bg=floor). The effect lasts 1.20 seconds. The player waits another 0.40 seconds before repeating it. The MP4 contains just the effect, with 72 frames at 960 × 540 and camera shake enabled.

For an offline copy, run `python3 lunar_judgment/preview.py` after the build and open `build/lunar-judgment.html`. The file embeds the player, textures and floor. Rebuild and export it again after editing the effect.

## Inspect the animation

The time links open the local player with camera shake disabled. The PNG links open the saved Node.js Canvas renders. The left side of the frame has room for a character in the host game.

| Time (s) | Frame | What to look for |
|---|---|---|
| [0.00](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.00&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.00.png) | The stone floor is clear. |
| [0.18](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.18&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.18.png) | The seal lights up as the moon and rune arcs expand. |
| [0.33](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.33&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.33.png) | The crescent reaches the moon just before the crack appears. |
| [0.42](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.42&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.42.png) | The main sprites hold their pose from 0.40 to 0.45 s while the particles and camera continue moving during playback. |
| [0.50](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.50&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.50.png) | The eight arcs leave their orbit. Glass scatters to the right. |
| [0.65](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.65&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.65.png) | The moon shrinks as a wave spreads across the floor. |
| [0.90](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=0.90&shake=0&bg=floor) | [PNG](qa/canvas/floor-0.90.png) | The crescent, seal and last shards fade. |
| [1.20](http://127.0.0.1:8000/player.html?fx=lunar_judgment&t=1.20&shake=0&bg=floor) | [PNG](qa/canvas/floor-1.20.png) | The floor matches the first frame and all particles have expired. |

Compare the peak on [black](qa/canvas/black-0.42.png) and [grass](qa/canvas/grass-0.42.png) to check the silhouette and the opacity of the moon. In the player, change `bg=floor` to `bg=black` or `bg=grass`.

## Edit the effect

The timeline lives under `effects.lunar_judgment` in [effects.json](../effects.json). Seven painted sprites, a disk mask and four procedural textures supply all 37 layers.

| Source | Use |
|---|---|
| [lunar-corona.png](../images/lunar-corona.png) | Eclipse rim and the thin leading edge of the ground wave |
| [lunar-surface.png](../images/lunar-surface.png) | Faint violet clouds inside the disk |
| [lunar-slash.png](../images/lunar-slash.png) | One crescent that narrows as it fades |
| [lunar-fissure.png](../images/lunar-fissure.png) | Fracture between the moon surface and the crescent |
| [lunar-rune-arc.png](../images/lunar-rune-arc.png) | Eight copies with independent positions and rotations |
| [lunar-sigil.png](../images/lunar-sigil.png) | Circular seal compressed vertically at runtime |
| [lunar-shard.png](../images/lunar-shard.png) | Ten pieces of glass with individual flight paths |
| [lunar-mask.png](../images/lunar-mask.png) | White disk tinted almost black and drawn with normal blending to cover the floor |

Run `python3 lunar_judgment/make_mask.py .` to recreate the mask. The builder draws the ring, glow, dot and small splinter procedurally.

To redraw a painted sprite, move its source PNG aside and run the command below with the Codex CLI signed in. Supply your own reference image. The script skips existing PNGs and attaches the reference only to lunar prompts. Without `LUNAR_REFERENCE`, it sends the prompt text alone.

```sh
LUNAR_REFERENCE="/path/to/concept.png" bash gen_images.sh images 1
```

The builder trims each image independently. After a redraw, check the rim against the mask and align the crack, flash and crescent at the point of impact.

## Reproduce the captures

The optional capture script checks the pose hold, arc separation, particle lifetimes, camera shake, reverse seeking and the clean final frame. It also checks that each other effect renders visible pixels. The included captures use native Canvas. Browser interpolation may differ, and the browser captures have not been verified.

- **Browser** — Install Playwright and its Chromium browser. Start the server above, then run `node lunar_judgment/capture.cjs`. The script waits for `window.ready` and saves frames under `lunar_judgment/qa/browser/`.
- **Native Canvas** — Install `@napi-rs/canvas` and run `node lunar_judgment/capture.cjs --canvas`. This executes the renderer from `player.html` in Node.js and refreshes `lunar_judgment/qa/canvas/`.

Append `--movie` to either command to write 72 frames with camera shake to `build/lunar-frames/`. Encode them with FFmpeg.

```sh
ffmpeg -framerate 60 -i build/lunar-frames/%03d.png -frames:v 72 -c:v libx264 -pix_fmt yuv420p -crf 15 -movflags +faststart media/lunar-judgment.mp4
```
