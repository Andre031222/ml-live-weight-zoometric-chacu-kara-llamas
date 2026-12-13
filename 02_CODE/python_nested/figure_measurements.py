import pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
from matplotlib.patches import Ellipse, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFilter

root = pathlib.Path(__file__).resolve().parents[2]
photos = root / "01_DATA" / "fotos_campo"
plt.rcParams.update({"font.family": "Helvetica", "pdf.fonttype": 42})
COLOR = {"Heights": "#1f5fbf", "Lengths": "#d9480f", "Diameters": "#0b8457", "Circumferences": "#8a4fbf"}


def soften(name, oval, box):
    im = Image.open(photos / name).convert("RGB")
    x0, y0, x1, y1 = oval
    radius = (x1 - x0) * 0.16
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).ellipse(oval, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(radius * 0.45))
    return Image.composite(im.filter(ImageFilter.GaussianBlur(radius)), im, mask).crop(box)


def side_view():
    im = Image.open(photos / "image7.png").convert("RGB")
    k = 1500 / im.width
    return im.resize((1500, round(im.height * k)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 60, 2)), k


halo = [pe.Stroke(linewidth=3.4, foreground="white"), pe.Normal()]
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
    ax.plot([a[0], b[0]], [a[1], b[1]], color="white", lw=0.9, ls=(0, (3, 2)), zorder=2)


def ring(ax, x, y, w, h, color, horizontal=False):
    t = np.linspace(0, 2 * np.pi, 200)
    px, py = x + w * np.cos(t), y + h * np.sin(t)
    front = py >= y if horizontal else px <= x
    ax.plot(np.where(front, px, np.nan), np.where(front, py, np.nan), color=color, lw=1.8, path_effects=halo, zorder=3)
    ax.plot(np.where(~front, px, np.nan), np.where(~front, py, np.nan), color="white", lw=1.0, ls=(0, (2, 1.5)), zorder=3)


def across(ax, x, y, color):
    ax.scatter([x], [y], s=62, color="white", zorder=4)
    ax.scatter([x], [y], s=40, facecolor=color, edgecolor=color, zorder=5)
    ax.scatter([x], [y], s=14, marker="x", color="white", lw=1.1, zorder=6)


fig = plt.figure(figsize=(7.48, 5.5))
grid = fig.add_gridspec(3, 2, width_ratios=[1.42, 1], height_ratios=[1, 1, 0.42], wspace=0.04, hspace=0.07,
                        left=0.01, right=0.99, top=0.985, bottom=0.01)
ax = fig.add_subplot(grid[:2, 0])
im, k = side_view()
ax.imshow(im)
ax.set_xlim(335, 1480); ax.set_ylim(1345, 92)
ground = lambda x: 1200 - (x - 725) * 60 / 360
H, L, D, C = (COLOR[g] for g in COLOR)
ax.plot([560, 1400], [ground(560), ground(1400)], color="white", lw=1.2, ls=(0, (5, 3)), zorder=2)
span(ax, (655, 548), (655, ground(655)), H); tag(ax, 590, 1110, "ALCRU", H, (655, 1110))
span(ax, (850, 826), (850, ground(850)), H); tag(ax, 922, 1010, "ALAB", H, (850, 1010))
guide(ax, (1090, 552), (1345, 552)); span(ax, (1330, 552), (1330, ground(1330)), H); tag(ax, 1395, 840, "ALGRU", H, (1330, 840))
guide(ax, (655, 548), (655, 455)); guide(ax, (1165, 560), (1165, 455)); span(ax, (655, 470), (1165, 470), L); tag(ax, 910, 432, "LARDO", L)
span(ax, (546, 690), (1208, 672), L); tag(ax, 1020, 725, "LACU", L, (1020, 677))
span(ax, (1045, 562), (1206, 640), L); tag(ax, 1250, 505, "LAGRU", L, (1130, 602))
span(ax, (705, 550), (705, 812), D); tag(ax, 460, 800, "PROF", D, (705, 770))
across(ax, 610, 640, D); tag(ax, 432, 640, "AMPLI", D, (610, 640))
across(ax, 1110, 640, D); tag(ax, 1238, 755, "ANGRU", D, (1110, 640))
ring(ax, 768, 682, 24, 140, C); tag(ax, 768, 890, "PETO", C, (768, 822))
ring(ax, 945, 672, 26, 126, C); tag(ax, 975, 862, "PEAB", C, (950, 798))
ring(ax, 722, 1040, 30, 11, C, True); tag(ax, 500, 1010, "PECAN", C, (694, 1040))
b = fig.add_subplot(grid[0, 1]); b.imshow(soften("image5.png", (342, 184, 412, 262), (150, 36, 927, 616)))
c = fig.add_subplot(grid[1, 1]); c.imshow(soften("image6.png", (706, 284, 786, 358), (186, 15, 963, 595)))
for a, letter in zip((ax, b, c), "abc"):
    a.axis("off")
    a.text(0.018, 0.972, letter, transform=a.transAxes, fontsize=9, fontweight="bold", va="top", ha="left",
           bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="none"))
key = fig.add_subplot(grid[2, :]); key.axis("off"); key.set_xlim(0, 4); key.set_ylim(0, 4.4)
names = {
    "Heights": [("ALCRU", "withers height"), ("ALGRU", "rump height"), ("ALAB", "belly height")],
    "Lengths": [("LARDO", "back length"), ("LACU", "body length"), ("LAGRU", "rump length")],
    "Diameters": [("PROF", "chest depth"), ("AMPLI", "chest width"), ("ANGRU", "rump width")],
    "Circumferences": [("PETO", "heart girth"), ("PEAB", "abdominal circumference"), ("PECAN", "fore cannon circumference")],
}
for i, (group, items) in enumerate(names.items()):
    x = i + 0.06
    key.plot([x, x + 0.86], [3.45, 3.45], color=COLOR[group], lw=2)
    key.text(x, 3.75, group, fontsize=8, fontweight="bold", color=COLOR[group])
    for j, (code, label) in enumerate(items):
        key.text(x, 2.65 - j * 0.95, code, fontsize=7.2, fontweight="bold", color="#222222")
        key.text(x + 0.27, 2.65 - j * 0.95, label, fontsize=7.2, color="#444444")
out = root / "03_RESULTS" / "figures_final"
out.mkdir(exist_ok=True)
for ext in ("pdf", "png"):
    fig.savefig(out / f"Figure_2.{ext}", dpi=600)
