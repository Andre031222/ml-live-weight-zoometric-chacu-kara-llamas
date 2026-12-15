import pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

root = pathlib.Path(__file__).resolve().parents[2]
COLOR = {"Heights": "#1f5fbf", "Lengths": "#d9480f", "Diameters": "#0b8457", "Circumferences": "#8a4fbf"}
K = 2720 / 1600
BOXES = [
    ("LARDO", "Lengths", 773, 268, 917, 309), ("LAGRU", "Lengths", 1029, 320, 1160, 359),
    ("AMPLI", "Diameters", 405, 419, 524, 459), ("LACU", "Lengths", 845, 477, 966, 513),
    ("ANGRU", "Diameters", 991, 498, 1112, 538), ("PROF", "Diameters", 419, 527, 538, 568),
    ("ALGRU", "Heights", 1128, 554, 1259, 596), ("PETO", "Circumferences", 682, 593, 772, 649),
    ("PEAB", "Circumferences", 814, 576, 918, 631), ("PECAN", "Circumferences", 476, 677, 608, 718),
    ("ALAB", "Heights", 791, 668, 897, 724), ("ALCRU", "Heights", 561, 752, 646, 809),
]


def relabel(check=False):
    im = Image.open(root / "01_DATA" / "ilustracion" / "llama_ilustracion_ia.jpeg").convert("RGB")
    draw = ImageDraw.Draw(im)
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48, index=1)
    for code, group, x0, y0, x1, y1 in BOXES:
        box = [round(v * K) for v in (x0 - 5, y0 - 5, x1 + 5, y1 + 5)]
        if check:
            draw.rectangle(box, outline="red", width=4)
            continue
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        draw.rounded_rectangle(box, radius=12, fill=COLOR[group], outline="white", width=4)
        size = 48
        while draw.textlength(code, font=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size, index=1)) > box[2] - box[0] - 26:
            size -= 2
        draw.text((cx, cy), code, font=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", size, index=1), fill="white", anchor="mm")
    return im.crop((300, 230, 2480, 1420))


if __name__ == "__main__":
    import sys
    if "check" in sys.argv:
        relabel(True).save("/private/tmp/claude-501/s/603861087194/scratchpad/f/chk_ai.jpg")
        raise SystemExit
    plt.rcParams.update({"font.family": "Helvetica", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(7.48, 5.3))
    grid = fig.add_gridspec(2, 1, height_ratios=[1, 0.25], hspace=0.02, left=0.01, right=0.99, top=0.99, bottom=0.01)
    ax = fig.add_subplot(grid[0]); ax.imshow(relabel()); ax.axis("off")
    key = fig.add_subplot(grid[1]); key.axis("off"); key.set_xlim(0, 4.22); key.set_ylim(0, 4.4)
    names = {
        "Heights": [("ALCRU", "withers height"), ("ALGRU", "rump height"), ("ALAB", "belly height")],
        "Lengths": [("LARDO", "back length"), ("LACU", "body length"), ("LAGRU", "rump length")],
        "Diameters": [("PROF", "chest depth"), ("AMPLI", "chest width"), ("ANGRU", "rump width")],
        "Circumferences": [("PETO", "heart girth"), ("PEAB", "abdominal circumference"), ("PECAN", "fore cannon circumference")],
    }
    for i, (group, items) in enumerate(names.items()):
        x = i * 1.04 + 0.06
        key.plot([x, x + 0.9], [3.45, 3.45], color=COLOR[group], lw=2)
        key.text(x, 3.75, group, fontsize=7.4, fontweight="bold", color=COLOR[group])
        for j, (code, label) in enumerate(items):
            key.text(x, 2.65 - j * 0.95, code, fontsize=6.4, fontweight="bold", color="#222222")
            key.text(x + 0.3, 2.65 - j * 0.95, label, fontsize=6.4, color="#444444")
    out = root / "03_RESULTS" / "figures_final"
    for ext in ("pdf", "png"):
        fig.savefig(out / f"Figure_2.{ext}", dpi=600)
