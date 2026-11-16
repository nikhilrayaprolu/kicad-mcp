"""Render staged board views for the video (run in the llm-pcb pixi env)."""
import copy, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llmpcb import render, fills
from llmpcb.ir import Project

OUT = Path(__file__).resolve().parents[1] / "assets"
prj = Project(Path(__file__).resolve().parents[2] / "designs/rv1106-sbc")
S = 26  # px per mm
L0 = copy.deepcopy(prj.layout)
real_fills = fills.read_fills
d = prj.design
diff = set()
for c in d.constraints:
    if c.kind == "diffpair":
        diff |= {c.p, c.n}
crit = diff | {"U10_XIN", "U10_XOUT", "U10_XOUT_R", "VBUS", "VSYS"} | {n for n in {t.net for t in L0.tracks} if n.endswith("_SW")}
power = {"VDD_0V9", "VCC_DDR", "VCC_1V8", "VCC_3V3", "GND", "VSYS_HDR", "VCC_1V8_PLL", "VCC_1V8_MIPI", "VCC_1V8_CODEC", "ETH_AVDD3V3", "VCC_RTC"}

def stage(name, tracks=None, vias=None, zones=False, layers=None, ratsnest=True, labels=True, hl=None):
    L = prj.layout
    L.tracks = [t for t in L0.tracks if tracks is None or tracks(t)]
    L.vias = [v for v in L0.vias if vias is None or vias(v)]
    L.zones = L0.zones if zones else []
    fills.read_fills = real_fills if zones else (lambda p: [])
    p = render.render_2d(prj, OUT / f"{name}.png", px_per_mm=S, layers=layers, ratsnest=ratsnest, labels=labels, highlight=hl)
    print(name, Image.open(p).size)

no = lambda t: False
prj.layout = copy.deepcopy(L0)
stage("s1_placement", tracks=no, vias=no)
stage("s2_critical", tracks=lambda t: t.net in crit, vias=lambda v: v.net in crit)
stage("s3_power", tracks=lambda t: t.net in crit | power, vias=lambda v: v.net in crit | power)
stage("s4_routed", zones=False, ratsnest=False)
stage("s5_full", zones=True, ratsnest=False)
for lay in ["F.Cu", "In1.Cu", "In2.Cu", "B.Cu"]:
    stage("layer_" + lay.replace(".", "_"), zones=True, layers=[lay], ratsnest=False, labels=False)
stage("hl_pairs", tracks=lambda t: t.net in diff, vias=lambda v: v.net in diff, zones=False, ratsnest=False)
prj.layout = L0

# floorplan: board outline + block regions + edge connectors
from llmpcb import board as brd
m = 3
W, H = d.board.width, d.board.height
img = Image.new("RGB", (int((W + 2*m)*S), int((H + 2*m)*S)), (20, 24, 28))
dr = ImageDraw.Draw(img, "RGBA")
T = lambda x, y: ((x + m)*S, (y + m)*S)
dr.polygon([T(*p) for p in brd.outline_poly(d)], fill=(34, 60, 40), outline=(230, 230, 120))
bcol = render._block_colors({c.block for c in d.components.values()})
f = ImageFont.load_default(size=30)
for c in d.constraints:
    if c.kind == "region":
        x1, y1, x2, y2 = c.rect; col = bcol.get(c.block, (200, 200, 200, 255))
        dr.rectangle([T(x1, y1), T(x2, y2)], fill=col[:3] + (60,), outline=col[:3] + (255,), width=4)
        dr.text(T(x1 + 0.6, y1 + 0.5), c.block.upper(), fill=col[:3] + (255,), font=f)
    if c.kind == "keepout":
        x1, y1, x2, y2 = c.rect
        dr.rectangle([T(x1, y1), T(x2, y2)], outline=(255, 90, 90, 255), width=3)
        for k in range(int(T(x1, 0)[0]), int(T(x2, 0)[0]), 14):
            dr.line([(k, T(0, y1)[1]), (k, T(0, y2)[1])], fill=(255, 90, 90, 70), width=2)
for mh in d.board.mounting_holes:
    cx, cy = T(mh[0], mh[1]); r = 1.6*S
    dr.ellipse([cx-r, cy-r, cx+r, cy+r], outline=(240, 240, 240), width=4)
img.save(OUT / "s0_floorplan.png"); print("floorplan")

# zoom crops from routed+pour full render (no labels clutter -> use labelled one)
S2 = 80
def hires(name, **kw):
    global S
    S0, S = S, S2
    stage(name, **kw); S = S0
    return Image.open(OUT / f"{name}.png")
full = hires("hi_full", zones=True, ratsnest=False)
pairs = hires("hi_pairs", tracks=lambda t: t.net in diff, vias=lambda v: v.net in diff, ratsnest=False)
plc = hires("hi_place", tracks=no, vias=no)
prj.layout = L0
def crop(name, x1, y1, x2, y2, src=full):
    im = src.crop((int((x1+m)*S2), int((y1+m)*S2), int((x2+m)*S2), int((y2+m)*S2)))
    im.thumbnail((1700, 1400))
    im.save(OUT / f"zoom_{name}.png"); print(name, im.size)
crop("soc", 19, 15, 41, 36)
crop("power", 0, 0, 26, 32)
crop("eth", 34, 10, 64, 36)
crop("csi", 24, 0, 48, 20)
crop("usb", 0, 4, 18, 26)
crop("pairs_eth", 30, 8, 64, 36, pairs)
crop("pairs_csi", 24, 0, 48, 24, pairs)
crop("placement_soc", 19, 15, 41, 36, plc)

# schematics: trim whitespace for display
sch = Path(__file__).resolve().parents[2] / "designs/rv1106-sbc/images"
for p in sorted(sch.glob("schematic_p*.png")):
    im = Image.open(p).convert("RGB")
    g = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 40 else 0)
    w, h = im.size
    # ignore frame/title block by cropping inner area
    inner = g.crop((int(w*.045), int(h*.07), int(w*.95), int(h*.78)))
    bb = inner.getbbox()
    if bb:
        bx = (bb[0]+int(w*.045)-30, bb[1]+int(h*.07)-30, bb[2]+int(w*.045)+30, bb[3]+int(h*.07)+30)
        im.crop(bx).save(OUT / f"sch_{p.stem.split('_')[1]}.png"); print(p.name, bx)
