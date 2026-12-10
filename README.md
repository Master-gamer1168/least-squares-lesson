# Least Squares: the best answer to a system with no answer

A 30-minute peer-taught linear algebra lesson (Chapter 6, Topic 8), with two explainer videos.

## Lesson materials (`lesson/`)

| File | What it is |
|---|---|
| `Lesson-Plan.pdf` | Minute-by-minute plan, roles, examples, activities, assessment, bibliography |
| `Handout.pdf` | Two-page student notesheet |
| `Exit-Ticket.pdf` | Four-question check for understanding (print one per student) |
| `Exit-Ticket-Answer-Key.pdf` | Worked answers, marking rubric and live tally sheet |
| `desmos/` | Desmos graphs. "Beat the Line" (`build-graph.js`, desmos.com/calculator) and "Closest point = projection" (`build-projection-3d.js`, desmos.com/3d), each with a test script. To build one, paste its script into the browser console on the matching Desmos page. |

`projection-app/index.html` is a standalone web app showing why the projection p is the closest point of Col A to b. Open it in any browser; it needs no server or internet.

The PDFs are built from `lesson/src/*.html`. To rebuild after editing: `sh lesson/build.sh` (uses a headless Chrome). Diagrams come from `lesson/make_figs.py`.

The slide deck is a Claude Slides artifact, kept separately.

## Participant worksheet (`lesson/worksheet/`)

Matches the current slide deck section by section and uses the format of the class handouts (U4 L7 Day 2).

| File | What it is |
|---|---|
| `Least-Squares-Worksheet.pdf` / `.docx` | 8-page participant worksheet: Parts 0–5 matching the slides, extensions, and a summary guide on the last page |
| `Least-Squares-Worksheet-Answer-Key.pdf` / `.docx` | Same pages with every blank filled in (answers in purple) |
| `Least-Squares-Exit-Ticket.pdf` / `.docx` | 5-minute, 4-question check for understanding (the "Quiz Time!" slide) |
| `Least-Squares-Exit-Ticket-Answer-Key.pdf` / `.docx` | Worked answers, points, and a debrief tally sheet |
| `STANDARDS-CHECK.md` | Results of the gated checks: math, slide alignment, L7 format, rubric standards, render quality |
| `SLIDE-FIXES.md` | Slide edits so the deck matches the worksheet (accuracy fixes, typos, Part/Q labels) |

The `.docx` files open in Word or import into Google Docs. To rebuild after editing `build_worksheet.py`:
`cd lesson/worksheet && npm install && python3 build_worksheet.py && python3 check_standards.py`
(needs python-docx, numpy, LibreOffice and the Open Sans font). `check_standards.py` exits non-zero if any check fails.

## Videos

| Folder | Video |
|---|---|
| `film/` | `least-squares.mp4`: 3-minute explainer of least squares, from the inconsistent system to the normal equations |
| `classroom/` | `least-squares-classroom.mp4`: 2½-minute companion on running a class "best study habits" fit |
| root | `least_squares.mp4`: an earlier matplotlib version (`least_squares.py`, notes in `explanation.md`) |

Both films are HyperFrames compositions (HTML rendered to video), narrated with the Kokoro "Michael" voice through Voicebox. The classroom film's data is illustrative.
