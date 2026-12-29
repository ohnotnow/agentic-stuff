---
name: mflux
description: >
  Make pictures locally on a Mac with mflux and FLUX.2 klein: icons, sprites,
  illustrations, stickers, game art, placeholder images, one picture or a
  thousand. Load it whenever a project needs images generated, or the user
  mentions mflux, Flux, klein, or drawing pictures on this machine, and before
  writing any script that calls mflux. It has tested scripts for drawing a
  batch, removing backgrounds and checking the results, plus the settings and
  prompt wording that worked and the mistakes that cost time.
allowed-tools: "Read,Write,Edit,Bash,Glob,Grep"
version: "0.1.0"
author: "ohnotnow <https://github.com/ohnotnow>"
license: "MIT"
---

# mflux

These notes come from one real job on 2026-12-23: 1,062 cartoon pictures of
food for a web page, then 146 redraws. Everything was measured with mflux
0.25.0 on an M6 Mac mini with 24 GB of memory, unless a line says otherwise.
If mflux is much newer than that, check a claim before you rely on it.

## Before you start

The author keeps the model files on an external drive. `~/bin/mflux-usb` is a
small wrapper script that exports the cache settings, then runs whatever command
you give it. If it exists, put it in front of every mflux command.

If it doesn't exist, leave `mflux-usb` out of the commands here, and mflux uses
its normal cache on the internal disk. To use an external drive, show the user
this script to save and make executable, with their own path:

```
#!/bin/bash
export HF_HUB_CACHE=/path/to/drive/mflux/hub
export HF_XET_CACHE=/path/to/drive/mflux/xet
export MFLUX_CACHE_DIR=/path/to/drive/mflux/cache
export HF_HUB_DISABLE_TELEMETRY=1
export PYTHONUNBUFFERED=1
exec "$@"
```

Without `export` the settings never reach mflux, and it quietly fills the
internal disk.

Use an SSD if there is one. The model loads several times faster from it than from
a portable hard disk, which matters most when making pictures one at a time.

If the wrapper is there:

```
cat ~/bin/mflux-usb                      # shows where the cache is
ls <that folder>/hub                     # is the drive plugged in?
uv tool list | grep '^mflux'             # which version?
memory_pressure | tail -1                # is there 8 GB to spare?
```

- If the wrapper exists, running mflux without it downloads another 6 GB to the
  internal disk.
- Don't set the cache variables yourself in a command (the author has a hook
  that blocks it). If the wrapper needs changing, ask.
- There is no command called `mflux`. There are many, such as
  `mflux-generate-flux2`. `mflux-usb mflux-generate-flux2 --help` is accurate.
- If the drive isn't there, stop and ask the user to plug it in.
- If mflux isn't installed, ask before running `uv tool install mflux`.

## Which model

Use FLUX.2 klein 4B, 6-bit, 4 steps, 512 x 512. It's a 6.2 GB download the first
time, and is already on the author's drive.

- The 4B is Apache 2.0, so the pictures can be used anywhere. The FLUX.2 klein
  9B licence is non-commercial. So is FLUX 3 Image Klein's, apart from an
  exception for users with revenue under US$5 million, and its definition of
  personal use excludes anything connected to a job. Read the licence before
  using either. (Checked on Hugging Face, 2026-12-23. Neither was tried here.)
- In Python, always pass `quantize=6`. With no `quantize`, the Python API
  downloads the full-size original weights. The command line behaves
  differently: with no `-q` it picks a level from the Mac's memory, which is
  6-bit on 24 GB. (Read from the mflux code, not tried.)

## One picture

```
mflux-usb mflux-generate-flux2 --model flux2-klein-4b -q 6 --steps 4 \
  --width 512 --height 512 --seed 7 --output out.png --prompt "..."
```

This took 13 to 16 seconds with the model on a USB SSD (2026-12-29), and 81 seconds
from a USB hard disk. Most of it is loading, which happens again for every picture.
For two or more, use the
script below.

## More than one picture

Use `scripts/draw.py` from this skill. The command line loads the model again
on every run. The script loads it once.

```
S=~/.claude/skills/mflux/scripts
PY="$(uv tool dir)/mflux/bin/python"
caffeinate -i mflux-usb "$PY" $S/draw.py looks.csv --out drawings \
  --style "A charming picture book illustration of {look}. ..."
```

`looks.csv` has the columns `name` and `look`, and optionally `seed`. Pictures
that exist are skipped, so stopping and restarting is safe. To redraw one, use
`--only NAME --again`.

What to expect:

- **Loading:** about 11 seconds from a USB SSD, or 80 to 110 from a USB hard disk.
- **Drawing:** about 4.3 seconds a picture. 1,059 took about 70 minutes.
- **Memory:** 7.5 GB at most.
- For a long run, start it in the background, read its output file for
  progress, and tell the user to leave the drive plugged in. `caffeinate -i`
  keeps the Mac awake.

### If you write your own script

**Call `mx.eval(model.parameters())` straight after loading.** MLX loads
lazily. Without that line the script says "loaded in 1.5s" and then reads the
weights from the drive again for every picture. From the hard disk, it took 51 seconds a picture
without the line and 4.3 with it. The sign is a first step of about 48 seconds
followed by three quick ones, with the drive reading steadily at 70 MB/s in
`iostat`.

**Measure memory with `mx.get_peak_memory()`.** The process size from `ps`
misses most of what MLX uses: it said 1.7 GB when MLX had used 6.5. A watchdog
that polls `ps` won't protect the Mac. `draw.py` checks MLX's own figure
between pictures and stops above 9 GB.

Anything above 1024, another model or another quantisation is untested. Draw one
picture, look at the peak it prints, then do the rest.

### Choosing a size

The same four subjects, style and seed at each size (2026-12-25):

| Size | Seconds each | Peak memory | What it looks like |
|---|---|---|---|
| 256 | 2.2 | 7.5 GB | Thick outlines, flat colour. Simple objects are fine, faces are smudged |
| 512 | 4.4 | 7.5 GB | Bold outlines, flat colour, clean faces |
| 768 | 9.5 | 7.6 GB | Slightly thinner outlines, more shading |
| 1024 | 16 | 8.0 GB | Thin outlines, watercolour texture, finer detail |

- **The size changes the drawing style, even with the same prompt.** Draw a whole
  set at one size, and choose the style from samples at the size you'll use.
- The same seed at another size gives a similar layout, but it's a different
  picture. The 512 stack of three cakes had four, and the other sizes had three.
  Don't approve a picture at 512 and expect the same one at 1024.
- 512 is the best default for small web pictures. Use 1024 for something seen
  large, or when the softer look suits it. A thousand would take about 4.5 hours.
- `cut-out.py` worked at 256 and 1024 without changes.
- Wide pictures work: 1024 x 576 centred the subject with empty space at the
  sides. `draw.py` only does squares, so use the command line for those.

## Getting good pictures

**Try a dozen first.** Choose awkward ones, draw them in two or three styles,
and put them on a page for the user to choose from. On the food job the style
everyone expected to win (glossy gummy sweets) gave mostly orange blobs, and
picture book won easily. It takes a few minutes.

**Keep what it looks like apart from how it's drawn.** The description goes in
the CSV and the style goes in `--style`. Then a set matches, and changing the
style is one line. This style worked, and its outlines cut out cleanly:

> A charming picture book illustration of {look}. Bold dark outlines, simple
> shapes, warm true to life colours, soft shading, clearly recognisable to a
> young child. Centred, the whole thing in view with space around it, plain
> pure white background. No text, no letters.

**Describe what is visible.** The model doesn't know what unusual things are,
so a name on its own isn't enough. This mattered more than anything else.

| Said | Got | Worked |
|---|---|---|
| flat currant cakes cooked on a hot stone | jam tarts | a stack of three flat, round griddle cakes, pale gold, dotted with dark raisins, dusted with sugar |
| shaped like a floppy elephant's ear | an elephant's head made of pastry | a big thin wavy round with one side gathered into a fold like a fan |
| half-moon shaped flatbread | a moon with a bite out of it | a flat half-circle of stuffed flatbread, one corner torn off |
| a chocolate bar with four long fingers | a box of human fingers | a flat rectangular bar divided into four long raised strips |
| a drink, a bit like apple | a glass with an apple stalk | a tall glass of dark brown fizzy drink with little bubbles and ice cubes |

- It takes comparisons literally. Use shape, colour, size, surface and what is
  showing where it's cut or bitten.
- Give numbers: "three", "one horse with one head". Without that, riders on
  horses came out with a head at each end.
- Say what isn't there if it would guess wrong: "solid, with no holes".
- Leave out plates and bowls when the picture will be small.
- **Say what people look like.** Left alone, the model made nearly everyone
  white, including Burundi's royal drummers. Look for this when you check.
- Mark descriptions you are guessing at, so the user can correct them.
- A few things never came right, even reworded: a tapir stayed a pig. After two
  tries, tell the user.

A new seed gives a different version of the same idea. If the idea is wrong,
change the words.

## Checking them

Look at every picture. A sample of 80 suggested about 80 duds in 1,062, and
checking all of them led to 127 redraws, then 19 more.

```
"$PY" $S/contact-sheet.py drawings sheet0.png --start 0 --count 80
```

Read each sheet, list the duds, reword them in the CSV, then move the old
pictures aside and run `draw.py` again. It draws only the missing ones.

## See-through backgrounds

```
"$PY" $S/cut-out.py drawings pictures --size 256
"$PY" $S/contact-sheet.py pictures cut.png --background "#ff3df0"
```

This needs a plain white background in the prompt. 1,062 pictures took 81
seconds and came to 16 MB as 256-pixel webp files.

- Check on bright pink. White parts inside the subject can be cut out by
  mistake: a zebra lost its stripes. Rerun with `--solid NAME` for those (23
  of 1,062 needed it). `--all` redoes everything, so give it the whole list of
  `--solid` names again.
- Scenes such as a sunset or a lake keep their background and stay rectangular.
- If you change the script, keep OpenCV's `connectedComponentsWithStats`. A
  version that flood-filled patch by patch with Pillow was still running after
  ten minutes.
- Run these two scripts with mflux's own Python as shown. It already has
  Pillow, numpy and OpenCV, so there is nothing to install.

## Before publishing

- The PNGs from mflux contain the full prompt, seed and settings. That's useful
  for redrawing, but check there is nothing private in the prompt before
  sharing them. `cut-out.py` leaves the prompt out of its webp files.
- Keep the full-size `drawings/` out of git, and commit the small ones and the
  CSV. Tell the user the originals are only on their machine.

## Where this came from

The [fancy-true-size-of](https://github.com/ohnotnow/fancy-true-size-of)
project has the original versions of the scripts
(`scripts/draw.py`, `scripts/cut-out.py`) and all 1,062 descriptions
(`data/looks.csv`), which are good examples of wording.
