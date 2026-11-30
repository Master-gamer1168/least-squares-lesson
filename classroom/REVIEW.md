# REVIEW: Least Squares in the Classroom

## Creative calls
- A companion to `../film`: the same chalkboard look, colour per object and narrator (Voicebox "Michael").
  It's built as one diagram per step of the lesson plan (survey → stack → fit → curve → plane → warnings → recap),
  so it doubles as the teacher's run sheet.
- **The data is illustrative and labelled that way on screen.** It's 30 seeded students from `tools/make_data.py`.
  The habits and their effects were chosen to show each idea: practice problems explain the scores better
  than hours, sleep has a sweet spot, and two habits together beat one. To show your real class instead,
  replace the rows in `assets/data.js` (keep the same keys: h, p, d, s, y). The fits, bars and plane redraw
  themselves, but three on-screen numbers are typed into the scenes and must be edited by hand:
  the error totals in `compositions/single.html`, "≈ 7.3 h" in `compositions/curve.html`, and the 61% / 53% in
  `compositions/multi.html`.
- The sleep peak is said as "just past seven hours" because the illustrative fit peaks at 7.26 h.

## Measured vs. looked at
- `check`: ok, 0 errors.
- Looked at: the review beats sheet, plus re-snapshots of every fix (intro script bug, empty scene openings, survey brackets).
- Sound is placed by measured peak times and was not listened to.

## Weakest shot
- `multi`: the plane is drawn without depth sorting, so where points sit below the plane, their stalks
  read through it. With more time, the points and stalks would be split by side and drawn in order.

## Warnings kept on purpose
- 8 × `dead_stretch`: holds where the narration explains a finished picture (the bars comparison, the causal diagram).
- 1 × `text_below_floor`: a superscript 2 inside the A matrix (about 30 px with its base glyph).
- `connector_detached` (info): the causal-diagram arrows end near text labels rather than on boxes, by design (no boxes).
