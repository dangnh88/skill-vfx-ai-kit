# Ten Thousand Swords Return

[Play at normal speed](../media/ten-thousand-swords-return.mp4) · [Play at half speed](../media/ten-thousand-swords-return-slow.mp4) · [Looping GIF](../media/ten-thousand-swords-return.gif)

![The lead spirit reaches the floor while three ranks converge behind it](qa/canvas/floor-0.98.png)

## Run the effect

From the repository root, use Python 3 with Pillow and Node.js 18 or later.

```sh
python3 build.py
node preview.cjs ten_thousand_swords_return
```

Open `build/ten-thousand-swords-return.html` directly. It embeds the animation, floor and textures.
For the full catalog, run `python3 -m http.server 8000 --bind 127.0.0.1` and open
[Ten Thousand Swords Return](http://127.0.0.1:8000/player.html?fx=ten_thousand_swords_return&bg=floor).
Append `&caster=0` to hide the character or `&t=0.60&shake=0` to inspect the pause before release.

## Timing

| Time | Action | Frames |
| --- | --- | --- |
| 0.00–0.35 s | The caster raises two fingers. Three ranks appear from the inside out. | [Opening](qa/canvas/floor-0.20.png) · [Formation](qa/canvas/floor-0.35.png) |
| 0.35–0.65 s | The rings widen. Each rank turns in a ripple, then all three hold their aim. | [Turn](qa/canvas/floor-0.48.png) · [Hold](qa/canvas/floor-0.60.png) |
| 0.65–1.10 s | The lead spirit leaves first. Its tip reaches the stone at 0.95 s. The following ranks fan out and converge. | [Flight](qa/canvas/floor-0.90.png) · [Contact](qa/canvas/floor-0.95.png) · [Waves](qa/canvas/floor-1.08.png) |
| 1.10–1.60 s | The lead spirit sinks into the final flash. Two ripples spread as cracks and gold dust fade. | [Final volley](qa/canvas/floor-1.28.png) · [Afterglow](qa/canvas/floor-1.43.png) · [End](qa/canvas/floor-1.60.png) |

The player waits another 0.40 s before looping. Both videos omit that pause. A game can use the first contact and the final pulse around 1.27 s as separate cues. The kit only renders the animation.

## Edit the formation

The `ten_thousand_swords_return` entry in [effects.json](../effects.json) contains the character poses, impact, camera shake and formation settings. [formation.py](formation.py) expands the formation during the build. The finished effect has 281 layers.

- Each `swordFormation.orbits` row gives the center x and y, horizontal and vertical radii, spirit count and nominal height. These coordinates use the 960 × 540 canvas with y increasing downward. The three ranks contain 22, 34 and 46 spirits.
- A single painted sprite supplies all 102 spirits and the larger lead. Each follows a pair of joined curves. The tip follows the path and the sprite turns with the tangent. The player reconstructs trails from recent keys when seeking.
- The lead lands at canvas (755, 394), or (275, −94) in effect coordinates. If you move the target, move the floor marker, cracks, waves, flashes and particle origins with it. Orbit glints and the lead's starting point also need alignment after layout changes.
- The two character poses and the spirit use transparent PNGs. To redraw them, move the relevant `images/celestial-*.png` files aside and run `CELESTIAL_REFERENCE=/path/to/concept.png ./gen_images.sh images 1`. The [prompts](prompts.txt) use the pointing pose as the reference for the raised hand. Rebuild and check the finger light and foot alignment after a redraw.
- The impact reuses `holy-cracks.png`. Thin ellipses, glows and particles supply the remaining shapes.

## Verify and export

The [captures](qa/canvas/) use the player script with Node.js and `@napi-rs/canvas`. Checks cover the exact ending, particle expiry, reverse seeking, camera shake and the caster toggle. Inspect the impact on [black](qa/canvas/black-0.98.png) and [grass](qa/canvas/grass-0.98.png) as well as stone.

For browser checks, install Playwright and Chromium, start the server above and run `node preview.cjs ten_thousand_swords_return --browser`.

Move previous PNG sequences out of the two frame directories before exporting again. The half-speed version samples the animation at 120 steps per second. Both MP4 files play at 60 fps.

```sh
node preview.cjs ten_thousand_swords_return --canvas --movie
node preview.cjs ten_thousand_swords_return --canvas --movie --half-speed
for clip in ten-thousand-swords-return ten-thousand-swords-return-slow; do
  ffmpeg -framerate 60 -i "build/$clip-frames/%03d.png" -c:v libx264 \
    -pix_fmt yuv420p -crf 15 -movflags +faststart "media/$clip.mp4"
done
ffmpeg -i media/ten-thousand-swords-return.mp4 -filter_complex \
  "fps=20,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  -final_delay 45 -loop 0 media/ten-thousand-swords-return.gif
```
