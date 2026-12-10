"""Draw arrows on a screenshot to point at a change that is easy to miss.

Usage:
    python3 -I arrow.py <after.png> --arrow TAIL_X,TAIL_Y,TIP_X,TIP_Y [--arrow ...]
                        [--width N] [--preview]

The first run copies <after.png> to <after>-raw.png. Every run draws from the raw
copy and writes <after.png>, so you can move an arrow and run it again without
stacking arrows. Coordinates are in the full-size image's pixels; when you picked
them from a scaled-down preview, scale them back up first.

Each arrow is a pink line and head with a white outline, so it shows on light and
dark screens. --width sets the line width in pixels; the default grows with the
image's width. --preview also writes a copy no wider than 1000 pixels to /tmp and
prints its path, for looking at the result.
"""

import argparse
import math
import os
import shutil
import sys

from PIL import Image, ImageDraw

COLOR = (214, 51, 108)
OUTLINE = (255, 255, 255)


def parse_arrow(text):
    parts = [float(p) for p in text.split(",")]
    if len(parts) != 4:
        raise argparse.ArgumentTypeError("expected TAIL_X,TAIL_Y,TIP_X,TIP_Y")
    return (parts[0], parts[1]), (parts[2], parts[3])


def head_points(tail, tip, width, grow):
    angle = math.atan2(tip[1] - tail[1], tip[0] - tail[0])
    length = width * 3.2
    base = (tip[0] - length * math.cos(angle), tip[1] - length * math.sin(angle))
    points = [(tip[0] + grow * math.cos(angle), tip[1] + grow * math.sin(angle))]
    for side in (angle + 2.6, angle - 2.6):
        points.append((tip[0] + (length + grow) * math.cos(side),
                       tip[1] + (length + grow) * math.sin(side)))
    return base, points


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("image")
    parser.add_argument("--arrow", action="append", type=parse_arrow, required=True)
    parser.add_argument("--width", type=int)
    parser.add_argument("--preview", action="store_true")
    args = parser.parse_args()

    root, ext = os.path.splitext(args.image)
    raw = f"{root}-raw{ext}"
    if not os.path.exists(raw):
        shutil.copyfile(args.image, raw)

    image = Image.open(raw).convert("RGB")
    width = args.width or max(8, round(image.width / 160))
    draw = ImageDraw.Draw(image)

    # Outlines first, so no arrow's outline covers another arrow.
    for tail, tip in args.arrow:
        base, points = head_points(tail, tip, width, 5)
        draw.line([tail, base], fill=OUTLINE, width=width + 8)
        draw.polygon(points, fill=OUTLINE)
    for tail, tip in args.arrow:
        base, points = head_points(tail, tip, width, 0)
        draw.line([tail, base], fill=COLOR, width=width)
        draw.polygon(points, fill=COLOR)
    image.save(args.image)
    print(f"wrote {args.image} from {raw} ({image.width}x{image.height}, width {width})")

    if args.preview:
        preview = image.copy()
        preview.thumbnail((1000, 1000 * image.height // image.width or 1))
        path = os.path.join("/tmp", f"{os.path.basename(root)}-preview.png")
        preview.save(path)
        print(f"preview {path}")


if __name__ == "__main__":
    sys.exit(main())
