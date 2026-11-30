# Draws the four print diagrams used by the plan and the handout (SVG, black-and-white friendly).
import numpy as np, matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "svg.fonttype": "none"})
OUT = __file__.rsplit("/", 1)[0] + "/figs/"
t = np.array([1, 2, 3]); y = np.array([63, 64, 83])
BLUE, RED, GREY = "#2B59C3", "#D1342F", "#888"

def axes(ax, title=None):
    ax.set_xlim(0, 4); ax.set_ylim(40, 100); ax.set_xticks([0, 1, 2, 3, 4]); ax.set_yticks(range(40, 101, 10))
    ax.set_xlabel("hours studied, t"); ax.set_ylabel("quiz score, y"); ax.grid(alpha=.3)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    if title: ax.set_title(title, fontsize=11)

def data(name, line=None, label=None):
    fig, ax = plt.subplots(figsize=(4.2, 3.0)); axes(ax)
    if line:
        C, D = line; xs = np.array([0, 4]); ax.plot(xs, C + D * xs, color=BLUE, lw=2, label=label)
        for ti, yi in zip(t, y): ax.plot([ti, ti], [yi, C + D * ti], color=RED, lw=2)
        ax.legend(loc="upper left", frameon=False)
    ax.scatter(t, y, s=40, color="black", zorder=3)
    for ti, yi in zip(t, y): ax.annotate(f"({ti}, {yi})", (ti, yi), textcoords="offset points", xytext=(6, -12), fontsize=9)
    fig.tight_layout(); fig.savefig(OUT + name); plt.close(fig)

data("data.svg")
data("best.svg", (50, 10), "y = 50 + 10t")

# two terrible lines whose errors still add to zero
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
for ax, (C, D) in zip(axs, [(70, 0), (10, 30)]):
    axes(ax, f"y = {C} + {D}t   ·   errors add to 0"); xs = np.array([0, 4]); ax.plot(xs, C + D * xs, color=BLUE, lw=2)
    for ti, yi in zip(t, y): ax.plot([ti, ti], [yi, C + D * ti], color=RED, lw=2)
    ax.scatter(t, y, s=36, color="black", zorder=3)
axs[1].set_ylabel("")
fig.tight_layout(); fig.savefig(OUT + "sumzero.svg"); plt.close(fig)

# column-space picture: plane, b above it, p = A x-hat, e perpendicular
fig = plt.figure(figsize=(4.4, 3.4)); ax = fig.add_subplot(projection="3d"); ax.set_axis_off()
ax.view_init(elev=18, azim=-60)
P = np.array([[-1.6, -1.2, 0], [1.8, -1.2, 0], [1.8, 1.6, 0], [-1.6, 1.6, 0]])
ax.add_collection3d(Poly3DCollection([P], alpha=.18, facecolor=BLUE, edgecolor=BLUE))
o = np.zeros(3); p = np.array([1.0, 0.6, 0]); b = np.array([1.0, 0.6, 1.5])
def arrow(a, c, col, lab, off):
    ax.quiver(*a, *(c - a), color=col, lw=2.2, arrow_length_ratio=.12)
    ax.text(*(a + (c - a) * .55 + off), lab, color=col, fontsize=12)
arrow(o, b, "black", "b", np.array([-.35, 0, .1]))
arrow(o, p, BLUE, "p = Ax̂", np.array([-.25, -.55, -.2]))
arrow(p, b, RED, "e = b − Ax̂", np.array([.12, 0, 0]))
s = .16; ax.plot([p[0] - s, p[0] - s, p[0]], [p[1], p[1], p[1]], [0, s, s], color="black", lw=1.2)
ax.set_xlim(-1.4, 1.6); ax.set_ylim(-1.2, 1.6); ax.set_zlim(0, 1.6); ax.set_box_aspect((3, 2.8, 1.6))
fig.savefig(OUT + "projection.svg", bbox_inches="tight", pad_inches=0.02); plt.close(fig)
print("ok")
