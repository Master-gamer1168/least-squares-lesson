# SPEC: Least Squares, the shadow of the data (storyline A, "One Picture, Two Spaces")

GOAL:    A viewer who has never heard of least squares can say "when no line fits, the best one makes the
         error perpendicular, and that gives AᵀAx̂ = Aᵀb", and remembers "the best answer is the shadow".
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps.
TIME:    184.66 s x 30 = 5540 frames. The narration (Voicebox profile "Michael", Kokoro am_michael) is
         the clock. Scenes: plot 43.27 · squares 23.87 · space 37.75 · normal 33.30 · solve 23.20 ·
         outro 23.27. Beat times are in tools/voice-timing.json.

LOOK:    The medium is a chalkboard. Ground slate #171A1F with 4% static fibre noise. Chalk ink #ECEEE8,
         muted chalk #8A9099. Each object has one colour for the whole film:
           data / b / scores  #F4C542 (yellow)
           error e / misses   #FF6B5B (red)
           model / line / plane / predictions  #A99BFF (lavender)
           column of ones a₁  #5EC8E8 (blue)    column of hours a₂  #8FD17E (green)
         Math: EB Garamond 56–64 px, italic for variables. Labels: Inter 400, 30 px, muted chalk.
         Titles: EB Garamond 76 px. No text under 28 px.
         Strokes are chalk: 3 px axes, 5 px lines, 6 px arrows, round caps. No shadows, glow or blur halos.
OBJECTS: Home stage plot: x (hours 0–3.5) spans px 170→1050, y (score 40–90) spans px 940→140, so
         16 px = 1 point on both axes. That makes the error squares true squares.
         Data points: (1,63) (2,64) (3,83), 13 px yellow dots. Right panel: x 1180–1800.
         3D world: ℝ³ is drawn as a floor (the column-space plane, lavender, 12% fill with a grid) viewed
         20° above its surface, with the normal n = (1,−2,1)/√6 pointing up the screen. b sticks up from
         the floor, and its shadow p = (60,70,80) lies on the floor.
MOTION:  Arrivals expo.out 0.5 s; chalk draw-on of lines with stroke-dashoffset, power2.inOut 0.6–0.9 s;
         the line's dials (C, D) move power2.inOut 1.1 s; camera zoom power2.inOut 2.2 s;
         exits 0.25 s power2.in. Math appears per term, 0.08 s apart, blur 6 px → 0.
         A landed title or equation is dead still.
SHOTS:
  plot    0–43.3   axes already drawn at frame 0; the dots pop on "sixty-three / sixty-four / eighty-three";
                   the line appears on "straight line"; dials C and D on the right steer it through each pair
                   in turn, and the missed point flashes red; the three equations appear one per point;
                   "no solution" is stamped in red; then the solution question is struck through and
                   "what is the best we can do?" is written over it.
  squares 0–23.9   same plot, trial line C=52, D=8; red misses on "misses"; misses grow into squares on
                   "square each"; a live total; the line wiggles on "Wiggle" and settles at C=50, D=10,
                   total 54.
  space   0–37.8   the column [63 64 83] carries across from the scores and becomes arrow b in ℝ³ (wide shot);
                   the prediction arrow (60,68,76); the floor plane fades in on "flat plane"; the camera
                   zooms to b's tip on "sticks out"; the red error from the prediction to b; the prediction
                   slides to the shadow p on "drop straight"; the right angle locks (bass impact).
  normal  0–33.3   left: zoomed 3D still with e and the column directions; right: a 2D dot-product sketch,
                   then e·a₁ = 0 and e·a₂ = 0, then A, then Aᵀe = 0, Aᵀ(b − Ax̂) = 0, and the boxed
                   AᵀAx̂ = Aᵀb (riser into impact, once in the film).
  solve   0–23.2   plot returns on the left; AᵀA = [3 6; 6 14], Aᵀb = [210; 440] → x̂ = (50, 10); the line
                   50 + 10t draws; misses 3, −6, 3; the checks 3 − 6 + 3 = 0 and 3 − 12 + 9 = 0, each ticked.
  outro   0–23.3   1000 seeded points rain in with their fitted line; closing line plus the normal equation
                   hold for 2.5 s or more.
SOUND:   The voice at volume 1. No music: HeyGen is not signed in, and the music catalog needs that
         sign-in. Bundled effects, 3–6 dB under the voice: pop on each data dot, whoosh-short on the
         scene carries, impact-bass on the right angle, riser plus impact on the normal equation.
BANNED:  dark void with small floating things (every diagram fills at least 55% of the frame height);
         glow, particles, gradients; three cards in a row; corner labels; everything fading up at once;
         titles that drift after landing; text repeating the narration word for word.
QA:      plot 22 (line misses a point), plot 35 ("no solution"), squares 22 (total 54),
         space 20 (b off the floor after the zoom), space 37 (right angle), normal 32 (boxed equation),
         solve 22 (both checks), outro 22.5 (closing line).
