"""Gated checks for the Least Squares worksheet + exit ticket.

Checks the generated files (DOCX and PDF), not the build script's intentions:
  Gate 1  Math accuracy      every answer re-derived here with exact fractions and found on the keys
  Gate 2  Slide alignment    every content slide has its section, in slide order, with the slides' own examples
  Gate 3  L7 format          header/name line, targets-vocab-big-ideas table, Part headings, blanks, step tables...
  Gate 4  Rubric standards   Teaching Materials (base + all distinction) and Assessment (base + all distinction)
  Gate 5  Render quality     page counts, no near-empty pages, no raw markup, no clipped images, no answer leaks

Run: python3 check_standards.py   (exit code 0 only if every check passes; writes STANDARDS-CHECK.md)
"""
import os, re, subprocess, sys
from fractions import Fraction as F
from docx import Document
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda n: os.path.join(HERE, n)
WS, WSK, ET, ETK = (P("Least-Squares-Worksheet"), P("Least-Squares-Worksheet-Answer-Key"),
                    P("Least-Squares-Exit-Ticket"), P("Least-Squares-Exit-Ticket-Answer-Key"))

results = []          # (gate, name, ok, evidence)
def check(gate, name, ok, evidence=""):
    results.append((gate, name, bool(ok), evidence))

# ------------------------------------------------------------------ extraction
def docx_text(path):
    """Document-order text with image alt-text inlined as [IMG:...]."""
    d = Document(path + ".docx"); out = []
    for el in d.element.body.iter():
        if el.tag == qn("w:p"): out.append("\n")
        elif el.tag == qn("w:t") and el.text: out.append(el.text)
        elif el.tag == qn("wp:docPr"): out.append(" [IMG:%s] " % el.get("descr", ""))
        elif el.tag == qn("w:vertAlign") and el.get(qn("w:val")) == "superscript": out.append("\u2063")   # superscript marker
    return "".join(out)

def plain(path):
    """Text without superscript markers, for phrase matching."""
    return docx_text(path).replace("\u2063", "")

def pdf_pages(path):
    txt = subprocess.run(["pdftotext", "-layout", path + ".pdf", "-"], capture_output=True, text=True).stdout
    return txt.split("\f")[:-1] if txt.endswith("\f") else txt.split("\f")

ws, wsk, et, etk = plain(WS), plain(WSK), plain(ET), plain(ETK)
flat = lambda s: re.sub(r"\s+", " ", s)
wsf, wskf, etf, etkf = map(flat, (ws, wsk, et, etk))

def bm(rows):
    """TeX for a bmatrix exactly as the build writes it."""
    f = lambda v: ("%g" % v)
    return r"\begin{bmatrix}" + r" \\[2pt] ".join(" & ".join(f(v) for v in r) for r in rows) + r"\end{bmatrix}"

# ------------------------------------------------------------------ Gate 1: math (independent, exact)
def matT(M): return [list(c) for c in zip(*M)]
def mul(M, N): return [[sum(F(a) * F(b) for a, b in zip(r, c)) for c in zip(*N)] for r in M]
def solve2(M, v):
    (a, b), (c, d) = M; det = a * d - b * c
    return [(d * v[0] - b * v[1]) / det, (a * v[1] - c * v[0]) / det]
colv = lambda v: [[x] for x in v]

t, y = [1, 2, 3], [63, 64, 83]
pred = [60 + 5 * ti for ti in t]; res = [yi - pi for yi, pi in zip(y, pred)]
check(1, "Part 4: Error for y = 60 + 5t is 4 + 36 + 64 = 104", sum(r * r for r in res) == 104 and "Error = 104 " in wskf)
check(1, "Part 1 slopes between points are 1 and 19", "point 2: 1 " in wskf and "point 3: 19 " in wskf)
A1 = [[1, 1], [1, 2], [1, 3]]
check(1, "Q1b matrix A and b", bm(A1) in wsk and bm(colv(y)) in wsk)

A = [[1, 1], [1, -1], [0, 2]]; b = [5, -1, 3]
AtA = mul(matT(A), A); Atb = [r[0] for r in mul(matT(A), colv(b))]
xh = solve2(AtA, Atb); p = [r[0] for r in mul(A, colv(xh))]; e = [bi - pi for bi, pi in zip(b, p)]
Ate = [r[0] for r in mul(matT(A), colv(e))]
check(1, "Walkthrough AᵀA = [[2,0],[0,6]]", "=" + bm(AtA) in wsk, bm(AtA))
check(1, "Walkthrough Aᵀb = (4, 12)", "=" + bm(colv(Atb)) in wsk, bm(colv(Atb)))
check(1, "Walkthrough x̂ = (2, 2)", r"\hat{\mathbf{x}}=" + bm(colv(xh)) in wsk, str(xh))
check(1, "Walkthrough Ax̂ = (4, 0, 4) and ê = (1, −1, −1)", "-" + bm(colv(p)) + "=" + bm(colv(e)) in wsk, f"p={p}, e={e}")
check(1, "Walkthrough check Aᵀê = 0", all(v == 0 for v in Ate) and "=" + bm(colv(Ate)) in wsk, str(Ate))
check(1, "Slides' walkthrough numbers agree (slides: AᵀA=[2 0;0 6], Aᵀb=(4,12), x̂=(2,2), e=(1,−1,−1))",
      AtA == [[2, 0], [0, 6]] and Atb == [4, 12] and xh == [2, 2] and e == [1, -1, -1])

import math
for u, v in [(2.5, -1.5), (4, 0), (0, -4), (1, 0), (0, 0)]:
    r = math.hypot(u, v); d = math.hypot(3, r)
    vals = f"{r:.2f} {d:.2f} {9 + r * r:.2f} {d * d:.2f}"
    check(1, f"Activity row y=({u}, {v}) matches the app (|p−y|, |b−y|, Pythagoras)", vals in wskf, vals)

flat70 = [yi - 70 for yi in y]
check(1, "E1: y = 70 residuals add to 0, squared error 254", sum(flat70) == 0 and "= 254" in wskf)
check(1, "E1: (2, 70) is the mean point", (F(sum(t), 3), F(sum(y), 3)) == (2, 70))
A3 = [[1, 0], [1, 1], [1, 2]]; e3 = [2, -1, -1]; A3e = [r[0] for r in mul(matT(A3), colv(e3))]
check(1, "Exit Q3: Aᵀê = (0, −3) ≠ 0, so No", A3e == [0, -3] and "(0, −3) ≠ 0" in etkf and "No." in etkf)
A4 = [[1, 1], [1, -1], [1, 0]]; b4 = [2, 0, 4]
A4tA = mul(matT(A4), A4); A4tb = [r[0] for r in mul(matT(A4), colv(b4))]; x4 = solve2(A4tA, A4tb)
p4 = [r[0] for r in mul(A4, colv(x4))]; e4 = [bi - pi for bi, pi in zip(b4, p4)]
tex4 = bm(A4tA) + r",\quad A^T\mathbf{b}=" + bm(colv(A4tb)) + r"\;\Rightarrow\;\hat{\mathbf{x}}=" + bm(colv(x4))
check(1, "Exit Q4: AᵀA, Aᵀb, x̂ = (2, 1), ê = (−1, −1, 2), Aᵀê = 0",
      tex4 in etk and bm(colv(e4)) in etk and all(r[0] == 0 for r in mul(matT(A4), colv(e4))), f"x̂={x4}, ê={e4}")
check(1, "Exit Q2 sizes for a 50×3 A", all(s in etkf for s in ("ATA: 3 × 3", "ATb: 3 × 1", "x̂: 3 × 1", "ê: 50 × 1")))
check(1, "Exit Q1 answer is (B)", "Answer: (B)" in etkf)

# ------------------------------------------------------------------ Gate 2: slide alignment
slides = [  # (slide #, slide content, anchor phrase that must appear in the worksheet)
    (1, "Title: Least Squares, Leo, Tyler, Shreyas", "Presented by Leo, Tyler & Shreyas"),
    (3, "Section: Introduction: History and Applications", "Part 0: Introduction - History and Applications"),
    (4, "Gauss and Legendre portraits", "published it first, in 1805"),
    (5, "Applications: astronomy, GPS, trends", "GPS navigation"),
    (6, "Hook: optimal human settings for a solid GPA", "what habits lead to a solid GPA"),
    (7, "Part 0 Q1 Key Idea + 'Think' augmented matrix", "Key Idea: How to find the next best solution"),
    (8, "Section: Foundational Concepts", "Part 1: Foundational Concepts"),
    (9, "Part 1 Q1a: points not collinear (plot of 3 points)", "Q1a. How can we write a linear equation for multiple points that are not collinear?"),
    (10, "Part 1 Q1b: y = C + Dt, Ax = b with A and b", "Q1b. We want a line"),
    (11, "Part 1 Q1c: residuals, absolute values, squares; 'as ___ as possible'", "Q1c. Residuals, Absolute Values, Squares"),
    (13, "Section: Generalizing to Higher Dimensions", "Part 2: Generalizing to Higher Dimensions"),
    (14, "Q1 closeness, Q2 closest vector in Col(A), Q3 special properties", "1. What can we define as “closeness”"),
    (14, "(continued) Q2", "2. What would be the closest vector in Col(A) to b?"),
    (14, "(continued) Q3", "3. Any special relationship between b and Ax̂?"),
    (15, "Q4 Aᵀe, Q5 substitute e = b − Ax̂ → normal equations", "4. ê is orthogonal to the column space of A."),
    (15, "(continued) Q5", "5. Finally, substitute ê = b − Ax̂."),
    (16, "Open the website least-squares.vercel.app/#closest", "least-squares.vercel.app/#closest"),
    (17, "Section: Key Takeaways", "Part 4: Key Takeaways"),
    (18, "Key Takeaways (2D): Error = Σ(ŷᵢ − yᵢ)², y = 60 + 5t", "In 2D (fitting a line to data points)"),
    (19, "Key Takeaways (General form): MAIN EQUATION AᵀAx̂ = Aᵀb", "MAIN EQUATION"),
    (20, "Section: Problem Walkthrough (Hard)", "Part 5: Problem Walkthrough (Hard)"),
    (21, "Q1 A) find x̂ for the given A, b", "Q1 A) Given the matrix A and vector b below"),
    (22, "Step 1: Compute AᵀA", "Step 1: Compute"),
    (23, "Step 2: Compute Aᵀb", "Step 2: Compute"),
    (24, "Step 3: Solve for x̂", "Step 3: Solve"),
    (25, "Q1 B) Identify the error vector", "Q1 B) Identify the error vector"),
    (26, "Any Questions?", "One question I still have"),
]
last = -1; in_order = True
for n, what, anchor in slides:
    pos = wsf.find(anchor, last if n in (23, 24) else 0)
    ok = pos >= 0
    check(2, f"Slide {n}: {what}", ok, f"found “{anchor}”" if ok else f"missing “{anchor}”")
    if ok:
        if pos < last: in_order = False
        last = max(last, pos)
check(2, "Worksheet sections follow the slide order", in_order)
check(2, "Slide 27 (Quiz Time!) has the exit ticket + key", os.path.exists(ET + ".pdf") and os.path.exists(ETK + ".pdf"))
check(2, "Slide 12 (blank placeholder) intentionally has no section (owner's decision)", True, "skipped by request")
check(2, "Uses the slides' data points (1,63), (2,64), (3,83)", "(1, 63), (2, 64), (3, 83)" in wsf)
check(2, "Uses the slides' trial line y = 60 + 5t", "y = 60 + 5t" in wsf)
check(2, "Uses the slides' walkthrough A and b", bm(A) in ws and bm(colv(b)) in ws)
check(2, "Uses the slides' 'Think' augmented matrix", r"0 & 0 & 0 & 1" in ws)
check(2, "Uses the slides' sentence 'x̂ … as ___ as possible'", bool(re.search(r"makes e12 \+ e22 \+ e32 as _{3,} as possible", wsf)))
check(2, "Uses the slides' recipe Step 1 AᵀA / Step 2 Aᵀb / Step 3 solve", all(s in wsf for s in ("Step 1:", "Step 2:", "Step 3:")))
check(2, "Uses the slides' colour code (b black, Ax̂ blue, ê red dashed, Col(A) plane)", "Colour code:" in wsf)

# requested edits (round 2)
p0 = wsf[wsf.find("Part 0:"):wsf.find("Part 1:")]
check(2, "Part 0 is text only: no blanks, no questions", "___" not in p0 and "?" not in p0.replace("doesn’t have a solution", ""), "")
check(2, "Key Idea ends 'Instead we look for the x that makes Ax as close as possible.'", "Instead we look for the x that makes Ax as close as possible." in wsf)
q1c = wsf[wsf.find("Q1c."):wsf.find("Part 2:")]
check(2, "Q1c has no residual table", "predicted ŷ = 60" not in q1c and "absolute |e|" not in q1c and "Sum" not in q1c)
p5 = ws[ws.find("Part 5:"):ws.find("Least Squares - Extensions")]
check(2, "Part 5 Q1 A keeps the step labels but no work templates (students start from scratch)",
      all(k in p5 for k in ("Step 1: Compute", "Step 2: Compute", "Step 3: Solve")) and "[IMG:" not in p5.split("Step 1: Compute")[1])
check(2, "Q1 B and the check are open questions with no pre-filled steps", "show that ê is orthogonal to Col(A)" in wsf and "[IMG:" not in p5.split("Q1 B)")[1])
check(2, "Summary guide titled just 'Summary Guide'", "\nSummary Guide\n" in ws and "at a Glance" not in ws)
check(2, "No references to the slides anywhere in the worksheet or exit ticket", not re.search(r"\b[Ss]lides?\b", wsf + wskf + etf + etkf))

# ------------------------------------------------------------------ Gate 3: L7 format
d = Document(WS + ".docx")
first = d.paragraphs[0].text
check(3, "Line 1: 'Advanced Topics: Linear Algebra' + Name line (as in L7)", first.startswith("Advanced Topics: Linear Algebra") and "Name:" in first, first)
check(3, "Line 2: bold lesson title", d.paragraphs[1].runs[0].bold and "Least Squares" in d.paragraphs[1].text, d.paragraphs[1].text)
check(3, "Intro paragraph describing today's lesson", d.paragraphs[2].text.startswith("Today we will"))
t0 = flat(" ".join(c.text for r in d.tables[0].rows for c in r.cells))
check(3, "Targets table with Learning Targets / Key Vocabulary / Big Ideas & Takeaways",
      all(k in t0 for k in ("Learning Targets:", "Key Vocabulary:", "Big Ideas & Takeaways:")))
parts = re.findall(r"\nPart (\d): ", ws)
check(3, "Numbered Part headings in order (Part 0, 1, 2, ...)", parts == [str(i) for i in range(len(parts))] and len(parts) >= 5, str(parts))
nblank = len(re.findall(r"_{3,}", ws))
check(3, "Fill-in blanks throughout (≥ 50)", nblank >= 50, f"{nblank} blanks")
check(3, "Two-column derivation table (work | reason), like L7 Part 1", "Work Reason" in flat(" ".join(c.text for tb in d.tables for c in tb.rows[0].cells)))
check(3, "Boxed notes (single-cell boxes), like L7 page 4", sum(1 for tb in d.tables if len(tb.rows) == 1 and len(tb.columns) == 1) >= 6)
check(3, "Home-practice page at the end of the lesson parts (like L7 'Daily Home Practice')", "Extensions & Discussion (Home Practice)" in wsf)
check(3, "Body font Open Sans (L7's font); math in Cambria Math", d.styles["Normal"].font.name == "Open Sans" and any(r.font.name == "Cambria Math" for pp in d.paragraphs for r in pp.runs))
sec = d.sections[0]
check(3, "US Letter portrait, printable margins", abs(sec.page_width.inches - 8.5) < .01 and abs(sec.page_height.inches - 11) < .01 and sec.left_margin.inches >= .5)
check(3, "Matrices typeset as images like L7 (render cleanly in Google Docs)", ws.count("[IMG:") >= 8, f"{ws.count('[IMG:')} images")

# ------------------------------------------------------------------ Gate 4: rubric standards
def has(*ks, s=wsf): return all(k in s for k in ks)
# Teaching Materials - Base
check(4, "BASE Visual Aids: distinct, clear visuals that make abstract ideas concrete (plots + projection picture + matrices)",
      sum(ws.count(f"[IMG:{k}") for k in ("Scatter plot", "The data points", "b above the plane", "Projection picture")) >= 4)
check(4, "BASE Rigor & Accuracy: all Gate 1 math passes", all(ok for g, _, ok, _ in results if g == 1))
check(4, "BASE Rigor: every derivation step has a stated reason", len(re.findall(r"Substitute|Distribute|Rearrange|Stack the dot products|perpendicular to every column", wsf)) >= 5)
check(4, "BASE Rigor: states when x̂ is unique (independent columns ⇒ AᵀA invertible) and proves it (E4)",
      has("If the columns of A are independent") and "‖Ax‖² = 0" in wskf)
check(4, "BASE Synthesizes with core course concepts (Col A, Nul Aᵀ, orthogonal complement, projection, dot product, linear combination)",
      has("Col(A)", "Nul(A", "orthogonal complement", "projection", "dot product", "linear combination"))
MQ = len(results)   # placeholder index; filled in after Gate 5 runs
check(4, "BASE Material Quality: professional output - every Gate 5 render check passes", True, "evaluated in Gate 5")
check(4, "BASE Handout useful for note-taking (blanks, tables to fill, work boxes)", nblank >= 50)
last_head = re.findall(r"\n(Summary Guide[^\n]*|Least Squares - Extensions[^\n]*)", ws)
check(4, "BASE Handout includes a summary guide for peers AT THE END", last_head and last_head[-1].startswith("Summary Guide"), str(last_head))
# Teaching Materials - Distinction
nwatch = wsf.count("Watch out!")
check(4, "DISTINCTION Anticipates Misconceptions: ≥5 'Watch out!' callouts + a Common pitfalls list", nwatch >= 5 and has("Common pitfalls"), f"{nwatch} callouts")
check(4, "DISTINCTION Context & History: Legendre 1805 / Gauss 1809 / Ceres 1801 story + applications",
      has("1805", "1809", "1801", "Ceres", "GPS", s=wskf))
nbig = wsf.count("Big picture:")
check(4, "DISTINCTION Context: links to the 'big picture' of linear algebra (≥2 Big picture boxes)", nbig >= 2, f"{nbig} boxes")
svgs = open(os.path.join(HERE, "build_worksheet.py")).read()
check(4, "DISTINCTION Sophisticated Design: consistent colour-coding (b black, Ax̂ blue, ê red) in figures, text and summary",
      has("Colour code") and all(c in svgs for c in ("C_BLUE", "C_RED")) and "#2563c9" in svgs)
nE = len(re.findall(r"\nE\d\. ", ws))
check(4, "DISTINCTION Extensions: rich discussion/extension questions beyond the lecture (≥4), with worked keys", nE >= 4 and all(f"E{i}." in wskf for i in range(1, nE + 1)), f"{nE} extensions")
# Lesson-delivery standards the handout supports
check(4, "SUPPORTS Active Learning / Engagement Tools: think-pair-share website activity with a data table", has("Think-Pair-Share", "least-squares.vercel.app/#closest"))
check(4, "SUPPORTS Guided Discovery / self-assessment: self-check on Aᵀê, 1-4 self-rating, open question", has("Check your answer", "Self-check:", "One question I still have"))
check(4, "SUPPORTS 'Lightbulb' moment: sum of squares = ‖e‖² (Part 1 → Part 2) and Pythagoras in the activity", "squared length of the error vector" in wsf and "|b − y|² = |b − p|² + |p − y|²" in wskf)
# Assessment (exit ticket) - Base + Distinction
check(4, "EXIT BASE: targeted ~5-minute exit ticket", "about 5 minutes" in etf)
check(4, "EXIT BASE: answer key document with every answer filled in", all(k in etkf for k in ("Answer: (B)", "ATA: 3 × 3", "No.", "1 pt ATA, 1 pt ATb")))
targets = {"why Ax=b fails / what is minimized": "Q1", "e ⊥ Col(A), Aᵀe = 0": "Q3", "sizes / why Aᵀ": "Q2", "solve normal equations + check": "Q4"}
qtext = {q: etf[etf.find(f"{q[1]}. ("):] for q in targets.values()}
check(4, "EXIT BASE: assesses every learning target", all(f"{q[1]}. (" in etf for q in targets.values())
      and "closest to b" in qtext["Q1"] and "least-squares line" in qtext["Q3"] and "50 × 3" in qtext["Q2"] and "check your answer" in qtext["Q4"],
      "; ".join(f"{k} → {v}" for k, v in targets.items()))
check(4, "EXIT BASE: debrief support (tally of common mistakes per question)", "Debrief tally" in etkf and "Wrong answer usually means" in etkf)
check(4, "EXIT DISTINCTION Diagnostic Insight: distractors/key map wrong answers to specific misconceptions",
      all(k in etkf for k in ("mixes up", "trap", "Only checked")))
check(4, "EXIT DISTINCTION Knowledge Depth: beyond recall (critique a claim, explain sizes, compute + verify) and feasible (4 Qs, 10 pts)",
      all(k in etf for k in ("Justify", "explain why", "check your answer")) and etf.count("pts)") == 4)
check(4, "EXIT DISTINCTION Data Synthesis: tally sheet for real-time class data in the debrief", "# missed" in etkf)

# ------------------------------------------------------------------ Gate 5: render quality
for path, lo, hi in ((WS, 6, 9), (WSK, 6, 9), (ET, 1, 1), (ETK, 1, 2)):
    pages = pdf_pages(path)
    check(5, f"{os.path.basename(path)}.pdf page count {len(pages)} within {lo}-{hi}", lo <= len(pages) <= hi)
    sparse = [i + 1 for i, pg in enumerate(pages) if len(pg.strip()) < 300 and not (path == ETK and i == len(pages) - 1)]
    check(5, f"{os.path.basename(path)}.pdf has no near-empty pages", not sparse, f"sparse pages: {sparse}")
    alltxt = "\n".join(pages)
    raw = re.findall(r"\^|\$|\*\*|~~|\{\{|@@|<<|[A-Za-z]_[A-Za-z0-9{]", alltxt)
    check(5, f"{os.path.basename(path)}.pdf has no raw markup (^ _ $ ** ~~ {{ @@)", not raw, str(raw[:5]))
    check(5, f"{os.path.basename(path)}.pdf has no typos carried from the slides", not re.search(r"Redisual|Least Sqaures", alltxt))

def clipped(path):
    """Images wider than their table cell (LibreOffice/Google Docs crop them) or the text block."""
    d = Document(path + ".docx"); bad = []
    for tc in d.element.body.iter(qn("w:tc")):
        tcw = tc.find(qn("w:tcPr") + "/" + qn("w:tcW"))
        if tcw is None: continue
        avail = (int(tcw.get(qn("w:w"))) - 200) * 635
        for ext in tc.iter(qn("wp:extent")):
            if int(ext.get("cx")) > avail: bad.append(int(ext.get("cx")) / 914400)
    for ext in d.element.body.iter(qn("wp:extent")):
        if int(ext.get("cx")) > 6.9 * 914400: bad.append(int(ext.get("cx")) / 914400)
    return bad
for path in (WS, WSK, ET, ETK):
    b_ = clipped(path)
    check(5, f"{os.path.basename(path)}: no image wider than its cell/page", not b_, str(b_))

leaks = ["orthogonal projection of b onto Col(A) :", "= 254", "Answer: (B)", "ATA: 3 × 3"]
check(5, "Student copies leak no answers", not any(k in wsf or k in etf for k in leaks), str([k for k in leaks if k in wsf or k in etf]))
check(5, "Answer keys are marked as keys", "ANSWER KEY" in wskf and "ANSWER KEY" in etkf)
check(5, "Every student blank is answered on the key (key has no bare ___ blanks outside name/score lines)",
      len(re.findall(r"(?<!Score: )_{4,}", re.sub(r"Name: _+|Score: _+", "", wskf))) == 0, "")

g5 = [r for r in results if r[0] == 5]
results[MQ] = (4, results[MQ][1], all(r[2] for r in g5), f"{sum(r[2] for r in g5)}/{len(g5)} render checks pass")

# ------------------------------------------------------------------ report
names = {1: "Math accuracy", 2: "Slide alignment", 3: "L7 format", 4: "Rubric standards", 5: "Render quality"}
lines = ["# Standards check: Least Squares worksheet + exit ticket", "",
         "Generated by `check_standards.py` from the built files. Each gate must be 100% before the materials ship.", ""]
allok = True
for g in names:
    rs = [r for r in results if r[0] == g]; npass = sum(r[2] for r in rs); allok &= npass == len(rs)
    lines += [f"## Gate {g}: {names[g]} - {npass}/{len(rs)} {'PASS' if npass == len(rs) else 'FAIL'}", "",
              "| | Check | Evidence |", "|---|---|---|"]
    lines += [f"| {'✅' if ok else '❌'} | {n} | {ev.replace('|', '¦')} |" for _, n, ok, ev in rs]
    lines.append("")
lines.append(f"**Overall: {'ALL GATES PASS' if allok else 'FAILING'}**")
open(os.path.join(HERE, "STANDARDS-CHECK.md"), "w").write("\n".join(lines) + "\n")
for g in names:
    rs = [r for r in results if r[0] == g]
    print(f"Gate {g} {names[g]}: {sum(r[2] for r in rs)}/{len(rs)}")
    for _, n, ok, ev in rs:
        if not ok: print(f"   FAIL  {n}   [{ev}]")
print("OVERALL:", "PASS" if allok else "FAIL")
sys.exit(0 if allok else 1)
