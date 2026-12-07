#!/usr/bin/env python3
"""Turn raw AI images into game-ready textures, and effects.json into build/effects.json for player.html.

    python3 build.py [images_dir]          # default: images/   (needs Pillow: pip install pillow)

What it does, per texture in effects.json:
  file     black-background PNG -> trimmed, resized so the longest side is `size`, converted to color + alpha
           (alpha = brightest channel, color = color / alpha). Looks identical to additive on black, keeps its
           color on bright ground instead of burning out to white.
  alpha    "source" on a file texture preserves the original PNG opacity, including dark opaque colors.
  grid     cuts one cell of a 4x2 sheet and moves the cell's brightness centroid to the frame center, so flipbook
           frames don't jitter. `vertical: true` (lightning) only centers horizontally and keeps both ends.
  draw     simple shapes drawn by code: ring, glow, dot, shard, smoke (white, tinted by keys at runtime).
  background  "background": {"file"}: the floor image, cover-cropped to 1000x580 -> build/background.jpg.
  measure  "head": finds where the meteor's rock is (the far end of the bright streak) and which way the tail points.
           Layers with "aim_from_tail" get that pivot and start `aim_from_tail` px back along the tail.
Missing images stop the build (an effect renderer silently draws nothing when an image is missing).
"""
import json
import math
import random
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

KIT = Path(__file__).resolve().parent
OUT = KIT / 'build'


# ---------- raw image -> texture ----------

def to_color_alpha(img, size, threshold=10):
    """Black-background art: trim to content, 3% margin, longest side = size, then color + alpha."""
    img = img.convert('RGB')
    box = img.convert('L').point(lambda v: 255 if v > threshold else 0).getbbox()
    if not box:
        raise SystemExit('image is empty (all black)')
    img = img.crop(box)
    pad = int(max(img.size) * 0.03)
    framed = Image.new('RGB', (img.width + 2 * pad, img.height + 2 * pad))
    framed.paste(img, (pad, pad))
    k = size / max(framed.size)
    framed = framed.resize((max(1, round(framed.width * k)), max(1, round(framed.height * k))), Image.LANCZOS)
    framed = framed.point(lambda v: 0 if v < 6 else v)
    out = Image.new('RGBA', framed.size)
    src, dst = framed.load(), out.load()
    for y in range(framed.height):
        for x in range(framed.width):
            r, g, b = src[x, y]
            a = max(r, g, b)
            dst[x, y] = (0, 0, 0, 0) if a == 0 else (min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a)
    return out


def source_alpha(img, size):
    """Keep painted opacity and use the same trim margin as black-background art."""
    img = img.convert('RGBA')
    if img.getchannel('A').getextrema()[0] == 255:
        raise SystemExit('source alpha requires a PNG with transparency')
    box = img.getchannel('A').point(lambda v: 255 if v > 10 else 0).getbbox()
    if not box:
        raise SystemExit('image is fully transparent')
    img = img.crop(box)
    pad = int(max(img.size) * 0.03)
    framed = Image.new('RGBA', (img.width + 2 * pad, img.height + 2 * pad))
    framed.paste(img, (pad, pad))
    scale = size / max(framed.size)
    return framed.resize(tuple(max(1, round(d * scale)) for d in framed.size), Image.LANCZOS)


def grid_cell(sheet, index, cols=4, rows=2, vertical=False):
    """One frame of a 4x2 sheet, re-centered on its brightness centroid (AI grid cells are not pixel-exact)."""
    img = sheet.convert('RGB')
    cw, ch = img.width / cols, img.height / rows
    side = int(min(cw, ch))
    c, r = index % cols, index // cols
    cell = img.crop((round(c * cw), round(r * ch), round((c + 1) * cw), round((r + 1) * ch)))
    lum = list(cell.convert('L').point(lambda v: v if v > 14 else 0).getdata())
    total = sum(lum) or 1
    w = cell.width
    cx = sum((k % w) * v for k, v in enumerate(lum)) / total
    cy = sum((k // w) * v for k, v in enumerate(lum)) / total
    if total < 500:                      # nearly black frame: keep the cell center
        cx, cy = cell.width / 2, cell.height / 2
    if vertical:                         # lightning: keep top and bottom ends, center horizontally only
        cy = side / 2
    ox, oy = round(c * cw + cx - side / 2), round(r * ch + cy - side / 2)
    frame = Image.new('RGB', (side, side))
    frame.paste(img.crop((ox, oy, ox + side, oy + side)))
    # cut what leaks in from neighbour cells: inner circle (vertical: central band), soft edge
    if vertical:
        band = Image.linear_gradient('L').rotate(90, expand=True).resize((side, side))
        mask = band.point(lambda v: 255 - min(255, max(0, abs(v - 128) - 70) * 5))
    else:
        mask = Image.radial_gradient('L').resize((side, side)).point(lambda v: 255 if v < 200 else max(0, 255 - (v - 200) * 5))
    frame = ImageChops.multiply(frame, Image.merge('RGB', [mask] * 3))
    # 4 faint corner pixels keep the trim at full frame size, so all frames keep the same scale
    for x, y in ((0, 0), (side - 1, 0), (0, side - 1), (side - 1, side - 1)):
        frame.putpixel((x, y), (12, 12, 12))
    return frame


def measure_head(tex):
    """Meteor: principal axis of the bright pixels; the rock is the far 10% toward the lower right."""
    a = tex.getchannel('A')
    w, h = tex.size
    px = a.load()
    pts = [(x, y, px[x, y]) for y in range(h) for x in range(w) if px[x, y] > 60]
    W = sum(p[2] for p in pts)
    mx = sum(p[0] * p[2] for p in pts) / W
    my = sum(p[1] * p[2] for p in pts) / W
    sxx = sum((p[0] - mx) ** 2 * p[2] for p in pts) / W
    syy = sum((p[1] - my) ** 2 * p[2] for p in pts) / W
    sxy = sum((p[0] - mx) * (p[1] - my) * p[2] for p in pts) / W
    ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
    dx, dy = math.cos(ang), math.sin(ang)
    if dx + dy < 0:
        dx, dy = -dx, -dy
    proj = sorted(((p[0] - mx) * dx + (p[1] - my) * dy, p) for p in pts)
    far = [p for _, p in proj[int(len(proj) * 0.9):]]
    cx = sum(p[0] for p in far) / len(far)
    cy = sum(p[1] for p in far) / len(far)
    # pivot: 0..1, y measured from the bottom; tail: unit vector from rock toward tail, y up
    return {'pivot': [round(cx / w, 3), round(1 - cy / h, 3)], 'tail': [round(-dx, 3), round(dy, 3)]}


# ---------- shapes drawn by code ----------

def _white(mask):
    out = Image.new('RGBA', mask.size, (255, 255, 255, 0))
    out.putalpha(mask)
    return out


def draw_ring(size, width=0.05, blur=0.012):
    s = size * 4
    m = Image.new('L', (s, s))
    pad = s * 0.1
    ImageDraw.Draw(m).ellipse([pad, pad, s - pad, s - pad], outline=255, width=max(1, int(s * width)))
    return _white(m.filter(ImageFilter.GaussianBlur(s * blur)).resize((size, size), Image.LANCZOS))


def draw_glow(size, power=2.2):
    m = Image.new('L', (size, size))
    c = (size - 1) / 2
    px = m.load()
    for y in range(size):
        for x in range(size):
            px[x, y] = int(255 * max(0.0, 1 - math.hypot(x - c, y - c) / c) ** power)
    return _white(m)


def draw_dot(size):
    return draw_glow(size, 1.4)


def draw_shard(size):
    s = size * 4
    m = Image.new('L', (s, s))
    c = s / 2
    ImageDraw.Draw(m).polygon([(c, s * 0.04), (c + s * 0.16, c), (c, s * 0.96), (c - s * 0.16, c)], fill=255)
    return _white(m.filter(ImageFilter.GaussianBlur(s * 0.02)).resize((size, size), Image.LANCZOS))


def draw_smoke(size, seed=7):
    rnd = random.Random(seed)
    m = Image.new('L', (size, size))
    d = ImageDraw.Draw(m)
    for _ in range(26):
        r = rnd.uniform(0.1, 0.22) * size
        a = rnd.uniform(0, math.tau)
        dist = rnd.uniform(0, 0.22) * size
        x, y = size / 2 + math.cos(a) * dist, size / 2 + math.sin(a) * dist
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(40, 90))
    m = m.filter(ImageFilter.GaussianBlur(size * 0.06))
    return _white(ImageChops.multiply(m, draw_glow(size, 1.0).getchannel('A')).point(lambda v: min(255, v * 2)))


SHAPES = {'ring': draw_ring, 'glow': draw_glow, 'dot': draw_dot, 'shard': draw_shard, 'smoke': draw_smoke}


# ---------- build ----------

def save_background(img, path, size=(1000, 580)):
    """Cover-crop the floor to the player's backdrop size (960x540 canvas + 20 px each side for screen shake)."""
    img = img.convert('RGB')
    k = max(size[0] / img.width, size[1] / img.height)
    img = img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS)
    x, y = (img.width - size[0]) // 2, (img.height - size[1]) // 2
    img.crop((x, y, x + size[0], y + size[1])).save(path, quality=90)
    print(f'background         {size[0]}x{size[1]} -> {path.name}')


def main(images):
    spec = json.loads((KIT / 'effects.json').read_text())
    (OUT / 'textures').mkdir(parents=True, exist_ok=True)
    wanted = {t.get('file') or t.get('grid') for t in spec['textures'].values() if 'draw' not in t}
    if 'background' in spec:
        wanted.add(spec['background']['file'])
    missing = sorted(wanted - {p.name for p in images.glob('*.png')})
    if missing:
        raise SystemExit(f'missing images in {images}: {", ".join(missing)}  (run gen_images.sh first)')
    if 'background' in spec:
        save_background(Image.open(images / spec['background']['file']), OUT / 'background.jpg')
    measured, sheets = {}, {}
    for name, t in spec['textures'].items():
        if t.get('preserveLayout'):
            # Atlas coordinates and alpha are part of the renderer's contract.
            shutil.copyfile(images / t['file'], OUT / 'textures' / f'{name}.png')
            continue
        if 'astralPart' in t:
            from astral_orrery.textures import extract
            tex = extract(Image.open(images / t['file']), t['astralPart'], t['size'])
        elif 'lotusPart' in t:
            from crimson_lotus_eruption.textures import paint
            tex = paint(Image.open(images / t['file']), t['lotusPart'], t['size'])
        elif t.get('draw') == 'slate':
            from heavenly_sword_fan.formation import slate
            tex = slate(t['size'])
        elif 'draw' in t:
            tex = SHAPES[t['draw']](t['size'])
        elif 'grid' in t:
            sheet = sheets.setdefault(t['grid'], Image.open(images / t['grid']))
            tex = to_color_alpha(grid_cell(sheet, t['cell'], vertical=t.get('vertical', False)), t['size'])
        elif t.get('alpha') == 'source':
            tex = source_alpha(Image.open(images / t['file']), t['size'])
            if t.get('outline') == 'gold':
                from celestial_seal.animation import gold_outline
                tex = gold_outline(tex)
        else:
            tex = to_color_alpha(Image.open(images / t['file']), t['size'])
        if t.get('measure') == 'head':
            measured[name] = measure_head(tex)
        tex.save(OUT / 'textures' / f'{name}.png', optimize=True)
        print(f'{name:18s} {tex.width}x{tex.height}')
    for fx in spec['effects'].values():
        if 'fireLotus' in fx:
            from crimson_lotus_eruption.animation import lotus_layers
            fx['layers'].extend(lotus_layers(fx.pop('fireLotus')))
        if 'mountainSeal' in fx:
            from celestial_seal.animation import seal_layers
            fx['layers'].extend(seal_layers(fx.pop('mountainSeal')))
        if 'swordFan' in fx:
            from heavenly_sword_fan.formation import fan_layers
            fx['layers'].extend(fan_layers(fx.pop('swordFan')))
        if 'swordFormation' in fx:
            from ten_thousand_swords_return.formation import formation_layers
            fx['layers'].extend(formation_layers(fx.pop('swordFormation')))
        for layer in fx['layers']:
            m = measured.get(layer.get('image'))
            if m and layer.get('aim_from_tail'):
                d = layer.pop('aim_from_tail')
                layer['pivot'] = m['pivot']
                hit = [k for k in layer['keys'] if 'x' in k][-1]        # last positioned key = impact point
                layer['keys'][0]['x'] = round(hit['x'] + m['tail'][0] * d, 1)
                layer['keys'][0]['y'] = round(hit['y'] + m['tail'][1] * d, 1)
    for name, m in measured.items():
        print(f'{name}: rock pivot {m["pivot"]}, tail direction {m["tail"]}')
    (OUT / 'effects.json').write_text(json.dumps(spec, separators=(',', ':')))
    print(f'-> {OUT}/effects.json, {len(spec["textures"])} textures. Open player.html through a local web server.')


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else KIT / 'images')
