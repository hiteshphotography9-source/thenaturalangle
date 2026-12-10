# Reel engine and 14-day batch builder (interiors account)

Used on 10 Dec 2026 to build batch 1 (14 days x reel + carousel + single post). Reuse it every 12 days.

## Per batch
1. Write `plan_<name>.py` (copy `plan_batch1.py`). Per day: theme, cover, 3 frames, 3 thumbs, post, captions, and a reel block (12 images, 3-line hook, music track, 5 captions). Use absolute image paths. No hotel names, no phone, no price.
2. Env: `BATCH_OUT=<dir> PLAN_MODULE=plan_<name> BATCH_START=<first date>`.
3. Carousels and singles: `python3 build_batch.py car` (runs `../scripts/make_content.py` per day). Look at every output.
4. Reels: `python3 build_batch.py cfg`, then `AUDIO_DIR=<dir> python3 run_reel.py <day>` for each day (4 in parallel, about 8 min each).
5. Re-encode reels for upload: `ffmpeg -i reelN.mp4 -c:v libx264 -preset medium -crf 24 -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a copy -movflags +faststart dNN-reel.mp4`.
6. Copy images and reels to `interiors/social/<batch>/`, push to main, wait for the Pages build, then `vidiq_upload_image` / `vidiq_video_upload` with the thenaturalangle.com URL (mcp.vidiq.com and storage hosts are not reachable from the sandbox).
7. Draft and schedule on account 30417939854472455: reel 09:00 IST, carousel 12:00 IST, single 19:00 IST.

## Audio (not committed, licensed)
`AUDIO_DIR` needs `t_calming.mp3 t_elegant.mp3 t_seat.mp3 t_sona.mp3 t_winter.mp3` (music, BPM and start offsets are in `TRK` in the plan) and `whoosh.mp3 impact.mp3 shutter.mp3`. Fetch them again with the Epidemic Sound connector if they are missing. Confirm the licence covers Instagram before posting.

## Fonts
Source Serif Pro (OFL) is in `fonts/`. Inter must exist in `/usr/share/fonts/opentype/inter/`.
