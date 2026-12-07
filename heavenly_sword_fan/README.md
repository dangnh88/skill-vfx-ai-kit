# Heavenly Sword Fan

[Normal speed](../media/heavenly-sword-fan.mp4) · [Half speed](../media/heavenly-sword-fan-slow.mp4) · [Looping GIF](../media/heavenly-sword-fan.gif)

![A gold and silver fan converges on a single flash as slate fragments rise](qa/canvas/floor-1.42.png)

## Play

Run these commands from the repository root with Python 3, Pillow and Node.js 18 or later.

```sh
python3 build.py
python3 heavenly_sword_fan/verify.py
node preview.cjs heavenly_sword_fan
```

Open `build/heavenly-sword-fan.html` directly. To play the full catalog, run
`python3 -m http.server 8000 --bind 127.0.0.1` and open
[Heavenly Sword Fan](http://127.0.0.1:8000/player.html?fx=heavenly_sword_fan&bg=floor).
Append `&caster=0` to hide the character or `&t=1.42&shake=0` to inspect the impact.

## Animation

The 2.20 s effect places 99 smaller spirits around a single celestial sword. Each rank turns in place, holds for six frames at 60 fps and accelerates along a straight line. All ranks finish turning before the first release. The earlier [Ten Thousand Swords Return](../ten_thousand_swords_return/README.md) remains available in the player.

| Time | Motion | Sample |
| --- | --- | --- |
| 0.00–0.60 s | Four ranks appear beneath a double gold arc. | [Fan](qa/canvas/floor-0.55.png) |
| 0.60–1.08 s | The caster points. Each rank completes its turn and holds for 0.10 s. Releases begin two frames apart. | [Turn](qa/canvas/floor-0.80.png) · [Hold](qa/canvas/floor-0.95.png) |
| 1.08–1.33 s | The first spirits reach the mark. The central sword grows as it descends. | [Flight](qa/canvas/floor-1.22.png) |
| 1.33–1.80 s | The central impact lifts pieces of slate and sends two waves across the floor. The remaining ranks converge. | [Impact](qa/canvas/floor-1.42.png) · [Last volley](qa/canvas/floor-1.68.png) |
| 1.80–2.20 s | The cracks, dust and gold light fade. | [Afterglow](qa/canvas/floor-1.94.png) · [End](qa/canvas/floor-2.20.png) |

## Edit and verify

- In [effects.json](../effects.json), `swordFan` defines the arc, rank spacing, hold and target. Each rank lists the candidate count, inset fraction, nominal sprite height and release frame. [formation.py](formation.py) leaves a gap around the central sprite. The builder expands the effect into 449 layers.
- The target is (701, 406) in canvas coordinates, or (221, −106) in effect coordinates. If you move it, move the floor marker, cracks, waves, flashes and particle origins with it.
- The animation uses a single rotation from release through contact. The position and scale share an easing curve. The player samples the same path for the trail. [verify.py](verify.py) checks the stationary turn, hold, direction, tip position and ray alignment against the built keys.
- The caster poses and smaller spirits reuse the celestial artwork. The floor reuses `holy-cracks.png`. The builder draws the slate. To redraw the central sprite, move `images/heavenly-sword.png` aside and run `FAN_REFERENCE=/path/to/concept.png ./gen_images.sh images 1`. Keep the PNG transparent and check the pivot and tip after rebuilding. See the [art prompt](prompts.txt).
- The [captures](qa/canvas/) use the player script with Node.js and `@napi-rs/canvas`. Check the edges on [black](qa/canvas/black-1.42.png) and contrast on [grass](qa/canvas/grass-1.42.png). For browser checks, start the server, install Playwright with Chromium and run `node preview.cjs heavenly_sword_fan --browser`.

## Export

Move previous PNG sequences out of the frame directories before exporting. Both videos run at 60 fps. The slow version samples twice as many frames. The player adds a 0.40 s loop pause after the effect ends.

```sh
node preview.cjs heavenly_sword_fan --canvas --movie
node preview.cjs heavenly_sword_fan --canvas --movie --half-speed
for clip in heavenly-sword-fan heavenly-sword-fan-slow; do
  ffmpeg -framerate 60 -i "build/$clip-frames/%03d.png" -c:v libx264 \
    -pix_fmt yuv420p -crf 15 -movflags +faststart "media/$clip.mp4"
done
ffmpeg -i media/heavenly-sword-fan.mp4 -filter_complex \
  "fps=20,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  -final_delay 45 -loop 0 media/heavenly-sword-fan.gif
```
