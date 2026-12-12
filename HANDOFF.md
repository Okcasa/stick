# Handoff — stick

Written 2026-12-12.

## What this is

A small tool that cuts one long 16:9 YouTube video into vertical parts for
TikTok and Instagram Reels, in the style of the account `mr.beng`. It lives
apart from the manhwa project on purpose: this is a separate job.

## What is measured and copied

The header sizes came from a real upload of that account, frame by frame:

| Thing | Value |
|---|---|
| `PART n` letter height | 76 px on a 1080 wide frame |
| Gap between letters | 6 px |
| Black outline | 8 px |
| `PART n` ink top | y 394, word 305 px wide, centred |
| Title letter height | 40 px, 5 px outline, ink top y 513 |
| Part length in the reference | 4:25 |

The exact font cannot be read from a video. 13 free fonts were tested by shape
and by width; **Luckiest Guy** was closest, so `cut.py` uses it.

## State

- `cut.py` works and has cut one real video end to end.
- First video: *What if you grew up in 100x gravity?* (18:54, 1080p).
  Four parts of 4:43 were rendered first; the header was too big in those.
  Then a 5:00 part 1 with the correct header was rendered and checked.
- Parts 2 to 4 of the 5:00 version are **not rendered yet**.
- Renders are not in this repo (they are output, and large).

## Open

1. Render the remaining parts: `--part-len 300 --only 2,3,4`.
2. The credit comment needs the original channel name. The downloaded file has
   no channel name in it, so the owner must supply it.
3. Posting is manual: one part per day, `part 1` … at the front of the caption.

## Speed

On a 4 core 1.1 GHz laptop with 2 GB memory, one 5 minute part takes about
20 minutes. A faster laptop, or hardware encoding, cuts that a lot. Do not run
two parts at once on a low memory machine.

## Rules

- One render at a time.
- Never delete an old render; use a new folder or a new name.
- Commit code and documents only, not video.

## The risk

The footage belongs to the original channel. Credit does not transfer
copyright. Content ID can claim, mute or remove the upload, and repeat claims
can cost the account. See `PLAYBOOK.md` for the two ways to lower the risk.
