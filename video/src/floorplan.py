import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llmpcb import render, libs, board as brd
from llmpcb.ir import Project
prj = Project(Path(__file__).resolve().parents[2] / "designs/rv1106-sbc"); d, L = prj.design, prj.layout
S, m = 26, 3
W, H = d.board.width, d.board.height
img = Image.new("RGB", (int((W + 2*m)*S), int((H + 2*m)*S)), (20, 24, 28)); dr = ImageDraw.Draw(img, "RGBA")
T = lambda x, y: ((x + m)*S, (y + m)*S)
dr.polygon([T(*p) for p in brd.outline_poly(d)], fill=(34, 60, 40), outline=(230, 230, 120))
bcol = render._block_colors({c.block for c in d.components.values()})
FD = Path(__file__).resolve().parents[1] / ".pixi/envs/default/fonts"
f = ImageFont.truetype(str(FD / "Ubuntu-B.ttf"), 34)
boxes = {}
for ref, c in d.components.items():
    pl = L.placement.get(ref)
    if not pl or pl.side != "top" or c.block == "test":
        continue
    fp = libs.get_footprint_side(c.footprint, pl.side)
    x1, y1, x2, y2 = libs.bbox_rot(fp.courtyard, pl.rot)
    g = {"J1": "usb", "J6": "uart", "J7": "io", "F1": "io"}.get(ref, c.block)
    if ref in ("D2", "R14"): g = "power"
    b = boxes.setdefault(g, [1e9, 1e9, -1e9, -1e9])
    b[0] = min(b[0], pl.x + x1); b[1] = min(b[1], pl.y + y1); b[2] = max(b[2], pl.x + x2); b[3] = max(b[3], pl.y + y2)
order = ["soc", "power", "usb", "sd", "flash", "eth", "camera", "io", "uart", "ui"]
names = {"soc": "SoC", "power": "POWER", "usb": "USB-C", "sd": "microSD", "flash": "FLASH", "eth": "ETHERNET", "camera": "CAMERA", "io": "GPIO", "uart": "UART", "ui": "BUTTONS / LEDs"}
for b in order:
    if b not in boxes: continue
    x1, y1, x2, y2 = boxes[b]; col = bcol.get(b, bcol["io"])
    dr.rounded_rectangle([T(x1 - .3, y1 - .3), T(x2 + .3, y2 + .3)], 12, fill=col[:3] + (70,), outline=col[:3] + (255,), width=5)
for b in order:
    if b not in boxes: continue
    x1, y1, x2, y2 = boxes[b]
    cx, cy = T((x1 + x2) / 2, (y1 + y2) / 2)
    dr.text((cx, cy), names[b], font=f, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(20, 24, 28))
for c in d.constraints:
    if c.kind == "keepout" and "RJ45" in c.note:
        x1, y1, x2, y2 = c.rect
        for k in range(int(T(x1, 0)[0]), int(T(x2, 0)[0]), 16):
            dr.line([(k, T(0, y1)[1]), (k, T(0, y2)[1])], fill=(255, 90, 90, 90), width=2)
        dr.rectangle([T(x1, y1), T(x2, y2)], outline=(255, 90, 90), width=3)
for mh in d.board.mounting_holes:
    cx, cy = T(mh[0], mh[1]); r = 1.6*S
    dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(240, 240, 240), width=4)
img.save(Path(__file__).resolve().parents[1] / "assets/s0_floorplan.png"); print(boxes)
