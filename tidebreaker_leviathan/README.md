# Tidebreaker Leviathan

[Watch the 60 fps clip](../media/tidebreaker-leviathan.mp4) · [Looping GIF](../media/tidebreaker-leviathan.gif)

![The whale strikes the stone as the crown of water rises](qa/canvas/floor-1.10.png)

## Play

From the repository root, build the textures with Python 3 and Pillow. Use Node.js to package a standalone player.

```sh
python3 build.py
node tidebreaker_leviathan/preview.cjs
```

Open `build/tidebreaker-leviathan.html` directly. It includes the floor, textures and player. The animation lasts 2.20 s and the player waits another 0.40 s before repeating.

To switch between all effects, run `python3 -m http.server 8000 --bind 127.0.0.1` and open
[Tidebreaker Leviathan](http://127.0.0.1:8000/player.html?fx=tidebreaker_leviathan&bg=floor).
Append `&t=1.10&shake=0` to inspect the impact or `&caster=0` to hide the mage, shadow and hand light.

## Timing

| Time | Motion | Sample |
| --- | --- | --- |
| 0.00–0.40 s | A whirlpool marks the target. A water gate rises behind it and reveals the whale. | [Summon](qa/canvas/floor-0.33.png) |
| 0.40–0.93 s | The whale accelerates down and right. Its tail passes behind the near rim. | [Dive](qa/canvas/floor-0.72.png) |
| 0.93–1.40 s | The snout hits the floor. The whale stays visible as the crown rises and the first wave spreads outward. | [Contact](qa/canvas/floor-0.93.png) · [Crown](qa/canvas/floor-1.30.png) |
| 1.40–2.20 s | The body breaks into foam, the gate closes and the crown falls into shallow surf. | [Breakup](qa/canvas/floor-1.57.png) · [Surf](qa/canvas/floor-1.83.png) · [End](qa/canvas/floor-2.20.png) |

Contact is frame 56 counting from zero at 60 fps. With shake disabled, it lands at (696, 392) on the 960 × 540 canvas, or (216, −92) in effect coordinates. A game can trigger a central knock-up there and apply a weaker push at the expanding edge. The player renders the visual cues only.

## Edit the effect

- The 35 layers live under `tidebreaker_leviathan` in [effects.json](../effects.json). Keep the two gate halves synchronized. Their shared rotation runs behind and in front of the whale.
- The seven [source images](../images/) use the prefix `tidebreaker-`. The whale and mage preserve PNG opacity. The gate, wake, crown, wave and spray use black backgrounds. The player adds glows, droplets and flecks.
- The whale pivots at its snout. Adjust the pivot after replacing the art. The animated `wash` value removes dark water first and leaves bright streaks that fade into the splash.
- To redraw a sprite, move its PNG aside and run `TIDEBREAKER_REFERENCE=/path/to/concept.png ./gen_images.sh images 1`. The script reads [prompts.txt](prompts.txt) and skips existing files. The supplied PNGs are sufficient for a fresh build.

## Verify and export

The checked-in [captures](qa/canvas/) use Node.js with `@napi-rs/canvas`. They exercise the player on stone, [grass](qa/canvas/grass-1.00.png) and [black](qa/canvas/black-1.00.png). The script checks camera shake, caster visibility, reverse seeking, particle expiry and the exact end frame. For a browser run, start the server above, install Playwright with Chromium and use `--browser` in place of `--canvas`.

Move any previous PNG sequence out of `build/tidebreaker-leviathan-frames/` before exporting. The movie contains 132 frames and omits the loop pause. The GIF adds a short pause on the last frame.

```sh
node tidebreaker_leviathan/preview.cjs --canvas --movie
ffmpeg -framerate 60 -i build/tidebreaker-leviathan-frames/%03d.png -frames:v 132 \
  -c:v libx264 -pix_fmt yuv420p -crf 15 -movflags +faststart media/tidebreaker-leviathan.mp4
ffmpeg -i media/tidebreaker-leviathan.mp4 -filter_complex \
  "fps=20,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  -final_delay 45 -loop 0 media/tidebreaker-leviathan.gif
```
