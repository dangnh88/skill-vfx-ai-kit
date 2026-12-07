# Astral Orrery

[Three-second cast with stereo sound](../media/astral-orrery.mp4) · [Impact still](../media/astral-orrery-peak.png) · [Social MP4](../media/astral-orrery-x.mp4) · [Looping GIF](../media/astral-orrery-x.gif)

The stage follows the main illustration in the storyboard. The gold frame, title and four explanatory panels are omitted so the spell can play at full size. The mage holds her casting pose while the book opens and the light changes. The painted character, stonework and engravings are recreations.

## Play

From the project root, run `python3 build.py` and `python3 -m http.server 8000 --bind 127.0.0.1`. Open [the player](http://127.0.0.1:8000/player.html?fx=astral_orrery&bg=floor) and click **Sound off** to start with audio. The player pauses for 0.4 seconds between casts.

Use [the impact view](http://127.0.0.1:8000/player.html?fx=astral_orrery&bg=floor&t=1.90&shake=0) to inspect the locked axes. Use [the caster-free view](http://127.0.0.1:8000/player.html?fx=astral_orrery&bg=floor&caster=0) to inspect the effect alone. Run `node preview.cjs astral_orrery` to make a self-contained page at `build/astral-orrery.html`.

## Timing

| Seconds | Action |
|---|---|
| 0.00–0.50 | The cover swings open, a page turns and the first constellations trace the floor. [Summoning](qa/canvas/floor-0.48.png) |
| 0.50–1.25 | The brass sections join three independently rotating hoops. Sapphires light up around a growing star. [Assembly](qa/canvas/floor-1.00.png) |
| 1.25–1.60 | The outer hoop expands. All three axes stop at 1.45 with a metal latch and chime. The compressed star holds until release. [Alignment](qa/canvas/floor-1.45.png) |
| 1.60–2.15 | The faceted light reaches the stone at 1.73. The eight-point rose opens and the surrounding stars flare outward. [Impact](qa/canvas/floor-1.90.png) |
| 2.15–3.00 | The light recedes, the arcs drift apart, the sapphires shed dust and the constellations go dark in groups. [Afterglow](qa/canvas/floor-2.43.png) · [End](qa/canvas/floor-3.00.png) |

The player supplies visual and audio cues. A host game can apply its own target selection and damage at contact and during the expanding wave.

## Implementation

- [Effect settings](../effects.json) define the stage, timeline, shake and three independently drawn groups. The courtyard belongs only to this spell. Grass and black remain available for testing.
- [Renderer](render.mjs) projects each ring's rectangular cross section and sorts short sections by depth. A painted strip follows the tangent of the visible metal surface. Settings and dust share the moving arc coordinates. Absolute time controls all motion, so seeking needs no saved simulation state.
- [Texture extraction](textures.py) separates the mage, book, cover, jewel and brass from [one transparent atlas](../images/astral-atlas.png). The [courtyard](../images/astral-court.png) is a separate plate. To regenerate either source, set `ORRERY_REFERENCE` to the storyboard path and run `./gen_images.sh images 2` with the relevant output paths free. Check the atlas crop coordinates after a redraw.
- [Sound](sound.py) synthesizes page noise, moving brass, the locking chime, the descending tone, impact and fading high notes at 48 kHz. Run it with NumPy after changing the event times.

## Rebuild and check

Use Python with Pillow, Node.js with `@napi-rs/canvas`, and FFmpeg with ffprobe. Move previous exports and the HD frame directory aside before rendering again.

```sh
python3 build.py
node preview.cjs astral_orrery --canvas --movie --hd
sh astral_orrery/export.sh
python3 astral_orrery/verify.py --media
```

The cast contains 180 frames at 60 fps. The social files open with frame 114 for 0.65 seconds before the complete cast. The MP4 delays the sound by the same amount. The GIF loops silently at 20 fps.
