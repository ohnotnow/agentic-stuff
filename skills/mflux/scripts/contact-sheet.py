"""Put lots of pictures on one labelled sheet, so a whole batch can be looked at in a few images.

    "$(uv tool dir)/mflux/bin/python" contact-sheet.py drawings sheet.png --start 0 --count 80
    ... contact-sheet.py pictures cut.png --background "#ff3df0"      bright pink shows up bad cut-outs
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("source", type=Path)
parser.add_argument("out", type=Path)
parser.add_argument("--only", action="append", help="just this name. Can be used more than once")
parser.add_argument("--start", type=int, default=0)
parser.add_argument("--count", type=int, default=80)
parser.add_argument("--columns", type=int, default=10)
parser.add_argument("--cell", type=int, default=170)
parser.add_argument("--background", default="white")
args = parser.parse_args()

files = sorted(f for f in args.source.iterdir() if f.suffix in (".png", ".webp", ".jpg") and f.stem != "unfinished")
if args.only:
    files = [f for f in files if f.stem in args.only]
total = len(files)
files = files[args.start : args.start + args.count]
if not files:
    raise SystemExit(f"No pictures there ({total} in all)")
columns, cell = min(args.columns, len(files)), args.cell
sheet = Image.new("RGB", (columns * cell, -(-len(files) // columns) * (cell + 14)), args.background)
draw = ImageDraw.Draw(sheet)
for i, f in enumerate(files):
    x, y = i % columns * cell, i // columns * (cell + 14)
    picture = Image.open(f).convert("RGBA").resize((cell, cell))
    sheet.paste(picture, (x, y), picture)
    draw.text((x + 4, y + cell), f.stem[-28:], fill="black")
sheet.save(args.out)
print(f"{args.start + 1} to {args.start + len(files)} of {total}")
