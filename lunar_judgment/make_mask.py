"""Create the opaque eclipse silhouette used by the kit's normal blend layer."""
from pathlib import Path
import sys

from PIL import Image, ImageDraw


def main(root):
    target = root / 'images' / 'lunar-mask.png'
    target.parent.mkdir(parents=True, exist_ok=True)
    mask = Image.new('L', (4096, 4096))
    ImageDraw.Draw(mask).ellipse((320, 320, 3775, 3775), fill=255)
    mask.resize((1024, 1024), Image.LANCZOS).save(target)


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
