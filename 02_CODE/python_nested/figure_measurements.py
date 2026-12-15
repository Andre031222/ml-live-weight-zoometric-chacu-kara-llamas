import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Ellipse, FancyArrowPatch
from matplotlib.patches import Polygon
from llama_outline import OUTLINE, smooth

root = pathlib.Path(__file__).resolve().parents[2]
photos = root / "01_DATA" / "fotos_campo"
plt.rcParams.update({"font.family": "Helvetica", "pdf.fonttype": 42})
COLOR = {"Heights": "#1f5fbf", "Lengths": "#d9480f", "Diameters": "#0b8457", "Circumferences": "#8a4fbf"}


halo = [pe.Stroke(linewidth=3.0, foreground="white"), pe.Normal()]
thin = [pe.Stroke(linewidth=1.8, foreground="white"), pe.Normal()]


def tag(ax, x, y, text, color, at=None):
    if at:
        ax.plot([x, at[0]], [y, at[1]], color=color, lw=0.7, path_effects=thin, zorder=4)
    ax.text(x, y, text, color="white", fontsize=6.6, fontweight="bold", ha="center", va="center", zorder=6,
            bbox=dict(boxstyle="round,pad=0.28", fc=color, ec="white", lw=0.7))


def span(ax, a, b, color):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>", mutation_scale=7, lw=1.5, color=color, shrinkA=0, shrinkB=0,
                                 path_effects=halo, zorder=3))


def guide(ax, a, b):
    ax.plot([a[0], b[0]], [a[1], b[1]], color="#8c8c8c", lw=0.7, ls=(0, (3, 2)), zorder=2)


def ring(ax, x, y, w, h, color, horizontal=False):
    t = np.linspace(0, 2 * np.pi, 200)
    px, py = x + w * np.cos(t), y + h * np.sin(t)
    front = py >= y if horizontal else px <= x
    ax.plot(np.where(front, px, np.nan), np.where(front, py, np.nan), color=color, lw=1.8, path_effects=halo, zorder=3)
    ax.plot(np.where(~front, px, np.nan), np.where(~front, py, np.nan), color=color, lw=0.8, ls=(0, (2, 1.5)), zorder=3)


def across(ax, x, y, color):
    ax.scatter([x], [y], s=62, color="white", zorder=4)
    ax.scatter([x], [y], s=40, facecolor=color, edgecolor=color, zorder=5)
    ax.scatter([x], [y], s=14, marker="x", color="white", lw=1.1, zorder=6)


fig = plt.figure(figsize=(6.3, 5.6))
grid = fig.add_gridspec(2, 1, height_ratios=[1, 0.27], hspace=0.02, left=0.01, right=0.99, top=0.99, bottom=0.01)
ax = fig.add_subplot(grid[0])
ax.set_xlim(335, 1480); ax.set_ylim(1250, 100); ax.set_aspect("equal"); ax.axis("off")
fig.patch.set_facecolor("white")
body = smooth(OUTLINE)
ground = lambda x: 1200 - (x - 725) * 60 / 360
from matplotlib.patches import Ellipse as Shade
from matplotlib.colors import LinearSegmentedColormap
ax.add_patch(Shade((935, 1172), 640, 52, angle=-9.5, fc="#d9cfbf", ec="none", alpha=0.7, zorder=0))
for x0, h0 in ((470, 60), (1290, 70), (1380, 45), (560, 40)):
    for dx in (-14, -6, 0, 7, 15):
        ax.plot([x0, x0 + dx * 1.6], [ground(x0) + 4, ground(x0) - h0 + abs(dx) * 1.8], color="#b7a98f", lw=0.8, zorder=0)
patch = Polygon(body, closed=True, fc="none", ec="none", zorder=1)
ax.add_patch(patch)
shade = LinearSegmentedColormap.from_list("coat", ["#e6a46b", "#c96f33", "#a4532a"])
gx, gy = np.meshgrid(np.linspace(0, 1, 300), np.linspace(0, 1, 300))
coat = ax.imshow(0.65 * gy + 0.35 * gx, cmap=shade, extent=(360, 1250, 1210, 120), origin="upper", alpha=0.95, zorder=1, interpolation="bicubic")
coat.set_clip_path(patch)
ax.add_patch(Polygon(body, closed=True, fc="none", ec="#6b3518", lw=1.0, joinstyle="round", zorder=2))
ax.plot([392], [228], marker="o", ms=2.4, color="#2b1a10", zorder=2)
ax.plot([380, 420, 470, 525, 545], [236, 250, 262, 238, 212], color="#f4efe6", lw=1.6, zorder=2, solid_capstyle="round")
H, L, D, C = (COLOR[g] for g in COLOR)
ax.plot([560, 1400], [ground(560), ground(1400)], color="#8c8c8c", lw=0.9, ls=(0, (5, 3)), zorder=0)
span(ax, (712, 556), (712, ground(712)), H); tag(ax, 600, 1120, "ALCRU", H, (712, 1120))
span(ax, (850, 826), (850, ground(850)), H); tag(ax, 922, 1010, "ALAB", H, (850, 1010))
guide(ax, (1090, 552), (1345, 552)); span(ax, (1330, 552), (1330, ground(1330)), H); tag(ax, 1395, 840, "ALGRU", H, (1330, 840))
guide(ax, (712, 556), (712, 455)); guide(ax, (1165, 548), (1165, 455)); span(ax, (712, 470), (1165, 470), L); tag(ax, 938, 432, "LARDO", L)
span(ax, (546, 690), (1208, 672), L); tag(ax, 1020, 725, "LACU", L, (1020, 677))
span(ax, (1045, 562), (1206, 640), L); tag(ax, 1250, 505, "LAGRU", L, (1130, 602))
span(ax, (668, 562), (668, 790), D); tag(ax, 455, 800, "PROF", D, (668, 760))
across(ax, 600, 660, D); tag(ax, 432, 640, "AMPLI", D, (600, 660))
across(ax, 1110, 640, D); tag(ax, 1238, 755, "ANGRU", D, (1110, 640))
ring(ax, 768, 682, 24, 140, C); tag(ax, 768, 890, "PETO", C, (768, 822))
ring(ax, 945, 672, 26, 126, C); tag(ax, 975, 862, "PEAB", C, (950, 798))
ring(ax, 726, 1040, 30, 11, C, True); tag(ax, 520, 1010, "PECAN", C, (697, 1040))
key = fig.add_subplot(grid[1]); key.axis("off"); key.set_xlim(0, 4.22); key.set_ylim(0, 4.4)
names = {
    "Heights": [("ALCRU", "withers height"), ("ALGRU", "rump height"), ("ALAB", "belly height")],
    "Lengths": [("LARDO", "back length"), ("LACU", "body length"), ("LAGRU", "rump length")],
    "Diameters": [("PROF", "chest depth"), ("AMPLI", "chest width"), ("ANGRU", "rump width")],
    "Circumferences": [("PETO", "heart girth"), ("PEAB", "abdominal circumference"), ("PECAN", "fore cannon circumference")],
}
for i, (group, items) in enumerate(names.items()):
    x = i + 0.06
    key.plot([x, x + 0.86], [3.45, 3.45], color=COLOR[group], lw=2)
    key.text(x, 3.75, group, fontsize=7.4, fontweight="bold", color=COLOR[group])
    for j, (code, label) in enumerate(items):
        key.text(x, 2.65 - j * 0.95, code, fontsize=6.4, fontweight="bold", color="#222222")
        key.text(x + 0.3, 2.65 - j * 0.95, label, fontsize=6.4, color="#444444")
out = root / "03_RESULTS" / "figures_final"
out.mkdir(exist_ok=True)
for ext in ("pdf", "png"):
    fig.savefig(out / f"Figure_2.{ext}", dpi=600)
