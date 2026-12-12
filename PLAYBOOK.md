# stickanis — cut one YouTube video into vertical parts

New job, started 2026-12-12. The model account is `mr.beng`: one long 16:9
video, cut into vertical parts for TikTok and Instagram Reels. No Shorts.

Reference measured from `snaptik_7718128121953766686_hd.mp4` (a real upload,
1080x1920, 30 fps, 4:25 long).

## The frame, measured on a real part (1080 wide frame)

| Thing | Value |
|---|---|
| Format | 1080x1920, 30 fps, H.264 + AAC stereo |
| `PART n` letter height | **76 px** |
| Gap between letters | **6 px** (the font is squeezed tighter than normal, so add 5–8 px) |
| Black outline on `PART n` | **8 px** |
| `PART n` ink top | y **394**, whole word 305 px wide, centred |
| Title letter height | **40 px**, 5 px outline, ink top y **513**, line 906 px wide |
| Middle band | the real 16:9 frame at full width, centred |
| Top and bottom | the same frame, blown up, blurred (sigma 12) and darkened (brightness −0.07) |
| Captions | none |
| Audio | the original video's audio, not re-timed |
| Title field | empty |
| Credit | in the comments, naming the original channel |

## The font

The exact font cannot be read out of a video, so it was matched by shape and by
width. 13 free fonts were tested against the reference letters. **Luckiest Guy**
is the closest: at the same letter height the title line comes out 4% wider and
the `PART n` word 3% narrower. Lilita One, Baloo 2 ExtraBold and Passion One
Bold were close in shape but clearly wider. `fonts/LuckiestGuy-Regular.ttf` is
therefore the one in use, with `Anton-Regular.ttf` kept as a spare.

## Use

```bash
cd /home/okcasa55/clipforge/stickanis

# equal parts
../manwha/tools/venv/bin/python cut.py \
  --src /path/to/source_16x9.mp4 \
  --title "WHAT IF YOU GREW UP IN 100X GRAVITY?" \
  --parts 4 --out ./out

# fixed part length (5:00), the setting used for the first real cut
... --part-len 300 --out ./out/gravity_v2

# only some parts of the set, numbering keeps its meaning
... --part-len 300 --only 2,3,4 --out ./out/gravity_v2

# skip an intro in the source
... --start 12
```

The laptop's own Python has no Pillow. Always run `cut.py` with
`../manwha/tools/venv/bin/python`.

`--parts 1` gives one file with the header but no `PART` label.
`--crf 20` is the default; lower is bigger and cleaner. Part length does not
change quality, only the cut points.

Output: `out/part_1.mp4`, `out/part_2.mp4`, ... The header PNGs stay in
`out/_header/`, so a part can be re-rendered alone. `out/` is ignored by git.

## Render speed on this machine (measured)

4 cores at 1.1 GHz, 2 GB memory, no usable graphics chip. One 5 minute part
takes about **20 minutes**. A 19 minute source needs about 70 to 80 minutes for
four parts. Two parts at once is not safe here because of the memory.

## Publishing, as the reference account does it

1. Upload one part per day, in order. The header says which part it is.
2. Leave the title empty.
3. Put the credit in the first comment: channel name plus the video title.
   Pin it.
4. Keep 3–5 hashtags in the description. An empty description is what the
   reference does; a few tags do not hurt.

## The risk, said plainly

The footage belongs to the original channel. Credit does not transfer
copyright. Content ID can claim the upload, mute the audio, or take it down,
and repeat claims can cost the account. The reference account is doing it and
is getting views, but that is not permission.

Two ways to lower the risk:
- Use videos released under Creative Commons or with the creator's written yes.
- Ask the original channel for permission. Many small channels say yes to a
  credit and a link.

## First real cut — state

Source: *What if you grew up in 100x gravity?*, 18:54, 1920x1080, 30 fps, no
intro and no end card to trim.

| Folder | What | State |
|---|---|---|
| `out/gravity/` | 4 parts of 4:43, first build | done, header 42% too big |
| `out/gravity_v2/` | 5:00 parts, reference-accurate header | part 1 done, parts 2–4 not rendered |

With `--part-len 300` the four parts come out 5:00, 5:00, 5:00 and 3:54, because
the source is 18:54.
