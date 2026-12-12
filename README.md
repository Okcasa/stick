# stick

Cut one 16:9 YouTube video into vertical parts for TikTok and Instagram Reels,
in the style of the account `mr.beng`. No Shorts.

Each part looks like this:

- `PART n` in yellow with a thick black outline, near the top
- the video title under it, white caps, one line
- the real 16:9 frame across the middle, full width
- the same frame, blown up, blurred and darkened above and below
- no captions, original audio, empty title, credit in the comments

## Use

```bash
python cut.py --src SOURCE.mp4 --title "WHAT IF YOU GREW UP IN 100X GRAVITY?" \
              --part-len 300 --out ./out/NAME
```

Needs `ffmpeg` on the path and Python with Pillow. If the machine's own Python
has no Pillow, use a virtual environment.

Options:

| Option | What it does |
|---|---|
| `--parts 4` | split into 4 equal parts |
| `--part-len 300` | fixed 5:00 per part instead |
| `--only 2,3` | render only some parts, numbering keeps its meaning |
| `--start 12` | skip an intro in the source |
| `--crf 20` | quality; lower is bigger and cleaner (default 20) |

Output is `out/part_1.mp4`, `out/part_2.mp4`, ... at 1080x1920, 30 fps,
H.264 + AAC. The header PNGs stay in `out/_header/`.

## Files

- `cut.py` — the cutter
- `PLAYBOOK.md` — the measured frame numbers, the font match, publishing steps,
  and the copyright risk
- `fonts/` — Luckiest Guy (in use), Anton (spare)

## State

See `HANDOFF.md`.
