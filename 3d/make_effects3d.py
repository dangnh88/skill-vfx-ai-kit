#!/usr/bin/env python3
"""Write effects3d.json: the 3D versions of the kit's effects, for player3d.html.

The textures are the 2D kit's (run ../build.py first): the same AI stills, placed in 3D. A 2D layer that was squashed
flat (fixed sy 0.3-0.5, a sigil or a ring "on the floor") becomes a `ground` plane at full aspect; a tall glow
becomes an `axis` plane that turns to face the camera; a burst or a fireball stays a camera-facing `billboard`.
Units: metres, y up; PX converts the 2D kit's pixels to metres.
"""
import json
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build import source_alpha, to_color_alpha      # noqa: E402  the 2D kit's texture steps

# The 3D branch's own images (3d/images): name -> (file, longest side in px, alpha). alpha 'source' keeps the PNG's
# own transparency (toon art with dark ink outlines); 'black' turns a black background into alpha (glowing art).
OWN_TEXTURES = {
    'toon-poof': ('toon-poof.png', 300, 'source'),
    'toon-starburst': ('toon-starburst.png', 340, 'source'),
    'toon-star': ('toon-star.png', 72, 'source'),
    'toon-scorch': ('toon-scorch.png', 420, 'source'),
    'toon-ring': ('toon-ring.png', 384, 'black'),
    'toon-spark': ('toon-spark.png', 110, 'black'),
}
PX = 0.01                     # 1 px of the 2D kit = 1 cm
EFFECTS = {}


def layer(type_, name, keys=None, **kw):
    out = {'type': type_, ('particles' if type_ == 'particles' else 'image'): name, **kw}
    if keys is not None:
        out['keys'] = keys
    return out


def light(keys, **kw):
    return {'type': 'light', **kw, 'keys': keys}


# ---------- Healing Circle ----------
GREEN, PALE, GOLD_W = '#5cff9a', '#b6ffc8', '#fff0a8'
EFFECTS['healing_circle'] = {
    'about': 'The sigil lies on the floor and turns, a counter-rotating copy glows over it, two rings spread on the '
             'ground, a pillar of light rises (it turns to face the camera), leaves and motes float up, and a green '
             'light washes over the floor.',
    'duration': 2.6, 'px': PX,
    'camera': {'target': [0, 0.7, 0], 'dist': 6.2, 'azim': 20, 'elev': 32, 'fov': 40},
    'layers': [
        layer('ground', 'healing-sigil', [{'t': 0, 's': 0.2, 'r': 0, 'a': 0, 'tint': '#ffffff'},
                                          {'t': 0.35, 's': 1, 'r': 25, 'a': 1, 'ease': 'out'},
                                          {'t': 2.6, 's': 1, 'r': 90, 'a': 1}], blend='normal', order=0),
        layer('ground', 'healing-sigil', [{'t': 0, 's': 0.3, 'r': 0, 'a': 0, 'tint': PALE},
                                          {'t': 0.35, 's': 1.08, 'r': -20, 'a': 0.55, 'ease': 'out'},
                                          {'t': 1.4, 's': 1.12, 'r': -55, 'a': 0.25}, {'t': 2.6, 's': 1.08, 'r': -90, 'a': 0.5}],
              order=1),
        *[layer('ground', 'ring', [{'t': 0, 's': 0.4, 'a': a0, 'tint': GOLD_W}, {'t': 0.7, 's': 1.5, 'a': 0, 'tint': GREEN, 'ease': 'out'}],
                order=2, delay=d) for d, a0 in ((0.25, 0.9), (1.4, 0.7))],
        # the pillar: a tall glow standing on the sigil, turned to the camera; a thinner bright core inside it
        layer('axis', 'glow', [{'t': 0, 'sx': 0.2, 'sy': 0.6, 'a': 0, 'tint': '#d8ffe0'},
                               {'t': 0.3, 'sx': 1.6, 'sy': 3.4, 'a': 0.7, 'ease': 'out'},
                               {'t': 1.3, 'sx': 1.65, 'sy': 3.5, 'a': 0.45}, {'t': 2.6, 'sx': 1.6, 'sy': 3.4, 'a': 0.6}],
              order=3, pivot=[0.5, 0.25]),
        layer('axis', 'glow', [{'t': 0, 'sx': 0.1, 'sy': 0.6, 'a': 0, 'tint': '#f4fff0'},
                               {'t': 0.3, 'sx': 0.5, 'sy': 3.0, 'a': 0.5, 'ease': 'out'},
                               {'t': 1.3, 'a': 0.3}, {'t': 2.6, 'a': 0.45}], order=3, pivot=[0.5, 0.25]),
        layer('particles', 'leaf', delay=0.2, order=4, emitter={
            'count': 22, 'emit': -1, 'life': 1.5, 'life_var': 0.4, 'shape': 'disc', 'area': [1.4, 0.05, 1.4],
            'dir': [0, 1, 0], 'spread': 12, 'speed': 0.75, 'speed_var': 0.25, 'swirl': 0.6,
            'size': [0.36, 0.14], 'size_var': 0.08, 'spin': [0, 140], 'spin_var': 60, 'color': ['#f2ffd8', 1, '#38ff86', 0]}),
        layer('particles', 'dot', delay=0.3, order=4, emitter={
            'count': 30, 'emit': -1, 'life': 1, 'life_var': 0.3, 'shape': 'disc', 'area': [1.5, 0.05, 1.5],
            'dir': [0, 1, 0], 'spread': 6, 'speed': 1.5, 'speed_var': 0.5,
            'size': [0.08, 0.02], 'size_var': 0.03, 'color': ['#fff6c0', 1, '#7dffb0', 0]}),
        light([{'t': 0, 'i': 0, 'tint': GREEN}, {'t': 0.3, 'i': 45, 'ease': 'out'}, {'t': 1.3, 'i': 28},
               {'t': 2.6, 'i': 38}], y=0.9, distance=9),
    ],
}


def blink(image, t, a=1.0, s=1.0, hold=0.05, fade=0.02, **kw):
    """One frame of a flipbook: pops in at t, holds, fades (the 2D kit's frame keys)."""
    return layer(kw.pop('type_', 'billboard'), image, [{'t': 0, 's': s, 'a': 0}, {'t': 0.012, 'a': a},
                                                       {'t': hold, 's': s, 'a': a}, {'t': hold + fade, 's': s, 'a': 0}],
                 delay=t, **kw)


# ---------- Fireball ----------
# The 2D arc (x 0 -> 450 px, y up to 105 px) becomes a lob through space: out of the caster's hand, up, and down onto a
# spot on the floor a little further from the camera. A point light rides with the ball, so the floor lights up under
# it all the way; the blast lights the floor around the impact.
HAND, HIT = (-2.6, 1.1, 0.6), (1.6, 0.0, -0.3)
ARC = [(0, HAND), (0.05, (-2.2, 1.38, 0.55)), (0.25, (-0.45, 2.05, 0.2)), (0.4, (1.0, 1.0, -0.12)),
       (0.47, (1.5, 0.35, -0.26)), (0.5, (1.6, 0.18, -0.3))]


def arc_keys(scale, alpha):
    out = []
    for i, (t, (x, y, z)) in enumerate(ARC):
        k = {'t': t, 'x': x, 'y': y, 'z': z, 's': scale * (0.5 if i == 0 else 0.6 if i == len(ARC) - 1 else 1),
             'a': 0 if i in (0, len(ARC) - 1) else alpha}
        out.append(k)
    return out


hx, _, hz = HIT
EFFECTS['fireball'] = {
    'about': 'A fireball lobs from the hand through the air (its light moves over the floor with it, two ghost copies '
             'trail it), hits the floor: 8-frame explosion, flash, the blast lights the floor, a scorch mark and a '
             'shockwave ring lie on the ground, embers bounce, smoke rises.',
    'duration': 2.25, 'px': PX,
    'camera': {'target': [-0.4, 0.9, 0], 'dist': 7.6, 'azim': 12, 'elev': 22, 'fov': 42},
    'shake': [{'at': 0.5, 'duration': 0.3, 'times': 4, 'x': 0.04, 'y': 0.06}],
    'layers': [
        *[layer('billboard', 'fireball', arc_keys(sc, a), delay=d, order=6, face_motion=True)
          for d, sc, a in ((0.07, 0.8, 0.25), (0.035, 0.9, 0.45), (0, 1.0, 1))],
        # the light the ball carries
        light([{'t': k['t'], 'x': k['x'], 'y': k['y'], 'z': k['z'], 'i': 0 if k['a'] == 0 else 14, 'tint': '#ff9a3a'}
               for k in arc_keys(1, 1)], distance=6),
        # on the floor: the scorch mark (dark, normal blend) and the shockwave ring
        layer('ground', 'glow', [{'t': 0, 's': 0.6, 'a': 0, 'tint': '#1c1008'}, {'t': 0.2, 's': 2.4, 'a': 0.7, 'ease': 'out'},
                                 {'t': 1.4, 's': 2.5, 'a': 0.6}, {'t': 1.9, 'a': 0}],
              blend='normal', x=hx, z=hz, delay=0.55, order=0),
        layer('ground', 'ring', [{'t': 0, 's': 0.2, 'a': 1, 'tint': '#ffe7a0'},
                                 {'t': 0.45, 's': 1.25, 'a': 0, 'tint': '#ff5a1a', 'ease': 'out'}],
              x=hx, z=hz, delay=0.52, order=1),
        # the explosion flipbook stands on the floor (pivot low in the frame), facing the camera
        *[blink(f'explosion-{i + 1}', 0.5 + 0.075 * i, s=1 + 0.04 * i, hold=0.075, fade=0.03, x=hx, y=0, z=hz,
                pivot=[0.5, 0.3], depth=False, order=7) for i in range(8)],
        layer('billboard', 'glow', [{'t': 0, 's': 0.5, 'a': 0, 'tint': '#fff6d0'}, {'t': 0.04, 's': 2.2, 'a': 0.55, 'ease': 'out'},
                                    {'t': 0.25, 's': 2.8, 'a': 0, 'tint': '#ff8a2a'}], x=hx, y=0.5, z=hz, delay=0.49, order=8),
        layer('particles', 'dot', x=hx, y=0.3, z=hz, delay=0.56, order=9, emitter={
            'count': 40, 'emit': 0.12, 'life': 1.1, 'life_var': 0.3, 'shape': 'disc', 'area': [0.25, 0.1, 0.25],
            'dir': [0, 1, 0], 'spread': 70, 'speed': 3.6, 'speed_var': 1.3, 'gravity': [0, -7, 0], 'bounce': 0.35,
            'size': [0.11, 0.03], 'size_var': 0.04, 'color': ['#fff2b0', 1, '#ff3c00', 0]}),
        layer('particles', 'smoke', blend='normal', x=hx, y=0.7, z=hz, delay=0.78, order=5, emitter={
            'count': 10, 'emit': 0.35, 'life': 1.2, 'life_var': 0.3, 'shape': 'disc', 'area': [0.4, 0.15, 0.4],
            'dir': [0, 1, 0], 'spread': 35, 'speed': 0.55, 'speed_var': 0.2,
            'size': [0.8, 1.7], 'size_var': 0.2, 'spin': [0, 60], 'spin_var': 90, 'color': ['#4a443e', 0.7, '#1e1c1a', 0]}),
        # the blast's light on the floor
        light([{'t': 0, 'i': 0, 'tint': '#ffd890'}, {'t': 0.04, 'i': 55, 'ease': 'out'},
               {'t': 0.35, 'i': 30, 'tint': '#ff7a20'}, {'t': 0.65, 'i': 22}, {'t': 1.2, 'i': 0}], x=hx, y=1.2, z=hz, distance=10, delay=0.49),
    ],
}

# ---------- Thunder Judgment ----------
# The 2D "sky darkens" glow becomes an `ambient` layer that dims the arena's own lights; the bolts are `axis` planes
# standing on the floor (they turn to face the camera), the main one in the middle and two side strikes spread in depth;
# every strike flashes a point light, so the floor lights up in bursts.
VIOLET, PALE_V = '#9a7cff', '#f2eaff'
SIDES = [((-2.3, -1.0), 0.58), ((2.1, 1.1), 0.66)]
thunder = [
    {'type': 'ambient', 'keys': [{'t': 0, 'i': 1}, {'t': 0.35, 'i': 0.3}, {'t': 1.1, 'i': 0.35}, {'t': 1.9, 'i': 1}]},
    layer('ground', 'thunder-sigil', [{'t': 0, 's': 0.25, 'r': 0, 'a': 0, 'tint': '#ffffff'},
                                      {'t': 0.4, 's': 1, 'r': 60, 'a': 1, 'ease': 'out'}, {'t': 0.47, 's': 1.08, 'r': 66, 'a': 1},
                                      {'t': 1.3, 's': 1.12, 'r': 120, 'a': 0.6}, {'t': 1.9, 's': 1.15, 'r': 144, 'a': 0}], order=0),
    layer('ground', 'thunder-sigil', [{'t': 0, 's': 0.25, 'r': 0, 'a': 0, 'tint': '#b8a0ff'},
                                      {'t': 0.4, 's': 1.08, 'r': -45, 'a': 0.5, 'ease': 'out'}, {'t': 0.47, 's': 1.16, 'r': -49.5, 'a': 0.5},
                                      {'t': 1.3, 's': 1.2, 'r': -90, 'a': 0.3}, {'t': 1.9, 's': 1.23, 'r': -108, 'a': 0}], order=1),
    # charge: motes drawn in toward the centre
    layer('particles', 'dot', y=0.35, order=4, emitter={
        'count': 26, 'emit': 0.4, 'life': 0.45, 'life_var': 0.13, 'shape': 'disc', 'area': [1.9, 0.35, 1.9],
        'speed': 0, 'radial': -9, 'size': [0.07, 0.02], 'size_var': 0.02, 'color': [PALE_V, 0.8, '#7a5cff', 0]}),
    # main strike, twice (flipbook)
    *[blink(f'bolt-{n}', 0.45 + 0.05 * i, type_='axis', order=6) for i, n in enumerate((1, 2, 3, 4, 5, 6))],
    *[blink(f'bolt-{n}', 0.8 + 0.055 * i, s=0.95, a=0.95, hold=0.055, type_='axis', order=6)
      for i, n in enumerate((6, 7, 8, 1, 2))],
    # flashes: a big glow high up, one on the ground
    layer('billboard', 'glow', [{'t': 0, 's': 1, 'a': 0, 'tint': '#ffffff'}, {'t': 0.05, 's': 4.2, 'a': 0.35, 'ease': 'out'},
                                {'t': 0.32, 's': 6, 'a': 0, 'tint': VIOLET}], y=2.2, delay=0.45, order=8),
    layer('billboard', 'glow', [{'t': 0, 's': 1, 'a': 0, 'tint': '#ffffff'}, {'t': 0.05, 's': 3.2, 'a': 0.25, 'ease': 'out'},
                                {'t': 0.28, 's': 4.5, 'a': 0, 'tint': VIOLET}], y=2.2, delay=0.8, order=8),
    layer('ground', 'glow', [{'t': 0, 's': 0.5, 'a': 0, 'tint': '#ffffff'}, {'t': 0.05, 's': 2.2, 'a': 0.45, 'ease': 'out'},
                             {'t': 0.9, 's': 3.2, 'a': 0, 'tint': '#6f7dff'}], delay=0.45, order=2),
    layer('ground', 'electric-cracks', [{'t': 0, 's': 0.3, 'a': 0}, {'t': 0.06, 's': 1, 'a': 1, 'ease': 'out'},
                                        {'t': 0.5, 's': 1.05, 'a': 0.9, 'tint': '#ffffff'},
                                        {'t': 1.4, 's': 1.08, 'a': 0.35, 'tint': '#8a6cff'}, {'t': 1.75, 'a': 0}], delay=0.46, order=1),
    layer('ground', 'ring', [{'t': 0, 's': 0.2, 'a': 1, 'tint': '#ffffff'}, {'t': 0.5, 's': 1.8, 'a': 0, 'tint': '#7a5cff', 'ease': 'out'}],
          delay=0.46, order=3),
    layer('ground', 'ring', [{'t': 0, 's': 0.2, 'a': 0.8, 'tint': '#e6dcff'}, {'t': 0.45, 's': 1.5, 'a': 0, 'tint': '#5b8cff', 'ease': 'out'}],
          delay=0.81, order=3),
    layer('particles', 'shard', y=0.1, delay=0.46, order=7, emitter={
        'count': 34, 'emit': 0.08, 'life': 0.7, 'life_var': 0.2, 'shape': 'disc', 'area': [0.15, 0.05, 0.15],
        'dir': [0, 1, 0], 'spread': 75, 'speed': 4.6, 'speed_var': 1.5, 'gravity': [0, -11, 0], 'bounce': 0.3,
        'size': [0.17, 0.04], 'size_var': 0.05, 'spin': [0, 0], 'spin_var': 180, 'color': ['#ffffff', 1, '#8a6cff', 0]}),
    layer('particles', 'dot', y=0.05, delay=0.5, order=5, emitter={
        'count': 22, 'emit': 1.1, 'life': 0.25, 'life_var': 0.08, 'shape': 'disc', 'area': [1.6, 0.02, 1.6],
        'dir': [0, 1, 0], 'spread': 90, 'speed': 0.4, 'size': [0.1, 0.02], 'size_var': 0.03, 'color': [PALE_V, 1, '#7a5cff', 0]}),
    # the strikes' light: one flicker per bolt frame
    light([{'t': 0, 'i': 0, 'tint': '#d8ccff'}, *[k for i in range(6) for k in (
        {'t': 0.45 + 0.05 * i, 'i': 80 if i % 2 == 0 else 40}, {'t': 0.47 + 0.05 * i, 'i': 60 if i % 2 == 0 else 30})],
           {'t': 0.76, 'i': 8, 'tint': VIOLET}, {'t': 0.8, 'i': 70, 'tint': '#d8ccff'},
           {'t': 0.9, 'i': 35}, {'t': 1.02, 'i': 50}, {'t': 1.15, 'i': 10, 'tint': VIOLET}, {'t': 1.6, 'i': 0}],
          y=1.6, distance=12),
]
for (sx, sz), t in SIDES:
    thunder += [
        *[blink(f'bolt-{n}', t + 0.045 * i, s=0.8, a=0.9, hold=0.045, type_='axis', x=sx, z=sz, order=6)
          for i, n in enumerate((3, 7, 5))],
        layer('billboard', 'glow', [{'t': 0, 's': 0.3, 'a': 0, 'tint': PALE_V}, {'t': 0.05, 's': 1.2, 'a': 0.6, 'ease': 'out'},
                                    {'t': 0.3, 's': 1.7, 'a': 0, 'tint': '#7a4dff'}], x=sx, y=0.2, z=sz, delay=t, order=8),
        layer('ground', 'ring', [{'t': 0, 's': 0.1, 'a': 0.8, 'tint': PALE_V}, {'t': 0.35, 's': 0.7, 'a': 0, 'tint': '#7a5cff', 'ease': 'out'}],
              x=sx, z=sz, delay=t, order=3),
        layer('particles', 'shard', x=sx, y=0.1, z=sz, delay=t + 0.02, order=7, emitter={
            'count': 12, 'emit': 0.08, 'life': 0.5, 'life_var': 0.15, 'shape': 'disc', 'area': [0.1, 0.05, 0.1],
            'dir': [0, 1, 0], 'spread': 70, 'speed': 3, 'speed_var': 1, 'gravity': [0, -11, 0], 'bounce': 0.3,
            'size': [0.13, 0.03], 'size_var': 0.04, 'color': ['#ffffff', 1, '#8a6cff', 0]}),
        light([{'t': 0, 'i': 0, 'tint': '#d8ccff'}, {'t': 0.012, 'i': 35}, {'t': 0.05, 'i': 18}, {'t': 0.06, 'i': 30},
               {'t': 0.14, 'i': 12}, {'t': 0.4, 'i': 0, 'tint': VIOLET}], x=sx, y=1.0, z=sz, distance=7, delay=t),
    ]
EFFECTS['thunder_judgment'] = {
    'about': 'The arena darkens, the sigil charges on the floor, the main bolt strikes twice (flipbook, it turns to face '
             'the camera), two side bolts hit around it; each strike flashes a light over the floor; cracks and rings on '
             'the ground, shards bounce, two shakes.',
    'duration': 2.2, 'px': PX,
    'camera': {'target': [0, 1.9, 0], 'dist': 10, 'azim': 25, 'elev': 17, 'fov': 42},
    'shake': [{'at': 0.45, 'duration': 0.32, 'times': 5, 'x': 0.05, 'y': 0.08},
              {'at': 0.8, 'duration': 0.4, 'times': 5, 'x': 0.04, 'y': 0.06}],
    'layers': thunder,
}

# ---------- Meteor Storm ----------
# Three meteors fall out of the sky onto three spots of the floor, the big one last and nearest. Each spot first shows a
# red warning ring closing in on the ground; the meteor dives in along a straight line (it turns along its path on
# screen, for any camera) carrying its own light; then the 8-frame explosion, a flash, the blast's light, a magma crater
# and a scorch mark on the ground, a shockwave ring, embers and rock chips that bounce, and smoke.
METEOR_ART = -39.7            # the meteor image points down-right: its tail goes [-0.769, 0.639] from the rock
SKY = (-2.6, 5.2, -2.1)       # where each meteor starts, relative to its spot


def meteor(spot, t_warn, k):
    """One meteor: warning at t_warn, the fall 0.08 s later (0.42 s long), impact at t_warn + 0.5. k = size."""
    x, z = spot
    hit = t_warn + 0.5
    fall = [{'t': 0, 'x': x + SKY[0], 'y': SKY[1], 'z': z + SKY[2], 's': 0.75 * k, 'a': 0},
            {'t': 0.04, 'a': 1}, {'t': 0.42, 'x': x, 'y': 0.15, 'z': z, 's': 0.95 * k, 'a': 1, 'ease': 'in2'},
            {'t': 0.435, 'a': 0}]
    return [
        layer('ground', 'ring', [{'t': 0, 's': 1.1 * k, 'a': 0, 'tint': '#ff2a10'}, {'t': 0.1, 's': 1.0 * k, 'a': 0.95},
                                 {'t': 0.5, 's': 0.45 * k, 'a': 0.95, 'tint': '#ff9a3a'}, {'t': 0.52, 'a': 0}],
              x=x, z=z, delay=t_warn, order=2),
        layer('ground', 'glow', [{'t': 0, 's': 0.4 * k, 'a': 0, 'tint': '#1a0c06'}, {'t': 0.5, 's': 1.6 * k, 'a': 0.5, 'ease': 'in'},
                                 {'t': 0.52, 'a': 0}], blend='normal', x=x, z=z, delay=t_warn, order=0),
        layer('billboard', 'meteor', fall, delay=t_warn + 0.08, pivot=[0.879, 0.138], face_motion=METEOR_ART, order=6),
        light([{**{f: v for f, v in key.items() if f in ('t', 'x', 'y', 'z', 'ease')}, 'i': 0 if key['a'] == 0 else 18 * k,
                'tint': '#ff9a3a'} for key in [dict(fall[0]), {**fall[0], **fall[1]}, fall[2], {**fall[2], **fall[3]}]],
              distance=7, delay=t_warn + 0.08),
        # impact
        *[blink(f'explosion-{i + 1}', hit + 0.07 * i, s=(0.95 + 0.04 * i) * k, hold=0.07, fade=0.03, x=x, y=0, z=z,
                pivot=[0.5, 0.3], depth=False, order=7) for i in range(8)],
        layer('billboard', 'glow', [{'t': 0, 's': 0.5, 'a': 0, 'tint': '#fff4d0'}, {'t': 0.05, 's': 2.2 * k, 'a': 0.55, 'ease': 'out'},
                                    {'t': 0.3, 's': 3 * k, 'a': 0, 'tint': '#ff7a2a'}], x=x, y=0.5, z=z, delay=hit, order=8),
        layer('ground', 'magma-crater', [{'t': 0, 's': 0.3 * k, 'a': 0}, {'t': 0.08, 's': 0.8 * k, 'a': 1, 'ease': 'out'},
                                         {'t': 0.6, 's': 0.82 * k, 'a': 0.85}, {'t': 2.6 - hit - 0.4, 's': 0.84 * k, 'a': 0.35, 'tint': '#ff5a1a'},
                                         {'t': 2.6 - hit, 'a': 0}], x=x, z=z, delay=hit + 0.02, order=1),
        layer('ground', 'glow', [{'t': 0, 's': 0.5 * k, 'a': 0, 'tint': '#140a05'}, {'t': 0.15, 's': 2 * k, 'a': 0.65, 'ease': 'out'},
                                 {'t': 2.75 - hit, 's': 2.1 * k, 'a': 0.5}], blend='normal', x=x, z=z, delay=hit, order=0),
        layer('ground', 'ring', [{'t': 0, 's': 0.2, 'a': 1, 'tint': '#ffe7a0'}, {'t': 0.45, 's': 1.3 * k, 'a': 0, 'tint': '#ff4a1a', 'ease': 'out'}],
              x=x, z=z, delay=hit + 0.01, order=3),
        layer('particles', 'dot', x=x, y=0.3, z=z, delay=hit + 0.03, order=9, emitter={
            'count': round(26 * k), 'emit': 0.08, 'life': 1.0, 'life_var': 0.3, 'shape': 'disc', 'area': [0.25, 0.1, 0.25],
            'dir': [0, 1, 0], 'spread': 70, 'speed': 3.2 * k, 'speed_var': 1.1, 'gravity': [0, -7, 0], 'bounce': 0.35,
            'size': [0.11, 0.03], 'size_var': 0.03, 'color': ['#fff2b0', 1, '#ff3c00', 0]}),
        layer('particles', 'shard', blend='normal', x=x, y=0.2, z=z, delay=hit + 0.02, order=9, emitter={
            'count': round(12 * k), 'emit': 0.08, 'life': 1.0, 'life_var': 0.25, 'shape': 'disc', 'area': [0.2, 0.05, 0.2],
            'dir': [0, 1, 0], 'spread': 75, 'speed': 3.8 * k, 'speed_var': 1.3, 'gravity': [0, -11, 0], 'bounce': 0.3,
            'size': [0.15, 0.08], 'size_var': 0.05, 'spin': [0, 0], 'spin_var': 180, 'color': ['#ffcf8a', 1, '#5a2a12', 0.8]}),
        layer('particles', 'smoke', blend='normal', x=x, y=0.8, z=z, delay=hit + 0.25, order=5, emitter={
            'count': 8, 'emit': 0.35, 'life': 1.2, 'life_var': 0.35, 'shape': 'disc', 'area': [0.4 * k, 0.15, 0.4 * k],
            'dir': [0, 1, 0], 'spread': 35, 'speed': 0.5, 'speed_var': 0.15,
            'size': [0.9 * k, 1.8 * k], 'size_var': 0.25, 'spin': [0, 60], 'spin_var': 90, 'color': ['#4a443e', 0.6, '#1e1c1a', 0]}),
        light([{'t': 0, 'i': 0, 'tint': '#ffd890'}, {'t': 0.04, 'i': 50 * k, 'ease': 'out'}, {'t': 0.35, 'i': 26 * k, 'tint': '#ff7a20'},
               {'t': 1.0, 'i': 12 * k}, {'t': 2.7 - hit, 'i': 0}], x=x, y=1.1, z=z, distance=9, delay=hit),
    ]


EFFECTS['meteor_storm'] = {
    'about': 'Three meteors: a red warning ring closes in on each spot of the floor, the meteor dives in from the sky '
             'with its own light, then an 8-frame explosion, the blast lights the floor, a magma crater, scorch and '
             'shockwave on the ground, bouncing embers and rock chips, smoke; the last one is the biggest. 3 shakes.',
    'duration': 2.8, 'px': PX,
    'camera': {'target': [0, 1.3, 0.2], 'dist': 10.5, 'azim': 15, 'elev': 22, 'fov': 42},
    'shake': [{'at': 0.55, 'duration': 0.3, 'times': 4, 'x': 0.035, 'y': 0.05},
              {'at': 0.8, 'duration': 0.3, 'times': 4, 'x': 0.035, 'y': 0.05},
              {'at': 1.08, 'duration': 0.55, 'times': 6, 'x': 0.08, 'y': 0.1}],
    'layers': meteor((-2.0, -1.0), 0.05, 0.85) + meteor((2.0, -0.1), 0.3, 0.85) + meteor((0.0, 1.1), 0.58, 1.25),
}

# ---------- Ice Chain ----------
# Seven clusters of ice spikes erupt one after another along a line on the floor, each bigger than the last, then all
# shatter together. In 2D a cluster is one sprite; here each cluster is three upright planes (a main spike and two
# smaller ones beside it, one mirrored) that turn to face the camera, so it keeps some body from any side. Frost lies
# on the floor along the line, a cold light runs along it with the eruption front, and snow falls the whole time.
LINE_A, LINE_B = (-2.7, 1.1), (2.5, -1.0)          # the line's ends on the floor (x, z), from the caster outward
SIDE = (0.38, 0.94)                                # unit vector across the line, in the floor plane
ICE, ICE_DEEP = '#bfefff', '#4aa6ff'
SHATTER = 1.09                                     # every cluster breaks at this time


def on_line(u, side=0.0):
    return (LINE_A[0] + u * (LINE_B[0] - LINE_A[0]) + side * SIDE[0],
            LINE_A[1] + u * (LINE_B[1] - LINE_A[1]) + side * SIDE[1])


def spike(t, x, z, s, flip=1, glint=True):
    """One upright ice plane: pops up (overshoot 15%), settles, holds, flashes white and breaks at SHATTER."""
    hold = SHATTER - t
    out = [layer('axis', 'ice-spikes', [{'t': 0, 'sx': flip * s * 0.5, 'sy': s * 0.05, 'a': 0.9},
                                        {'t': 0.08, 'sx': flip * s, 'sy': s * 1.15, 'a': 1, 'ease': 'out'},
                                        {'t': 0.14, 'sy': s * 0.97}, {'t': 0.2, 'sy': s},
                                        {'t': hold - 0.04, 'sx': flip * s, 'sy': s, 'a': 1},
                                        {'t': hold, 'sx': flip * s * 1.1, 'sy': s * 1.05, 'a': 0}],
                 blend='normal', x=x, z=z, delay=t, order=5)]
    if glint:
        out.append(layer('axis', 'ice-spikes', [{'t': 0, 'sx': flip * s * 0.5, 'sy': s * 0.05, 'a': 0, 'tint': ICE},
                                                {'t': 0.08, 'sx': flip * s, 'sy': s * 1.15, 'a': 0.9, 'ease': 'out'},
                                                {'t': 0.25, 'sy': s, 'a': 0.25}, {'t': hold - 0.14, 'a': 0.25},
                                                {'t': hold - 0.04, 'a': 0.9, 'tint': '#ffffff'}, {'t': hold, 'a': 0}],
                         x=x, z=z, delay=t, order=6))
    return out


ice = []
CLUSTERS = [(0.1, 0.0, 0.55, 0.3), (0.16, 0.16, 0.65, -0.3), (0.22, 0.31, 0.75, 0.25), (0.28, 0.47, 0.85, -0.25),
            (0.34, 0.63, 0.95, 0.2), (0.4, 0.8, 1.05, -0.15), (0.52, 1.0, 1.6, 0.0)]   # (time, u along line, size, side)
for i, (t, u, s, side) in enumerate(CLUSTERS):
    x, z = on_line(u, side)
    ice += spike(t, x, z, s)
    # two smaller spikes beside it (one mirrored), a beat later, so the cluster has depth
    for j, (dx, k, dt) in enumerate(((0.45, 0.6, 0.03), (-0.4, 0.5, 0.05))):
        sx_, sz_ = on_line(u + (0.03 if j else -0.03), side + dx * (0.6 + s * 0.4))
        ice += spike(t + dt, sx_, sz_, s * k, flip=-1 if j else 1, glint=False)
    # chips thrown up as it breaks out of the floor, and the shatter
    ice.append(layer('particles', 'shard', x=x, y=0.1, z=z, delay=t, order=8, emitter={
        'count': 8, 'emit': 0.08, 'life': 0.45, 'life_var': 0.12, 'shape': 'disc', 'area': [0.15, 0.05, 0.15],
        'dir': [0, 1, 0], 'spread': 55, 'speed': 1.6 + 1.3 * s, 'speed_var': 0.5, 'gravity': [0, -7, 0], 'bounce': 0.3,
        'size': [0.1, 0.03], 'size_var': 0.03, 'spin': [0, 0], 'spin_var': 180, 'color': ['#ffffff', 1, '#6fc8ff', 0]}))
    ice.append(layer('particles', 'shard', x=x, y=0.55 * s, z=z, delay=SHATTER - 0.04, order=8, emitter={
        'count': round(10 + 10 * s), 'emit': 0.08, 'life': 0.9, 'life_var': 0.25, 'shape': 'box',
        'area': [0.25 * s, 0.45 * s, 0.25 * s], 'dir': [0, 1, 0], 'spread': 100, 'speed': 1.5 + 2.2 * s, 'speed_var': 0.7,
        'gravity': [0, -7, 0], 'bounce': 0.3, 'size': [0.16, 0.05], 'size_var': 0.05, 'spin': [0, 0], 'spin_var': 180,
        'color': ['#ffffff', 1, ICE_DEEP, 0]}))
# frost on the floor along the line
for t, u, s in ((0.05, 0.0, 0.42), (0.17, 0.31, 0.57), (0.29, 0.63, 0.72), (0.45, 0.98, 0.9)):
    x, z = on_line(u)
    ice.append(layer('ground', 'frost', [{'t': 0, 's': s * 0.27, 'a': 0}, {'t': 0.25, 's': s, 'a': 0.85, 'ease': 'out'},
                                         {'t': 1.1, 's': s * 1.07, 'a': 0.7}, {'t': 1.75, 's': s * 1.1, 'a': 0}],
                     x=x, z=z, delay=t, order=1, r=40 * u))
xe, ze = on_line(1.0)
xm, zm = on_line(0.5)
ice += [
    # the last, biggest cluster: a flash and a ring on the ground
    layer('billboard', 'glow', [{'t': 0, 's': 0.5, 'a': 0, 'tint': '#e6faff'}, {'t': 0.05, 's': 2.4, 'a': 0.5, 'ease': 'out'},
                                {'t': 0.35, 's': 3.4, 'a': 0, 'tint': '#5ab4ff'}], x=xe, y=1.3, z=ze, delay=0.52, order=9),
    layer('ground', 'ring', [{'t': 0, 's': 0.2, 'a': 1, 'tint': '#ffffff'}, {'t': 0.45, 's': 1.5, 'a': 0, 'tint': ICE_DEEP, 'ease': 'out'}],
          x=xe, z=ze, delay=0.52, order=2),
    # the shatter: a cold flash over the line, snowflakes burst out
    layer('billboard', 'glow', [{'t': 0, 's': 1, 'a': 0, 'tint': '#ffffff'}, {'t': 0.05, 's': 4.2, 'a': 0.2, 'ease': 'out'},
                                {'t': 0.35, 's': 6.5, 'a': 0, 'tint': '#7cc8ff'}], x=xm, y=1.0, z=zm, delay=SHATTER - 0.04, order=9),
    layer('particles', 'snowflake', x=xm, y=0.8, z=zm, delay=SHATTER - 0.04, order=9, emitter={
        'count': 44, 'emit': 0.08, 'life': 1.6, 'life_var': 0.45, 'shape': 'disc', 'area': [2.4, 0.5, 2.4],
        'dir': [0, 1, 0], 'spread': 90, 'speed': 1.2, 'speed_var': 0.45, 'gravity': [0, -0.6, 0],
        'size': [0.22, 0.1], 'size_var': 0.06, 'spin': [0, 180], 'spin_var': 90, 'color': ['#ffffff', 1, '#9adfff', 0]}),
    # snow falling over the whole area from the start
    layer('particles', 'snowflake', x=0, y=3.2, z=0, order=9, emitter={
        'count': 30, 'emit': -1, 'life': 2.4, 'life_var': 0.5, 'shape': 'box', 'area': [3.6, 0.2, 2.2],
        'dir': [0, -1, 0], 'spread': 15, 'speed': 0.8, 'speed_var': 0.25,
        'size': [0.16, 0.08], 'size_var': 0.05, 'spin': [0, 120], 'spin_var': 90, 'color': ['#ffffff', 0.9, '#bfe8ff', 0]}),
    # a cold light that runs along the line with the eruption front, then the shatter's flash
    light([{'t': 0, 'i': 0, 'x': LINE_A[0], 'z': LINE_A[1], 'tint': '#9fdcff'},
           {'t': 0.1, 'i': 14}, {'t': 0.52, 'i': 22, 'x': xe, 'z': ze}, {'t': 0.6, 'i': 34, 'tint': '#d8f4ff'},
           {'t': 0.9, 'i': 16, 'tint': '#9fdcff'}, {'t': SHATTER - 0.06, 'i': 14}, {'t': 1.6, 'i': 0}], y=0.9, distance=7),
    light([{'t': 0, 'i': 0, 'tint': '#e6faff'}, {'t': 0.05, 'i': 32, 'ease': 'out'}, {'t': 0.5, 'i': 8, 'tint': '#5ab4ff'},
           {'t': 1.0, 'i': 0}], x=xm, y=1.4, z=zm, distance=10, delay=SHATTER - 0.04),
]
EFFECTS['ice_chain'] = {
    'about': 'Seven clusters of ice spikes erupt one after another along a line on the floor, each bigger than the '
             'last (each cluster is three upright planes that turn to face the camera); frost spreads on the floor, '
             'a cold light runs along the line; all of them flash white and shatter together, shards bounce, '
             'snowflakes burst out, snow falls the whole time. 2 shakes.',
    'duration': 2.4, 'px': PX,
    'camera': {'target': [0, 0.9, 0], 'dist': 8.6, 'azim': 18, 'elev': 22, 'fov': 42},
    'shake': [{'at': 0.52, 'duration': 0.3, 'times': 4, 'x': 0.035, 'y': 0.05},
              {'at': SHATTER - 0.04, 'duration': 0.4, 'times': 5, 'x': 0.06, 'y': 0.05}],
    'layers': ice,
}

# ---------- Toon Explosion ----------
# A cartoon blast built from five ingredients, all new AI stills with ink outlines: an impact starburst, a cluster of
# smoke poofs, a shockwave ring on the ground, comic sparks and stars, and a scorch decal. Toon timing: the starburst
# pops with an overshoot, the poofs boing up and later shrink away to nothing instead of fading; sparks turn along
# their flight (particles `align`), stars spin and bounce on the floor; the scorch's glowing cracks cool down.
POOFS = [  # (x, y, z, size, delay) of the smoke cluster around the blast, a rough dome
    (0.0, 1.05, 0.0, 1.0, 0.03), (-0.75, 0.75, 0.25, 0.8, 0.05), (0.8, 0.7, 0.1, 0.85, 0.06),
    (-0.35, 1.6, -0.2, 0.75, 0.08), (0.45, 1.55, -0.15, 0.7, 0.09), (0.1, 0.55, 0.65, 0.75, 0.07),
    (-0.2, 0.6, -0.7, 0.8, 0.1), (1.05, 1.25, -0.4, 0.55, 0.12), (-1.1, 1.3, -0.25, 0.55, 0.13),
]
toon = []
for i, (x, y, z, k, d) in enumerate(POOFS):
    gone = 0.95 + 0.065 * i
    toon.append(layer('billboard', 'toon-poof', [
        {'t': 0, 's': 0.05, 'r': 0, 'a': 1, 'tint': '#ff8a2a'},
        {'t': 0.13, 's': 1.12 * k, 'r': 6 if i % 2 else -6, 'y': 0.12, 'ease': 'out', 'tint': '#ffa448'},
        {'t': 0.22, 's': 0.96 * k, 'ease': 'out2'}, {'t': 0.32, 's': k, 'tint': '#ffc27a'},
        {'t': 0.6, 's': 1.03 * k, 'y': 0.3, 'r': 9 if i % 2 else -9, 'tint': '#ffe2bc'},
        {'t': gone - 0.2, 's': 1.06 * k, 'y': 0.5, 'r': 12 if i % 2 else -12, 'tint': '#e6dcd2'},
        {'t': gone, 's': 0.0, 'y': 0.6, 'ease': 'in', 'tint': '#c4bab0'}],
        blend='normal', x=x, y=y, z=z, delay=d, depth=False, order=4))
toon += [
    # the starburst pops in front of the cloud, a bigger orange one behind it
    layer('billboard', 'toon-starburst', [{'t': 0, 's': 0.3, 'r': 18, 'a': 1, 'tint': '#ffb347'},
                                          {'t': 0.07, 's': 1.55, 'r': 24, 'ease': 'out'},
                                          {'t': 0.3, 's': 1.35, 'r': 30, 'a': 1}, {'t': 0.4, 's': 0.0, 'r': 36, 'ease': 'in'}],
          blend='normal', y=1.0, depth=False, order=3),
    layer('billboard', 'toon-starburst', [{'t': 0, 's': 0.2, 'r': 0, 'a': 1}, {'t': 0.06, 's': 1.15, 'r': -4, 'ease': 'out'},
                                          {'t': 0.12, 's': 0.95}, {'t': 0.2, 's': 1.0, 'r': -8},
                                          {'t': 0.36, 's': 0.92, 'r': -12}, {'t': 0.46, 's': 0.0, 'r': -16, 'ease': 'in'}],
          blend='normal', y=1.0, z=0.3, depth=False, order=7),
    layer('billboard', 'glow', [{'t': 0, 's': 0.5, 'a': 0, 'tint': '#fffbe0'}, {'t': 0.04, 's': 3.2, 'a': 0.5, 'ease': 'out'},
                                {'t': 0.3, 's': 4, 'a': 0.25, 'tint': '#ff9a2a'}, {'t': 0.8, 's': 4.2, 'a': 0}], y=1.0, order=2),
    # on the ground: the scorch (its cracks glow, then cool) and two shockwave rings
    layer('ground', 'toon-scorch', [{'t': 0, 's': 0.3, 'a': 0}, {'t': 0.15, 's': 1.0, 'a': 1, 'ease': 'out'},
                                    {'t': 1.7, 's': 1.02, 'a': 1}, {'t': 2.3, 'a': 0}], blend='normal', delay=0.04, order=0),
    layer('ground', 'toon-scorch', [{'t': 0, 's': 0.3, 'a': 0, 'tint': '#ffb050'}, {'t': 0.15, 's': 1.0, 'a': 0.7, 'ease': 'out'},
                                    {'t': 0.6, 'a': 0.45, 'tint': '#ff6a1a'}, {'t': 1.6, 'a': 0, 'tint': '#a02a00'}],
          delay=0.04, order=1),
    layer('ground', 'toon-ring', [{'t': 0, 's': 0.25, 'r': 0, 'a': 1}, {'t': 0.5, 's': 2.1, 'r': 70, 'a': 0, 'ease': 'out'}],
          delay=0.02, order=2),
    layer('ground', 'toon-ring', [{'t': 0, 's': 0.2, 'r': 30, 'a': 0.8}, {'t': 0.4, 's': 1.2, 'r': 110, 'a': 0, 'ease': 'out'}],
          delay=0.12, order=2),
    # small poofs thrown out, shrinking away; sparks along their flight; stars that spin and bounce; dark debris
    layer('particles', 'toon-poof', blend='normal', y=0.9, delay=0.08, order=5, emitter={
        'count': 9, 'emit': 0.06, 'life': 0.85, 'life_var': 0.2, 'shape': 'disc', 'area': [0.4, 0.2, 0.4],
        'dir': [0, 1, 0], 'spread': 80, 'speed': 4.2, 'speed_var': 0.9, 'gravity': [0, -3, 0],
        'size': [0.55, 0.0], 'size_var': 0.12, 'spin': [0, 40], 'spin_var': 30, 'keep_aspect': True,
        'color': ['#ff9a3a', 1, '#e8ddd2', 1]}),
    layer('particles', 'toon-spark', blend='normal', y=1.0, delay=0.02, order=8, emitter={
        'count': 28, 'emit': 0.08, 'life': 0.55, 'life_var': 0.15, 'shape': 'disc', 'area': [0.4, 0.3, 0.4],
        'dir': [0, 1, 0], 'spread': 88, 'speed': 7, 'speed_var': 2, 'gravity': [0, -9, 0], 'align': True,
        'size': [1.1, 0.4], 'size_var': 0.15, 'keep_aspect': True, 'color': ['#fffbe0', 1, '#ff7a1a', 0]}),
    layer('particles', 'toon-star', blend='normal', y=1.0, delay=0.05, order=8, emitter={
        'count': 9, 'emit': 0.06, 'life': 1.2, 'life_var': 0.3, 'shape': 'disc', 'area': [0.3, 0.2, 0.3],
        'dir': [0, 1, 0], 'spread': 65, 'speed': 4.4, 'speed_var': 1.2, 'gravity': [0, -8, 0], 'bounce': 0.45,
        'size': [0.55, 0.32], 'size_var': 0.1, 'spin': [0, 540], 'spin_var': 180, 'keep_aspect': True,
        'color': ['#ffffff', 1, '#ffffff', 0.3]}),
    layer('particles', 'shard', blend='normal', y=0.4, delay=0.03, order=8, emitter={
        'count': 16, 'emit': 0.06, 'life': 0.9, 'life_var': 0.25, 'shape': 'disc', 'area': [0.3, 0.1, 0.3],
        'dir': [0, 1, 0], 'spread': 75, 'speed': 4, 'speed_var': 1.3, 'gravity': [0, -10, 0], 'bounce': 0.35,
        'size': [0.13, 0.08], 'size_var': 0.04, 'spin': [0, 0], 'spin_var': 180, 'color': ['#5a3a22', 1, '#2a1a10', 0.8]}),
    light([{'t': 0, 'i': 0, 'tint': '#fff0c0'}, {'t': 0.04, 'i': 80, 'ease': 'out'}, {'t': 0.3, 'i': 35, 'tint': '#ff9a3a'},
           {'t': 0.9, 'i': 14}, {'t': 1.8, 'i': 0, 'tint': '#ff6a1a'}], y=1.3, z=0.6, distance=10),
]
EFFECTS['toon_explosion'] = {
    'about': 'A cartoon blast from five new AI stills with ink outlines: the impact starburst pops, smoke poofs boing '
             'up into a dome and later shrink away, a shockwave ring spreads on the ground, sparks fly along their '
             'path, stars spin and bounce on the floor, dark debris, and a scorch decal whose cracks glow then cool.',
    'duration': 2.4, 'px': PX,
    'camera': {'target': [0, 0.95, 0], 'dist': 7.2, 'azim': 15, 'elev': 18, 'fov': 42},
    'shake': [{'at': 0.0, 'duration': 0.35, 'times': 4, 'x': 0.05, 'y': 0.07}],
    'layers': toon,
}

(HERE / 'textures').mkdir(exist_ok=True)
for name, (file, size, alpha) in OWN_TEXTURES.items():
    img = Image.open(HERE / 'images' / file)
    (source_alpha if alpha == 'source' else to_color_alpha)(img, size).save(HERE / 'textures' / f'{name}.png')
spec = {'floor': {'file': 'images/floor-top.png', 'size': 12, 'repeat': 3},
        'textures': {name: f'textures/{name}.png' for name in OWN_TEXTURES}, 'effects': EFFECTS}
(HERE / 'effects3d.json').write_text(json.dumps(spec, indent=1))
print(len(EFFECTS), 'effects:', ', '.join(f'{k} ({len(v["layers"])} layers)' for k, v in EFFECTS.items()))
