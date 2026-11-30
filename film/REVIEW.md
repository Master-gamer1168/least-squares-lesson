# REVIEW: Least Squares (HyperFrames build of storyline A)

## Creative calls
- **Storyline A, "One Picture, Two Spaces",** adapted for a viewer new to the topic. The example changed from the abstract (0,6),(1,0),(2,0)
  to **study hours vs. test score**: (1,63), (2,64), (3,83). The numbers were picked so every answer is a whole number:
  C = 50, D = 10, e = (3, −6, 3), total squared error 54. The perpendicular checks are 3 − 6 + 3 = 0 and 3 − 12 + 9 = 0.
- **Narration:** Voicebox, profile "Michael" (Kokoro am_michael), chosen as the most conversational of the three top-rated male
  presets. Samples of Michael, Fenrir and Puck are in `../hyperframes/voice-samples/`. The script is in `tools/voice.py`; edit a
  line and rerun it to re-record only that line, then update the scene timings to match.
- **3D scale:** in ℝ³, b = (63, 64, 83) sits only 7.35 units from the plane while being 123 units long. So the space scene starts
  wide (b looks like it lies on the plane) and then zooms to b's tip, where the gap shows. The film uses that zoom as the beat
  where "b sticks out of the plane".
- **Not built:** storyline B ("Is My Aim Getting Better?", stats card, 60–90 s) and storyline C ("The Shadow", 3D lamp and pencil).
  Both are in `../hyperframes/STORYLINES.md`.

## Measured vs. looked at
- `check`: ok (lint, runtime, layout, contrast, audio sources).
- Looked at: review beats, phone sheet, and the frames at each fix (x-hat glyph, carry into the space scene, outro gap).
- **Sound was measured, not heard:** effects are placed by their measured peak times; the voice was not listened to end to end.
- No music: HeyGen isn't signed in, and its music catalog needs that sign-in. To add a bed later, run `npx hyperframes auth login`,
  then ask for one.

## Weakest shot
- **Space scene, first 6 s:** only the b column is on screen while "Stack the three scores into a single arrow" plays. With more
  time, the three score labels would fly off the plot and stack into the column.
- **Normal scene:** the 3D still on the left barely moves (slow orbit) while the algebra plays on the right.

## Warnings kept on purpose
- **7 × `dead_stretch` (3–4 s holds):** these are moments where the narration explains a picture that is already complete
  (for example, the total of 54, the normal equation box, the final card). Adding motion there would compete with the voice.
- **`container_overflow` (info):** the 3D group is clipped to the left half by design.
