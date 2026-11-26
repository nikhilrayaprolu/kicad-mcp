"""Build the llm-pcb research poster (digital PDF, 16:9) for the Google PhD & Research Networking Event @ IIIT-H.

    python build_poster.py            # writes poster.html and poster.pdf next to this file
Needs: weasyprint. All figures are inline vector SVG generated here; data below is copied from
docs/EVALUATION.md and the PCBWorld D3 runs (var/results/engine_repair_cell/*, scored by eval/pipeline.py).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- data
# PCBWorld clean-pass (fraction of 10 boards), as published vs + our DRC-scored repair loop
D3 = {
    "D3-C (hard)": [("Expert (v3)", 0.0, 0.7), ("Freerouting", 0.2, 0.8), ("RR-Gen (RL)", 0.1, 0.8),
                    ("RR-Gen + A* finisher", 0.1, 0.8), ("BC (imitation)", 0.0, 0.8), ("Grid A* portfolio", 0.7, 0.8)],
    "D3-B": [("Expert (v3)", 0.6, 0.9), ("Freerouting", 0.8, 0.9), ("RR-Gen (RL)", 0.8, 1.0),
             ("RR-Gen + A* finisher", 0.8, 1.0), ("BC (imitation)", 0.5, 0.9), ("Grid A* portfolio", 0.7, 0.9)],
}
C_BEFORE, C_AFTER = "#eb6834", "#2a78d6"          # validated categorical slots 2 and 1 (dataviz reference palette)
INK, INK2, MUTED, GRID = "#13243b", "#4a5568", "#7a8494", "#e3e6ea"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def chart_d3():
    """Two small-multiple panels of paired horizontal bars, shared 0-1 scale, value labels at bar ends."""
    W, row, bh, gap = 800, 35, 13, 3
    lab_w, pw = 200, 210
    panels = list(D3.items())
    H = 66 + row * 6
    out = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Lato">']
    for p, (name, rows) in enumerate(panels):
        x0 = lab_w + p * (pw + 90)
        out.append(f'<text x="{x0}" y="22" font-size="19" font-weight="700" fill="{INK}">{esc(name)}</text>')
        for t in (0, 0.5, 1.0):
            x = x0 + t * pw
            out.append(f'<line x1="{x}" y1="38" x2="{x}" y2="{38 + row * 6}" stroke="{GRID}" stroke-width="1.5"/>')
            out.append(f'<text x="{x}" y="{58 + row * 6}" font-size="14" fill="{MUTED}" text-anchor="middle">{t:.1f}</text>')
        for i, (lab, b, a) in enumerate(rows):
            y = 44 + i * row
            if p == 0:
                out.append(f'<text x="{lab_w - 14}" y="{y + bh + 6}" font-size="16" fill="{INK2}" text-anchor="end">{esc(lab)}</text>')
            for j, (v, c) in enumerate(((b, C_BEFORE), (a, C_AFTER))):
                yy = y + j * (bh + gap)
                w = max(v * pw, 2.5)
                out.append(f'<path d="M{x0},{yy} h{w - 4} a4,4 0 0 1 4,4 v{bh - 8} a4,4 0 0 1 -4,4 h{-(w - 4)} z" fill="{c}"/>')
                weight = "700" if j else "400"
                out.append(f'<text x="{x0 + w + 6}" y="{yy + bh - 3}" font-size="14" font-weight="{weight}" fill="{INK}">{v:.1f}</text>')
    out.append('</svg>')
    return "\n".join(out)


def arch_svg():
    """Pipeline: intent (LLM) -> MCP -> IR -> engines -> KiCad judge -> diagnostics back to the LLM."""
    W, H = 900, 588
    s = [f'<svg viewBox="0 0 {W} {H}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Lato">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         f'<path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker>'
         '<marker id="ahb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
         '<path d="M0,0 L10,5 L0,10 z" fill="#c2410c"/></marker></defs>']

    def box(x, y, w, h, fill, stroke, title, lines=(), tsize=19, lsize=14.5, r=12):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        ty = y + 28
        s.append(f'<text x="{x + w / 2}" y="{ty}" font-size="{tsize}" font-weight="700" fill="{INK}" text-anchor="middle">{esc(title)}</text>')
        for k, ln in enumerate(lines):
            s.append(f'<text x="{x + w / 2}" y="{ty + 22 + k * 19}" font-size="{lsize}" fill="{INK2}" text-anchor="middle">{esc(ln)}</text>')

    def arrow(x1, y1, x2, y2, col=INK2, mk="ah", dash=""):
        s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="2.5" {dash} marker-end="url(#{mk})"/>')

    # 1 intent
    box(40, 14, 330, 86, "#fff4ec", "#eb6834", "Spec + datasheets", ["requirements, reference designs", "pin tables with page citations"])
    box(430, 10, 430, 104, "#fff4ec", "#eb6834", "LLM agent  ·  decides INTENT",
        ["parts · pins by datasheet function · ref. blocks", "netclasses · floorplan · critical nets · rail budgets",
         "never a coordinate"])
    arrow(370, 57, 428, 57)
    # 2 MCP + IR
    box(250, 146, 400, 66, "#eef3fb", "#2a78d6", "MCP server  ·  29 coarse tools", [], tsize=18)
    s.append(f'<text x="450" y="200" font-size="14.5" fill="{INK2}" text-anchor="middle">transactional ir_edit · design IR (design.json + layout.json)</text>')
    arrow(645, 114, 560, 144)
    # 3 engines
    ey, eh, ew = 240, 140, 196
    engines = [("Placer", ["64 parallel SA chains", "rigid cluster macros", "double-sided"]),
               ("Router", ["hroute (C++): 45°,", "negotiated congestion,", "coupled diff pairs", "+ Freerouting bulk"]),
               ("Repair loop", ["KiCad DRC → rip up", "near errors → reroute", "6 variants × 4 rounds,", "keep the best"]),
               ("Power copper", ["DC IR-drop solve", "(raster + R + vias)", "widen · local pours", "IPC-2221 checks"])]
    s.append(f'<text x="28" y="{ey - 12}" font-size="15" font-weight="700" fill="{MUTED}" letter-spacing="1.5">DETERMINISTIC ENGINES  ·  GEOMETRY</text>')
    for k, (t, ls) in enumerate(engines):
        x = 28 + k * (ew + 14)
        box(x, ey, ew, eh, "#eef3fb", "#2a78d6", t, ls, tsize=18, lsize=14)
    arrow(441, 212, 441, 230)
    # 4 judge
    jy = 418
    s.append(f'<text x="28" y="{jy - 12}" font-size="15" font-weight="700" fill="{MUTED}" letter-spacing="1.5">KICAD 10 AS THE JUDGE</text>')
    box(28, jy, 412, 92, "#ecf8f2", "#1baf7a", "ERC · DRC · netlist parity", ["kicad-cli on the real board files", "0 errors / 0 unconnected required"], tsize=18, lsize=14)
    box(460, jy, 412, 92, "#ecf8f2", "#1baf7a", "expert_review: 15 graded checks", ["pours, stitching, pair symmetry,", "IR drop, 45° routing, fiducials, TPs"], tsize=18, lsize=14)
    arrow(441, ey + eh + 4, 441, jy - 26)
    # 5 output
    box(250, 532, 400, 50, "#f6f7f9", "#9aa3ae", "Gerbers · drill · BOM · CPL · renders", [], tsize=17)
    arrow(450, jy + 92, 450, 530)
    # feedback loop
    s.append(f'<path d="M872,{jy + 46} H894 V62 H866" fill="none" stroke="#c2410c" stroke-width="2.5" stroke-dasharray="7 5" marker-end="url(#ahb)"/>')
    s.append(f'<text x="880" y="300" font-size="14.5" font-weight="700" fill="#c2410c" text-anchor="middle" transform="rotate(-90 880 300)" dy="-1">compact diagnostics (≤ 2 KB) + renders</text>')
    s.append('</svg>')
    return "\n".join(s)


CSS = """
@page { size: 2400px 1350px; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: Lato, 'DejaVu Sans', sans-serif; color: #13243b; background: #f4f6f9; font-size: 19px; line-height: 1.32; }
.header { height: 178px; background: #13243b; color: #fff; display: flex; align-items: flex-start; padding: 26px 44px 0 44px; gap: 36px; }
.header .t { flex: 1; }
.header h1 { font-size: 46px; line-height: 1.08; margin: 0 0 12px 0; font-weight: 900; letter-spacing: -0.3px; }
.header h1 span { color: #8cc0ff; }
.authors { font-size: 21px; color: #dbe4f0; }
.authors u { color: #fff; font-weight: 700; text-decoration-thickness: 2px; }
.track { text-align: right; padding-top: 14px; }
.chip { display: inline-block; background: #2a78d6; color: #fff; font-weight: 900; font-size: 20px; padding: 9px 18px; border-radius: 8px; letter-spacing: 0.5px; }
.chip2 { display: block; margin-top: 10px; font-size: 18px; color: #b9c7da; }
.grid { position: relative; height: 1172px; }
.col { position: absolute; top: 18px; } .col > .card { margin-bottom: 14px; }
.c1 { left: 34px; width: 540px; } .c2 { left: 600px; width: 900px; } .c3 { left: 1526px; width: 840px; }
.card { background: #fff; border-radius: 14px; padding: 15px 22px; border: 1px solid #dfe4ea; }
.card h2 { font-size: 23px; margin: 0 0 10px 0; color: #13243b; font-weight: 900; text-transform: uppercase; letter-spacing: 1px; }
.card h2 .n { color: #2a78d6; margin-right: 8px; }
.card p { margin: 0 0 8px 0; }
ul { margin: 0; padding-left: 22px; } li { margin-bottom: 7px; }
b { font-weight: 900; }
.prior { display: flex; gap: 14px; align-items: flex-start; margin-bottom: 9px; }
.prior .k { flex: 0 0 104px; font-size: 30px; font-weight: 900; color: #eb6834; text-align: right; line-height: 1; padding-top: 2px; }
.prior .k small { display: block; font-size: 13px; color: #7a8494; font-weight: 700; margin-top: 3px; }
.prior .v { flex: 1; font-size: 18px; }
.thesis { background: #13243b; color: #fff; border: none; }
.thesis h2 { color: #8cc0ff; }
.thesis p { font-size: 20.5px; line-height: 1.32; }
.thesis em { color: #ffb48a; font-style: normal; font-weight: 700; }
.roles { display: flex; gap: 10px; margin-top: 6px; }
.role { color: #13243b; flex: 1; border-radius: 10px; padding: 10px 8px; text-align: center; font-size: 16px; font-weight: 700; }
.r1 { background: #fff4ec; border: 2px solid #eb6834; } .r2 { background: #eef3fb; border: 2px solid #2a78d6; } .r3 { background: #ecf8f2; border: 2px solid #1baf7a; }
.role span { display: block; font-size: 22px; font-weight: 900; }
.nov li { font-size: 18px; }
.hero { display: flex; gap: 16px; align-items: center; border: 2px solid #2a78d6; }
.hero .big { font-size: 38px; font-weight: 900; color: #1f6fc9; white-space: nowrap; }
.hero .cap { font-size: 16px; }
.imgs { display: flex; gap: 14px; }
.imgcard { position: absolute; left: 600px; width: 900px; bottom: 16px; margin: 0; }
.imgs figure { margin: 0; flex: 1; }
.imgs img { width: 100%; height: 178px; object-fit: contain; background: #13243b; border-radius: 8px; display: block; }
figcaption { font-size: 14px; color: #4a5568; margin-top: 4px; }
.legend { display: flex; gap: 22px; font-size: 15.5px; color: #4a5568; margin: 2px 0 4px 0; }
.sw { display: inline-block; width: 15px; height: 15px; border-radius: 3px; margin-right: 7px; vertical-align: -2px; }
.stats { display: flex; gap: 10px; }
.stat { flex: 1; background: #f4f6f9; border-radius: 10px; padding: 7px 6px; text-align: center; }
.stat .num { font-size: 30px; font-weight: 900; color: #13243b; line-height: 1.05; }
.stat .lab { font-size: 14px; color: #4a5568; }
table { border-collapse: collapse; width: 100%; font-size: 16px; margin-top: 6px; }
th, td { padding: 3px 6px; border-bottom: 1px solid #e3e6ea; text-align: left; }
th { color: #7a8494; font-size: 13.5px; text-transform: uppercase; letter-spacing: 0.6px; }
td.n { text-align: right; font-variant-numeric: tabular-nums; } td.good { font-weight: 900; color: #1f6fc9; }
.note { font-size: 14px; color: #7a8494; margin-top: 6px; }
.crit li { font-size: 17.5px; }
.links { display: flex; gap: 18px; align-items: center; }
.links img { width: 100px; height: 100px; }
.links .lt { font-size: 16px; }
.links code { font-family: 'DejaVu Sans Mono', monospace; font-size: 15.5px; color: #1f6fc9; }
"""


def html():
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>LLM Intent, Engine Geometry, KiCad Judge</title>
<style>{CSS}</style></head><body>
<div class="header">
  <div class="t">
    <h1>The LLM Decides, Engines Draw, KiCad Judges:<br><span>agentic PCB design from a spec to fab-ready Gerbers</span></h1>
    <div class="authors"><u>Nikhil Rayaprolu</u>  ·  [Co-authors]  ·  Advisor: [Advisor name]  ·  [Lab name], IIIT Hyderabad</div>
  </div>
  <div class="track"><span class="chip">TRACK 3 · HARDWARE ARCHITECTURE, SILICON &amp; EDGE SYSTEMS</span>
    <span class="chip2">Focus area: AI-assisted CAD / silicon &amp; board design</span></div>
</div>
<div class="grid">

<div class="col c1">
  <div class="card"><h2><span class="n">01</span>Why it matters</h2>
    <ul>
      <li>Every edge-AI product needs a custom board, and <b>layout takes expert-weeks</b> per spin.</li>
      <li>LLMs read datasheets well, but a PCB is <b>thousands of exact coordinates</b> under hard physical rules.</li>
      <li>A board that is "almost right" is worthless: <b>one short or open kills it</b>.</li>
    </ul></div>
  <div class="card"><h2><span class="n">02</span>Where prior approaches break</h2>
    <div class="prior"><div class="k">100s<small>primitives</small></div><div class="v"><b>LLM CAD tool servers</b> expose add_track / move_footprint: the model must invent geometry, and DRC fails.</div></div>
    <div class="prior"><div class="k">0.10<small>clean pass</small></div><div class="v"><b>RL routing policies</b> (RR-Gen) on PCBWorld D3-C; imitation (BC) <b>0.00</b>. Long horizons, dangling stubs, power nets left open.</div></div>
    <div class="prior"><div class="k">0.20<small>clean pass</small></div><div class="v"><b>Classical autorouters</b> (Freerouting): no design intent, so no coupled pairs, decoupling or power awareness.</div></div>
    <div class="prior"><div class="k">0 A<small>DRC's view</small></div><div class="v"><b>DRC is blind to current</b>: a 0.25 mm trace feeding the SoC core passes DRC and browns out under load.</div></div>
  </div>
  <div class="card thesis"><h2>Thesis</h2>
    <p>Let the LLM make <em>only the decisions an engineer makes</em> (parts, pins, constraints, floorplan, what is critical), never a coordinate. <em>Deterministic engines</em> produce all geometry, <em>KiCad itself</em> is the judge, and compute buys <em>diversity</em> (portfolios), not cleverness.</p>
    <div class="roles"><div class="role r1"><span>LLM</span>intent</div><div class="role r2"><span>Engines</span>geometry</div><div class="role r3"><span>KiCad</span>verdict</div></div>
  </div>
  <div class="card hero"><div class="big">0.10 → 0.80</div>
    <div class="cap"><b>8× more boards clean</b> on PCBWorld D3-C: RL router + our repair loop.</div></div>
</div>

<div class="col c2">
  <div class="card"><h2><span class="n">03</span>System architecture  ·  kicad-mcp</h2>
    {arch_svg()}
  </div>
  <div class="card nov"><h2><span class="n">04</span>What is new</h2>
    <ul>
      <li><b>Intent-only contract over MCP.</b> 29 coarse tools, each returning ≤ 2 KB of diagnostics plus renders. The free-form script escape hatch was used <b>0 times</b>.</li>
      <li><b>Verifier-in-the-loop repair.</b> Every candidate is scored by real KiCad DRC. Rip-up around violations, re-route variants in parallel, keep the best. It lifts <i>any</i> router's output.</li>
      <li><b>hroute + power review.</b> An own C++ router (45°, negotiated congestion, coupled diff pairs, serpentine tuning), and a DC IR-drop solver that catches what DRC cannot.</li>
    </ul></div>
  </div>
  <div class="card imgcard"><div class="imgs">
    <figure><img src="board_3d_top.png" style="background:#ffffff; border:1px solid #dfe4ea"><figcaption>RV1106 Linux SBC: 130 parts, 4 layers, 65 × 50 mm; all geometry by the engines.</figcaption></figure>
    <figure><img src="../images/pcb_layout_2d.png"><figcaption>Double-sided layout: decoupling under the QFN-128, tuned CSI/ETH pairs.</figcaption></figure>
  </div></div>

<div class="col c3">
  <div class="card"><h2><span class="n">05</span>Benchmark · PCBWorld D3 routing</h2>
    <div class="legend"><span><span class="sw" style="background:{C_BEFORE}"></span>baseline as published</span><span><span class="sw" style="background:{C_AFTER}"></span>+ our DRC-scored repair loop</span></div>
    {chart_d3()}
    <div class="note">Clean pass = all connections routed and 0 DRC errors (PCBWorld's own evaluator), 10 held-out boards per split.</div>
  </div>
  <div class="card"><h2><span class="n">06</span>Case study · RV1106 SBC, end to end</h2>
    <div class="stats">
      <div class="stat"><div class="num">0 / 0</div><div class="lab">ERC errors /<br>DRC errors</div></div>
      <div class="stat"><div class="num">15/15</div><div class="lab">expert_review<br>checks</div></div>
      <div class="stat"><div class="num">0</div><div class="lab">coordinates<br>written by the LLM</div></div>
      <div class="stat"><div class="num">156</div><div class="lab">tool calls,<br>≈ 20 k tokens</div></div>
    </div>
    <table>
      <tr><th>Metric</th><th style="text-align:right">v1 (1-sided, autorouter)</th><th style="text-align:right">final</th></tr>
      <tr><td>Crystal to SoC XIN</td><td class="n">11.1 mm</td><td class="n good">&lt; 4 mm</td></tr>
      <tr><td>Placement-constraint excess</td><td class="n">27.1 mm</td><td class="n good">8.7 mm</td></tr>
      <tr><td>Worst diff-pair skew (5 pairs)</td><td class="n">9.8 mm</td><td class="n good">0.99 mm</td></tr>
      <tr><td>VBUS IR drop at 1.5 A (DC solve)</td><td class="n">33 mV</td><td class="n good">24.5 mV</td></tr>
    </table>
  </div>
  <div class="card crit"><h2><span class="n">07</span>Critical analysis</h2>
    <ul>
      <li><b>Diversity beats prediction.</b> A learned CNN supervisor for repair actions did no better than random choice (offline 0.074 vs 0.085; equal live clean pass): parallel variety is what pays.</li>
      <li><b>Failure modes:</b> 2 of 10 D3-C boards stay open for every method: one is too congested, one needs copper pours the benchmark strips out.</li>
      <li><b>Limits:</b> a single full case study; no SI/thermal simulation; generated land patterns still need human sign-off.</li>
    </ul></div>
  <div class="card"><div class="links"><img src="qr_repo.svg">
    <div class="lt"><b>Open source, headless, no sudo.</b> Works with any MCP agent (Claude Code, Cursor, custom).<br>
    <code>github.com/nikhilrayaprolu/kicad-mcp</code><br>RV1106 design files, every MCP call, 16-min video, agent playbook. Impact: fast, verified board spins for edge-AI hardware.</div></div></div>
</div>

</div></body></html>"""


if __name__ == "__main__":
    (HERE / "poster.html").write_text(html())
    from weasyprint import HTML
    HTML(str(HERE / "poster.html"), base_url=str(HERE)).write_pdf(str(HERE / "poster.pdf"))
    print("wrote", HERE / "poster.pdf")
