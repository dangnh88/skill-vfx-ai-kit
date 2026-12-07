# Crimson Lotus Eruption

For X, use the [GIF](../media/crimson-lotus-eruption-x.gif) or [Full HD video](../media/crimson-lotus-eruption-x.mp4) that opens at full bloom. Both hold the peak for 0.65 seconds before playing the full three-second cast. Run `sh crimson_lotus_eruption/export_social.sh` with the HD frames available to reproduce these versions.

[Full HD with sound](../media/crimson-lotus-eruption.mp4) · [Half-speed replay](../media/crimson-lotus-eruption-slow.mp4) · [Full bloom at 1920 × 1080](../media/crimson-lotus-eruption-peak.png)

![A fire lotus closes, opens in three tiers and scatters burning petals](../media/crimson-lotus-eruption.gif)

## Play

Run from the kit root with Python 3, Pillow and Node.js.

```sh
python3 build.py
node preview.cjs crimson_lotus_eruption
```

Open `build/crimson-lotus-eruption.html` directly. Click **Sound off** to restart with sound.
For the full catalog, run `python3 -m http.server 8000 --bind 127.0.0.1` and open
[the player](http://127.0.0.1:8000/player.html?fx=crimson_lotus_eruption&bg=floor).
Append `&caster=0` to hide the caster or `&t=1.95&shake=0` to freeze the largest bloom.

## Timing

Frames start at zero. The player waits 0.40 seconds between casts. Both videos omit the pause.

| Seconds | Frames at 60 fps | Action |
| --- | --- | --- |
| 0–0.45 | 0–27 | [Ignition](qa/canvas/floor-0.45.png) traces eight lobes on the floor as sparks spiral inward. |
| 0.45–1.20 | 27–72 | Petals rise from a low crown and fold into a [closed bud](qa/canvas/floor-1.20.png). |
| 1.20–1.50 | 72–90 | The bud contracts and [the seams brighten](qa/canvas/floor-1.45.png). |
| 1.50, 1.65, 1.80 | 90, 99, 108 | Four inner petals reveal the heart. Five middle petals rise behind them. Six outer petals sweep outward. Each release has a sound and a ground wave. |
| 1.95–2.20 | 117–132 | [Full bloom](qa/canvas/floor-1.95.png) holds briefly as the tips flicker. |
| 2.20–3.00 | 132–180 | [Burnout](qa/canvas/floor-2.37.png) travels from tip to hinge. Fragments drift away and the [floor imprint](qa/canvas/floor-2.76.png) fades last. The [end](qa/canvas/floor-3.00.png) matches the opening. |

## Art and animation

The reference is a framed storyboard. The player shows the action on the kit's stone floor, with the caster at lower left. The optional caster keeps her casting pose throughout. The attack telegraph, pull and three hits are visual cues. A host game can use frames 90, 99 and 108 for damage.

- [effects.json](../effects.json) registers the effect, textures, camera shake and sound. [animation.py](animation.py) defines the projected layout, arcs, timing, embers and lighting. Keep the sound, shake and authored poses aligned when retiming.
- [textures.py](textures.py) maps the root and tip of each painted petal to a common axis. This lets each petal rotate around its own base. A separate closed painting splits at release. The renderer curls and erodes each open petal along its axis.
- The three sources are [petals](../images/lotus-petals.png), [bud, heart, imprint and wave](../images/lotus-fire.png) and [caster](../images/lotus-caster.png). The two atlases use black backgrounds. The caster uses PNG transparency.
- [prompts.txt](prompts.txt) contains the reference-guided art prompts. To redraw, move aside the selected source files and run `LOTUS_REFERENCE=/absolute/path/to/storyboard.png ./gen_images.sh images 4`. Recheck the atlas coordinates before rebuilding.
- [sound.py](sound.py) synthesizes the 48 kHz sound with a fixed seed. Run `python3 crimson_lotus_eruption/sound.py` to regenerate the WAV.

## Verify and export

The native checks need `@napi-rs/canvas`. The export also needs FFmpeg and ffprobe.
Move any previous frame directory and exported clips aside before exporting again.

```sh
python3 crimson_lotus_eruption/verify.py
node preview.cjs crimson_lotus_eruption --canvas
node preview.cjs crimson_lotus_eruption --canvas --movie --half-speed --hd
sh crimson_lotus_eruption/export.sh
```

The export renders 360 distinct samples at 1920 × 1080. The three-second clip takes every other sample. The six-second clip uses all samples and plays the sound one octave lower. Both run at 60 fps.
The exact end is captured separately. The checks compare the opening and ending with the caster visible and compare both against the bare floor when she is hidden.
