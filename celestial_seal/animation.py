"""Generate the projected seal, the two rising rock rings and the falling gold fragments."""

import math
import random

from PIL import Image, ImageChops, ImageFilter

GOLD = "#ffb83e"
LIGHT = "#fff2ae"
DARK = "#100e11"


def gold_outline(image):
    """Keep the silhouette and gilded relief registered to the solid jade sprite."""
    red, green, blue, alpha = image.split()
    rim = ImageChops.subtract(
        alpha.filter(ImageFilter.MaxFilter(3)), alpha.filter(ImageFilter.MinFilter(3))
    )
    metal = ImageChops.subtract(red, blue).point(lambda v: min(255, max(0, 3 * v - 55)))
    metal = ImageChops.multiply(metal, alpha)
    lines = ImageChops.lighter(rim, metal)
    result = Image.new("RGBA", image.size, (255, 193, 72, 0))
    result.putalpha(ImageChops.add(lines, lines.filter(ImageFilter.GaussianBlur(4))))
    return result


def key(frame, **values):
    return dict(t=round(frame / 60, 6), **values)


def layer(image, pos, z, keys, **options):
    return dict(image=image, x=pos[0] - 480, y=300 - pos[1], z=z, keys=keys, **options)


def light(pos, z, width, height, tint, beats, rotation=0, blend="add", **options):
    keys = [key(f, s=s, a=a) for f, s, a in beats]
    keys[0]["tint"] = tint
    return layer(
        "glow",
        pos,
        z,
        keys,
        blend=blend,
        fixed=dict(sx=width / 128, sy=height / 128, r=rotation),
        **options
    )


def lines(pos, z, paths, width, tint, beats):
    keys = [key(f, trace=t, a=a) for f, t, a in beats]
    keys[0]["tint"] = tint
    return dict(paths=paths, width=width, x=pos[0] - 480, y=300 - pos[1], z=z, keys=keys, blend="add")


def project(u, v):
    # The two edges of a square seen from the arena camera.
    return [154 * u - 65 * v, -21 * u - 53 * v]


def square(radius):
    return [project(u * radius, v * radius) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1)]]


def inscription(center):
    # Trace four interlocking right-angle spirals outward, then close the borders.
    paths = []
    for i in range(4):
        path = []
        for u, v in [
            (0.39, 0.39),
            (0.39, 0.56),
            (0.57, 0.56),
            (0.57, 0.25),
            (0.22, 0.25),
            (0.22, 0.74),
            (0.76, 0.74),
            (0.76, 0.09),
            (0.04, 0.09),
        ]:
            for _ in range(i):
                u, v = -v, u
            path.append(project(u, v))
        paths.append(path)
    groups = [
        ([square(0.07)], 3, 0, 7),
        (paths, 5.3, 3, 26),
        ([square(0.85)], 3.8, 15, 31),
        ([square(0.95)], 1.9, 20, 33),
    ]
    for strokes, width, start, end in groups:
        yield lines(
            center,
            10,
            strokes,
            width,
            GOLD,
            [
                (start, 0, 0),
                (end, 1, 0.87),
                (54, 1, 0.66),
                (78, 1, 0.59),
                (95, 1, 0.74),
                (96, 1, 1),
                (135, 1, 0.98),
                (157, 1, 0.84),
                (171, 1, 0.38),
                (180, 1, 0),
            ],
        )
        yield lines(
            center,
            11,
            strokes,
            width * 0.38,
            LIGHT,
            [
                (start, 0, 0),
                (end, 1, 0.66),
                (55, 1, 0.31),
                (95, 1, 0.26),
                (96, 1, 1),
                (109, 1, 0.27),
                (130, 1, 0.35),
                (157, 1, 0.55),
                (177, 1, 0),
            ],
        )
    yield light(
        center,
        6,
        523,
        194,
        GOLD,
        [
            (0, 0.12, 0),
            (33, 0.9, 0.31),
            (79, 1, 0.14),
            (96, 1, 0.68),
            (110, 1, 0.33),
            (143, 1, 0.26),
            (180, 1, 0),
        ],
    )
    for radius, begin in [(222, 4), (383, 96), (351, 104)]:
        if begin == 4:
            keys = [
                key(4, s=0.12, a=0),
                key(33, s=1, a=0.55, ease="out2"),
                key(95, a=0.23),
                key(100, a=0),
            ]
        else:
            keys = [
                key(begin, s=0.28, a=0),
                key(begin + 2, s=0.54, a=1),
                key(begin + 22, s=0.99, a=0.88, ease="out2"),
                key(148, s=1.04, a=0.29),
                key(172, s=1.06, a=0),
            ]
        keys[0]["tint"] = GOLD
        yield dict(
            ellipse=[radius, radius * 0.355],
            x=center[0] - 480,
            y=300 - center[1],
            z=8,
            blend="add",
            keys=keys,
        )


def rock_rings(center, config, rng):
    cx, cy = center
    for ring, (count, rx, ry) in enumerate(config["rings"]):
        onset = 96 + ring * config["ringDelayFrames"]
        for i in range(count):
            angle = math.tau * (i + 0.28 + ring * 0.35) / count + rng.uniform(-0.026, 0.026)
            x, y = math.cos(angle), math.sin(angle)
            front = y > 0.22
            pos = (cx + rx * x + 10 * math.sin(i * 13.7), cy + ry * y + 6 * math.cos(i * 3.5))
            tall = not ring and y < 0.61
            image = "seal_slab" if tall or i % 3 == 1 else "seal_ledge"
            width = rx * math.tau / count * rng.uniform(0.85, 1.19)
            if abs(x) > 0.79:
                width *= 0.92
            height = width * rng.uniform(0.94, 1.53) if tall else width * rng.uniform(0.40, 0.69)
            if image == "seal_ledge":
                height *= 2.82
            if front:
                height *= 0.83
            sign = 1 if x > 0 else -1
            rotation = sign * rng.uniform(-15, 17)
            f = onset + i % 3
            peak = f + 10 + i % 4
            settle = 135 + ring * 6 + i % 5
            end = settle + 24
            z = (55 if front else 17) + round(y * 8)
            # Lift about the fractured foot. Keep front stones low enough to see the imprint.
            sx = sign * width / 200
            sy = height / 200
            yield layer(
                image,
                pos,
                z,
                [
                    key(f, sx=sx * 0.78, sy=0.025, r=0, a=0, tint="#cec5bd" if i % 3 else "#f1e3cf"),
                    key(f + 2, sx=sx * 0.94, sy=sy * 0.34, r=rotation * 0.35, a=1),
                    key(peak, sx=sx, sy=sy, r=rotation, a=1, ease="out2"),
                    key(peak + 6, sy=sy * 0.94, r=rotation * 0.90),
                    key(settle, sy=sy * 0.89),
                    key(end - 6, sy=sy * 0.18, a=0.87, ease="in"),
                    key(end, sy=0.01, a=0),
                ],
                pivot=[0.45, 0.13],
                group="outer" if ring else "inner",
            )
            yield light(
                pos,
                z - 2,
                width * 2.13,
                61,
                DARK,
                [(f, 0.3, 0), (peak, 1, 1), (settle, 1, 0.91), (end, 0.55, 0)],
                blend="normal",
            )
            yield light(
                (pos[0] - sign * width * 0.22, pos[1] - 4),
                z + 1,
                width * 1.54,
                43,
                GOLD,
                [(f, 0.04, 0), (f + 5, 0.97, 0.91), (peak, 1, 0.68), (settle, 1, 0.39), (end, 0.8, 0)],
                rotation * 0.6,
            )
            # A low rolling cloud follows each rise and a smaller puff follows the fall.
            yield layer(
                "smoke",
                pos,
                z + 2,
                [
                    key(f, sx=0.14, sy=0.05, tint="#c3a580", a=0),
                    key(f + 8, x=x * 13, y=5 - y * 6, sx=1.23, sy=0.49, a=0.74),
                    key(f + 24, x=x * 32, y=7 - y * 13, sx=1.58, sy=0.65, a=0.42),
                    key(settle + 8, x=x * 42, y=10 - y * 18, sx=1.63, sy=0.67, a=0.12),
                    key(end - 5, x=x * 11, y=2, sx=1.16, sy=0.47, a=0.42),
                    key(min(179, end + 9), x=x * 18, y=6, sx=1.07, sy=0.32, a=0),
                ],
            )


def rubble(center, rng):
    cx, cy = center
    for i in range(38):
        angle = rng.uniform(0, math.tau)
        x, y = math.cos(angle), math.sin(angle)
        r = rng.uniform(166, 244)
        pos = (cx + x * r, cy + y * r * 0.36)
        f = rng.randint(8, 30)
        h = rng.uniform(10, 40)
        size = rng.uniform(0.041, 0.125)
        yield layer(
            "fan_slate",
            pos,
            62,
            [
                key(f, s=0, a=0, r=0),
                key(40, y=h * 0.45, s=size, a=0.93),
                key(74, y=h, s=size, r=79),
                key(92, y=h * 0.90, r=94),
                key(96, y=0, r=121, ease="in"),
                key(101, s=0, a=0),
            ],
        )
    for i in range(54):
        angle = rng.uniform(0, math.tau)
        x, y = math.cos(angle), math.sin(angle)
        f = 96 + (i % 2) * 9 + i % 4
        h = rng.uniform(27, 94)
        size = rng.uniform(0.09, 0.28)
        spin = rng.uniform(-210, 210)
        keys = []
        for j in range(11):
            t = j / 10
            d = 146 + 166 * t
            keys.append(
                key(
                    f + 3 * j,
                    x=x * d,
                    y=-y * d * 0.37 + 4 * h * t * (1 - t),
                    s=size,
                    r=spin * t,
                    a=min(1, j / 2, (10 - j) / 3),
                )
            )
        yield layer("fan_slate", center, 59 if y > 0 else 22, keys)


def fragments(center, rng):
    cx, cy = center
    for i in range(80):
        depth = rng.random()
        f = 132 + round(26 * depth) + rng.randint(0, 1)
        spread = 56 if depth < 0.21 else 114
        pos = (cx + rng.uniform(-spread, spread), cy - 234 + depth * 263)
        dx = rng.uniform(-40, 40)
        dy = rng.uniform(25, 73)
        size = rng.uniform(0.32, 1.38)
        turn = rng.uniform(-55, 55)
        shape = [[-4, 6], [3, 6], [3, -5], [-3, -5], [-3, 2], [0, 2], [0, -2]]
        yield dict(
            paths=[shape],
            width=1.8,
            blend="add",
            z=68,
            x=pos[0] - 480,
            y=300 - pos[1],
            keys=[
                key(f, s=0.06, a=0, tint=GOLD, r=turn),
                key(f + 3, s=size, a=1, x=dx * 0.21, y=dy * 0.26),
                key(f + 9, s=size * 0.82, a=0.91, x=dx * 0.63, y=dy * 0.64, r=turn + 29),
                key(f + 17, s=0.14, a=0, x=dx, y=dy, r=turn + 57),
            ],
        )


# The pivot is the center of the bottom face in the trimmed 420 x 411 painting.
PIVOT = [0.5, 64 / 411]
CORNERS = [(-196, -18), (86, -50), (196, 23), (-86, 55)]
HOVER, LANDED = 0.54, 0.73
LIFT = 149


def stamp(center):
    cx, cy = center
    yield light(
        center,
        12,
        434,
        152,
        "#050609",
        [(33, 0.55, 0), (62, 0.9, 0.97), (78, 0.9, 0.97), (95, 1, 1), (151, 1, 0.8), (163, 1, 0)],
        blend="normal",
    )
    yield light(
        (cx, cy - LIFT - 70),
        24,
        432,
        336,
        GOLD,
        [(33, 0.38, 0), (45, 0.75, 0.4), (67, 0.85, 0.16), (78, 0.9, 0.19), (95, 1, 0)],
    )
    yield layer(
        "seal_outline",
        center,
        42,
        [
            key(33, y=LIFT - 10, s=HOVER, a=0),
            key(44, y=LIFT, a=1),
            key(50, a=0.94),
            key(66, a=0.07),
            key(78, a=0.22),
            key(96, y=0, s=LANDED, a=0.3, ease="in"),
            key(101, a=0.08),
            key(123, a=0),
        ],
        pivot=PIVOT,
        blend="add",
    )
    yield layer(
        "seal_jade",
        center,
        40,
        [
            key(43, y=LIFT, s=HOVER, a=0),
            key(62, a=1),
            key(78),
            key(96, y=0, s=LANDED, ease="in"),
            key(101),
            key(132, wash=0),
            key(159, wash=1),
            key(160, a=0),
        ],
        pivot=PIVOT,
        breakup="descending",
    )

    # Both endpoints use the same acceleration as the stamp. The far corner
    # passes behind the jade. The near three leave a short vertical streak.
    for i, (x, y) in enumerate(CORNERS):
        z = 36 if i == 3 else 44
        top = y + 224
        for width, tint in [(32, GOLD), (6, LIGHT)]:
            yield layer(
                "glow",
                center,
                z,
                [
                    key(78, x=x * HOVER, y=LIFT + top * HOVER, sx=width / 128, sy=1.05, a=0, tint=tint),
                    key(96, x=x * LANDED, y=top * LANDED, sx=width / 128, sy=1.63, a=1, ease="in"),
                    key(101, sy=1.11, a=0.63),
                    key(119, sy=0.04, a=0),
                ],
                pivot=[0.5, 0.24],
                blend="add",
            )
        pos = (cx + x * LANDED, cy - y * LANDED)
        for w, h in [(104, 57), (12, 129)]:
            yield light(
                pos,
                z + 1,
                w,
                h,
                LIGHT,
                [
                    (95, 0.05, 0),
                    (96, 1, 1),
                    (101, 0.88, 1),
                    (117, 0.74, 0.81),
                    (132, 0.6, 0.61),
                    (155, 0.18, 0),
                ],
            )
    rim = [[x * LANDED, y * LANDED] for x, y in CORNERS[:3]]
    for width, tint in [(5, GOLD), (1.9, LIGHT)]:
        yield lines(
            center,
            46,
            [rim],
            width,
            tint,
            [(95, 1, 0), (96, 1, 1), (101, 1, 1), (118, 1, 0.86), (139, 1, 0.63), (157, 1, 0)],
        )
    for a, b in zip(rim, rim[1:]):
        pos = (cx + (a[0] + b[0]) / 2, cy - (a[1] + b[1]) / 2)
        angle = math.degrees(math.atan2(a[1] - b[1], b[0] - a[0]))
        yield light(
            pos,
            47,
            1.7 * math.dist(a, b),
            52,
            GOLD,
            [(95, 0.1, 0), (96, 1, 1), (101, 1, 1), (117, 0.95, 0.47), (141, 0.8, 0.52), (157, 0.5, 0)],
            angle,
        )
    yield light(
        (cx, cy + 23),
        48,
        512,
        103,
        LIGHT,
        [(95, 0.1, 0), (96, 1, 1), (101, 0.98, 0.78), (111, 0.85, 0.18), (126, 0.7, 0)],
    )
    yield layer(
        "holy-cracks",
        center,
        5,
        [
            key(96, s=0.24, a=0.1, tint=GOLD),
            key(105, s=0.61, a=1),
            key(118, s=1, a=0.94, ease="out"),
            key(146, a=0.6),
            key(174, a=0),
        ],
        fixed=dict(sx=1.93, sy=0.67),
        blend="add",
    )


def caster():
    yield light(
        (89, 469), 80, 172, 33, "#06080d", [(0, 1, 1), (209, 1, 1)], blend="normal", role="caster"
    )
    for image, scale, pivot, beats in [
        ("seal_press", 0.66, [0.55, 0.035], [(0, 1), (31, 1), (34, 0), (78, 0), (81, 1), (209, 1)]),
        ("seal_summon", 0.67, [0.57, 0.035], [(31, 0), (34, 1), (78, 1), (81, 0)]),
    ]:
        yield layer(
            image, (107, 470), 81, [key(f, s=scale, a=a) for f, a in beats], pivot=pivot, role="caster"
        )
    yield light(
        (149, 362),
        82,
        47,
        47,
        GOLD,
        [(32, 0.1, 0), (45, 1, 0.92), (78, 0.85, 1), (81, 0.1, 0)],
        role="caster",
    )
    yield light(
        (154, 394),
        82,
        58,
        42,
        LIGHT,
        [(79, 0.2, 0), (82, 1, 1), (96, 0.65, 0.72), (112, 0.1, 0)],
        role="caster",
    )


def dust(center, rng):
    # Ground dust lifts during the warning and rolls out behind the pressure wave.
    for i in range(42):
        angle = i * math.tau / 42
        x, y = math.cos(angle), math.sin(angle)
        pos = (center[0] + x * 185, center[1] + y * 68)
        z = 66 if y > 0.35 else 13
        f = rng.randint(5, 26)
        yield layer(
            "smoke",
            pos,
            12,
            [
                key(f, sx=0.14, sy=0.06, a=0, tint="#be9867"),
                key(f + 20, x=x * 7, y=6, sx=0.49, sy=0.16, a=0.29),
                key(f + 49, x=x * 16, y=13, sx=0.82, sy=0.32, a=0),
            ],
        )
        f = 98 + i % 5
        d = rng.uniform(140, 180)
        yield layer(
            "smoke",
            pos,
            z,
            [
                key(f, sx=0.23, sy=0.12, a=0, tint="#ddbb92", r=rng.uniform(-14, 14)),
                key(f + 9, x=x * d * 0.56, y=5 - y * d * 0.21, sx=0.92, sy=0.32, a=0.56),
                key(f + 20, x=x * d * 0.91, y=8 - y * d * 0.34, sx=1.29, sy=0.49, a=0.39),
                key(f + 48, x=x * d, y=13 - y * d * 0.38, sx=1.55, sy=0.60, a=0),
            ],
        )


def fractures(center, rng):
    # Thin fissures travel past the slabs and fork as the second ring lifts.
    for i in range(19):
        angle = math.tau * (i + rng.uniform(-0.24, 0.24)) / 19
        x, y = math.cos(angle), math.sin(angle)
        length = rng.uniform(337, 406)
        path = []
        for j in range(14):
            radius = 174 + (length - 174) * j / 13
            side = rng.uniform(-14, 14)
            path.append([radius * x - side * y, 0.39 * (radius * y + side * x)])
        branch = [path[8]]
        for j in range(1, 5):
            branch.append(
                [
                    path[8][0] + j * 12 * (x - y) + rng.uniform(-5, 5),
                    path[8][1] + j * 5 * (y + x) + rng.uniform(-3, 3),
                ]
            )
        yield lines(
            center, 7, [path], 1.1, GOLD, [(98, 0, 0), (117, 1, 0.86), (142, 1, 0.51), (169, 1, 0)]
        )
        yield lines(center, 7, [branch], 0.74, LIGHT, [(108, 0, 0), (121, 1, 0.6), (158, 1, 0)])
        # Smaller pieces break the outline at the foot of each large slab.
        for j in range(3):
            u, v = path[7 + j]
            f = 105 + j
            size = rng.uniform(0.14, 0.38)
            yield layer(
                "fan_slate",
                (center[0] + u, center[1] - v),
                65 if v < 0 else 21,
                [
                    key(f, s=0, a=0, r=rng.uniform(-90, 90)),
                    key(f + 8, s=size, a=1, y=8),
                    key(f + 14, y=0),
                    key(142),
                    key(165, s=0, a=0),
                ],
            )


def sparks(center):
    for start, count, area, speed, gravity, life, emit, z in [
        (0.09, 82, [152, 41], 31, 6, 0.45, 0.93, 27),
        (1.6, 102, [106, 18], 213, -525, 0.51, 0.08, 49),
        (1.75, 88, [234, 60], 158, -460, 0.44, 0.09, 61),
        (2.22, 86, [105, 61], 47, 8, 0.26, 0.38, 70),
    ]:
        yield dict(
            particles="dot",
            x=center[0] - 480,
            y=300 - center[1] + (80 if start > 2 else 0),
            delay=start,
            z=z,
            blend="add",
            emitter=dict(
                count=count,
                emit=emit,
                life=life,
                life_var=0.08,
                area=area,
                angle=90,
                angle_var=65,
                speed=speed,
                speed_var=speed * 0.45,
                gravity=[0, gravity],
                size=[6, 1],
                color=[LIGHT, 1, GOLD, 0],
            ),
        )


def seal_layers(config):
    rng = random.Random(730)
    center = config["center"]
    yield from inscription(center)
    yield from stamp(center)
    yield from rock_rings(center, config, rng)
    yield from rubble(center, rng)
    yield from fragments(center, rng)
    yield from dust(center, rng)
    yield from fractures(center, rng)
    yield from sparks(center)
    yield from caster()
