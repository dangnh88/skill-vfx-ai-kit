# Meteorfall

[Play the cast with sound](../media/meteorfall.mp4) · [Watch the version for X](../media/meteorfall-x.mp4) · [Inspect the impact](../media/meteorfall-peak.png)

[![A basalt meteor hits a red seal in a castle courtyard](qa/canvas/floor-1.80.png)](../media/meteorfall.mp4)

Run `python3 build.py` and `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root. Open [Meteorfall](http://127.0.0.1:8000/player.html?fx=meteorfall&bg=floor) and select **Sound off** to enable the stereo cue. Append `&caster=0` to hide the wizard. The [impact view](http://127.0.0.1:8000/player.html?fx=meteorfall&bg=floor&t=1.80&shake=0) freezes the camera.

| Time | Action |
|---|---|
| 0–0.55 s | The wizard raises the staff. A red [target circle](qa/canvas/floor-0.55.png) draws across the tiles. |
| 0.55–1.25 s | The [meteor](qa/canvas/floor-1.25.png) heats up above its moving shadow. |
| 1.25–1.65 s | The rock [accelerates](qa/canvas/floor-1.60.png) along the same axis as its wake. |
| 1.65–2.25 s | [Contact](qa/canvas/floor-1.65.png) starts a short camera shake. The rock holds for five frame intervals. Slabs lift first, the fire ring follows 48 ms later, and the meteor splits into independently tumbling pieces. |
| 2.25–3.00 s | The [embers](qa/canvas/floor-2.43.png), dust and cracks fade. The [last frame](qa/canvas/floor-3.00.png) matches the opening. |

The cast runs for 180 frames at 60 fps. The X edit holds frame 108 for 0.65 s before playing the complete cast. Its audio starts 0.65 s later. The player adds a short pause between casts.

## Rebuild

The checked-in images and WAV are sufficient to play the effect. The player uses the timing and camera settings in [effects.json](../effects.json). The [renderer](render.mjs) samples the painted atlas directly, rotates the arm around the shoulder and clips the rock into 40 cells during breakup. Particle positions depend on the clock and a fixed seed so seeking is repeatable.

To redraw missing art, set `METEORFALL_REFERENCE` to the concept image and run `./gen_images.sh images 3`. The [prompts](prompts.txt) describe the three sheets. New art needs matching crop coordinates, shoulder masks and a contact pivot in the renderer. The supplied rock atlas is 1254 × 1254 with alpha. The fire sheet is 1672 × 941 on black.

The commands below use Python with Pillow, Node with `@napi-rs/canvas`, and FFmpeg with ffprobe. NumPy is needed only to synthesize a replacement WAV. Move any previous HD frame directory aside before rendering.

```sh
python3 meteorfall/sound.py
python3 build.py
node preview.cjs meteorfall --canvas --movie --hd
./meteorfall/export.sh
python3 meteorfall/verify.py --media
```

Open `build/meteorfall.html` for offline playback. To repeat the browser checks, serve the repository on port 8000 and run `node preview.cjs meteorfall --browser` with Playwright and Chromium installed.
