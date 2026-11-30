# SPEC: Least Squares in the Classroom (companion to ../film)

GOAL:    A teacher, or a student in the room, can say how to run the lesson (survey → stack → solve → question),
         which habits become columns, why a parabola finds a sweet spot, and why the result describes rather
         than prescribes.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps.
TIME:    154.84 s x 30 = 4645 frames. The narration is the clock (Voicebox "Michael"; tools/voice-timing.json).
         Scenes: intro 15.03 · survey 27.42 · single 23.27 · curve 24.82 · multi 26.03 · caution 26.07 · outro 12.20.
DATA:    30 illustrative students, seeded (tools/make_data.py → assets/data.js). Every fit is solved with
         AᵀAx̂ = Aᵀb. Results: hours R² 0.20 (SSE 8155) · problems R² 0.53 (SSE 4838) · sleep parabola peak 7.26 h ·
         plane (problems + days) R² 0.61. Labelled "illustrative data" on screen whenever it is plotted.
LOOK:    Same chalkboard as ../film: slate #171A1F with 4% fibre, chalk #ECEEE8, muted #8A9099.
         Score / b #F4C542 · error #FF6B5B · model (line, curve, plane) #A99BFF ·
         hours #8FD17E · problems #5EC8E8 · days #F29E4C · sleep #E88BC4.
         EB Garamond for math and titles (56–96 px), Inter 30 px for labels; nothing under 28 px.
OBJECTS: Scatter stage: x px 170→1050, score 0–100 on y px 940→140 (8 px a point). Survey card: a 520 x 760
         rounded check-in form with a header bar, one row per question, each with a colour chip and a sample answer.
         3D stage: an orthographic floor of (problems, days), score up, 30 points with red stalks to the plane.
MOTION:  Arrivals blur 6 px → 0 in 0.22 s; dots slide between habits in 1.4 s (power2.inOut); fits morph in 1.2 s;
         line draw-on 0.9 s; 3D orbit at 0.6° a second. Landed text is dead still.
SHOTS:   intro: the film's three points burst into 30 students; the question is written.
         survey: the form fills one question at a time; answers stack into a table, then into b and A.
         single: hours scatter and its fit, then the dots slide to problems; leftover bars compare the two.
         curve: the sleep line runs off "more is always better?"; an s² column turns it into a parabola; the peak is marked.
         multi: the 3D floor, points, plane and stalks; A = [1 p d]; the boxed normal equation.
         caution: an outlier drags the line; a 10 x 10 square next to a 1 x 1 square; a causal diagram
         (prior skill → problems, prior skill → score, problems → score?).
         outro: four stations (survey, stack, solve, question) as data points with a best-fit line drawn through them.
SOUND:   Voice at 1.0. Effects 3–6 dB under the voice: pop on the burst and on the outlier, whoosh-short on the cuts
         into curve and caution, impact-bass on the normal equation. No music (left out by choice, as on ../film).
BANNED:  a dark void with small things floating in it; glow; three cards in a row; corner labels; text that drifts
         after landing; on-screen text repeating the narration word for word.
QA:      survey 26 (A and b labelled), single 20 (bars compare), curve 23.5 (peak marked), multi 18 (plane + box),
         caution 12 (squares), caution 24 (diagram), outro 11.5.
