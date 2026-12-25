"""Draw a batch of pictures with FLUX.2 klein 4B, loading the model once.

    mflux-usb "$(uv tool dir)/mflux/bin/python" draw.py looks.csv --out drawings --style "A picture book illustration of {look}. ..."

The CSV needs the columns name and look. An optional seed column overrides --seed for that row.
Pictures are saved as <out>/<name>.png. Ones that already exist are skipped, so it can be stopped and restarted.
"""
import argparse
import csv
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("csv", type=Path)
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--style", default="{look}", help="the prompt, with {look} where the description goes")
parser.add_argument("--only", action="append", help="just this name. Can be used more than once")
parser.add_argument("--again", action="store_true", help="redraw pictures that already exist")
parser.add_argument("--seed", type=int, default=7)
parser.add_argument("--size", type=int, default=512, help="multiple of 16")
parser.add_argument("--memory-limit", type=float, default=9, help="GB. Stops between pictures if MLX has needed more")
args = parser.parse_args()
if "{look}" not in args.style:
    parser.error("--style has to have {look} in it")
if args.size % 16:
    parser.error("--size has to be a multiple of 16")

with open(args.csv, encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))
names = [row["name"] for row in rows]
if len(set(names)) != len(names):
    sys.exit("Two rows have the same name, so one picture would overwrite the other")
if args.only:
    missing = set(args.only) - set(names)
    if missing:
        sys.exit(f"Not in {args.csv}: {', '.join(sorted(missing))}")
    rows = [row for row in rows if row["name"] in args.only]
args.out.mkdir(parents=True, exist_ok=True)
rows = [row for row in rows if args.again or not (args.out / f"{row['name']}.png").exists()]
if not rows:
    sys.exit("Nothing to draw. Use --again to redraw.")

import mlx.core as mx  # noqa: E402 (slow to load, so only once we know there's something to do)
from mflux.models.common.config.model_config import ModelConfig  # noqa: E402
from mflux.models.flux2.variants import Flux2Klein  # noqa: E402

start = time.time()
model = Flux2Klein(quantize=6, model_config=ModelConfig.flux2_klein_4b())
# MLX loads lazily. Without this line the weights are read from disk again for every picture.
mx.eval(model.parameters())
print(f"Model loaded in {time.time() - start:.0f}s", flush=True)

start = time.time()
for done, row in enumerate(rows, 1):
    image = model.generate_image(
        seed=int(row.get("seed") or args.seed), prompt=args.style.replace("{look}", row["look"]),
        num_inference_steps=4, width=args.size, height=args.size,
    )
    # Saved under another name first, so that stopping half way never leaves half a picture.
    unfinished = args.out / "unfinished.png"
    image.save(path=str(unfinished), overwrite=True)
    unfinished.replace(args.out / f"{row['name']}.png")
    each = (time.time() - start) / done
    peak = mx.get_peak_memory() / 1e9
    print(f"{done}/{len(rows)} {row['name']} ({each:.1f}s each, {each * (len(rows) - done) / 60:.0f} minutes to go, peak {peak:.1f} GB)", flush=True)
    if peak > args.memory_limit:
        sys.exit(f"Used more than {args.memory_limit} GB of memory, so stopping")
