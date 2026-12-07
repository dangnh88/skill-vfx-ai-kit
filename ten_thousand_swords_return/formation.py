"""Expand the three projected orbits into independently keyed spirit swords."""

import math
import random

GOLD = '#ffcc79'
ICE = '#a9caff'
PIVOT = [.5, .719]  # Center of the gold ornament in the trimmed texture.


def key(frame, x, y, **values):
    """Author in canvas coordinates and convert to the kit's upward y axis."""
    return dict(t=round(frame / 60, 5), x=round(x - 480, 2), y=round(300 - y, 2),
                **{k: round(v, 4) if isinstance(v, float) else v for k, v in values.items()})


def point(origin, angle, distance):
    return origin[0] + math.cos(angle) * distance, origin[1] + math.sin(angle) * distance


def curve(points, u):
    """Return a cubic position and its tangent so each sprite follows the bend."""
    a, b, c, d = points
    v = 1 - u
    pos = [v**3*w + 3*v*v*u*x + 3*v*u*u*y + u**3*z for w,x,y,z in zip(a,b,c,d)]
    dx, dy = [v*v*(x-w) + 2*v*u*(y-x) + u*u*(z-y) for w,x,y,z in zip(a,b,c,d)]
    return pos, math.degrees(math.atan2(dy, dx)) - 90


def flight(start, target, length, final_length, entry, arrival, launch, hit, depth, leader):
    # Stop the ornament short of the target so the luminous tip touches the floor.
    end = point(target, arrival, -.728 * final_length)
    tip = point(start, entry, .728 * length)
    reach = target[0] - tip[0]
    # Gather the distant ranks into a curved fan. The tip drives the path so
    # increasing the sprite size cannot push it past the landing point.
    lane = (math.degrees(arrival)-42)/28
    near = max(0, min(1, (430-reach)/200))
    rise = tip[1] + .30*(target[1]-tip[1])
    bend = (tip[0]+reach*.42, (223-66*lane)*(1-near)+rise*near if not leader else 229)
    heading = math.radians((12-12*lane)*(1-near)+39*near if not leader else 19)
    first = (tip, point(tip,entry,.21*reach), point(bend,heading,-.16*reach), bend)
    last = (bend, point(bend,heading,.20*reach), point(target,arrival,-.26*reach), target)
    keys = []
    for frame in range(launch, hit + 1):
        t = (frame - launch) / (hit - launch)
        u = .47*t + .53*t*t
        pos, rotation = curve(first,u/.44) if u<.44 else curve(last,(u-.44)/.56)
        height = length + (final_length - length) * (1 - (1-u)**2)
        if not leader:
            height += (10 + 18*depth) * math.sin(math.pi*u)
        scale = height / 320
        pos = point(pos, math.radians(rotation+90), -.728*height)
        keys.append(key(frame, *pos, sx=scale*(1.06 if leader else .96), sy=scale,
                        r=rotation, a=1))
    # The lead spirit remains legible while the following ranks arrive.
    if leader:
        keys.append(dict(keys[-1], t=1.10))
        keys.append(key(74, *point(end, arrival, 34), sx=.39, sy=.42, a=.84))
        keys.append(key(78, *target, sx=.04, sy=.04, a=0))
    else:
        keys.append(key(hit+2, *target, sx=.006, sy=.006, a=0))
    return keys


def spirit(start, rest, length, born, tilt, launch, hit, target, entry, arrival,
           depth, color, leader=False):
    final_length = 182 if leader else 23 + 44*depth
    moving = flight(start, target, length, final_length, entry, arrival, launch, hit, depth, leader)
    size = length / 320
    width = size * (1.06 if leader else .96)
    angle = moving[0]['r']
    # Open vertically, turn in a ripple, then hold the aim before releasing.
    keys = [key(born, *rest, sx=.006, sy=.006, r=0, a=0),
            key(born+5, *rest, sx=width, sy=size, a=1, ease='out2'),
            key(21, *rest), key(tilt, *start, r=0),
            key(tilt+6, *start, r=angle-3, ease='out2'),
            key(tilt+8, *start, r=angle)] + moving
    z = 55 if leader else 20 + round(20*depth)
    yield dict(image='celestial_sword', z=z, pivot=PIVOT, keys=keys,
               trail=dict(start=launch/60, seconds=.155 if leader else .108,
                          width=8 if leader else round(1.2+2*depth, 2), color=color))
    if leader:
        # Carry a cool halo along the same path to separate the lead from the volley.
        yield dict(image='glow', blend='add', z=z-1, keys=[
            dict(k, tint='#91baff', sx=k.get('sy',size)*1.2,
                 sy=k.get('sy',size)*3.4, a=k.get('a',1)*.42)
            for k in keys])
    # A small glint makes the distant rank visible at gameplay scale.
    yield dict(image='glow', blend='add', z=z+1, keys=[
        key(born, *rest, tint=GOLD, s=0, a=0),
        key(born+4, *rest, s=.25, a=.96),
        key(21, *rest, s=.11, a=.55),
        key(tilt, *start, s=.13, a=.54),
        key(tilt+6, *start, s=.18, a=.94),
        key(launch, *start, s=.11, a=0)])


def formation_layers(config):
    rng = random.Random(19)
    target = config['target']
    roll = math.radians(config['roll'])
    for tier, orbit in enumerate(config['orbits']):
        cx, cy, rx, ry, count, height = orbit
        born = 1 + tier*4
        for offset, alpha in [(1, .64), (1.049, .22)]:
            yield dict(ellipse=[rx*offset,ry*offset], blend='add', z=12, x=cx-480, y=300-cy,
                       keys=[dict(t=born/60, s=.49, a=0, tint=GOLD, r=config['roll']),
                             dict(t=(born+7)/60, s=.94, a=alpha, ease='out2'),
                             dict(t=.35, s=.94), dict(t=.48, s=1),
                             dict(t=.88+tier*.06, a=alpha*.92),
                             dict(t=1.21+tier*.06, s=1.045, a=0)])
        for index in range(count):
            theta = math.tau*(index+.32*tier)/count
            x, y = rx*math.cos(theta), ry*math.sin(theta)
            dx = x*math.cos(roll) - y*math.sin(roll)
            dy = x*math.sin(roll) + y*math.cos(roll)
            start = (cx+dx, cy+dy)
            rest = (cx+.94*dx, cy+.94*dy)
            depth = .5+.5*math.sin(theta)
            length = height*(.7+.43*depth)
            phase = (index*7 % count)/count
            tilt = 23 + tier + round(3*phase)
            launch = 42 + tier*4 + round((13+tier)*phase)
            hit = 61 + tier*3 + round(11*phase**.8)
            lane = .72*math.sin(theta) + .28*math.cos(theta*3+tier)
            entry = math.radians(7 + 18*lane - .09*dy)
            arrival = math.radians(42 - 26*lane + rng.uniform(-5,5))
            landing = (target[0]+rng.uniform(-13,13), target[1]+rng.uniform(-4,4))
            yield from spirit(start, rest, length, born+index%4, tilt, launch, hit,
                              landing, entry, arrival, depth, GOLD if index%3 else ICE)
    yield from spirit((319,158), (319,158), 101, 3, 22, 39, 57, target,
                      math.radians(8), math.radians(39), 1, ICE, True)
