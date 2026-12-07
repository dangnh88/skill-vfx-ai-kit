# Celestial Seal

For X, the [Full HD showcase with sound and replay](../media/celestial-seal-x.mp4) and [short looping GIF](../media/celestial-seal-x.gif) open on both rings of stone at 2.00 seconds. Each holds that frame for 0.65 seconds before the full cast begins. To reproduce these exports from the original showcase, run `sh celestial_seal/export_social.sh` from the repository root with the output paths free.

[Watch with sound](../media/celestial-seal.mp4) · [Watch at half speed](../media/celestial-seal-slow.mp4) · [Inspect the impact](qa/canvas/floor-1.93.png)

![A black jade mountain stamp strikes a square gold inscription and lifts two rings of stone](../media/celestial-seal.gif)

## Play

Run these commands from the repository root with Python, Pillow and Node.js installed.

```sh
python3 build.py
node preview.cjs celestial_seal
```

Open `build/celestial-seal.html` offline. Select **Sound off** to restart with sound. The player pauses for 0.40 s between casts. Both videos omit this pause. The slow clip plays the cue an octave lower.

For the full catalog, run `python3 -m http.server 8000 --bind 127.0.0.1` and open [Celestial Seal](http://127.0.0.1:8000/player.html?fx=celestial_seal&bg=floor). Append `&caster=0` to hide the character or `&t=1.93&shake=0` to inspect the two rings. Frozen frames are silent.

## Timing

| Seconds | Motion and sound | Still |
| --- | --- | --- |
| 0.00–0.55 | Four square spirals light up inside the border. Dust and loose stone rise with the bell. | [Inscription](qa/canvas/floor-0.55.png) |
| 0.55–1.30 | The caster raises a palm. The gold outline fills with dark jade and a shadow falls across the mark. | [Suspension](qa/canvas/floor-1.15.png) |
| 1.30–1.60 | The palm drops. The stamp accelerates vertically with four corner streaks and a short rush of air. | [Descent](qa/canvas/floor-1.50.png) |
| 1.60–2.20 | A low thud and a flash mark contact at frame 96. The stamp holds through frame 101. The inner ring starts at contact and the outer ring follows at frame 105 with a second crack. | [Contact](qa/canvas/floor-1.60.png) · [Inner ring](qa/canvas/floor-1.68.png) · [Both rings](qa/canvas/floor-1.93.png) |
| 2.20–3.00 | The mountain dissolves from the top down. Gold fragments drift up as the stone settles and the imprint fades. | [Breakup](qa/canvas/floor-2.43.png) · [Imprint](qa/canvas/floor-2.65.png) · [End](qa/canvas/floor-3.00.png) |

## Edit the effect

- [effects.json](../effects.json) sets the center, ring counts, radii, delay, shake and sound under `celestial_seal`. The animation is visual. Damage and crowd control belong to the host game.
- [animation.py](animation.py) builds the projected inscription, stamp, fractures, debris and two caster poses. Frame numbers start at zero and use 60 Hz. Keep the pivot and corner coordinates aligned with the trimmed jade texture when changing the painting.
- The five `images/seal-*.png` sprites use their own alpha. The builder extracts the gold outline from the jade. Fine rubble reuses the procedural slate texture. The inscription and fragments use animated paths.
- [prompts.txt](prompts.txt) contains the art directions. To redraw, move aside the selected PNGs, then run `SEAL_REFERENCE=/absolute/path/to/concept.png ./gen_images.sh images 4`. The second pose uses the first pose as its reference. The checked-in sprites are sufficient for a normal build.
- [sound.py](sound.py) synthesizes the mono 48 kHz cue with a fixed seed. Run `python3 celestial_seal/sound.py` after editing the sound. Rebuild the standalone page and clips when changing timing or audio.

## Verify and export

```sh
python3 celestial_seal/verify.py
node preview.cjs celestial_seal --canvas
```

The second command requires `@napi-rs/canvas`. With the caster visible, the frame at exactly 3.00 s must match the opening pose. With the caster hidden, both frames must match the bare stone floor pixel for pixel. The command also checks particle expiry, backward seeking, camera shake and caster visibility. It writes stills on stone, grass and black. To run the same checks in Chromium, start the server above and use `--browser` with Playwright installed.

Move previous frame sequences aside before running these exports. The standard clip contains 180 frames. The slow clip samples 360 distinct timestamps.

```sh
node preview.cjs celestial_seal --canvas --movie
node preview.cjs celestial_seal --canvas --movie --half-speed
ffmpeg -framerate 60 -i build/celestial-seal-frames/%03d.png \
  -i celestial_seal/celestial-seal.wav -c:v libx264 -pix_fmt yuv420p -crf 15 \
  -c:a aac -b:a 192k -t 3 -movflags +faststart media/celestial-seal.mp4
ffmpeg -framerate 60 -i build/celestial-seal-slow-frames/%03d.png \
  -i celestial_seal/celestial-seal.wav -af asetrate=24000,aresample=48000 \
  -c:v libx264 -pix_fmt yuv420p -crf 15 -c:a aac -b:a 192k -t 6 \
  -movflags +faststart media/celestial-seal-slow.mp4
ffmpeg -i media/celestial-seal.mp4 \
  -filter_complex "fps=20,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" \
  -final_delay 45 -loop 0 media/celestial-seal.gif
```
