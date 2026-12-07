"""Build the fan, straight volleys and falling slate for Heavenly Sword Fan."""

import math
import random

from PIL import Image, ImageDraw

GOLD = '#ffcd79'
WHITE = '#fff8db'


def slate(size):
    """A small faceted stone with one edge lit by the impact."""
    image = Image.new('RGBA', (size, size))
    draw = ImageDraw.Draw(image)
    a, b, c, d, e, f, g = [(int(x*size), int(y*size)) for x, y in
        [(.06,.51), (.26,.21), (.68,.23), (.94,.49), (.54,.81), (.22,.71), (.47,.47)]]
    for face, color in [([a,b,g,f], '#504e54'), ([b,c,g], '#a3947a'),
                        ([g,c,d], '#766c61'), ([f,g,d,e], '#242532')]:
        draw.polygon(face, fill=color)
    draw.line([b,c,d], fill='#ffdb96', width=max(1, size//24))
    return image


def key(frame, pos, **values):
    x, y = pos
    return dict(t=round(frame/60, 6), x=x-480, y=300-y, **values)


def between(a, b, fraction):
    return tuple(x+(y-x)*fraction for x,y in zip(a,b))


def angle(a, b):
    return math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))-90


def glow(z, keys):
    return dict(image='glow', blend='add', z=z, keys=keys)


def spirit(start, target, length, born, release, hit, hold, major=False):
    # Measure the visible tip from the pivot in the built transparent texture.
    texture, size, pivot, tip = (('heavenly_sword',600,.745, .710) if major
                                 else ('celestial_sword',320,.719, .685))
    distance = math.dist(start, target)
    heading = angle(start, target)
    rest = angle(start, (438,420))
    locked = release-hold
    z = 62 if major else (37 if length>85 else 26)
    end_length = 508 if major else length*.94
    end = between(target, start, tip*end_length/distance)
    if tip*end_length >= distance:
        raise ValueError('The sprite must have room to advance before contact')

    def pose(frame, pos, height, rotation, opacity=1, **extra):
        scale = height/size
        return key(frame, pos, sx=scale*(1.09 if major else .90), sy=scale,
                   r=rotation, a=opacity, **extra)

    # All ranks start turning together. Each settles exactly six frames before launch.
    keys = [pose(born,start,1,rest,0), pose(born+8,start,length,rest,ease='out2'),
            pose(36,start,length,rest), pose(locked,start,length,heading,ease='out2'),
            pose(release,start,length,heading),
            pose(hit,end,end_length,heading,ease='in')]
    if major:
        keys.append(pose(88,end,end_length,heading))
        keys.append(pose(99,between(end,target,.65),end_length*.35,heading,.78))
    keys.append(pose(104 if major else hit+3,target,0,heading,0))
    yield dict(image=texture, pivot=[.5,pivot], z=z, keys=keys,
               trail=dict(start=release/60, seconds=.23, width=7 if major else 2,
                          color=GOLD if major or born%2 else '#bbd9ff'))

    # These highlights inherit the same transforms, including the stationary turn.
    yield glow(z-1, [dict(k, sx=k['sy']*size/128*.23, sy=k['sy']*size/128*1.55,
                          tint=GOLD if major else '#b6ceff', a=k['a']*(.36 if major else .32))
                     for k in keys])
    if major or length>85:
        yield glow(z+1, [dict(k,sx=k['sy']*size/128*.28,sy=k['sy']*size/128*.28,
                              tint=GOLD,a=k['a']*(.22 if major else .53)) for k in keys])

    # A narrow line catches the impact light along the same ray as the sprite.
    if not major:
        strength = .47 if length>85 else (.27 if born%2 else .11)
        yield dict(ray=[start[0]-target[0],target[1]-start[1]],
                   x=target[0]-480,y=300-target[1],blend='add',z=18,keys=[
                       dict(t=1.25,tint=GOLD if born%3 else WHITE,a=0),
                       dict(t=1.34,a=strength),dict(t=1.49,a=strength*.57),dict(t=1.72,a=0)])


def crown(center, radii, bounds):
    cx, cy = center
    rx, ry = radii
    for offset, strength in [(0,.88),(9,.52)]:
        yield dict(ellipse=[rx+offset,ry+offset],arc=bounds,z=12,blend='add',keys=[
            key(2,center,tint=GOLD,a=0),key(20,center,a=strength),
            key(80,center,a=strength*.87),key(103,center,a=0)])
    for index in range(11):
        theta = bounds[0]+(bounds[1]-bounds[0])*index/10
        p = (cx+rx*math.cos(theta),cy+ry*math.sin(theta))
        for width,height,rotation in [(.17,.17,0),(.055,.52,0),(.036,.38,90)]:
            yield glow(16,[key(5+index,p,tint=GOLD,r=rotation,sx=width,sy=height,a=0),
                           key(25,p,a=.92),key(81,p,a=.91),key(102,p,a=0)])
        yield dict(image='shard',blend='add',z=17,keys=[
            key(5+index,p,tint=WHITE,sx=.42,sy=.48,r=math.degrees(theta)+90,a=0),
            key(25,p,a=1),key(82,p,a=.96),key(100,p,a=0)])


def debris(target, rng):
    x, y = target
    for i in range(18):
        sign = (-1,1)[i%2]
        drift = sign*rng.uniform(112,208)
        depth = rng.uniform(-21,28)
        height = rng.uniform(22,89)
        size = rng.uniform(.08,.28)
        spin = rng.uniform(-210,210)
        born = 80+i%2
        duration = rng.randint(21,34)
        stones, shadows = [], []
        for step in range(13):
            t = step/12
            frame = born+round(duration*t)
            opacity = min(1,step,(12-step)/3)
            travel = 1-(1-t)**(1.45+.45*(i%5))
            ground = (x+drift*travel,y+depth*travel)
            lift = 4*height*travel*(1-travel)
            stones.append(key(frame,(ground[0],ground[1]-lift),sx=size*sign,sy=size,
                              r=spin*t+i*19,a=opacity))
            shadows.append(key(frame,ground,tint='#090d19',sx=size,sy=size*.23,a=.7*opacity))
        yield dict(image='fan_slate',z=76,keys=stones)
        yield dict(image='glow',z=6,keys=shadows)


def fan_layers(config):
    rng = random.Random(44)
    target, center, radii = config['target'], config['center'], config['radii']
    bounds = [math.radians(v) for v in config['arc']]
    hold = config['holdFrames']
    yield from crown(center,radii,bounds)

    def rim(u):
        t = bounds[0]+u*(bounds[1]-bounds[0])
        return center[0]+radii[0]*math.cos(t), center[1]+radii[1]*math.sin(t)

    for rank, (count,inset,length,release) in enumerate(config['ranks']):
        for i in range(count):
            u = (i+.45+.15*rank)/count
            # Leave a clear channel around the central apparition.
            outer = rim(u)
            start = between(outer,(514,418),inset+rng.uniform(-.019,.019))
            if abs(angle(start,target)-angle(config['lead'],target)) < (6 if rank==1 else 3):
                continue
            born = 2+rank*3+round(abs(u-.5)*11)
            hit = 75+i%4 if rank==0 and i%5==0 else 91+(i*7+rank*3)%12
            if rank==1:
                hit = 103+i%4
            yield from spirit(start,target,length*rng.uniform(.82,1.14),
                              born,release,hit,hold)
    yield from spirit(config['lead'],target,164,4,63,80,hold,major=True)
    yield from debris(target,rng)
