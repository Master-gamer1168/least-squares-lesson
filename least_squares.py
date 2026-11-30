"""Least Squares — a 3Blue1Brown-style explainer, rendered with matplotlib + ffmpeg.

ponytail: Manim needs cairo/LaTeX (not installed), so this is a tiny stateless
renderer: every frame is draw(t) from scratch. Narration is macOS `say`.

Usage:  python least_squares.py            -> renders least_squares.mp4
        python least_squares.py still 42.5  -> writes still_42.5.png (preview)
"""
import hashlib, os, re, subprocess, sys, textwrap, wave
from multiprocessing import Pool

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import imageio_ffmpeg

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "_build")
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H, DPI, FPS = 1920, 1080, 120, 30
VOICE, RATE = "Daniel", 172

BG, WHITE, GREY = "#0e0e12", "#ECECEC", "#7a7a85"
BLUE, GREEN, YELLOW, RED, TEAL = "#58C4DD", "#83C167", "#F7D96F", "#FC6255", "#5CD0B3"

plt.rcParams.update({"font.family": "STIXGeneral", "mathtext.fontset": "stix",
                     "axes.unicode_minus": False})

# ---------------------------------------------------------------- the math
A = np.array([[1, 0], [1, 1], [1, 2]], float)
b = np.array([6, 0, 0], float)
xhat = np.linalg.solve(A.T @ A, A.T @ b)          # (5, -3)
p = A @ xhat                                       # (5, 2, -1)
e = b - p                                          # (1, -2, 1)
assert np.allclose(xhat, [5, -3]) and np.allclose(A.T @ e, 0)
a1, a2 = A[:, 0], A[:, 1]
q1 = a1 / np.linalg.norm(a1)
q2 = np.array([-1, 0, 1]) / np.sqrt(2)             # a2 - a1, orthogonal to a1
PLANE_C = p / 2


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (10 - 15 * x + 6 * x * x)


# ---------------------------------------------------------------- context
class Ctx:
    def __init__(self, fig, ax, t, sc):
        self.fig, self.ax, self.t = fig, ax, t
        self.B, self.D, self.T = sc["B"], sc["D"], sc["T"]

    def P(self, start, dur=1.0):
        return smooth((self.t - start) / dur)

    def at(self, k, frac=0.0, dur=1.0):
        """eased 0->1 starting at `frac` of the way through beat k"""
        return self.P(self.B[k] + frac * self.D[k], dur)

    def end(self, dur=0.6):
        """1 -> 0 over the last `dur` seconds of the scene"""
        return 1 - self.P(self.T - dur - 0.1, dur)


def tx(c, x, y, s, size=30, color=WHITE, alpha=1.0, ha="center", va="center", rise=True, **kw):
    if alpha <= 0.01:
        return
    dy = -0.15 * (1 - alpha) if rise else 0
    c.ax.text(x, y + dy, s, fontsize=size, color=color, alpha=float(alpha), ha=ha, va=va, **kw)


def matrix(c, x, y, rows, alpha=1.0, size=28, colors=None, cw=0.62, rh=0.62, color=WHITE):
    """Bracketed matrix with left edge x, vertical centre y. Returns right edge."""
    nr, nc = len(rows), len(rows[0])
    h, w, pad = nr * rh, nc * cw, 0.1
    if alpha > 0.01:
        for x0, d in ((x, 1), (x + w + 2 * pad, -1)):
            c.ax.plot([x0 + d * .13, x0, x0, x0 + d * .13], [y + h / 2, y + h / 2, y - h / 2, y - h / 2],
                      color=color, lw=2, alpha=float(alpha), solid_capstyle="butt")
        for i, row in enumerate(rows):
            for j, s in enumerate(row):
                col = colors[j] if colors else color
                tx(c, x + pad + cw * (j + .5), y + h / 2 - rh * (i + .5), s, size, col, alpha, rise=False)
    return x + w + 2 * pad


def plot_axes(c, rect, xlim, ylim, alpha=1.0, xlabel="$t$", ylabel="$b$"):
    pa = c.fig.add_axes(rect)
    pa.set_facecolor("none")
    pa.set_xlim(*xlim); pa.set_ylim(*ylim)
    for s in ("top", "right"):
        pa.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        pa.spines[s].set_color(GREY); pa.spines[s].set_alpha(alpha); pa.spines[s].set_linewidth(1.5)
    pa.spines["left"].set_position(("data", 0)); pa.spines["bottom"].set_position(("data", 0))
    pa.tick_params(colors=(*matplotlib.colors.to_rgb(GREY), alpha), labelsize=15)
    for lab in pa.get_xticklabels() + pa.get_yticklabels():
        lab.set_alpha(alpha)
    pa.text(xlim[1], 0.25, xlabel, color=GREY, alpha=alpha, fontsize=22, ha="right", va="bottom")
    pa.text(0.12, ylim[1], ylabel, color=GREY, alpha=alpha, fontsize=22, ha="left", va="top")
    return pa


def draw3d(c, rect, azim, elev=18, cols=1.0, plane=1.0, bvec=1.0, CD=None, err=0.0, perp=0.0,
           plabel=0.0, labels=1.0):
    ax3 = c.fig.add_axes(rect, projection="3d", computed_zorder=False)
    ax3.set_facecolor("none"); ax3.set_axis_off()
    lim = (-2.5, 6.5)
    ax3.set_xlim(*lim); ax3.set_ylim(*lim); ax3.set_zlim(*lim)
    ax3.set_box_aspect((1, 1, 1)); ax3.view_init(elev, azim)
    for v in np.eye(3):                                     # coordinate axes
        seg = np.array([lim[0] * v, lim[1] * v])
        ax3.plot(*seg.T, color=GREY, lw=1, alpha=.45, zorder=1)
    if plane > 0.01:                                        # the column space
        g = np.linspace(-5.5, 5.5, 2)
        al, be = np.meshgrid(g, g)
        pts = PLANE_C[:, None, None] + q1[:, None, None] * al + q2[:, None, None] * be
        ax3.plot_surface(*pts, color=BLUE, alpha=.16 * plane, shade=False, zorder=2)
        for s in np.linspace(-5.5, 5.5, 9):
            for u, v in ((q1, q2), (q2, q1)):
                seg = np.array([PLANE_C + s * u - 5.5 * v, PLANE_C + s * u + 5.5 * v])
                ax3.plot(*seg.T, color=BLUE, lw=.6, alpha=.22 * plane, zorder=2)
        tx3(ax3, PLANE_C + 5.2 * q1 - 5.2 * q2, "column space of $A$", BLUE, plane * labels, 15)

    def arrow(v, color, a, start=np.zeros(3), z=5, lw=3):
        if a > 0.01:
            ax3.quiver(*start, *(v * 1.0), color=color, alpha=float(min(1, a * 3)), lw=lw,
                       arrow_length_ratio=.12 / max(np.linalg.norm(v) / 6, .3), zorder=z)

    g1, g2 = cols, cols
    arrow(a1 * g1, BLUE, cols); arrow(a2 * g2, GREEN, cols)
    tx3(ax3, a1 * 1.25 + [0, -.3, .25], "$a_1$", BLUE, cols * labels)
    tx3(ax3, a2 * 1.15 + [0, .2, .3], "$a_2$", GREEN, cols * labels)
    arrow(b * bvec, YELLOW, bvec, lw=3.5)
    tx3(ax3, b * 1.06 + [0, 0, .5], "$b$", YELLOW, bvec * labels, 24)
    if CD is not None:
        Ax = A @ np.asarray(CD)
        if err > 0.01:
            ax3.plot(*np.array([[0, 0, 0], Ax]).T, color=WHITE, lw=1.2, ls=":", alpha=.6 * err, zorder=4)
            ax3.scatter(*Ax, color=WHITE, s=40, alpha=float(err), zorder=7, depthshade=False)
            arrow(b - Ax, RED, err, start=Ax, z=6, lw=3)
            tx3(ax3, (Ax + b) / 2 + [0, -.5, .5], "$e$", RED, err * labels, 22)
            tx3(ax3, Ax + [0, .35, -.75], "$p$" if plabel > .5 else "$Ax$", WHITE, err * labels, 20)
    if perp > 0.01:
        ue, up = e / np.linalg.norm(e), -q1
        s = .55
        sq = np.array([p + s * up, p + s * up + s * ue, p + s * ue])
        ax3.plot(*sq.T, color=WHITE, lw=1.5, alpha=float(perp), zorder=8)
    return ax3


def tx3(ax3, pos, s, color, alpha, size=20):
    if alpha > 0.01:
        ax3.text(*pos, s, color=color, alpha=float(min(1, alpha)), fontsize=size, ha="center", zorder=10)


# ================================================================ scenes
def s_title(c):
    rng = np.random.default_rng(3)
    xs = np.linspace(1, 15, 26); ys = 2.2 + .35 * xs + rng.normal(0, .7, xs.size)
    a = c.at(0, 0, 2) * c.end()
    c.ax.scatter(xs, ys, s=30, color=BLUE, alpha=.35 * a, zorder=1)
    m, k = np.polyfit(xs, ys, 1)
    u = c.at(0, .25, 4)
    ang = (1 - u) * 1.1                         # line swings into place
    xx = np.array([0, 16]); mid = 8
    yy = (m * mid + k) + np.tan(np.arctan(m) + ang) * (xx - mid)
    c.ax.plot(xx, yy, color=YELLOW, lw=2, alpha=.5 * a * c.at(0, .2))
    tx(c, 8, 5.4, "Least Squares", 66, WHITE, c.at(0, 0, 1.2) * c.end())
    tx(c, 8, 4.3, "the best solution to a system that has no solution", 28, GREY, c.at(0, .25) * c.end())


DATA_T, DATA_B = np.array([0, 1, 2.]), b


def scene_points(c, pa, a, which=(0, 1, 2), starts=None, labels=True):
    for i in which:
        ai = a if starts is None else starts[i] * a
        if ai > .01:
            pa.scatter([DATA_T[i]], [DATA_B[i]], s=110, color=YELLOW, alpha=float(ai), zorder=6)
            if labels:
                pa.text(DATA_T[i] + .1, DATA_B[i] + .35, f"$({DATA_T[i]:.0f},\\,{DATA_B[i]:.0f})$",
                        color=YELLOW, alpha=float(ai), fontsize=17)


def s_data(c):
    fade = c.end()
    pa = plot_axes(c, [.06, .16, .44, .74], (-.6, 3.2), (-3, 8), c.at(0, 0) * fade)
    scene_points(c, pa, fade, starts=[c.at(0, .25 + .22 * i, .6) for i in range(3)])
    # line trying (and failing) to hit all three
    la = c.at(1, .3) * fade
    tt = c.t
    C = 3 + 2.6 * np.sin(.75 * tt); D = -1.6 + 1.6 * np.sin(1.05 * tt + 1)
    xx = np.array([-.6, 3.2])
    stop = c.at(3, .55, .8)
    pa.plot(xx, C + D * xx, color=BLUE, lw=3, alpha=float(la * (1 - .65 * stop)))
    tx(c, 11.6, 7.7, "$b = C + D\\,t$", 38, BLUE, c.at(1, 0) * fade)
    eqs = ["$C + 0D = 6$", "$C + 1D = 0$", "$C + 2D = 0$"]
    for i, s in enumerate(eqs):
        tx(c, 11.6, 6.1 - .85 * i, s, 32, WHITE, c.at(2, .1 + .2 * i, .7) * fade)
    tx(c, 13.9, 5.25, "3 equations\n2 unknowns", 18, GREY, c.at(2, .75) * fade, ha="left")
    tx(c, 11.6, 3.15, "$\\Rightarrow\\ \\ D = 0,\\ \\ C = 0$", 28, WHITE, c.at(3, .12) * fade)
    tx(c, 11.6, 2.4, "$\\Rightarrow\\ \\ 0 = 6$", 28, RED, c.at(3, .38) * fade)
    tx(c, 11.6, 1.45, "no solution: the system is inconsistent", 24, RED, c.at(3, .62) * fade)


def s_matrix(c):
    f = c.end(); a0 = c.at(0, 0) * f
    y = 6.3
    tx(c, 3.1, y, "$A$", 26, GREY, c.at(0, .25) * f, rise=False)
    r = matrix(c, 3.6, y, [["1", "0"], ["1", "1"], ["1", "2"]], a0, colors=[BLUE, GREEN])
    r = matrix(c, r + .15, y, [["C"], ["D"]], c.at(0, .4) * f, color=WHITE)
    tx(c, r + .45, y, "$=$", 32, WHITE, c.at(0, .4) * f)
    matrix(c, r + .9, y, [["6"], ["0"], ["0"]], c.at(0, .55) * f, color=YELLOW)
    tx(c, 4.4, y - 1.45, "ones   times", 16, GREY, c.at(0, .3) * f)
    tx(c, r + 1.28, y - 1.45, "data", 16, YELLOW, c.at(0, .6) * f)
    tx(c, 10.6, y, "$A\\,x = b$", 44, WHITE, c.at(0, .15) * f)
    # column picture
    yc = 2.9; a1_ = c.at(1, .25) * f
    tx(c, 3.0, yc, "$C$", 32, WHITE, a1_)
    r = matrix(c, 3.4, yc, [["1"], ["1"], ["1"]], a1_, color=BLUE)
    tx(c, r + .62, yc, "$+\\ \\ D$", 32, WHITE, a1_)
    r = matrix(c, r + 1.3, yc, [["0"], ["1"], ["2"]], a1_, color=GREEN)
    tx(c, r + .45, yc, "$\\overset{?}{=}$", 34, WHITE, c.at(1, .55) * f)
    matrix(c, r + .9, yc, [["6"], ["0"], ["0"]], c.at(1, .55) * f, color=YELLOW)
    tx(c, 11.6, yc + .3, "Is $b$ a combination", 28, WHITE, c.at(1, .75) * f)
    tx(c, 11.6, yc - .4, "of the columns of $A$?", 28, WHITE, c.at(1, .75) * f)


def wander(t):
    return np.array([3 + 1.4 * np.sin(.9 * t), -.6 + 1.0 * np.cos(1.3 * t)])


def s_space(c):
    f = c.end()
    azim = -150 + 12 * np.sin(c.t / c.T * np.pi)
    # moving A x, then glide to the projection
    g = c.at(3, .25, 2.6)
    CD = (1 - g) * wander(c.t) + g * xhat
    show_err = c.at(2, .3)
    draw3d(c, [-.02, -.02, .66, 1.04], azim, 28, cols=c.at(0, .05, 1.5) * f, plane=c.at(0, .5, 1.5) * f,
           bvec=c.at(1, .05, 1.3) * f, CD=CD, err=show_err * f, perp=c.at(3, .8) * f, plabel=c.at(4, 0))
    tx(c, 12.4, 7.6, "column space", 34, BLUE, c.at(0, .5) * f)
    tx(c, 12.4, 6.95, "all vectors $C\\,a_1 + D\\,a_2$", 24, GREY, c.at(0, .6) * f)
    tx(c, 12.4, 5.8, "$b$ is not on it", 30, YELLOW, c.at(1, .4) * f)
    tx(c, 12.4, 4.5, "$e = b - A\\,x$", 34, RED, c.at(2, .45) * f)
    n = np.linalg.norm(b - A @ CD)
    tx(c, 12.4, 3.6, f"$\\Vert e\\Vert = {n:.3f}$", 30, WHITE, show_err * f)
    tx(c, 12.4, 2.8, f"$C = {CD[0]:.2f},\\ \\ D = {CD[1]:.2f}$", 22, GREY, show_err * f)
    tx(c, 12.4, 1.6, "closest point $p$ = projection of $b$", 26, YELLOW, c.at(4, .1) * f)


def s_normal(c):
    f = c.end()
    draw3d(c, [-.04, .02, .56, .96], -150, 28, CD=xhat, err=1, perp=1, plabel=1)
    x = 11.4
    tx(c, x, 7.7, "$e\\ \\perp$ every column", 32, RED, c.at(0, .1) * f)
    tx(c, x, 6.75, "$a_1^{T} e = 0 \\qquad a_2^{T} e = 0$", 32, WHITE, c.at(0, .5) * f)
    tx(c, x, 5.6, "$A^{T} e = 0$", 36, WHITE, c.at(1, .2) * f)
    tx(c, x, 4.5, "$A^{T}(b - A\\hat{x}) = 0$", 36, WHITE, c.at(2, .1) * f)
    a = c.at(2, .55) * f
    if a > .01:
        c.ax.text(x, 3.15 - .15 * (1 - a), "$A^{T}\\!A\\,\\hat{x} = A^{T} b$", fontsize=46, color=YELLOW,
                  alpha=a, ha="center", va="center",
                  bbox=dict(boxstyle="round,pad=0.45", fc="none", ec=YELLOW, lw=2, alpha=a))
    tx(c, x, 2.05, "the normal equation", 22, YELLOW, a)
    tx(c, x, 1.55, "3 eqs, 2 unknowns  $\\longrightarrow$  2 eqs, 2 unknowns", 22, GREY, c.at(3, .2) * f)
    tx(c, x, 1.0, "one solution whenever the columns are independent", 18, GREY, c.at(3, .55) * f)


def s_compute(c):
    f = c.end(); y = 6.9
    a = c.at(0, .05) * f
    tx(c, .95, y, "$A^{T}\\!A =$", 34, WHITE, a)
    r = matrix(c, 1.9, y, [["1", "1", "1"], ["0", "1", "2"]], a, colors=[WHITE] * 3)
    r = matrix(c, r + .1, y, [["1", "0"], ["1", "1"], ["1", "2"]], a, colors=[BLUE, GREEN])
    tx(c, r + .4, y, "$=$", 32, WHITE, c.at(0, .3) * f)
    matrix(c, r + .8, y, [["3", "3"], ["3", "5"]], c.at(0, .3) * f, color=TEAL)
    a = c.at(0, .5) * f; y2 = y
    tx(c, 9.3, y2, "$A^{T} b =$", 34, WHITE, a)
    r = matrix(c, 10.3, y2, [["1", "1", "1"], ["0", "1", "2"]], a)
    r = matrix(c, r + .1, y2, [["6"], ["0"], ["0"]], a, color=YELLOW)
    tx(c, r + .4, y2, "$=$", 32, WHITE, c.at(0, .7) * f)
    matrix(c, r + .8, y2, [["6"], ["0"]], c.at(0, .7) * f, color=TEAL)
    y3 = 3.9; a = c.at(1, 0) * f
    r = matrix(c, 4.2, y3, [["3", "3"], ["3", "5"]], a, color=TEAL)
    r = matrix(c, r + .1, y3, [["C"], ["D"]], a)
    tx(c, r + .4, y3, "$=$", 32, WHITE, a)
    r = matrix(c, r + .8, y3, [["6"], ["0"]], a, color=TEAL)
    a = c.at(1, .45) * f
    tx(c, r + .8, y3, "$\\Longrightarrow$", 34, WHITE, a)
    tx(c, r + 1.6, y3, "$\\hat{x} =$", 34, WHITE, a)
    matrix(c, r + 2.3, y3, [["5"], ["−3"]], a, color=YELLOW, cw=.8)
    tx(c, 8, 1.6, "$b = 5 - 3\\,t$", 54, YELLOW, c.at(2, .05) * f)


def residual_squares(c, pa, C, D, a, rect):
    """Draw residual segments and true squares on them (pixel-correct)."""
    (x0, x1), (y0, y1) = pa.get_xlim(), pa.get_ylim()
    ratio = ((y1 - y0) / (rect[3] * H)) / ((x1 - x0) / (rect[2] * W))   # x-units per y-unit (screen)
    total = 0
    for ti, bi in zip(DATA_T, DATA_B):
        fit = C + D * ti; r = bi - fit; total += r * r
        pa.plot([ti, ti], [fit, bi], color=RED, lw=2.5, alpha=float(a[0]), zorder=4)
        if a[1] > .01:
            side = abs(r)
            pa.add_patch(Rectangle((ti, min(fit, bi)), side / ratio, side, fc=RED, ec=RED,
                                   alpha=.28 * float(a[1]), lw=1.5, zorder=3))
    return total


def s_squares(c):
    f = c.end()
    rect = [.06, .1, .5, .82]
    pa = plot_axes(c, rect, (-.6, 3.6), (-3, 8), f)
    env = c.at(2, .1, 1) * (1 - c.at(3, 0, 1.6))
    tt = c.t
    C = 5 + 1.3 * env * np.sin(1.3 * tt); D = -3 + .7 * env * np.sin(1.9 * tt + 1)
    la = c.at(0, .05) * f
    xx = np.array([-.6, 3.6])
    pa.plot(xx, C + D * xx, color=BLUE, lw=3, alpha=float(la))
    total = residual_squares(c, pa, C, D, (c.at(0, .35) * f, c.at(1, .1) * f), rect)
    scene_points(c, pa, f, labels=False)
    for ti, lab, dy in ((0, "+1", .5), (1, "−2", -1), (2, "+1", .5)):
        pa.text(ti - .12, C + D * ti + dy, lab, color=RED, fontsize=20, ha="right",
                alpha=float(c.at(0, .5) * f * (1 - env)))
    tx(c, 12.3, 7.6, "$b = C + D\\,t$", 34, BLUE, la * (1 - c.at(3, 0)))
    tx(c, 12.3, 6.4, "$e_1^2 + e_2^2 + e_3^2 = 1 + 4 + 1 = 6$", 28, WHITE, c.at(1, .45) * f * (1 - c.at(2, 0)))
    tx(c, 12.3, 5.6, "$= \\Vert e\\Vert^2$", 28, RED, c.at(1, .7) * f * (1 - c.at(2, 0)))
    a = c.at(2, 0) * f * (1 - c.at(3, .2))
    tx(c, 12.3, 6.0, f"total area $= {total:.2f}$", 34, YELLOW if total < 6.05 else WHITE, a)
    # bar: area vs the minimum
    if a > .01:
        c.ax.add_patch(Rectangle((10.3, 4.6), min(total, 24) / 24 * 4, .35, fc=RED, alpha=.6 * a))
        c.ax.plot([10.3 + 6 / 24 * 4] * 2, [4.45, 5.1], color=YELLOW, lw=2, alpha=a)
        tx(c, 10.3 + 1, 4.15, "minimum = 6", 16, YELLOW, a)
    a = c.at(3, .1) * f
    if a > .01:
        draw3d(c, [.58, .1, .4, .66], -150, 28, CD=xhat, err=a, perp=a, plabel=1, cols=a, plane=a, bvec=a,
               labels=a)
        tx(c, 12.6, 7.5, "smallest squares", 28, RED, a)
        tx(c, 12.6, 6.9, "=  shortest error vector", 28, RED, a)


RNG = np.random.default_rng(7)
BT = np.sort(RNG.uniform(.3, 9.7, 60))
BB = 1 + .3 * BT + .1 * BT ** 2 + RNG.normal(0, .9, BT.size)
FIT1 = np.linalg.lstsq(np.c_[np.ones_like(BT), BT], BB, rcond=None)[0]
FIT2 = np.linalg.lstsq(np.c_[np.ones_like(BT), BT, BT ** 2], BB, rcond=None)[0]


def s_big(c):
    f_plot = 1 - c.at(3, 0, 1)
    f = c.end()
    pa = plot_axes(c, [.05, .12, .5, .8], (0, 10.3), (-1, 15), f_plot * c.at(0, 0))
    k = int(BT.size * c.at(0, .05, 4))
    pa.scatter(BT[:k], BB[:k], s=26, color=YELLOW, alpha=.9 * f_plot, zorder=5)
    xx = np.linspace(0, 10.3, 200)
    u = c.at(2, .25, 2)
    line = FIT1[0] + FIT1[1] * xx
    para = FIT2[0] + FIT2[1] * xx + FIT2[2] * xx ** 2
    la = c.at(0, .45) * f_plot
    pa.plot(xx, (1 - u) * line + u * para, color=BLUE, lw=3, alpha=float(la))
    fitp = (1 - u) * (FIT1[0] + FIT1[1] * BT) + u * (FIT2[0] + FIT2[1] * BT + FIT2[2] * BT ** 2)
    for ti, bi, fi in zip(BT, BB, fitp):
        pa.plot([ti, ti], [fi, bi], color=RED, lw=1, alpha=.5 * float(la))
    x = 12.4
    tx(c, x, 7.6, "60 equations, 2 unknowns", 26, GREY, c.at(0, .5) * f_plot)
    tx(c, x, 6.7, "$b\\in\\mathbb{R}^{60}$", 30, YELLOW, c.at(0, .65) * f_plot)
    tx(c, x, 5.2, "$P = A\\,(A^{T}\\!A)^{-1}A^{T}$", 38, WHITE, c.at(1, .2) * f_plot)
    tx(c, x, 4.4, "projection onto the column space", 20, GREY, c.at(1, .4) * f_plot)
    tx(c, x, 3.0, "$A = [\\ 1\\ \\ \\ t\\ \\ \\ t^2\\ ]$", 34, BLUE, c.at(2, .2) * f_plot)
    tx(c, x, 2.2, "add a column, fit a parabola", 20, GREY, c.at(2, .3) * f_plot)
    a = c.at(3, .1, 1.5) * f
    if a > .01:
        c.ax.text(8, 5.2, "$A^{T}\\!A\\,\\hat{x} = A^{T} b$", fontsize=60, color=YELLOW, alpha=a,
                  ha="center", va="center")
    tx(c, 8, 3.6, "the best you can do is the shadow of the truth", 30, WHITE, c.at(3, .55, 1.5) * f)


# narration: one string per beat; visuals key off beat start times
SCENES = [
    (s_title, ["What is the best solution to a system of equations that has no solution? It sounds like a "
               "contradiction. But answering it carefully gives us one of the most useful ideas in all of "
               "applied mathematics: the method of least squares."]),
    (s_data, ["Let's start small. Here are three measurements. At time zero we see six. At time one, zero. "
              "And at time two, zero again.",
              "Suppose we believe the data should follow a straight line, b equals C plus D t. "
              "Can we choose C and D so that the line passes through all three points?",
              "Writing out what that demands, we get three equations, but only two unknowns.",
              "The last two equations force D to be zero, and then C to be zero. But then the first one "
              "says zero equals six. There is no solution. The system is inconsistent."]),
    (s_matrix, ["In matrix language, this is A x equals b. The matrix A has a column of ones and a column of "
                "times. x holds our two unknowns, and b holds the measurements.",
                "Now here's the key shift in perspective. The product A x is a combination of the columns of A: "
                "C times the first column, plus D times the second. So the real question is: "
                "is b a combination of those two columns?"]),
    (s_space, ["Each column is a vector in three dimensional space. All of their combinations sweep out a flat "
               "plane through the origin. This is the column space of A.",
               "And here is b. It points off the plane. No combination of the columns can reach it. "
               "That is exactly what inconsistent means, geometrically.",
               "So we change the question. If we can't hit b exactly, which point on the plane is closest to it? "
               "Every choice of C and D lands somewhere on the plane, and leaves behind an error vector, "
               "e equals b minus A x, reaching from that landing spot up to b.",
               "The best choice makes this error as short as possible. And intuition tells us where that happens: "
               "directly beneath b, where the error drops straight down, perpendicular to the plane.",
               "That closest point, p, is the projection of b onto the column space."]),
    (s_normal, ["Perpendicular is the whole secret. The error vector must be orthogonal to every column of A. "
                "In symbols, the dot product of each column with e is zero.",
                "Stack those two conditions together, and you get: A transpose, times e, equals zero.",
                "Substitute e equals b minus A x hat, rearrange, and out comes the famous normal equation. "
                "A transpose A, x hat, equals A transpose b.",
                "Notice what happened. We started with three equations and two unknowns, and no solution. "
                "The normal equation has two equations and two unknowns, and as long as the columns of A are "
                "independent, it always has exactly one solution."]),
    (s_compute, ["Let's run the numbers. A transpose A is the two by two matrix three, three, three, five. "
                 "And A transpose b is six, zero.",
                 "Solving this small system gives C equals five, and D equals negative three.",
                 "So the best line is b equals five minus three t."]),
    (s_squares, ["Back to the picture. Here is the line five minus three t. It misses each point by a little: "
                 "by one, by negative two, and by one. Those misses are exactly the three components of the "
                 "error vector e.",
                 "Now draw each miss as an actual square. The total area, one plus four plus one, is six. "
                 "That's the length of e, squared.",
                 "Wiggle the line in any direction you like, and the total area only grows. This line minimizes "
                 "the sum of the squared errors. That is where the name least squares comes from.",
                 "And now the two pictures click together. Making the squares as small as possible down here, "
                 "is the same as finding the shortest error vector up in three dimensions. Calculus and "
                 "geometry arrive at the same answer."]),
    (s_big, ["Nothing here depended on having only three points. With sixty noisy measurements, b lives in "
             "sixty dimensional space, and we can no longer draw it. But the logic is identical: "
             "project b onto the column space.",
             "That projection is a single matrix. P equals A, times the inverse of A transpose A, times A transpose.",
             "And the same machinery fits parabolas, planes, and models with thousands of parameters. "
             "Just add columns to A. Linear regression, curve fitting, GPS, the backbone of statistics: "
             "underneath, they are all solving A transpose A x hat equals A transpose b.",
             "So, what is the best solution to a system with no solution? It's the one whose error is "
             "perpendicular to everything you could have done. The best you can do is the shadow of the truth."]),
]


# ================================================================ audio + timeline
def say(text):
    os.makedirs(WORK, exist_ok=True)
    path = os.path.join(WORK, hashlib.md5(f"{VOICE}{RATE}{text}".encode()).hexdigest() + ".wav")
    if not os.path.exists(path):
        subprocess.run(["say", "-v", VOICE, "-r", str(RATE), "--file-format=WAVE",
                        "--data-format=LEI16@22050", "-o", path, text], check=True)
    return path


def wav_len(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def timeline():
    out, t, clips = [], 0.0, []
    for fn, beats in SCENES:
        B, D, tau = [], [], .7
        for text in beats:
            path = say(text); d = wav_len(path)
            B.append(tau); D.append(d); clips.append((t + tau, path)); tau += d + .55
        out.append(dict(fn=fn, start=t, T=tau + .6, B=B, D=D, texts=beats))
        t += tau + .6
    return out, t, clips


def caption(c, sc):
    for k, (b0, d) in enumerate(zip(sc["B"], sc["D"])):
        if b0 <= c.t < b0 + d + .4:
            sents = re.split(r"(?<=[.?!:])\s+", sc["texts"][k])
            w = np.cumsum([len(s) + 8 for s in sents]); w = w / w[-1] * d
            i = int(np.searchsorted(w, c.t - b0, side="right")); i = min(i, len(sents) - 1)
            c.ax.text(8, .32, "\n".join(textwrap.wrap(sents[i], 110)), fontsize=15, color="#a8a8b0",
                      ha="center", va="center", alpha=.9)
            return


TL, TOTAL, CLIPS = timeline()


def render_frame(fig, t):
    fig.clf()
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off")
    ax.set_facecolor(BG)
    sc = next((s for s in TL if s["start"] <= t < s["start"] + s["T"]), TL[-1])
    c = Ctx(fig, ax, t - sc["start"], sc)
    sc["fn"](c)
    caption(c, sc)


def new_fig():
    return plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)


def render_chunk(args):
    i, f0, f1 = args
    out = os.path.join(WORK, f"part_{i:03d}.mp4")
    fig = new_fig()
    proc = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                             "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fr in range(f0, f1):
        render_frame(fig, fr / FPS)
        fig.canvas.draw()
        proc.stdin.write(fig.canvas.buffer_rgba().tobytes())
    proc.stdin.close(); proc.wait()
    return out


def build_audio(path):
    rate = 22050
    track = np.zeros(int((TOTAL + 1) * rate), np.int16)
    for t0, clip in CLIPS:
        with wave.open(clip) as w:
            s = np.frombuffer(w.readframes(w.getnframes()), np.int16)
        i = int(t0 * rate); track[i:i + s.size] = s[: track.size - i]
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(track.tobytes())


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "still":
        for ts in sys.argv[2:]:
            fig = new_fig(); render_frame(fig, float(ts))
            fig.savefig(os.path.join(WORK, f"still_{ts}.png"), dpi=DPI // 2, facecolor=BG); plt.close(fig)
        return
    if len(sys.argv) > 1 and sys.argv[1] == "times":
        for s in TL:
            print(s["fn"].__name__, round(s["start"], 1), [round(s["start"] + x, 1) for x in s["B"]])
        print("total", round(TOTAL, 1)); return
    n = int(TOTAL * FPS); k = os.cpu_count() or 4; step = -(-n // (k * 2))
    chunks = [(i, f, min(n, f + step)) for i, f in enumerate(range(0, n, step))]
    with Pool(k) as pool:
        parts = pool.map(render_chunk, chunks)
    lst = os.path.join(WORK, "parts.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file '{q}'\n" for q in parts)
    audio = os.path.join(WORK, "narration.wav"); build_audio(audio)
    out = os.path.join(HERE, "least_squares.mp4")
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", audio,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", out], check=True)
    print("wrote", out, f"{TOTAL:.1f}s")


if __name__ == "__main__":
    main()
