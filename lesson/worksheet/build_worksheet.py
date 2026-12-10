"""Builds the Least Squares participant worksheet and exit ticket (student + answer key) as DOCX and PDF.

The layout follows the class's "Advanced Topics: Linear Algebra" handouts (e.g. U4 L7 Day 2): header with a
name line, a Learning Targets / Key Vocabulary / Big Ideas table, numbered Parts with fill-in blanks,
two-column derivation tables, boxed notes, and a home-practice page. Parts match the slide deck's
"Part / Q" labels and order.

All numbers on the answer keys are computed here (numpy) so the keys cannot drift from the math.

Run:  npm install && python3 build_worksheet.py   (needs python-docx, numpy, node + playwright, LibreOffice, Open Sans)
"""
import json, os, re, shutil, subprocess, sys
import numpy as np
from docx import Document
from docx.enum.table import WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
KATEX_DIR = os.environ.get("KATEX_DIR", os.path.join(HERE, "node_modules"))

# ----------------------------------------------------------------------------------------------
# Math: single source of truth for every answer
# ----------------------------------------------------------------------------------------------
T_, X_ = "ᵀ", "x̂"          # superscript T, x-hat
fmt = lambda v: ("%g" % v).replace("-", "−")

# Part 1: the GPA data from the slides, and the slide's trial line y = 60 + 5t
gpa_t = np.array([1, 2, 3]); gpa_y = np.array([63, 64, 83])
A1 = np.column_stack([np.ones(3), gpa_t]); trial = np.array([60, 5])
pred = A1 @ trial; resid = gpa_y - pred
SUM_R, SUM_ABS, SUM_SQ = resid.sum(), np.abs(resid).sum(), (resid ** 2).sum()
assert list(resid) == [-2, -6, 8] and (SUM_R, SUM_ABS, SUM_SQ) == (0, 16, 104)

# Part 5: the walkthrough problem from the slides
A5 = np.array([[1, 1], [1, -1], [0, 2]]); b5 = np.array([5, -1, 3])
AtA5, Atb5 = A5.T @ A5, A5.T @ b5
xh5 = np.linalg.solve(AtA5, Atb5); p5 = A5 @ xh5; e5 = b5 - p5
assert np.allclose(AtA5, [[2, 0], [0, 6]]) and np.allclose(Atb5, [4, 12])
assert np.allclose(xh5, [2, 2]) and np.allclose(e5, [1, -1, -1]) and np.allclose(A5.T @ e5, 0)
E5SQ = float(e5 @ e5)

# Part 3: the "Closest point in Col A" web app (b = (0,0,3), p = origin, y = (u, v, 0))
H_APP = 3.0
app_rows = [(2.5, -1.5), (4, 0), (0, -4), (1, 0), (0, 0)]
def app_vals(u, v):
    r = float(np.hypot(u, v)); d = float(np.hypot(H_APP, r)); return r, d
# Extensions
ext_flat = np.array([70, 0]); ext_res = gpa_y - A1 @ ext_flat            # a bad line whose residuals add to 0
assert ext_res.sum() == 0
best_gpa = np.linalg.solve(A1.T @ A1, A1.T @ gpa_y)                   # used only as a check value
assert np.allclose(best_gpa, [50, 10])

# Exit ticket
TQ3_A = np.array([[1, 0], [1, 1], [1, 2]]); TQ3_e = np.array([2, -1, -1])     # passes column 1, fails column 2
TQ3_Ate = TQ3_A.T @ TQ3_e; assert list(TQ3_Ate) == [0, -3]
TQ4_A = np.array([[1, 1], [1, -1], [1, 0]]); TQ4_b = np.array([2, 0, 4])
TQ4_AtA, TQ4_Atb = TQ4_A.T @ TQ4_A, TQ4_A.T @ TQ4_b
TQ4_x = np.linalg.solve(TQ4_AtA, TQ4_Atb); TQ4_p = TQ4_A @ TQ4_x; TQ4_e = TQ4_b - TQ4_p
assert np.allclose(TQ4_x, [2, 1]) and np.allclose(TQ4_e, [-1, -1, 2]) and np.allclose(TQ4_A.T @ TQ4_e, 0)

def tex_mat(M, blank=False, w=r"\phantom{00}"):
    M = np.atleast_2d(M)
    if M.shape[0] == 1 and M.ndim == 2 and not blank and False: pass
    rows = []
    for r in M:
        rows.append(" & ".join(w if blank else fmt(v).replace("−", "-") for v in r))
    return r"\begin{bmatrix}" + r" \\[2pt] ".join(rows) + r"\end{bmatrix}"
col = lambda v: np.array(v).reshape(-1, 1)
BL = r"\phantom{00}"          # blank cell inside a matrix
BLW = r"\phantom{000}"

# ----------------------------------------------------------------------------------------------
# Figures (SVG) – colours match the slides: data points blue, fit line red, residuals orange;
# b black, Ax-hat blue, e-hat red dashed, Col(A) light-blue plane.
# ----------------------------------------------------------------------------------------------
C_PT, C_LINE, C_RES, C_BLUE, C_RED = "#2f62c8", "#c8473a", "#ef8a1f", "#2563c9", "#d1342f"

def plot_svg(line=None, residuals=False, labels=False, w=340, h=240):
    x0, x1, y0, y1 = 48, w - 14, h - 34, 12          # pixel box
    X = lambda t: x0 + (x1 - x0) * t / 4
    Y = lambda y: y0 - (y0 - y1) * (y - 50) / 40
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="Open Sans" font-size="11">']
    for t in range(5):
        s.append(f'<line x1="{X(t)}" y1="{y0}" x2="{X(t)}" y2="{y1}" stroke="#e4e4e4"/>')
        s.append(f'<text x="{X(t)}" y="{y0 + 15}" text-anchor="middle" fill="#444">{t}</text>')
    for y in range(50, 91, 5):
        s.append(f'<line x1="{x0}" y1="{Y(y)}" x2="{x1}" y2="{Y(y)}" stroke="#e4e4e4"/>')
        s.append(f'<text x="{x0 - 6}" y="{Y(y) + 4}" text-anchor="end" fill="#444">{y}</text>')
    s.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="#333"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1}" stroke="#333"/>')
    s.append(f'<text x="{(x0 + x1) / 2}" y="{h - 3}" text-anchor="middle" font-style="italic" fill="#222">t</text>')
    s.append(f'<text x="12" y="{(y0 + y1) / 2}" font-style="italic" fill="#222">y</text>')
    if line:
        C, D = line
        s.append(f'<line x1="{X(0)}" y1="{Y(C)}" x2="{X(4)}" y2="{Y(C + 4 * D)}" stroke="{C_LINE}" stroke-width="2"/>')
        s.append(f'<text x="{X(0.12)}" y="{Y(C + 0.12 * D) - 7}" fill="{C_LINE}" font-size="10.5">y = {C} + {D}t</text>')
        if residuals:
            for t, y in zip(gpa_t, gpa_y):
                s.append(f'<line x1="{X(t)}" y1="{Y(y)}" x2="{X(t)}" y2="{Y(C + D * t)}" stroke="{C_RES}" stroke-width="3"/>')
    for t, y in zip(gpa_t, gpa_y):
        s.append(f'<circle cx="{X(t)}" cy="{Y(y)}" r="4.5" fill="{C_PT}"/>')
        if labels:
            s.append(f'<text x="{X(t) + 8}" y="{Y(y) + 4}" fill="#222" font-size="10">({t}, {y})</text>')
    s.append("</svg>")
    return "".join(s)

def proj_svg(blank=False, w=480, h=250):
    O, P, B = (150, 196), (300, 168), (300, 26)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="DejaVu Serif" font-size="15">',
         '<defs>'
         f'<marker id="ab" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker>'
         f'<marker id="au" markerWidth="10" markerHeight="10" refX="8" refY="5" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{C_BLUE}"/></marker>'
         '</defs>',
         '<polygon points="20,232 330,232 410,140 100,140" fill="#dde8fb" stroke="#86a6dc" stroke-width="1.5"/>',
         f'<line x1="{O[0]}" y1="{O[1]}" x2="{B[0] - 3}" y2="{B[1] + 6}" stroke="#111" stroke-width="2.4" marker-end="url(#ab)"/>',
         f'<line x1="{O[0]}" y1="{O[1]}" x2="{P[0] - 6}" y2="{P[1] + 1}" stroke="{C_BLUE}" stroke-width="2.6" marker-end="url(#au)"/>',
         f'<line x1="{P[0]}" y1="{P[1]}" x2="{B[0]}" y2="{B[1]}" stroke="{C_RED}" stroke-width="2.2" stroke-dasharray="7 5"/>',
         f'<polyline points="{P[0] - 12},{P[1]} {P[0] - 12},{P[1] - 12} {P[0]},{P[1] - 12}" fill="none" stroke="{C_RED}" stroke-width="1.5"/>']
    if blank:
        def box(x, y, n):
            return (f'<rect x="{x}" y="{y}" width="78" height="24" rx="3" fill="#fff" stroke="#555"/>'
                    f'<text x="{x - 5}" y="{y + 17}" text-anchor="end" font-family="Open Sans" font-size="12" fill="#333">({n})</text>')
        s += [box(158, 76, 1), box(214, 198, 2), box(342, 78, 3), box(64, 200, 4)]
    else:
        s += [f'<text x="196" y="96" font-style="italic" font-weight="bold" fill="#111">b</text>',
              f'<text x="236" y="208" font-style="italic" font-weight="bold" fill="{C_BLUE}">Ax̂</text>',
              f'<text x="314" y="88" font-style="italic" font-weight="bold" fill="{C_RED}">ê = b − Ax̂</text>',
              f'<text x="314" y="106" font-family="Open Sans" font-size="11" fill="{C_RED}">(shortest path)</text>',
              f'<text x="40" y="224" fill="#3c5f9c" font-family="Open Sans" font-weight="bold" font-size="13">Col(A)</text>']
    s.append("</svg>")
    return "".join(s)

IMAGES = {
    # Part 0
    "think": r"\left[\begin{array}{ccc|c} 1 & 2 & 3 & 4 \\ 0 & -1 & -2 & -2 \\ 0 & 0 & 0 & 1 \end{array}\right]",
    # Part 1
    "fig_points": plot_svg(labels=True),
    "fig_resid": plot_svg(line=(60, 5), residuals=True),
    "sys1b": r"A=" + tex_mat(np.zeros((3, 2)), blank=True, w=BLW) + r"\qquad \mathbf{x}=\begin{bmatrix} C \\[2pt] D\end{bmatrix}\qquad \mathbf{b}=" + tex_mat(np.zeros((3, 1)), blank=True, w=BLW),
    "sys1b_key": r"A=" + tex_mat(A1) + r"\qquad \mathbf{x}=\begin{bmatrix} C \\[2pt] D\end{bmatrix}\qquad \mathbf{b}=" + tex_mat(col(gpa_y)),
    # Part 2
    "fig_proj": proj_svg(),
    "fig_proj_blank": proj_svg(blank=True),
    "stack": r"A^{T}\hat{\mathbf{e}}=\begin{bmatrix} \text{—}\ \mathbf{a}_1^{T}\ \text{—} \\ \text{—}\ \mathbf{a}_2^{T}\ \text{—} \\ \vdots \\ \text{—}\ \mathbf{a}_n^{T}\ \text{—}\end{bmatrix}\hat{\mathbf{e}}=\begin{bmatrix}\mathbf{a}_1\cdot\hat{\mathbf{e}} \\ \mathbf{a}_2\cdot\hat{\mathbf{e}} \\ \vdots \\ \mathbf{a}_n\cdot\hat{\mathbf{e}}\end{bmatrix}=\begin{bmatrix}0\\0\\ \vdots \\ 0\end{bmatrix}",
    # Part 4
    "err2d": r"\text{Error}=\sum_{i=1}^{n}\left(y_i-\hat{y}_i\right)^2",
    # Part 5
    "q1": r"A=" + tex_mat(A5) + r",\qquad \mathbf{b}=" + tex_mat(col(b5)),
    "s1": r"A^TA=" + tex_mat(A5.T) + tex_mat(A5) + "=" + tex_mat(np.zeros((2, 2)), blank=True, w=BLW),
    "s1_key": r"A^TA=" + tex_mat(A5.T) + tex_mat(A5) + "=" + tex_mat(AtA5),
    "s2": r"A^T\mathbf{b}=" + tex_mat(A5.T) + tex_mat(col(b5)) + "=" + tex_mat(np.zeros((2, 1)), blank=True, w=BLW),
    "s2_key": r"A^T\mathbf{b}=" + tex_mat(A5.T) + tex_mat(col(b5)) + "=" + tex_mat(col(Atb5)),
    "s3": r"\begin{bmatrix}\phantom{00}&\phantom{00}\\[2pt]\phantom{00}&\phantom{00}\end{bmatrix}\begin{bmatrix}\hat{x}_1\\[2pt]\hat{x}_2\end{bmatrix}=\begin{bmatrix}\phantom{000}\\[2pt]\phantom{000}\end{bmatrix}\quad\Longrightarrow\quad \hat{\mathbf{x}}=\begin{bmatrix}\phantom{000}\\[2pt]\phantom{000}\end{bmatrix}",
    "s3_key": tex_mat(AtA5) + r"\begin{bmatrix}\hat{x}_1\\[2pt]\hat{x}_2\end{bmatrix}=" + tex_mat(col(Atb5)) + r"\quad\Longrightarrow\quad \begin{aligned}2\hat{x}_1&=4\\ 6\hat{x}_2&=12\end{aligned}\quad\Longrightarrow\quad\hat{\mathbf{x}}=" + tex_mat(col(xh5)),
    "s4": r"\hat{\mathbf{e}}=\mathbf{b}-A\hat{\mathbf{x}}=" + tex_mat(col(b5)) + "-" + tex_mat(A5) + tex_mat(np.zeros((2, 1)), blank=True) + "=" + tex_mat(col(b5)) + "-" + tex_mat(np.zeros((3, 1)), blank=True) + "=" + tex_mat(np.zeros((3, 1)), blank=True),
    "s4_key": r"\hat{\mathbf{e}}=\mathbf{b}-A\hat{\mathbf{x}}=" + tex_mat(col(b5)) + "-" + tex_mat(A5) + tex_mat(col(xh5)) + "=" + tex_mat(col(b5)) + "-" + tex_mat(col(p5)) + "=" + tex_mat(col(e5)),
    "s5": r"A^T\hat{\mathbf{e}}=" + tex_mat(A5.T) + tex_mat(col(e5)) + "=" + tex_mat(np.zeros((2, 1)), blank=True, w=BLW),
    "s5_key": r"A^T\hat{\mathbf{e}}=" + tex_mat(A5.T) + tex_mat(col(e5)) + "=" + tex_mat(col(A5.T @ e5)),
    # Exit ticket
    "t3": r"A=" + tex_mat(TQ3_A) + r",\qquad \hat{\mathbf{e}}=" + tex_mat(col(TQ3_e)),
    "t4": r"A=" + tex_mat(TQ4_A) + r",\qquad \mathbf{b}=" + tex_mat(col(TQ4_b)),
    "t4_key": r"A^TA=" + tex_mat(TQ4_AtA) + r",\quad A^T\mathbf{b}=" + tex_mat(col(TQ4_Atb)) + r"\;\Rightarrow\;\hat{\mathbf{x}}=" + tex_mat(col(TQ4_x)) + r",\quad A\hat{\mathbf{x}}=" + tex_mat(col(TQ4_p)) + r",\quad \hat{\mathbf{e}}=" + tex_mat(col(TQ4_e)),
}
ALT = {k: v for k, v in IMAGES.items() if not v.startswith("<svg")}   # alt text = TeX source
ALT.update({"fig_points": "Scatter plot of the data points (1, 63), (2, 64), (3, 83)",
            "fig_resid": "The data points with the line y = 60 + 5t and orange residual segments",
            "fig_proj": "b above the plane Col(A); Ax-hat is the projection of b; e-hat = b - Ax-hat is perpendicular to Col(A)",
            "fig_proj_blank": "Projection picture with four blank labels to fill in"})

def render_images():
    items = [{"id": k, "svg": v} if v.startswith("<svg") else {"id": k, "tex": v} for k, v in IMAGES.items()]
    os.makedirs(IMG, exist_ok=True)
    jp = os.path.join(IMG, "items.json"); json.dump(items, open(jp, "w"))
    subprocess.run(["node", os.path.join(HERE, "render_images.js"), jp, IMG, KATEX_DIR], check=True)
    os.remove(jp)
    return json.load(open(os.path.join(IMG, "sizes.json")))

# ----------------------------------------------------------------------------------------------
# DOCX helpers
# ----------------------------------------------------------------------------------------------
FONT, MATHFONT = "Open Sans", "Cambria Math"
KEYC = RGBColor(0x6A, 0x1B, 0x9A)          # answer-key purple (red and blue are taken by the colour-coding)
COLORS = {"blue": RGBColor(0x25, 0x63, 0xC9), "red": RGBColor(0xD1, 0x34, 0x2F), "orange": RGBColor(0xD9, 0x77, 0x06),
          "grey": RGBColor(0x66, 0x66, 0x66), "key": KEYC}
TEXT_W = 6.9   # inches between margins

class Builder:
    def __init__(self, key, sizes):
        self.key, self.sizes = key, sizes
        self.doc = Document()
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Inches(8.5), Inches(11)
        sec.left_margin = sec.right_margin = Inches(0.8)
        sec.top_margin, sec.bottom_margin = Inches(0.6), Inches(0.6)
        st = self.doc.styles["Normal"]
        st.font.name, st.font.size = FONT, Pt(10.5)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        st.paragraph_format.space_after = Pt(4); st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.line_spacing = 1.12
        # footer page numbers
        fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._field(fp, "PAGE", size=8.5)

    # ---- low level
    def _field(self, p, code, size=9):
        r = p.add_run(); r.font.size = Pt(size); r.font.color.rgb = COLORS["grey"]
        for tag, text in (("begin", None), (None, code), ("end", None)):
            if tag:
                e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
            else:
                e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = f" {text} "; r._r.append(e)

    def _run(self, p, text, bold=False, italic=False, color=None, size=None, font=None, underline=False):
        r = p.add_run(text)
        r.bold, r.italic, r.underline = bold, italic, underline
        if color is not None: r.font.color.rgb = color
        if size: r.font.size = Pt(size)
        if font:
            r.font.name = font
            rf = r._r.get_or_add_rPr().get_or_add_rFonts()
            for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"): rf.set(qn(a), font)
        return r

    SPECIAL = re.compile(r"(\S\u0302|[^\u0000-\u017F\u2010-\u2026\u2212\u00D7\u2260\u2264\u2265])")

    def emit(self, p, text, math=False, **f):
        """Write text: ᵀ, ^x, ^{..}, _x, _{..} become real super/subscripts (the last four in math only);
        characters Open Sans lacks (ᵀ, ‖, ℝ, x̂, arrows...) fall back to the math font."""
        parts = re.split(r"(\^\{[^}]*\}|\^.|_\{[^}]*\}|_.|ᵀ)" if math else r"(ᵀ)", text)
        for part in parts:
            if not part: continue
            sup = sub = False
            if part == "ᵀ": part, sup = "T", True
            elif math and part[0] in "^_" and len(part) > 1:
                sup, sub = part[0] == "^", part[0] == "_"
                part = part[2:-1] if part[1] == "{" else part[1]
            for seg in ([part] if math else self.SPECIAL.split(part)):
                if not seg: continue
                ff = dict(f)
                if not math and self.SPECIAL.fullmatch(seg): ff["font"] = MATHFONT
                r = self._run(p, seg, **ff)
                if sup: r.font.superscript = True
                if sub: r.font.subscript = True

    def pic(self, p, name, scale=0.82, max_w=TEXT_W):
        w_css, _ = self.sizes[name]
        w = min(w_css / 96 * scale, max_w)
        r = p.add_run(); r.add_picture(os.path.join(IMG, name + ".png"), width=Inches(w))
        dp = r._r.find(".//" + qn("wp:docPr"))
        if dp is not None and name in ALT: dp.set("descr", ALT[name]); dp.set("title", name)
        return r

    TOK = re.compile(r"(\{\{.*?\}\}|@@.*?@@|<<\w+:.*?>>|\$.*?\$|\*\*.*?\*\*|~~.*?~~)")

    def md(self, p, text, base=None):
        """Mini-markup: {{answer|width}} blank, @@img|keyimg|scale@@, <<color:math>>, $math$, **bold**, ~~italic~~"""
        base = dict(base or {})
        for tok in self.TOK.split(text):
            if not tok: continue
            if tok.startswith("{{"):
                body = tok[2:-2]; ans, _, width = body.rpartition("|")
                if not width.isdigit(): ans, width = body, ""
                width = int(width) if width else max(8, int(len(re.sub(r"[$*~]", "", ans)) * 1.3))
                if self.key:
                    self._run(p, " ", **base)
                    self.md(p, ans, dict(base, color=KEYC, underline=True, bold=True))
                    self._run(p, " ", **base)
                else:
                    self._run(p, "_" * width, **{k: v for k, v in base.items() if k in ("size",)})
            elif tok.startswith("@@"):
                parts = tok[2:-2].split("|")
                name = parts[1] if (self.key and len(parts) > 1 and parts[1]) else parts[0]
                scale = float(parts[2]) if len(parts) > 2 else 0.82
                self.pic(p, name, scale)
            elif tok.startswith("<<"):
                c, _, body = tok[2:-2].partition(":")
                self.emit(p, body, math=True, **dict(base, color=COLORS[c], bold=True, italic=True, font=MATHFONT))
            elif tok.startswith("$"):
                self.emit(p, tok[1:-1], math=True, **dict(base, italic=True, font=MATHFONT))
            elif tok.startswith("**"):
                self.md(p, tok[2:-2], dict(base, bold=True))
            elif tok.startswith("~~"):
                self.md(p, tok[2:-2], dict(base, italic=True))
            else:
                self.emit(p, tok, **base)
        return p

    # ---- block level
    def par(self, text="", after=4, before=0, align=None, indent=0, size=None, base=None, keep_next=False, container=None, new_page=False):
        p = (container or self.doc).add_paragraph()
        pf = p.paragraph_format; pf.space_after, pf.space_before = Pt(after), Pt(before)
        if new_page: pf.page_break_before = True
        if indent: pf.left_indent = Inches(indent)
        if align == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if keep_next: pf.keep_with_next = True
        b = dict(base or {});
        if size: b["size"] = size
        self.md(p, text, b)
        return p

    def keyonly(self, text, **kw):
        """A line that only appears on the answer key (worked answers)."""
        if self.key: return self.par(text, base={"color": KEYC}, **kw)

    def space(self, pts):
        """Blank writing space on the student copy, or nothing on the key."""
        if not self.key:
            p = self.doc.add_paragraph(); p.paragraph_format.space_after = Pt(pts); p.paragraph_format.line_spacing = 1

    def part(self, title, slide=None):
        p = self.par("", before=12, after=4, keep_next=True)
        self._run(p, title, bold=True, size=11.5)
        if slide: self._run(p, f"   (Slides: {slide})", size=8.5, color=COLORS["grey"])

    def sub(self, text, before=6):
        return self.par(text, before=before, after=3, keep_next=True, base={"bold": True})

    def bullets(self, items, container=None, sym="○", after=1, size=None):
        for it in items:
            p = self.par(f"{sym}  " + it, after=after, container=container, size=size)
            p.paragraph_format.left_indent = Inches(0.22); p.paragraph_format.first_line_indent = Inches(-0.17)

    def blank_lines(self, n, key_text=None):
        if self.key:
            if key_text: self.par(key_text, base={"color": KEYC}, indent=0.15)
            return
        for _ in range(n):
            p = self.par("_" * 86, after=2); p.paragraph_format.line_spacing = 1.45

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ---- tables
    @staticmethod
    def _shade(cell, fill):
        tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), fill); tcPr.append(sh)

    @staticmethod
    def _borders(table, color="000000", sz=6, inside=True):
        tblPr = table._tbl.tblPr; b = OxmlElement("w:tblBorders")
        for edge in ("top", "left", "bottom", "right") + (("insideH", "insideV") if inside else ()):
            e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "single"); e.set(qn("w:sz"), str(sz)); e.set(qn("w:color"), color); b.append(e)
        tblPr.append(b)

    @staticmethod
    def _cell_margins(table, top=60, bottom=60, left=100, right=100):
        tblPr = table._tbl.tblPr; m = OxmlElement("w:tblCellMar")
        for k, v in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
            e = OxmlElement(f"w:{k}"); e.set(qn("w:w"), str(v)); e.set(qn("w:type"), "dxa"); m.append(e)
        tblPr.append(m)

    def table(self, rows, cols, widths, header=False, border="000000"):
        t = self.doc.add_table(rows=rows, cols=cols)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
        self._borders(t, border); self._cell_margins(t)
        for r in t.rows:
            trPr = r._tr.get_or_add_trPr(); cs = OxmlElement("w:cantSplit"); trPr.append(cs)
            for i, c in enumerate(r.cells): c.width = Inches(widths[i])
        # explicit grid + fixed layout so Word, LibreOffice and Google Docs all honour the column widths
        for i, gc in enumerate(t._tbl.tblGrid.findall(qn("w:gridCol"))): gc.set(qn("w:w"), str(int(widths[i] * 1440)))
        tblPr = t._tbl.tblPr
        tw = OxmlElement("w:tblW"); tw.set(qn("w:w"), str(int(sum(widths) * 1440))); tw.set(qn("w:type"), "dxa"); tblPr.append(tw)
        lay = OxmlElement("w:tblLayout"); lay.set(qn("w:type"), "fixed"); tblPr.append(lay)
        return t

    def cell(self, c, text, size=None, base=None, align=None, after=2):
        p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(after)
        if align == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        b = dict(base or {});
        if size: b["size"] = size
        self.md(p, text, b); return p

    def cell_par(self, c, text, size=None, base=None, after=2, align=None):
        p = c.add_paragraph(); p.paragraph_format.space_after = Pt(after)
        if align == "center": p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        b = dict(base or {});
        if size: b["size"] = size
        self.md(p, text, b); return p

    def box(self, text_lines, fill=None, border="000000", label=None, label_color=None, height=None, key_lines=None, keep=False):
        """Single-cell boxed note (like the boxed notes in the L7 handout)."""
        t = self.table(1, 1, [TEXT_W], border=border)
        c = t.rows[0].cells[0]
        if fill: self._shade(c, fill)
        if height:
            t.rows[0].height = Pt(height); t.rows[0].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        first = True
        if label:
            p = c.paragraphs[0]; self._run(p, label + "  ", bold=True, color=label_color); first = False
            self.md(p, text_lines[0]); text_lines = text_lines[1:]
            p.paragraph_format.space_after = Pt(2)
        for ln in text_lines:
            if first: self.cell(c, ln); first = False
            else: self.cell_par(c, ln)
        if self.key and key_lines:
            for ln in key_lines: self.cell_par(c, ln, base={"color": KEYC})
        if keep:
            for q in c.paragraphs: q.paragraph_format.keep_with_next = True
        self.par("", after=2, keep_next=keep)
        return t

    def watch(self, text):
        """Anticipated misconception callout."""
        return self.box([text], fill="FFF4E0", border="E0A030", label="Watch out!", label_color=COLORS["orange"])

    def connect(self, text):
        """Big-picture link back to core course ideas."""
        return self.box([text], fill="EAF1FC", border="7DA0D8", label="Big picture:", label_color=COLORS["blue"])

    def steps(self, rows, left_w=4.3, height=46, head=None):
        """L7-style derivation table: left = student work (blank on student copy), right = the reason."""
        n = len(rows) + (1 if head else 0)
        t = self.table(n, 2, [left_w, TEXT_W - left_w])
        i0 = 0
        if head:
            self.cell(t.rows[0].cells[0], head[0], base={"bold": True}, align="center")
            self.cell(t.rows[0].cells[1], head[1], base={"bold": True})
            i0 = 1
        for i, (given, key_ans, reason) in enumerate(rows):
            r = t.rows[i0 + i]
            r.height = Pt(height); r.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
            c0, c1 = r.cells
            c0.vertical_alignment = c1.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if given: self.cell(c0, given, align="center")
            elif self.key: self.cell(c0, key_ans, base={"color": KEYC, "bold": True}, align="center")
            self.cell(c1, reason)
        self.par("", after=2)
        return t

    def header(self, title, intro):
        p = self.par("", after=0)
        p.paragraph_format.tab_stops.add_tab_stop(Inches(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
        self._run(p, "Advanced Topics: Linear Algebra", bold=True)
        if self.key: self._run(p, "\tANSWER KEY (answers in purple)", bold=True, color=KEYC)
        else: self._run(p, "\tName: ______________________________")
        p = self.par("", after=2); self._run(p, title, bold=True)
        self.par(intro, after=6)

    def save(self, path):
        self.doc.save(path)

# ----------------------------------------------------------------------------------------------
# Worksheet content
# ----------------------------------------------------------------------------------------------
def worksheet(B):
    K = B.key
    B.header("Linear Algebra Masterclass - The Method of Least Squares (Chapter 6)",
             "Today we will learn how to find the “next best” solution to a system that has ~~no~~ solution. We start with a "
             "line of best fit through data, then generalize to any matrix using the Chapter 6 tools of column space, "
             "orthogonality, and projection. Follow along with the slides and fill in each Part as we go. "
             "~~Presented by Leo, Tyler & Shreyas.~~")

    # Targets / vocab / big ideas table (same layout as the L7 handouts)
    t = B.table(2, 2, [3.35, TEXT_W - 3.35])
    a = t.cell(0, 0).merge(t.cell(1, 0))
    B.cell(a, "**Learning Targets:**")
    B.bullets([
        "Explain why an inconsistent system $Ax = b$ has no exact solution, and what the “best” approximate solution means.",
        "Compute residuals and use the ~~sum of squared errors~~ to judge how well a line fits data.",
        f"Explain why the error $ê = b − A{X_}$ is orthogonal to $Col(A)$ and use it to derive $A{T_}A{X_} = A{T_}b$.",
        f"Solve the normal equations for ${X_}$, find the projection $A{X_}$ and the error $ê$, and check the answer.",
    ], container=a, size=9.5)
    B.cell(t.cell(0, 1), "**Key Vocabulary:** Inconsistent System, Residual, Sum of Squared Errors, Least-Squares Solution "
           f"${X_}$, Column Space $Col(A)$, Orthogonal Projection, Error Vector $ê$, Normal Equations", size=9.5)
    B.cell(t.cell(1, 1), "**Big Ideas & Takeaways:** When $Ax = b$ has no solution, we pick the "
           f"${X_}$ that makes $A{X_}$ as close as possible to $b$. The closest point in $Col(A)$ is the "
           f"**orthogonal projection** of $b$, so the error $ê = b − A{X_}$ is perpendicular to every column of $A$. "
           f"That one fact gives the **normal equations** $A{T_}A{X_} = A{T_}b$.", size=9.5)
    B.par("", after=2)

    # ---------------- Part 0
    B.part("Part 0: Introduction - History and Applications", "Introduction, Key Idea · Part 0 Q1")
    B.par("Around 1800, two mathematicians developed the method of least squares independently. "
          "{{Adrien-Marie Legendre|24}} published it first, in 1805. {{Carl Friedrich Gauss|24}} published in 1809, but "
          "said he had used it since 1795. In 1801 he used it to predict where the dwarf planet {{Ceres|12}} would "
          "reappear after astronomers lost track of it behind the Sun.")
    B.par("Applications shown today:   1. Astronomy (planet and comet orbits)     2. {{GPS / navigation|22}}", after=1)
    B.par("                                              3. {{Predicting trends (stocks, economics)|30}}")
    B.par("**Hook:** ~~“What are the most optimal human settings to get a solid GPA?”~~  Which habit would you measure, "
          "and why can’t one formula fit ~~every~~ student exactly?", after=2)
    B.blank_lines(2, "Sample: hours of sleep or study time. Real data is noisy, so no single line passes through every point. "
                     "We want the line that is “closest” to all of them.")

    B.sub("Key Idea (Q1): How do we find the next best solution to a problem that doesn’t have a solution?")
    p = B.par("**Think:**   ", align="center"); B.pic(p, "think", 0.8)
    B.par("The last row says {{0|5}} = {{1|5}}, which is impossible, so the system is {{inconsistent|14}}. "
          "In Chapter 6 language: $b$ is ~~not~~ in {{Col(A)|10}}, so ~~no~~ $x$ makes $Ax = b$. "
          "Instead we look for the $x$ that makes $Ax$ as {{close to b|14}} as possible.")
    B.watch("“No solution” does not mean “give up.” Real measurements always contain noise, so systems built from data "
            "(more equations than unknowns) are almost never consistent. Least squares is how we answer them anyway.")

    # ---------------- Part 1
    B.part("Part 1: Foundational Concepts - The Line of Best Fit", "Foundational Concepts · Part 1 Q1a–1c")
    B.sub("Q1a. How can we write a linear equation for multiple points that are not collinear?", before=2)
    t = B.table(1, 2, [3.45, TEXT_W - 3.45], border="FFFFFF")
    c0, c1 = t.rows[0].cells
    B.cell(c0, "@@fig_points|fig_points|0.88@@", align="center")
    B.cell(c1, "Our data: $(1, 63)$, $(2, 64)$, $(3, 83)$.")
    B.cell_par(c1, "1. Sketch the line you think fits best on the graph.")
    B.cell_par(c1, "2. Slope from point 1 to point 2: {{1|6}}")
    B.cell_par(c1, "    Slope from point 2 to point 3: {{19|6}}")
    B.cell_par(c1, "3. Can one line pass through all three points? {{No|6}}  Why?")
    B.cell_par(c1, "{{The slopes are different, so the points are not collinear.|46}}")
    B.par("", after=2)

    B.sub("Q1b. We want a line $y = C + Dt$ through all three points.")
    B.par("Plug each point into $y = C + Dt$:     {{63|4}} $= C + D($ {{1|3}} $)$       {{64|4}} $= C + D($ {{2|3}} $)$"
          "       {{83|4}} $= C + D($ {{3|3}} $)$")
    B.par(f"Now write the system as $Ax = b$:", after=2)
    p = B.par("", align="center"); B.md(p, "@@sys1b|sys1b_key|0.8@@")
    B.par("There are {{3|4}} equations but only {{2|4}} unknowns ($C$ and $D$), so the system is ~~overdetermined~~. "
          "Column 1 of $A$ (all 1’s) multiplies {{C|4}}; column 2 holds the {{t-values (1, 2, 3)|20}}.")

    B.sub("Q1c. Residuals, Absolute Values, Squares")
    t = B.table(1, 2, [3.45, TEXT_W - 3.45], border="FFFFFF")
    c0, c1 = t.rows[0].cells
    B.cell(c0, "@@fig_resid|fig_resid|0.88@@", align="center")
    B.cell(c1, "The slides test the line $y = 60 + 5t$ (not the best line, just a guess).")
    B.cell_par(c1, "A **residual** is the vertical miss:")
    B.cell_par(c1, "$e_i$ = actual $y_i$ − predicted $ŷ_i$", align="center")
    B.cell_par(c1, "Fill in the table. Each orange segment on the graph is one residual.")
    B.par("", after=2)

    t = B.table(5, 6, [0.55, 1.0, 1.55, 1.3, 1.1, 1.4])
    heads = ["$t$", "actual $y$", "predicted $ŷ = 60 + 5t$", "residual $e = y − ŷ$", "absolute $|e|$", "square $e^2$"]
    for j, h in enumerate(heads):
        B.cell(t.rows[0].cells[j], h, base={"bold": True}, align="center", size=9.5); B._shade(t.rows[0].cells[j], "F2F2F2")
    for i in range(3):
        vals = [str(gpa_t[i]), str(gpa_y[i]), "{{%s|6}}" % fmt(pred[i]), "{{%s|6}}" % fmt(resid[i]),
                "{{%s|6}}" % fmt(abs(resid[i])), "{{%s|6}}" % fmt(resid[i] ** 2)]
        for j, v in enumerate(vals): B.cell(t.rows[i + 1].cells[j], v, align="center")
    B.cell(t.rows[4].cells[0], "**Sum**", align="center"); B._shade(t.rows[4].cells[0], "F2F2F2")
    t.rows[4].cells[1].merge(t.rows[4].cells[2])
    for j, v in ((3, SUM_R), (4, SUM_ABS), (5, SUM_SQ)):
        B.cell(t.rows[4].cells[j], "{{%s|6}}" % fmt(v), align="center")
    B.par("", after=2)

    B.par("**Problem with adding residuals:** {{Positive and negative misses cancel. This line’s residuals add to 0, yet it misses every point.|70}}")
    B.par("**Problem with absolute values:** {{|e| has a sharp corner at 0, so it is hard to minimize with algebra, and it has no nice geometry.|70}}")
    B.par("**Why squares win:** {{Squares are never negative, they punish big misses most, and the sum of squares is a squared length (geometry!).|70}}")
    B.box([f"Let $e$ be the vector of residuals (the side length of each square). "
           f"**Least-squares solution:** ${X_}$ is the $x$ that makes $e_1^2 + e_2^2 + e_3^2$ as {{{{small|12}}}} as possible."],
          fill="F7F7F7")
    B.watch("A sum of residuals equal to 0 does ~~not~~ mean a perfect fit. Above, $−2 − 6 + 8 = 0$ even though the line misses "
            "all three points. Always add the ~~squares~~.")
    B.connect("$e_1^2 + e_2^2 + e_3^2$ is exactly $‖e‖^2$, the squared ~~length~~ of the error vector. "
              "So “smallest total squared error” means “shortest error vector.” Part 2 turns this into geometry.")

    # ---------------- Part 2
    B.part("Part 2: Generalizing to Higher Dimensions", "Generalizing to More Dimensions · Q1–Q5")
    B.par("**1. What can we define as “closeness”? What makes a vector “closer” than another?**", keep_next=True)
    B.par("We want to minimize  $‖b − Ax‖$  →  minimize  $‖b − Ax‖^2$.   Squaring {{removes the square root|24}}, which makes "
          "the math easier, and does not change which $x$ is best.", indent=0.15)
    B.par("**2. What would be the closest vector in Col(A) to b?**", keep_next=True)
    B.par("Every product $Ax = x_1a_1 + x_2a_2 + … + x_na_n$ is a linear combination of the {{columns|10}} of $A$, so $Ax$ "
          "always lies in {{Col(A)|10}}. The closest vector in $Col(A)$ to $b$ is the {{orthogonal projection of b onto Col(A)|34}}:", indent=0.15)
    B.par(f"$A{X_} = proj_{{Col(A)}} b$,   which minimizes  $‖b − A{X_}‖^2$.", align="center")
    B.par(f"**3. Any special relationship between b and A{X_}?** (hint: look at $b − A{X_}$)", keep_next=True)
    t = B.table(1, 2, [3.9, TEXT_W - 3.9], border="FFFFFF")
    c0, c1 = t.rows[0].cells
    B.cell(c0, "@@fig_proj|fig_proj|0.72@@", align="center")
    B.cell(c1, "Colour code (same as the slides):")
    B.cell_par(c1, "$b$ (black): the target we can’t reach")
    B.cell_par(c1, f"<<blue:A{X_}>>: the closest point we ~~can~~ reach")
    B.cell_par(c1, f"<<red:ê = b − A{X_}>>: the error (shortest path)")
    B.cell_par(c1, f"$ê$ is {{{{orthogonal|12}}}} to every vector in $Col(A)$, so $ê$ is perpendicular to each column $a_1, …, a_n$ of $A$.")
    B.par("", after=2)
    B.watch(f"${X_}$ is ~~not~~ the vector closest to $b$; <<blue:A{X_}>> is. If $A$ is $m × n$, then ${X_}$ lives in $ℝ^n$ "
            f"(it holds the weights $C, D, …$) while $b$ and $A{X_}$ live in $ℝ^m$.")

    B.par(f"**4. ê is orthogonal to the column space of A. What happens if we compute A{T_}ê?**", keep_next=True)
    B.par(f"The rows of $A{T_}$ are the columns of $A$, so each entry of $A{T_}ê$ is a {{{{dot product|14}}}} of one column with $ê$:", keep_next=True)
    p = B.par("", align="center"); B.pic(p, "stack", 0.72)
    B.par(f"**5. Finally, substitute ê = b − A{X_}.** Fill in the left column; the right column gives the reason.", keep_next=True)
    B.steps([
        (None, f"a₁ · ê = 0,  a₂ · ê = 0, …,  aₙ · ê = 0", "$ê$ is perpendicular to every column of $A$"),
        (None, f"A{T_}ê = 0", f"Stack the dot products: row $i$ of $A{T_}$ is column $a_i$"),
        (None, f"A{T_}(b − A{X_}) = 0", f"Substitute $ê = b − A{X_}$"),
        (None, f"A{T_}b − A{T_}A{X_} = 0", "Distribute $A" + T_ + "$"),
        (None, f"A{T_}A{X_} = A{T_}b", "Rearrange: the **normal equations**"),
    ], height=30, head=("Work", "Reason"))
    B.box([f"**Size check: why can we multiply $A{T_}$ by $ê$?**  Suppose $A$ is $m × n$ ($m$ data points, $n$ unknowns). Fill in each size:"],
          fill="F7F7F7", keep=True)
    t = B.table(2, 7, [TEXT_W / 7] * 7)
    for j, (h, v) in enumerate([("$A$", "m × n"), (f"${X_}$", "{{n × 1|7}}"), ("$b$", "{{m × 1|7}}"), ("$ê$", "{{m × 1|7}}"),
                                (f"$A{T_}$", "{{n × m|7}}"), (f"$A{T_}ê$", "{{n × 1|7}}"), (f"$A{T_}A$", "{{n × n|7}}")]):
        B.cell(t.rows[0].cells[j], h, align="center", base={"bold": True}); B._shade(t.rows[0].cells[j], "F2F2F2")
        B.cell(t.rows[1].cells[j], v, align="center")
    B.par(f"$A{T_}$ has {{{{m|3}}}} columns and $ê$ has {{{{m|3}}}} entries, so the product is always defined. "
          f"$A{T_}A$ is ~~square~~ even when $A$ is not.", before=3)
    B.watch(f"You can’t “cancel” $A{T_}$ from both sides of $A{T_}A{X_} = A{T_}b$: that would give $A{X_} = b$, which has no solution. "
            "And $A$ has no inverse ($A$ isn’t even square), which is why we multiply by $A" + T_ + "$ first.")
    B.connect(f"Vectors with $A{T_}y = 0$ form $Nul(A{T_})$. So $ê$ lives in $Nul(A{T_})$, which is the "
              f"~~orthogonal complement~~ of $Col(A)$: column space, null space, transpose and orthogonality all meet here.")

    # ---------------- Part 3
    B.part("Part 3: Activity - The Closest Point in Col(A)", "“Open up your laptops” · least-squares.vercel.app/#closest")
    B.par("**Think-Pair-Share.** Open **least-squares.vercel.app/#closest**. The plane is $Col(A)$, $b$ floats above it, "
          "$p$ is the point directly below $b$, and the orange point $y$ is ~~any other~~ point in $Col(A)$. "
          "Use the sliders to put $y$ at each position and record the readouts.")
    t = B.table(6, 5, [1.7, 1.1, 1.1, 1.5, 1.5])
    heads = ["Sliders (left/right, front/back)", "$|p − y|$", "$|b − y|$", "$|b − p|^2 + |p − y|^2$", "$|b − y|^2$"]
    for j, h in enumerate(heads):
        B.cell(t.rows[0].cells[j], h, base={"bold": True}, align="center", size=9.5); B._shade(t.rows[0].cells[j], "F2F2F2")
    for i, (u, v) in enumerate(app_rows):
        r, d = app_vals(u, v)
        lab = f"({fmt(u)}, {fmt(v)})" + ("  start" if i == 0 else "") + ("  “Move y to p”" if (u, v) == (0, 0) else "")
        vals = [lab, "{{%.2f|6}}" % r, "{{%.2f|6}}" % d, "{{%.2f|8}}" % (H_APP ** 2 + r * r), "{{%.2f|8}}" % (d * d)]
        for j, v_ in enumerate(vals): B.cell(t.rows[i + 1].cells[j], v_, align="center")
    B.par("", after=2)
    B.par("1. Which distance never changes as $y$ moves? {{|b − p| = 3.00|16}}   2. When is $|b − y|$ smallest? {{When y = p (3.00)|20}}")
    B.par("3. With your partner, use the Pythagorean theorem to explain why ~~no~~ point $y$ in $Col(A)$ can beat $p$:", after=2)
    B.blank_lines(2, "b, p and y form a right triangle with the right angle at p, so |b − y|² = |b − p|² + |p − y|² ≥ |b − p|². "
                     "The extra |p − y|² is 0 only when y = p.")
    B.par(f"4. Connect it: $p$ = {{{{A{X_}|8}}}}, the projection of $b$, and $b − p$ = {{{{ê|5}}}}, which is "
          f"{{{{perpendicular|12}}}} to the plane $Col(A)$.")

    # ---------------- Part 4
    B.part("Part 4: Key Takeaways", "Key Takeaways (2D) · Key Takeaways (General form)")
    B.sub("In 2D (fitting a line to data points):", before=2)
    p = B.par("", align="center"); B.pic(p, "err2d", 0.72)
    B.par("$y_i$ = {{the actual data value (each data point)|34}}      $ŷ_i$ = {{the value the line predicts at $t_i$|30}}")
    B.par("For $y = 60 + 5t$ from Part 1, Error = {{104|6}}. The same formula works for hundreds of data points: "
          "every orange segment is one $y_i − ŷ_i$.")
    B.sub("In general (any matrix A):")
    t = B.table(1, 2, [3.9, TEXT_W - 3.9], border="FFFFFF")
    c0, c1 = t.rows[0].cells
    B.cell(c0, "@@fig_proj_blank|fig_proj|0.72@@", align="center")
    B.cell(c1, "**Label the picture:**")
    B.cell_par(c1, "(1) {{b|8}}     (2) {{Ax̂|8}}")
    B.cell_par(c1, "(3) {{ê = b − Ax̂|8}}     (4) {{Col(A)|8}}")
    B.cell_par(c1, f"**MAIN EQUATION:**  {{{{A{T_}A{X_} = A{T_}b|16}}}}")
    B.cell_par(c1, "**Recipe:**")
    B.cell_par(c1, f"Step 1: compute {{{{A{T_}A|8}}}}")
    B.cell_par(c1, f"Step 2: compute {{{{A{T_}b|8}}}}")
    B.cell_par(c1, f"Step 3: solve for {{{{{X_}|6}}}}")
    B.cell_par(c1, f"Step 4 (check): {{{{A{T_}ê = 0|10}}}}")
    B.par("", after=2)

    # ---------------- Part 5
    B.part("Part 5: Problem Walkthrough (Hard)", "Problem Walkthrough · Q1 A–B")
    B.par(f"**Q1 A)** Given the matrix $A$ and vector $b$ below, find the least-squares solution ${X_}$ to the inconsistent system $Ax = b$.", keep_next=True)
    p = B.par("", align="center"); B.pic(p, "q1", 0.8)
    rows = [("s1", "Step 1: Compute $A" + T_ + "A$"), ("s2", "Step 2: Compute $A" + T_ + "b$"),
            ("s3", f"Step 3: Solve $A{T_}A{X_} = A{T_}b$ for ${X_}$")]
    t = B.table(len(rows), 2, [1.45, TEXT_W - 1.45])
    for i, (img, lab) in enumerate(rows):
        r = t.rows[i]; r.height = Pt(66); r.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST
        for c in r.cells: c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        B.cell(r.cells[0], lab)
        B.cell(r.cells[1], f"@@{img}|{img}_key|0.72@@", align="center")
    B.par("", after=2)
    B.par(f"**Q1 B)** Identify the error vector $ê = b − A{X_}$.", keep_next=True)
    p = B.par("", align="center"); B.md(p, "@@s4|s4_key|0.72@@")
    B.par(f"**Check your answer** (self-assessment): is $ê$ really perpendicular to $Col(A)$?", keep_next=True)
    p = B.par("", align="center"); B.md(p, "@@s5|s5_key|0.72@@")
    B.par(f"Smallest possible squared error: $‖ê‖^2$ = {{{{{fmt(E5SQ)}|5}}}}.   Is $b$ in $Col(A)$? {{{{No, because ê ≠ 0|18}}}}   "
          f"The closest point to $b$ in $Col(A)$ is $A{X_}$ = {{{{({', '.join(fmt(v) for v in p5)})|10}}}}.")
    B.watch(f"Keep $b − A{X_}$ in that order, and remember $A{X_}$ is a ~~vector~~ in $ℝ^3$ here, not the numbers in ${X_}$. "
            "If your check is not zero, recheck $A" + T_ + "b$ first: that is where most arithmetic slips happen.")

    extensions(B)

    # ---------------- Summary guide (last page, a take-away reference)
    B.par("**Summary Guide - Least Squares at a Glance**", after=4, size=12, new_page=True)
    t = B.table(7, 2, [1.6, TEXT_W - 1.6])
    rows = [
        ("The problem", "$Ax = b$ has no solution when $b$ is not in $Col(A)$, e.g. more data points (equations) than unknowns."),
        ("What “best” means", f"Choose ${X_}$ to make the total squared error $‖b − Ax‖^2 = e_1^2 + … + e_m^2$ as small as possible. "
                              "Squares: no cancelling, big misses count most, and the total is a squared length."),
        ("The geometry", f"<<blue:A{X_}>> is the orthogonal projection of $b$ onto $Col(A)$, the closest point we can reach. "
                         f"The error <<red:ê = b − A{X_}>> is perpendicular to $Col(A)$ (Pythagoras: no other point is closer)."),
        ("The equation", f"$ê ⊥$ every column  ⇔  $A{T_}ê = 0$  ⇔  $A{T_}A{X_} = A{T_}b$ (the **normal equations**). "
                         f"If the columns of $A$ are independent, $A{T_}A$ is invertible and ${X_} = (A{T_}A)^{{−1}}A{T_}b$."),
        ("The recipe", f"1. $A{T_}A$   2. $A{T_}b$   3. solve for ${X_}$   4. $ê = b − A{X_}$   5. check $A{T_}ê = 0$"),
        ("Sizes", f"$A$ is $m × n$  →  $A{T_}A$: $n × n$,  $A{T_}b$: $n × 1$,  ${X_}$: $n × 1$,  $A{X_}$ and $ê$: $m × 1$."),
        ("Where it’s used", "Astronomy (Gauss and Ceres, 1801), GPS positioning, trend lines in finance and science, "
                            "and linear regression in statistics and machine learning."),
    ]
    for i, (h, v) in enumerate(rows):
        B.cell(t.rows[i].cells[0], f"**{h}**"); B._shade(t.rows[i].cells[0], "F2F2F2")
        B.cell(t.rows[i].cells[1], v)
    B.par("", after=2)
    B.box(["**Common pitfalls**"], fill="FFF4E0", border="E0A030")
    tb = B.doc.tables[-1].rows[0].cells[0]
    B.bullets([
        "Residuals that add to 0 can still be a terrible fit. Add the ~~squares~~.",
        f"${X_}$ is the list of weights; $A{X_}$ is the closest vector to $b$.",
        f"Don’t cancel $A{T_}$ or look for $A^{{−1}}$: solve $A{T_}A{X_} = A{T_}b$.",
        f"Order matters: $ê = b − A{X_}$, and the check is $A{T_}ê = 0$ (every entry, i.e. every column).",
        f"If $Ax = b$ ~~is~~ consistent, least squares gives the exact solution ($ê = 0$).",
    ], container=tb, sym="•", size=9.5)
    B.par("**Self-check:** circle one for each (1 = not yet, 4 = I could teach it)", before=4, after=2)
    t = B.table(4, 2, [5.2, TEXT_W - 5.2])
    for i, s in enumerate(["I can explain why $Ax = b$ can fail and what least squares minimizes.",
                           f"I can explain why $ê = b − A{X_}$ is perpendicular to $Col(A)$.",
                           f"I can solve the normal equations $A{T_}A{X_} = A{T_}b$ and check $A{T_}ê = 0$.",
                           "I can set up $A$ and $b$ from data points for a line $y = C + Dt$."]):
        B.cell(t.rows[i].cells[0], s, size=9.5); B.cell(t.rows[i].cells[1], "1     2     3     4", align="center")
    B.par("One question I still have:", before=6, after=2)
    B.blank_lines(2, "(student’s own question)")

def extensions(B):
    B.par("**Least Squares - Extensions & Discussion (Home Practice)**", before=14, after=4, size=12, keep_next=True)
    B.par("These go beyond the lesson. Try them with a partner or at home.", after=6)
    B.sub("E1. When “adding the errors” fails", before=2)
    B.par(f"The flat line $y = 70$ also has residuals that add to 0: $e$ = ({', '.join(fmt(v) for v in ext_res)}). "
          f"Find its total squared error and compare it with your Error for $y = 60 + 5t$ from Part 1. "
          "Then explain why ~~every~~ line through the point $(2, 70)$ has residuals that add to 0.")
    B.space(34)
    B.keyonly(f"Squared error = {' + '.join(fmt(v ** 2) for v in ext_res)} = {fmt((ext_res ** 2).sum())}, much worse than "
              f"{fmt(SUM_SQ)}. (2, 70) is the average point (mean t, mean y); a line through it has "
              "Σ(yᵢ − ŷᵢ) = 3·(mean y) − 3·ŷ(mean t) = 0.")
    B.sub("E2. What if there ~~is~~ a solution?")
    B.par(f"Suppose $b$ is already in $Col(A)$. What are $A{X_}$ and $ê$? Does least squares agree with the exact solution?")
    B.space(26)
    B.keyonly(f"The closest point of Col(A) to b is b itself, so A{X_} = b, ê = 0, and {X_} is the exact solution.")
    B.sub("E3. Bending the line")
    B.par("To fit a parabola $y = C + Dt + Et^2$ to the three Part 1 points, what is the new matrix $A$? "
          "What error do you get, and is a “perfect fit” always better?")
    B.space(34)
    B.keyonly("A has rows (1, t, t²): (1,1,1), (1,2,4), (1,3,9). It is square and invertible, so the parabola passes through "
              "all three points and ê = 0. That is overfitting: with 3 parameters any 3 points fit perfectly, so a perfect fit "
              "says nothing about new data.")
    B.sub(f"E4. Why does {X_} exist and stay unique?")
    B.par(f"Show that if the columns of $A$ are independent, $A{T_}A$ is invertible. "
          f"(Hint: if $A{T_}Ax = 0$, multiply on the left by $x{T_}$ and recognize $‖Ax‖^2$.)")
    B.space(34)
    B.keyonly(f"If A{T_}Ax = 0 then x{T_}A{T_}Ax = (Ax)·(Ax) = ‖Ax‖² = 0, so Ax = 0. Independent columns give x = 0, "
              f"so Nul(A{T_}A) = {{0}} and the square matrix A{T_}A is invertible.")
    B.sub("E5. Discussion: Gauss and Ceres")
    B.par("Gauss had only a few observations of Ceres, each with measurement error, and an orbit with six unknowns. "
          "Why would his system be inconsistent, and why is “closest” the right goal?")
    B.space(30)
    B.keyonly("More observations than unknowns, plus measurement error, so no orbit matches every observation exactly. "
              "The least-squares orbit balances all the errors and makes the total squared miss smallest.")

def exit_ticket(B):
    B.header("Linear Algebra Masterclass - Least Squares: Check for Understanding (Exit Ticket)",
             "Work individually, no notes, about 5 minutes. Show your reasoning; a correct answer with no reasoning earns partial credit.   **Score:  ______ / 10**")
    B.par(f"**1.** (2 pts) The system $Ax = b$ has no solution, and ${X_}$ is its least-squares solution. Circle the ~~true~~ statement.", keep_next=True)
    for s, txt in (("A", f"$A{X_} = b$, apart from rounding."), ("B", f"$A{X_}$ is the vector in $Col(A)$ that is closest to $b$."),
                   ("C", f"${X_}$ is the vector that is closest to $b$."), ("D", f"${X_}$ makes the sum of the entries of $b − A{X_}$ as small as possible.")):
        B.par(f"({s})  {txt}", indent=0.3, after=1)
    B.keyonly("Answer: (B). (A) ignores that b is not in Col(A); (C) mixes up x̂ (in ℝⁿ) with Ax̂ (in ℝᵐ); "
              "(D) is the “add the residuals” trap from Part 1.", before=2)
    B.par(f"**2.** (2 pts) A study fits a parabola to 50 data points, so $A$ is $50 × 3$. Give the size of each, "
          f"and explain why $A{T_}ê$ is defined.", before=8)
    B.par(f"$A{T_}A$: {{{{3 × 3|8}}}}     $A{T_}b$: {{{{3 × 1|8}}}}     ${X_}$: {{{{3 × 1|8}}}}     $ê$: {{{{50 × 1|8}}}}")
    B.par(f"Why $A{T_}ê$ is defined: {{{{Aᵀ is 3 × 50 and ê has 50 entries, so the inner sizes match.|56}}}}")
    B.par(f"**3.** (2 pts) A student fits a line $y = C + Dt$ to data at $t = 0, 1, 2$ and says their answer is the "
          "least-squares line because “the errors add up to 0.” Their matrix and error vector are:", before=8, keep_next=True)
    p = B.par("", align="center"); B.pic(p, "t3", 0.72)
    B.par("Is this the least-squares line? Circle:  **Yes  /  No**.   Justify with a calculation:", after=2)
    B.space(40)
    B.keyonly(f"No. Aᵀê = (2 − 1 − 1, 0·2 + 1·(−1) + 2·(−1)) = ({fmt(TQ3_Ate[0])}, {fmt(TQ3_Ate[1])}) ≠ 0. "
              "The error is perpendicular to column 1 (errors add to 0) but not to column 2, so a better line exists. "
              "(1 pt for No, 1 pt for computing the second entry.)")
    B.par(f"**4.** (4 pts) Find the least-squares solution ${X_}$ and the error vector $ê$, then check your answer.", before=8, keep_next=True)
    p = B.par("", align="center"); B.pic(p, "t4", 0.72)
    B.space(120)
    if B.key:
        p = B.par("", align="center"); B.pic(p, "t4_key", 0.62)
        B.keyonly(f"1 pt AᵀA, 1 pt Aᵀb, 1 pt x̂ = (2, 1), 1 pt ê = (−1, −1, 2) with check Aᵀê = (0, 0).")
    B.par("How confident do you feel about least squares right now?   1 (lost)    2    3    4 (I could teach it)", before=8)
    if B.key:
        B.par("**Debrief tally** (mark during grading, then target the most-missed idea in the 5-minute debrief)", before=10, after=2, new_page=True)
        t = B.table(5, 3, [2.6, 2.5, 1.8])
        for j, h in enumerate(["Question · idea", "Wrong answer usually means…", "# missed"]):
            B.cell(t.rows[0].cells[j], h, base={"bold": True}); B._shade(t.rows[0].cells[j], "F2F2F2")
        for i, (a, b) in enumerate([("1 · Ax̂ vs x̂ vs b", "Mixing up x̂ with Ax̂ (C) or summing residuals (D)"),
                                    ("2 · sizes", "Unsure why Aᵀ is needed (A is not square)"),
                                    ("3 · Aᵀê = 0 check", "Only checked “errors add to 0” (column 1)"),
                                    ("4 · normal equations", "Arithmetic in Aᵀb, or reversed b − Ax̂")]):
            B.cell(t.rows[i + 1].cells[0], a); B.cell(t.rows[i + 1].cells[1], b)

# ----------------------------------------------------------------------------------------------
def to_pdf(docx_path):
    out = os.path.dirname(docx_path)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", out, docx_path],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def main():
    sizes = render_images()
    outs = []
    for make, name in ((worksheet, "Least-Squares-Worksheet"), (exit_ticket, "Least-Squares-Exit-Ticket")):
        for key in (False, True):
            B = Builder(key, sizes); make(B)
            path = os.path.join(HERE, name + ("-Answer-Key" if key else "") + ".docx")
            B.save(path); to_pdf(path); outs.append(path)
    print("\n".join(outs))

if __name__ == "__main__":
    main()
