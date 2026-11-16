"""Hand-drawn (PIL) explainer graphics + schematic crops for the video."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / "assets"
FD = ROOT / ".pixi/envs/default/fonts"
def F(size, w="R"):
    return ImageFont.truetype(str(FD / f"Ubuntu-{w}.ttf"), size)
MONO = lambda s: ImageFont.truetype(str(FD / "UbuntuMono-R.ttf"), s)

BG = (15, 20, 25); PANEL = (28, 35, 44); EDGE = (70, 82, 96)
TXT = (230, 233, 237); SUB = (154, 165, 177); COP = (240, 180, 41)
RED = (220, 80, 70); BLUE = (80, 130, 230); GRN = (90, 190, 110); YEL = (220, 190, 60); PUR = (170, 110, 220)


def box(d, xy, label, sub="", col=EDGE, fill=PANEL, fs=30):
    d.rounded_rectangle(xy, 16, fill=fill, outline=col, width=4)
    cx, cy = (xy[0] + xy[2]) / 2, (xy[1] + xy[3]) / 2
    d.text((cx, cy - (14 if sub else 0)), label, font=F(fs, "M"), fill=TXT, anchor="mm")
    if sub:
        d.text((cx, cy + 22), sub, font=F(20), fill=SUB, anchor="mm")


def arrow(d, a, b, col=SUB, w=4, label=""):
    import math
    d.line([a, b], fill=col, width=w)
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    L = 16
    p1 = (b[0] - L * math.cos(ang - 0.4), b[1] - L * math.sin(ang - 0.4))
    p2 = (b[0] - L * math.cos(ang + 0.4), b[1] - L * math.sin(ang + 0.4))
    d.polygon([b, p1, p2], fill=col)
    if label:
        d.text(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 16), label, font=F(19), fill=col, anchor="mm")


def block_diagram():
    im = Image.new("RGB", (1840, 840), BG); d = ImageDraw.Draw(im)
    box(d, (30, 330, 250, 470), "USB-C", "5 V + USB 2.0", COP)
    box(d, (320, 330, 520, 470), "Schottky", "VBUS -> VSYS", SUB)
    bucks = [("Buck 0.9 V", "core / NPU / logic"), ("Buck 1.344 V", "DDR3L VDDQ"), ("Buck 1.8 V", "PLL, codec, MIPI, IO"), ("Buck 3.3 V", "IO, ETH, flash, SD")]
    for i, (a, b) in enumerate(bucks):
        y = 60 + i * 190
        box(d, (600, y, 860, y + 140), a, b, GRN, fs=27)
        arrow(d, (520, 400), (600, y + 70), GRN)
        arrow(d, (860, y + 70), (980, 400 + (i - 1.5) * 40), GRN)
    arrow(d, (250, 400), (320, 400), COP)
    box(d, (980, 250, 1300, 590), "RV1106G3", "A7 + NPU + 256 MB DDR3L", COP, fs=40)
    periph = [("SPI NAND 1 Gbit", "FSPI boot", 40), ("microSD", "SDMMC0", 175), ("RJ45 MagJack", "internal 10/100 PHY", 310),
              ("MIPI CSI FPC", "2 lanes + clock", 445), ("UART + 2x10 GPIO", "console, I2C, SPI, PWM", 580), ("Buttons, LEDs, TPs", "reset, recovery", 715)]
    for a, b, y in periph:
        box(d, (1440, y, 1810, y + 110), a, b, BLUE, fs=26)
        arrow(d, (1300, 420 + (y - 380) * 0.4), (1440, y + 55), BLUE)
    d.line([(250, 470), (250, 760), (1140, 760), (1140, 590)], fill=PUR, width=4)
    d.text((620, 785), "USB 2.0 OTG data (ESD-protected)", font=F(22), fill=PUR, anchor="mm")
    im.save(A / "block_diagram.png")


def sequencing():
    im = Image.new("RGB", (1200, 900), BG); d = ImageDraw.Draw(im)
    x0, x1 = 230, 1150
    rails = [("VSYS", 5.0, 0, RED), ("VDD_0V9", 0.9, 40, GRN), ("VCC_DDR", 1.344, 230, YEL), ("VCC_1V8", 1.8, 230, BLUE), ("VCC_3V3", 3.3, 560, PUR)]
    for i, (n, v, t0, col) in enumerate(rails):
        y = 120 + i * 150
        d.text((40, y + 40), n, font=F(30, "M"), fill=col)
        d.text((40, y + 80), f"{v:g} V", font=F(22), fill=SUB)
        d.line([(x0, y + 100), (x1, y + 100)], fill=EDGE, width=2)
        xs = x0 + t0
        d.line([(x0, y + 100), (xs, y + 100), (xs + 60, y + 20), (x1, y + 20)], fill=col, width=6)
    d.text((x0 + 40 + 30, 60), "EN = VSYS", font=F(24), fill=GRN, anchor="mm")
    d.text((x0 + 230 + 40, 60), "RC 100k x 100n", font=F(24), fill=YEL, anchor="mm")
    d.text((x0 + 560 + 60, 60), "RC 200k x 1u", font=F(24), fill=PUR, anchor="mm")
    for t in (40, 230, 560):
        d.line([(x0 + t, 90), (x0 + t, 860)], fill=(60, 66, 74), width=2)
    d.text((x1, 880), "time ->", font=F(22), fill=SUB, anchor="rm")
    im.save(A / "sequencing.png")


def stackup():
    im = Image.new("RGB", (1500, 860), BG); d = ImageDraw.Draw(im)
    layers = [("F.Cu", "signals + GND pour, SoC, connectors", RED, 34), ("prepreg", "~0.2 mm (7628)", (90, 80, 50), 50),
              ("In1.Cu", "SOLID GND PLANE (reference)", GRN, 34), ("core", "~1.1 mm FR-4", (70, 64, 44), 170),
              ("In2.Cu", "power: VSYS | 3V3 | 0V9 regions", YEL, 34), ("prepreg", "~0.2 mm (7628)", (90, 80, 50), 50),
              ("B.Cu", "signals + GND pour, decoupling, test pads", BLUE, 34)]
    y = 120
    for n, desc, col, h in layers:
        d.rectangle((120, y, 700, y + h), fill=col)
        d.text((740, y + h / 2), n, font=F(30, "M"), fill=TXT if "Cu" in n else SUB, anchor="lm")
        if desc:
            d.text((880, y + h / 2), desc, font=F(22), fill=SUB, anchor="lm")
        y += h + 14
    d.text((120, 60), "4-layer, 1.6 mm, JLC-style 7628 stackup", font=F(34, "M"), fill=TXT)
    d.text((120, y + 40), "Outer-layer signals reference the adjacent GND plane (In1) or the In2 power layer.", font=F(24), fill=SUB)
    d.text((120, y + 80), "Confirm exact dielectric heights and impedance with your fab before ordering.", font=F(24), fill=SUB)
    im.save(A / "stackup.png")


def netclasses():
    im = Image.new("RGB", (1200, 860), BG); d = ImageDraw.Draw(im)
    rows = [("Class", "Track", "Clear.", "Via", "Nets"), ("Default", "0.127", "0.10", "0.45/0.25", "all signals"),
            ("PWR", "0.25", "0.10", "0.50/0.25", "core rails, GND"), ("PWR_HI", "0.40", "0.20", "0.60/0.30", "VBUS, VSYS, *_SW"),
            ("USB", "0.15 / gap 0.15", "0.10", "0.45/0.25", "USB_DP/DM (90 R)"), ("ETH", "0.20 / gap 0.15", "0.10", "0.45/0.25", "TX/RX pairs (100 R)"),
            ("CSI", "0.15 / gap 0.15", "0.10", "0.45/0.25", "MIPI lanes (100 R)")]
    cols = [40, 230, 480, 610, 800]
    for i, r in enumerate(rows):
        y = 70 + i * 92
        if i == 0:
            d.rectangle((20, y - 10, 1180, y + 60), fill=PANEL)
        for c, x in zip(r, cols):
            d.text((x, y + 25), c, font=F(28, "M" if i == 0 else "R"), fill=COP if i == 0 else TXT, anchor="lm")
        d.line([(20, y + 72), (1180, y + 72)], fill=EDGE, width=1)
    d.text((40, 760), "Escape check at 0.35 mm pitch:  0.127 + 0.10 = 0.227 <= 0.35  OK", font=MONO(30), fill=GRN)
    d.text((40, 810), "Wider classes neck down to escape width right at the pins.", font=F(26), fill=SUB)
    im.save(A / "netclasses.png")


def layers_grid():
    names = [("layer_F_Cu.png", "F.Cu  top"), ("layer_In1_Cu.png", "In1.Cu  GND plane"),
             ("layer_In2_Cu.png", "In2.Cu  power"), ("layer_B_Cu.png", "B.Cu  bottom")]
    W, H = 900, 480
    im = Image.new("RGB", (1840, 1020), BG); d = ImageDraw.Draw(im)
    for i, (f, lab) in enumerate(names):
        t = Image.open(A / f).convert("RGB"); t.thumbnail((W, H - 10))
        x = 10 + (i % 2) * (W + 20); y = 20 + (i // 2) * (H + 30)
        im.paste(t, (x + (W - t.width) // 2, y + 30))
        d.text((x + 10, y), lab, font=F(28, "M"), fill=COP)
    im.save(A / "layers_grid.png")


def checks():
    im = Image.new("RGB", (1200, 860), BG); d = ImageDraw.Draw(im)
    items = [("ERC", "0 errors, netlist parity OK"), ("DRC", "0 errors / 0 warnings / 0 unconnected"),
             ("Diff-pair vias", "ETH 0/0, 1/1  CSI 0/0, 2/2, 2/2"), ("Diff-pair skew", "0.09 - 0.99 mm, all in budget"),
             ("Pours", "F 57%  In1 83%  In2 63%  B 74%"), ("Stitching", "edge fence + grid, no floating islands"),
             ("Routing", "45-degree, no acute corners"), ("DFM", "3 fiducials, rail test pads, labels, title/rev")]
    for i, (a, b) in enumerate(items):
        y = 50 + i * 100
        d.ellipse((40, y + 8, 84, y + 52), fill=GRN)
        d.line([(50, y + 30), (60, y + 42), (76, y + 18)], fill=BG, width=6)
        d.text((110, y + 30), a, font=F(32, "M"), fill=TXT, anchor="lm")
        d.text((440, y + 30), b, font=F(28), fill=SUB, anchor="lm")
    im.save(A / "checks.png")


def crop_sch(page, box_preview, out, off=(240, 300), scale=None):
    im = Image.open(A / f"hisch_p{page}.png")
    s = scale
    x1, y1, x2, y2 = box_preview
    c = im.crop((int(off[0] + x1 * s), int(off[1] + y1 * s), int(off[0] + x2 * s), int(off[1] + y2 * s)))
    c.thumbnail((2200, 1800))
    c.save(A / out)


def trim_sch(page, out):
    im = Image.open(A / f"hisch_p{page}.png").convert("RGB")
    w, h = im.size
    g = ImageOps.invert(im.convert("L")).point(lambda v: 255 if v > 60 else 0)
    x0, y0 = int(w * .045), int(h * .07)
    bb = g.crop((x0, y0, int(w * .95), int(h * .78))).getbbox()
    c = im.crop((bb[0] + x0 - 60, bb[1] + y0 - 60, bb[2] + x0 + 60, bb[3] + y0 + 60))
    c.thumbnail((2200, 1800)); c.save(A / out)


if __name__ == "__main__":
    block_diagram(); sequencing(); stackup(); netclasses(); layers_grid(); checks()
    s6, s8 = 5210 / 2000, 6660 / 2000
    crop_sch(6, (0, 20, 1050, 300), "sch_usb_in.png", scale=s6)
    crop_sch(6, (0, 340, 1000, 590), "sch_buck_ddr.png", scale=s6)
    crop_sch(6, (0, 620, 960, 850), "sch_buck_3v3.png", scale=s6)
    crop_sch(8, (0, 40, 720, 700), "sch_soc.png", scale=s8)
    crop_sch(8, (0, 720, 830, 860), "sch_decap_a.png", scale=s8)
    crop_sch(8, (820, 720, 1650, 860), "sch_decap_b.png", scale=s8)
    a, b = Image.open(A / "sch_decap_a.png"), Image.open(A / "sch_decap_b.png")
    st = Image.new("RGB", (max(a.width, b.width), a.height + b.height), (245, 244, 238)); st.paste(a, (0, 0)); st.paste(b, (0, a.height)); st.save(A / "sch_decap.png")
    crop_sch(8, (0, 900, 560, 1090), "sch_zq.png", scale=s8)
    crop_sch(8, (580, 900, 1000, 1090), "sch_xtal.png", scale=s8)
    for p, n in [(1, "root"), (2, "camera"), (3, "eth"), (4, "flash"), (5, "io"), (7, "sd"), (9, "test"), (10, "ui"), (11, "usb")]:
        trim_sch(p, f"sch_{n}.png")
    print("ok")
