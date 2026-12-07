"""Check the expanded animation after running build.py."""

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'heavenly_sword_fan'


def frame(key):
    return round(key['t'] * 60)


def check_spirit(layer, target):
    keys = layer['keys']
    release = round(layer['trail']['start'] * 60)
    index = next(i for i,k in enumerate(keys) if frame(k) == release)
    start, lock, launch, contact = keys[0], keys[index-1], keys[index], keys[index+1]
    assert 5 <= release-frame(lock) <= 7
    assert all(lock[field] == launch[field] for field in ('x','y','r','sx','sy'))
    assert all((k['x'],k['y']) == (start['x'],start['y']) for k in keys[:index+1])
    assert contact['ease'] == 'in' and frame(contact) > release

    # Local coordinates use upward y. Rotation is clockwise from the downward axis.
    theta = math.radians(launch['r'])
    dx, dy = -math.sin(theta), -math.cos(theta)
    previous = math.inf
    for k in keys[index-1:]:
        assert k['r'] == launch['r']
        x, y = target[0]-k['x'], target[1]-k['y']
        assert abs(dx*y-dy*x) < 1e-6, 'A position key left the locked axis'
        distance = dx*x+dy*y
        assert -1e-6 <= distance <= previous+1e-6
        previous = distance

    # Both position coordinates share the same interpolation, so all intermediate
    # samples and the trail segments joining them lie on the same line.
    length = 600*.710 if layer['image']=='heavenly_sword' else 320*.685
    tip = (contact['x']+dx*length*contact['sy'],contact['y']+dy*length*contact['sy'])
    assert math.dist(tip,target) < .01
    return release, frame(contact)


def main():
    source = json.loads((ROOT/'effects.json').read_text())['effects'][NAME]
    effect = json.loads((ROOT/'build/effects.json').read_text())['effects'][NAME]
    x,y = source['swordFan']['target']
    target = (x-480,300-y)
    spirits = [l for l in effect['layers'] if 'trail' in l]
    rays = [l for l in effect['layers'] if 'ray' in l]
    assert len(spirits) == len(rays)+1 and len(spirits)>1
    timings = [check_spirit(l,target) for l in spirits]
    assert len(set(t[0] for t in timings))>1
    assert max(t[0]-source['swordFan']['holdFrames'] for t in timings) <= min(t[0] for t in timings)
    for ray,layer in zip(rays,[s for s in spirits if s['image']=='celestial_sword']):
        assert (ray['x'],ray['y']) == target
        start = layer['keys'][0]
        assert math.dist(ray['ray'],(start['x']-target[0],start['y']-target[1])) < 1e-6
    lead = next(l for l in spirits if l['image']=='heavenly_sword')
    assert check_spirit(lead,target)[1] == round(effect['shake'][0]['at']*60)
    print(f'Checked the turn, hold, straight flight and common contact point for {len(spirits)} spirits.')


if __name__ == '__main__':
    main()
