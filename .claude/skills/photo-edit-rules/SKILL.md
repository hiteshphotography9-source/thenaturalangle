---
name: photo-edit-rules
description: Mandatory rules and colour check for every property, hotel or interior photo edit by The Natural Angle. Use before editing, before uploading photos to Drive or the website, and before sending any client link.
---

# Photo edit rules

Why this exists: wood, curtains and walls can slowly lose their real colour during editing, and it is easy to miss
unless every edit is compared with the camera photo.

## The rules

1. **Compare with the camera, never with an earlier edit.** Every edited photo is checked against the camera's own photo of the same frame.
2. **Real colours stay real.** Wood, curtains, sofa, wall paint and tiles keep their colour. Brighten, do not repaint.
   Correct white balance with one setting for the whole photo. Never force every wall to the same white: a cream wall stays cream.
   Generic RAW converters can turn red-brown wood olive before any editing starts. Learn the colour from the camera's own JPEG
   inside the RAW file, then brighten. Wood hue must stay within about 5 degrees of the camera.
   Keep highlights and depth too: under 1% of the photo burnt white, lamp and window detail from the darker bracket, and blacks as deep as the camera's.
3. **Three samples first.** One bright room, one room with a lot of wood, one with lamps on. Edit the rest only after Hitesh approves the samples.
4. **Run the check on every photo before upload.** A FAIL is not sent. Fix it, or Hitesh accepts that photo by name.
5. **Look at the side-by-side sheet, every photo.** The numbers miss things. Check wood, curtains, one shade per wall and ceiling, lamp detail, noise, tilt, leftover cables.
6. **The website follows the same check.** No photo goes on the website without passing it.
7. **One live version per client.** Name one folder FINAL. Do not share trial versions.
8. **Changes to reality are declared.** New sky, dusk to day, new bedding, added plants or furniture: the client is told, and the original is kept.
9. **Report honestly.** Say how many photos were checked, how many failed and what was not checked. Never write "all checked" for a sample.

## The check

    python3 .claude/skills/photo-edit-rules/check_colours.py EDITED_FOLDER CAMERA_FOLDER OUT_FOLDER

CAMERA_FOLDER holds JPEG previews of the RAW files, all brackets, about 900 px wide or larger. Needs `opencv-python` and `numpy`.
It writes `report.csv` and `sheet_*.jpg` (camera left, edit right) and ends with exit code 1 if any photo fails.

| Result | Meaning |
|---|---|
| FAIL | Wood or warm colours lost their red, colour is badly faded, or a large area is burnt white |
| LOOK | Borderline, a strong cast, crushed shadows, or no camera match. Decide by eye |
| OK | Numbers are fine. Still look at the sheet |

Known false alarms: dusk turned into day, photos where people or objects moved or were removed, and "colour faded" alone
when a strong yellow lamp cast was correctly removed. Then check by eye that wood, fabric and lamp glow are still there.
