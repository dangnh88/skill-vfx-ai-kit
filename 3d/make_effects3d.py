#!/usr/bin/env python3
"""Write effects3d.json: the 3D versions of the kit's effects, for player3d.html.

The textures are the 2D kit's (run ../build.py first): the same AI stills, placed in 3D. A 2D layer that was squashed
flat (fixed sy 0.3-0.5, a sigil or a ring "on the floor") becomes a `ground` plane at full aspect; a tall glow
becomes an `axis` plane that turns to face the camera; a burst or a fireball stays a camera-facing `billboard`.
Units: metres, y up; PX converts the 2D kit's pixels to metres.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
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

spec = {'floor': {'file': 'images/floor-top.png', 'size': 12, 'repeat': 3}, 'effects': EFFECTS}
(HERE / 'effects3d.json').write_text(json.dumps(spec, indent=1))
print(len(EFFECTS), 'effects:', ', '.join(f'{k} ({len(v["layers"])} layers)' for k, v in EFFECTS.items()))
