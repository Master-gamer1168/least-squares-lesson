# Least Squares: three storylines

The one idea: **when Ax = b has no solution, the best x makes the error perpendicular to the column space, which gives AᵀAx̂ = Aᵀb.**
What the viewer should remember: *"The best answer is the shadow, the point where the miss goes straight down."*

All three use the same worked example, with numbers from the existing `explanation.md`: the points (0,6), (1,0), (2,0) → b = 5 − 3t, e = (1, −2, 1), ‖e‖² = 6.

---

## A. One Picture, Two Spaces (recommended: the closest to 3Blue1Brown, with one example carried through every step)

**Device:** one diagram that grows. **Form:** one frame that rebuilds itself and never cuts.
The three points and a failing line sit on a chalk-grey board. Then the plot transforms: its three vertical misses swing up to become the x, y and z axes of ℝ³, the data becomes the vector b, and the possible lines become a plane. The viewer watches the 2D picture turn into the 3D one, sees the error drop straight down onto the plane, and then watches the normal equation write itself out of that right angle.

- **First 2 s:** three yellow dots are already on screen. A blue line pivots, passes through two of them, misses the third, and "0 = 6" is stamped in red beside it.
- **Beats:** the impossible line → Ax = b read by columns → plot morphs into ℝ³ (residuals become axes) → b sticks off the plane → a point slides around the plane while ‖e‖ counts down → it lands on the projection p and a right angle snaps in → Aᵀe = 0 → AᵀAx̂ = Aᵀb → numbers give 5 − 3t → misses become squares with total area 6 → 60 noisy points and a parabola → closing line.
- **Look:** slate ground (#16181d) with diagrams filling the frame, not floating small. Thin chalk lines, a serif for the math, one accent colour per object (b yellow, error red, columns blue and green).
- **Sound:** narration drives the timing, over a sparse piano bed, with a soft tick each time a part is named and a low "thunk" when the right angle locks in.
- **Length:** 2.5–3.5 min.

## B. Is My Aim Getting Better?

**Device:** a moment in someone's day. **Form:** an object-to-object chain, where each shot ends on the thing that opens the next.
A generic battle-royale post-match stats card (no game branding) shows eliminations over five sessions: 1, 2, 2, 3, 4. The player wants to know if they're improving, but the dots won't line up. The stats card turns into a plot, the misses turn into squares, the squares turn into a single error vector, and the answer arrives: **+0.7 eliminations per session**. Then the film zooms out to the same equation running everywhere else.

- **First 2 s:** a stats card slams in reading "SESSION 5 · 4 ELIMS", and a question types itself underneath: "am I actually getting better?"
- **Beats:** stats card → dots on a plot → no line fits → squares → wiggle the line, area grows → normal equation → slope 0.7 → the same equation in GPS, regression and mesh simplification → "the best line is the shadow".
- **Look:** a bright HUD world (deep violet ground, chunky condensed type, electric-cyan accent) that gives way to the clean math board when the theory starts.
- **Sound:** a punchy synth bed, UI blips on each card, and a riser into the payoff number.
- **Length:** 60–90 s. It goes lighter on theory and skips the 3D column-space section.

## C. The Shadow (the bold one)

**Device:** the object is the explanation. **Form:** a flight through one 3D world.
A lit tabletop scene in 3D. b is a pencil hovering above a sheet of glass, and the glass is the column space. A desk lamp swings around, and the pencil's shadow on the glass is Ax. A red thread from the pencil tip to the shadow tip is the error. As the lamp moves the thread stretches and shrinks, and it's shortest only when the lamp is directly overhead. The camera then dives under the glass, where it turns out to be etched with the data plot.

- **First 2 s:** a lamp clicks on, and a pencil's long, slanted shadow falls across a glass sheet.
- **Beats:** pencil and glass → the lamp swings, the thread changes length → the lamp goes overhead, the thread is shortest and perpendicular → the glass shows the equations Aᵀe = 0 → AᵀAx̂ = Aᵀb → the camera dives under the glass: the etched plot, the line, the squares → closing line.
- **Look:** warm desk light on dark walnut, frosted glass, graphite. The math is etched into the glass rather than overlaid on top.
- **Sound:** room tone, the lamp click, a soft creak when the lamp swings, and a sustained string note while the thread shortens.
- **Length:** about 2 min. It's the most striking of the three, but the 3D build is the riskiest to get mathematically exact.

---

**Assumptions:** 1920×1080 at 30 fps, narrated, with music and sound effects. The narration uses the free macOS voice already used in the matplotlib version; a paid HeyGen voice is an option if you want a more natural voice. Music and sound effects come from free local sources unless you ask for catalog tracks. The lengths are the ranges given above.
