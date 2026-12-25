"""Cut the plain white background off pictures, and save them as small see-through webp files.

    "$(uv tool dir)/mflux/bin/python" cut-out.py drawings pictures --size 256

Enclosed white areas are cut out too, like the hole in a doughnut. For a picture where the white is part of the
thing (a zebra, false teeth, an egg), pass --solid NAME and only the outside is removed.
"""
import argparse
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageFilter

WHITE = 236  # anything lighter than this, joined up to the edge, is background


def cut_out(picture, size, solid):
    # A white frame all the way round, so that the background is one piece.
    framed = Image.new("RGB", (picture.width + 4, picture.height + 4), "white")
    framed.paste(picture.convert("RGB"), (2, 2))
    colour = np.array(framed).astype(float)
    light = colour.min(axis=2)

    # Number each patch of white. The one that touches the corner is the background.
    _, patches, sizes, _ = cv2.connectedComponentsWithStats((light >= WHITE).astype(np.uint8), connectivity=4)
    background = patches == patches[0, 0]
    # A hole is as white as the background all the way across. White things mostly have some shading.
    for number in np.flatnonzero(sizes[:, cv2.CC_STAT_AREA] > light.size / 1500):
        patch = patches == number
        if not solid and number and number != patches[0, 0] and np.percentile(light[patch], 12) >= 251:
            background |= patch

    # Soften the edge by a pixel, and take the white out of the pixels it was mixed into.
    mask = Image.fromarray(np.where(background, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    alpha = np.where(background, 0, np.array(mask)).astype(float) / 255
    a = np.maximum(alpha, 0.05)[..., None]
    colour = np.where(alpha[..., None] < 1, np.clip((colour - 255 * (1 - a)) / a, 0, 255), colour)
    done = Image.fromarray(np.dstack([colour, alpha * 255]).round().astype(np.uint8), "RGBA")

    done = done.crop(done.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
    done.thumbnail((size, size), Image.LANCZOS)
    square = Image.new("RGBA", (size, size))
    square.paste(done, ((size - done.width) // 2, (size - done.height) // 2))
    return square


def save(drawing, small, size, solid):
    with Image.open(drawing) as picture:
        cut_out(picture, size, solid).save(small, quality=82, method=6)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("to", type=Path)
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--solid", action="append", default=[], help="a name whose white insides are kept")
    parser.add_argument("--all", action="store_true", help="redo ones that are already up to date")
    args = parser.parse_args()
    args.to.mkdir(parents=True, exist_ok=True)
    jobs = []
    for drawing in sorted(args.source.glob("*.png")):
        small = args.to / (drawing.stem + ".webp")
        if drawing.stem == "unfinished":
            continue
        if not args.all and drawing.stem not in args.solid and small.exists() and small.stat().st_mtime > drawing.stat().st_mtime:
            continue
        jobs.append((drawing, small, args.size, drawing.stem in args.solid))
    if jobs:
        with ProcessPoolExecutor() as pool:
            list(pool.map(save, *zip(*jobs)))
    print(f"Cut out {len(jobs)} pictures")
