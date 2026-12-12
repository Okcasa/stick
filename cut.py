#!/usr/bin/env python3
"""Cut a 16:9 YouTube video into vertical parts, the way mr.beng does it.

The build is one frame recipe, repeated for every part:

    top      blurred + darkened copy of the same frame (fills 1080x1920)
    18%      header: "PART n" in yellow, the video title under it in white
    middle   the real 16:9 frame at full width, centred
    bottom   blurred copy again

Audio stays as the original. Nothing is re-timed, no captions are burned in.

Usage
    python cut.py --src video.mp4 --title "WHAT IF YOU GREW UP IN 100X GRAVITY?" \
                  --parts 4 --out ./out

    --parts 4        make 4 equal parts
    --part-len 265   or set a fixed length per part, in seconds
    --start 12       skip the intro of the source
    --crf 20         quality (lower = bigger file)

Output: out/part_1.mp4, out/part_2.mp4 ... 1080x1920, 30 fps, H.264 + AAC.
"""
import argparse
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_BIG = f'{HERE}/fonts/LuckiestGuy-Regular.ttf'
FONT_FALLBACK = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
W, H = 1080, 1920

# Numbers measured on a real mr.beng part (1080 wide): capital height 76 px,
# 8 px black outline, 6 px gap between letters, ink top at y 394. Title: capital
# height 40 px, 5 px outline, ink top at y 513, whole line 906 px wide.
PART_SIZE = 105
PART_TOP = 394
PART_TRACK = 6
PART_STROKE = 8
TITLE_SIZE = 52
TITLE_TOP = 513
TITLE_STROKE = 5
TITLE_MAX_W = 1040
TITLE_MIN_SIZE = 40


def probe(src):
    out = subprocess.run(
        ['ffprobe', '-v', 'error', '-print_format', 'json',
         '-show_format', '-show_streams', src],
        capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    return float(j['format']['duration']), v['width'], v['height']


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype(FONT_FALLBACK, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=fnt) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def ink_top_offset(fnt, text, track=0):
    """How far the ink starts below the drawing y, so the ink can be placed exactly."""
    probe = Image.new('L', (W, 400), 0)
    pd = ImageDraw.Draw(probe)
    x = 10
    for ch in text:
        pd.text((x, 100), ch, font=fnt, fill=255)
        x += pd.textlength(ch, font=fnt) + track
    box = probe.getbbox()
    return (box[1] - 100) if box else 0


def tracked(d, text, fnt, y, track, fill, stroke, stroke_fill):
    """Draw the text with extra space between characters, centred on x."""
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = (W - total) / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=fnt, fill=fill, stroke_width=stroke,
               stroke_fill=stroke_fill)
        x += w + track
    return total


def header(part, n_parts, title, path):
    """Transparent 1080x1920 sheet with the part label and the title."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if n_parts > 1:
        big = font(FONT_BIG, PART_SIZE)
        label = f'PART {part}'
        # ink_top_offset is measured on the fill, so the fill lands on PART_TOP
        y = PART_TOP - ink_top_offset(big, label, PART_TRACK)
        tracked(d, label, big, y, PART_TRACK, (255, 205, 20, 255),
                PART_STROKE, (0, 0, 0, 255))

    # one line if it can be made to fit, otherwise two lines at a smaller size
    text = title.upper()
    size = TITLE_SIZE
    while size > TITLE_MIN_SIZE and d.textlength(text, font=font(FONT_BIG, size)) > TITLE_MAX_W:
        size -= 2
    small = font(FONT_BIG, size)
    lines = [text] if d.textlength(text, font=small) <= TITLE_MAX_W else wrap(d, text, small, TITLE_MAX_W)
    y = TITLE_TOP
    for line in lines:
        off = ink_top_offset(small, line)
        tw = d.textlength(line, font=small)
        d.text(((W - tw) / 2, y - off), line, font=small,
               fill=(255, 255, 255, 255), stroke_width=TITLE_STROKE,
               stroke_fill=(0, 0, 0, 255))
        y += round(size * 1.22)
    im.save(path)
    return path


def render(src, start, dur, hdr, out, crf):
    """One part. Blurred fill from a small copy, so the CPU stays low."""
    fc = (
        # background: fill the frame, blur at low res, keep it dark
        '[0:v]scale=1080:1920:force_original_aspect_ratio=increase,'
        'crop=1080:1920,scale=270:480,gblur=sigma=12,'
        'scale=1080:1920,eq=brightness=-0.07:saturation=0.85[bg];'
        # the real frame, full width, sits centred
        '[0:v]scale=1080:-2[fg];'
        '[bg][fg]overlay=(W-w)/2:(H-h)/2[b];'
        '[b][1:v]overlay=0:0:format=auto,format=yuv420p[v]'
    )
    cmd = ['ffmpeg', '-v', 'error', '-y',
           '-ss', str(start), '-t', str(dur), '-i', src,
           '-loop', '1', '-framerate', '30', '-i', hdr,
           '-filter_complex', fc, '-map', '[v]', '-map', '0:a:0?',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', str(crf),
           '-pix_fmt', 'yuv420p', '-r', '30',
           '-c:a', 'aac', '-b:a', '192k', '-ac', '2',
           '-movflags', '+faststart', '-shortest', out]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--title', required=True)
    ap.add_argument('--out', default='out')
    ap.add_argument('--parts', type=int, default=4)
    ap.add_argument('--part-len', type=float, default=0)
    ap.add_argument('--start', type=float, default=0)
    ap.add_argument('--crf', type=int, default=20)
    ap.add_argument('--only', default='',
                    help='render only these part numbers, e.g. 1 or 1,3')
    a = ap.parse_args()

    total, sw, sh = probe(a.src)
    usable = total - a.start
    if a.part_len:
        n = max(1, math.ceil(usable / a.part_len))
        lens = [a.part_len] * n
        lens[-1] = usable - a.part_len * (n - 1)
    else:
        n = a.parts
        lens = [usable / n] * n

    os.makedirs(a.out, exist_ok=True)
    tmp = os.path.join(a.out, '_header')
    os.makedirs(tmp, exist_ok=True)
    print(f'source {sw}x{sh} {total:.1f}s -> {n} parts of {lens[0]:.0f}s')
    t = a.start
    only = {int(p) for p in a.only.split(',') if p.strip()} if a.only else None
    for i, dur in enumerate(lens, 1):
        if only and i not in only:
            t += dur
            continue
        hdr = header(i, n, a.title, f'{tmp}/h{i}.png')
        out = os.path.join(a.out, f'part_{i}.mp4')
        print(f'part {i}/{n}: {t:.0f}s + {dur:.0f}s -> {out}', flush=True)
        render(a.src, t, dur, hdr, out, a.crf)
        t += dur
    print('done')


if __name__ == '__main__':
    sys.exit(main())
