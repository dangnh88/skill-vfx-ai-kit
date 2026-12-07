"""Extract independent moving parts from the reference-guided artwork."""
from PIL import Image, ImageOps

# Coordinates in the artist's 1536 x 1024 atlas. Avoid adjacent edge pixels.
BOXES = dict(mage=(0, 0, 833, 1024), book=(896, 0, 1400, 259),
             cover=(955, 264, 1320, 519), gem=(970, 526, 1290, 786),
             brass=(836, 817, 1502, 915))


def extract(image, part, size):
    if part == 'court':
        return ImageOps.fit(image.convert('RGB'), (size, round(size*.58)), Image.Resampling.LANCZOS)
    image = image.convert('RGBA')
    image = image.crop(tuple(round(v * image.size[i % 2] / (1536, 1024)[i % 2])
                             for i, v in enumerate(BOXES[part])))
    if part != 'brass':
        image = image.crop(image.getchannel('A').point(lambda a: 255 if a > 24 else 0).getbbox())
    ratio = size / max(image.size)
    return image.resize(tuple(round(v*ratio) for v in image.size), Image.Resampling.LANCZOS)
