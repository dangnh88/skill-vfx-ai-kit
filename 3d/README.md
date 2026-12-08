# 3D branch: the same AI stills, placed in a 3D scene

The 2D kit fakes depth on a fixed camera. A sigil is "on the floor" because it is squashed to 45% height. A bolt
"stands" because it is drawn upright. This folder takes the **same textures** (`../build/textures`, made by `../build.py`)
into a real 3D scene with Three.js, so the camera can orbit and the effects still read right from any side.
The floor, `images/floor-top.png`, is a new AI image painted top-down so it can tile. Toon Explosion also has six
new AI stills of its own (`images/toon-*.png`, prompts in `prompts.txt`); `make_effects3d.py` turns them into
`textures/`.

```bash
python3 ../build.py            # the 2D kit's textures (once)
python3 make_effects3d.py      # writes effects3d.json and textures/ (needs Pillow)
python3 -m http.server 8778 --directory ..   # then open http://127.0.0.1:8778/3d/player3d.html
```

Drag to orbit and use the wheel to zoom. URL options: `?fx=fireball`, `?t=0.7` (freeze a frame), `?azim=90&elev=30`,
`?bloom=0`, `?shake=0`.
Three.js r187 is vendored in `vendor/` (MIT), so there is nothing to install.

## How a 2D layer becomes a 3D layer

| 2D trick | 3D layer type | What it is |
|---|---|---|
| Sigil, ring, scorch, cracks squashed flat (`fixed: {sy: 0.45}`) | `ground` | A plane lying on the floor at full aspect. `r` spins it seen from above |
| Pillar of light, lightning bolt | `axis` | An upright plane that turns around y to face the camera. Pivot y 0 = its foot on the floor |
| Fireball, meteor, explosion, flash | `billboard` | A sprite that always faces the camera. `face_motion: true` turns it along its path on screen (a number instead gives the direction the art points, as for the diagonal meteor). `depth: false` keeps a burst on the floor from being cut by it |
| Glow under a hit (fake lighting) | `light` | A real point light: the floor lights up under the fireball as it flies, and at each lightning strike |
| Dark overlay ("the sky darkens") | `ambient` | A factor on the arena's own lights |
| Particles (2D angle and gravity) | `particles` | A 3D emitter: box or disc area, a direction cone, radial and swirl around the emitter, gravity, `bounce` off the floor, `align` (each particle turns along its flight on screen: sparks, streaks) |

Units are metres with y up; 1 px of the 2D kit is 1 cm (`px: 0.01`). Keys work as in the 2D kit: `t, x, y, z, s|sx|sy,
r, a, tint, i, ease`. A field you leave out keeps its previous value. The full model is in the comment at the top of
`player3d.html`.

## The six sample effects

- **Healing Circle** (9 layers): the sigil and a counter-rotating copy lie on the floor, two rings spread on it, and a
  pillar of light faces the camera. Leaves and motes float up, and a green light washes the floor.
- **Fireball** (18 layers): the ball lobs from the hand to a spot on the floor and carries a light with it, with two
  ghost copies trailing. On impact come an 8-frame explosion standing on the floor, a flash, the blast's light, a scorch
  mark and a shockwave ring on the ground, embers that bounce, and smoke.
- **Thunder Judgment** (38 layers): the arena darkens and the sigil charges. The main bolt strikes twice (8-frame
  flipbook), and two side bolts hit around it at different depths. Every strike flashes a light over the floor, then
  come cracks and rings on the ground, bouncing shards, and two camera shakes.
- **Meteor Storm** (60 layers): three meteors, the last one the biggest. A red warning ring closes in on each spot of
  the floor, then the meteor dives in from the sky with its own light. The diagonal meteor image turns so its head
  points along its path from any camera. Each impact brings an 8-frame explosion, the blast's light, a magma crater, a
  scorch mark and a shockwave on the ground, bouncing embers and rock chips, and smoke. Three camera shakes.
- **Ice Chain** (53 layers): seven clusters of ice spikes erupt one after another along a line on the floor, each
  bigger than the last. The 2D kit draws a cluster as one sprite; here each cluster is three upright planes (a main
  spike and two smaller ones beside it, one mirrored), so the line keeps its body even when you look straight along it.
  Frost spreads on the floor and a cold light runs along the line with the eruption front. Then all the clusters flash
  white and shatter together: bouncing shards, a burst of snowflakes, and snow falling the whole time. Two camera
  shakes.
- **Toon Explosion** (21 layers, 6 new AI stills): a cartoon blast from five ingredients: smoke poofs, an impact
  starburst, a shockwave ring, comic sparks and stars with debris, and a ground scorch decal. Toon timing: the
  starburst pops with an overshoot, nine poofs boing up into an orange-lit dome and later shrink away to nothing
  instead of fading, sparks turn along their flight, stars spin and bounce on the floor, and the scorch's cracks glow
  then cool.

  ![The six AI stills of Toon Explosion](../media/toon-explosion-ingredients.png)

  ![Toon Explosion in 3D, the camera orbiting](../media/toon-explosion-3d.gif)

**Limit:** upright and camera-facing planes are still flat images. Seen from straight above, a bolt shows as a thin
zig-zag. Keep the camera below about 60° of elevation, as most 3D action games do.

## Testing hook

`window.renderAt(name, seconds, {azim, elev, bloom, shake})` draws one frame and returns a PNG data URL. This makes
frame-exact captures possible from Playwright.
