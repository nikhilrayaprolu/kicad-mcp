"""Narration + slide script for "Designing an RV1106 Linux SBC in KiCad".

Each slide: chapter (YouTube chapter title or None), title, image (assets path or None), layout,
steps = [(bullet shown on screen, narration spoken while it appears)].
Narration is written for the ear: "R V eleven oh six", "zero point nine volts".
"""
A = "assets/"
SBC = "R V eleven oh six"

SLIDES = [
    dict(chapter="Intro", title="Designing an RV1106 Linux SBC", sub="Schematic, placement and 4-layer layout, step by step",
         image=A + "pcb_3d_iso.png", layout="hero", steps=[
        ("", f"In this video we design a complete Linux single board computer around the Rockchip {SBC}, "
             "from the first schematic sheet to fabrication files."),
        ("", "We'll walk through every block of the schematic, explain why each part is there, "
             "then place and route a four layer board the way an experienced P C B designer would, "
             "and finish with copper pours, verification and manufacturing outputs."),
    ]),
    dict(chapter="What we are building", title="The board: LP-1106", image=A + "pcb_3d_top.png", steps=[
        ("65 x 50 mm, 4 layers, 1.6 mm, 137 parts", "The board is sixty five by fifty millimetres, four copper layers, one point six millimetres thick, with one hundred and thirty seven parts."),
        ("USB-C: 5 V power + USB 2.0 OTG", "Power and U S B two device mode come in through a single U S B C connector."),
        ("10/100 Ethernet with RJ45 MagJack", "There is ten / one hundred Ethernet on an R J forty five jack with built in magnetics."),
        ("SPI NAND boot + microSD", "It boots from a one gigabit S P I NAND flash, with a micro S D slot for extra storage."),
        ("2-lane MIPI CSI camera, UART, 2x10 GPIO", "And it has a two lane MIPI camera connector, a debug UART header and a two by ten GPIO header."),
    ]),
    dict(chapter="Why the RV1106G3", title="The SoC: Rockchip RV1106G3", image=A + "sch_soc.png", steps=[
        ("Cortex-A7 + RISC-V MCU + 1 TOPS NPU", f"The heart of the board is the {SBC} G three: an ARM Cortex A seven with a small RISC V microcontroller and a one TOPS neural accelerator."),
        ("256 MB DDR3L inside the package", "The key feature for a small board is that two hundred and fifty six megabytes of DDR three L memory sit inside the package."),
        ("=> no external DDR routing", "That means there is no external DDR bus to route. That's the hardest part of most Linux boards, and here it's simply gone."),
        ("QFN-128, 0.35 mm pitch, exposed pad = GND", "The catch is the package: a twelve millimetre QFN with one hundred and twenty eight pins at zero point three five millimetre pitch, plus a large exposed ground pad.", A + "zoom_placement_soc.png"),
        ("Integrated 10/100 Ethernet PHY, USB 2.0, MIPI CSI", "It also integrates the Ethernet PHY, U S B two and the MIPI camera receiver, which keeps the part count low."),
    ]),
    dict(chapter=None, title="Start with facts, not guesses", image=None, layout="text", steps=[
        ("Pin table from the datasheet, with page citations", "Before drawing anything, an expert collects facts. Extract the pin table from the datasheet and record the page for every pin."),
        ("Rail voltages and limits per power pin", "Write down the allowed voltage range of every power pin, and which I O bank runs at which voltage."),
        ("Copy proven support circuits from a reference design", "Then study a working reference design to copy proven details: decoupling counts, the ZQ resistor, crystal loading, reset and boot straps, and the power up order."),
        ("Mark anything unverified", "Anything you can't confirm, such as the land pattern for this QFN, gets flagged as unverified so it is checked before ordering."),
    ]),
    dict(chapter="Block diagram", title="System block diagram", image=A + "block_diagram.png", layout="wide", steps=[
        ("", "Here is the system at a glance. Five volts from U S B C passes through a Schottky diode to become the system rail, V SYS."),
        ("", "Four identical buck converters make zero point nine volts for the core, one point three five volts for the DDR, one point eight volts and three point three volts."),
        ("", "Around the SoC sit the boot flash, the S D card, the Ethernet jack, the camera connector and the headers. Each block becomes its own schematic sheet."),
    ]),
    dict(chapter="Schematic: power input", title="Power input: USB-C sink", image=A + "sch_usb_in.png", steps=[
        ("CC1/CC2: 5.1 kOhm Rd to GND", "On the U S B C connector, each C C pin gets a five point one kilo ohm pull down. This identifies the board as a sink, so a charger will turn on five volts."),
        ("USBLC6-2 ESD on D+/D- and VBUS", "A U S B L C six array clamps electrostatic discharge on the data lines, right at the connector."),
        ("Schottky VBUS -> VSYS (reverse protection)", "A two amp Schottky diode feeds V SYS, so the board can't back feed the host, and other sources can share the rail."),
        ("VBUS detect divider 10k/18k into the SoC", "A ten k and eighteen k divider scales V BUS down to a safe level, so the SoC can detect when a cable is connected.", A + "sch_usb.png"),
    ]),
    dict(chapter="Schematic: buck regulators", title="Four identical buck cells (TLV62569)", image=A + "sch_buck_ddr.png", steps=[
        ("2 A sync buck, 1.5 MHz, Vfb = 0.6 V", "Each rail uses a T I T L V six two five six nine: a two amp synchronous buck switching at one point five megahertz, with a zero point six volt reference."),
        ("Vout = 0.6 x (1 + Rtop/Rbot)", "The output is set by the feedback divider: zero point six volts times one plus R top over R bottom."),
        ("0.9 V: 49.9k | 1.344 V: 124k | 1.8 V: 200k | 3.32 V: 453k", "With one hundred k on the bottom, forty nine point nine k gives zero point nine volts, one twenty four k gives the DDR three L rail, two hundred k gives one point eight, and four fifty three k gives three point three."),
        ("10 uF in, 22 uF out, 1-2.2 uH, 22 pF feed-forward", "Every cell has ten micro farads at the input, twenty two at the output, a one or two point two micro henry inductor, and a twenty two pico farad feed forward capacitor for a faster transient response."),
        ("Same parts + same layout = predictable rails", "Using the same cell four times means one validated layout, one set of parts, and fewer surprises."),
    ]),
    dict(chapter="Schematic: power sequencing", title="Power sequencing with RC enables", image=A + "sequencing.png", steps=[
        ("1. VDD_0V9 first (EN pulled to VSYS)", "Rockchip parts expect the core rail first. The zero point nine volt buck has its enable pulled straight to V SYS, so it starts immediately."),
        ("2. DDR + 1.8 V: 100k x 100 nF (~10 ms)", "The DDR and one point eight volt bucks share one enable net, delayed by a one hundred k resistor and one hundred nano farad capacitor, a time constant of about ten milliseconds."),
        ("3. 3.3 V last: 200k x 1 uF (~200 ms)", "Three point three volts comes last, behind a two hundred k and one micro farad delay.", A + "sch_buck_3v3.png"),
        ("Verify on the bench with a scope", "These delays follow the reference design, but always confirm the real ramp order with an oscilloscope on the first prototypes."),
    ]),
    dict(chapter="Schematic: SoC support", title="SoC support circuitry", image=A + "sch_decap.png", steps=[
        ("100 nF per power pin + 1-10 uF bulk per rail", "Around the SoC, every power pin gets a one hundred nano farad capacitor, and every rail gets one to ten micro farads of bulk capacitance."),
        ("Ferrites isolate PLL, codec and Ethernet analog supplies", "Ferrite beads filter the noisy digital rails into the PLL, audio codec and Ethernet analog supplies. The MIPI supply gets a one ohm resistor and its own capacitor."),
        ("DRAM_ZQ = 240 Ohm 1%, ETH REXT = 6.04k 1%", "Two precision resistors matter: two hundred and forty ohms on DRAM Z Q calibrates the internal DDR drivers, and six point zero four k sets the Ethernet PHY bias.", A + "sch_zq.png"),
        ("24 MHz crystal, 18 pF loads, 22 Ohm series, 1 MOhm", "A twenty four megahertz crystal with eighteen pico farad load capacitors, a twenty two ohm series resistor to limit drive, and a one mega ohm bias resistor.", A + "sch_xtal.png"),
        ("Reset RC + RESET and BOOT/recovery buttons", "Reset has an R C delay and a button. A second button pulls the recovery strap, so a blank board can always be flashed over U S B.", A + "sch_ui.png"),
    ]),
    dict(chapter="Schematic: storage", title="Boot flash and microSD", image=A + "sch_flash.png", steps=[
        ("W25N01GV 1 Gbit SPI NAND on FSPI", "Boot storage is a Winbond one gigabit S P I NAND flash on the SoC's F S P I port."),
        ("10k pull-ups on IO2/IO3 (WP/HOLD)", "The I O two and I O three lines double as write protect and hold, so ten k pull ups keep them inactive in single bit mode."),
        ("22 Ohm series on SPI and SD clocks", "Both the flash clock and the S D clock get a twenty two ohm series resistor near the driver. It damps ringing on the fastest edges on the board."),
        ("microSD on SDMMC0, local 10 uF + 100 nF", "The micro S D card sits on S D M M C zero with its own local bulk and bypass capacitors, because card insertion causes a current surge.", A + "sch_sd.png"),
    ]),
    dict(chapter="Schematic: Ethernet & camera", title="Ethernet and MIPI camera", image=A + "sch_eth.png", steps=[
        ("Internal PHY -> MagJack (HR911105A)", "The internal Ethernet PHY connects directly to a MagJack, which contains the transformers and common mode chokes."),
        ("Centre-tap caps; chassis: 1 MOhm || 1 nF 2 kV", "The centre taps get ten nano farad capacitors, and the shield connects to ground through one mega ohm in parallel with a one nano farad, two kilovolt capacitor."),
        ("FPC-15: GND between every CSI pair", "The camera uses a fifteen pin F P C connector, with a ground pin between each MIPI pair for return current and shielding.", A + "sch_camera.png"),
        ("I2C pull-ups to the 1.8 V MIPI rail", "Camera I squared C pull ups go to the one point eight volt MIPI domain, matching the voltage of the SoC pins they connect to.", A + "sch_camera.png"),
    ]),
    dict(chapter=None, title="User I/O and test", image=A + "sch_io.png", steps=[
        ("Debug UART2 header (GND, TX, RX)", "A three pin header carries the UART two console, the first thing you'll need when bringing up Linux."),
        ("2x10 GPIO, VSYS through a 0.5 A PTC fuse", "The GPIO header exposes V SYS through a half amp resettable fuse, so a shorted accessory can't take down the board."),
        ("Power + status LEDs", "A power LED and a SoC controlled status LED give quick visual feedback.", A + "sch_ui.png"),
        ("Test pads on every rail + VBUS + GND", "And every power rail, plus V BUS and ground, gets a labelled test pad on the bottom side for probing and production testing.", A + "sch_test.png"),
    ]),
    dict(chapter=None, title="Gate 1: ERC and netlist parity", image=A + "sch_root.png", steps=[
        ("ERC: 0 errors", "Before touching the layout, run the electrical rules check and reach zero errors."),
        ("Unused pins explicitly marked no-connect", "Unused pins are explicitly marked no connect, and no power pin is left floating."),
        ("No single-pin nets", "A net with only one pin is almost always a typo, so look for those too."),
        ("Schematic and board netlists must match", "Finally, check that the schematic and board netlists match exactly. Every later step depends on this."),
    ]),
    dict(chapter="Board setup: stackup & rules", title="4-layer stackup", image=A + "stackup.png", steps=[
        ("F.Cu: signals + GND pour", "We use a standard four layer stackup. The top layer carries signals and a ground pour."),
        ("In1.Cu: solid GND plane", "Inner layer one is a solid, unbroken ground plane. Every high speed signal on the top layer references it."),
        ("In2.Cu: power (VSYS, 3V3, 0V9 regions)", "Inner layer two is split into power regions: V SYS under the regulators, three point three volts across the board, and a zero point nine volt island under the SoC."),
        ("B.Cu: signals, bottom parts, GND pour", "The bottom layer carries more signals, the decoupling under the SoC and test pads, and another ground pour."),
    ]),
    dict(chapter=None, title="Net classes and the escape rule", image=A + "netclasses.png", steps=[
        ("Default 0.127 / 0.1 mm", "Net classes encode intent. Default signals are zero point one two seven millimetres wide with zero point one millimetre clearance."),
        ("PWR 0.25 mm, PWR_HI 0.4 mm (VBUS, VSYS, SW)", "Power rails are a quarter millimetre, and the high current nets, V BUS, V SYS and the switch nodes, are zero point four millimetres."),
        ("Diff pairs: ETH 0.2/0.15, USB & CSI 0.15/0.15", "Differential pairs get their own width and gap, targeting ninety ohms for U S B and one hundred ohms for Ethernet and MIPI. Check these against your fab's impedance calculator."),
        ("Escape rule: track + clearance <= pin pitch", "The escape rule is critical: track plus clearance must fit the zero point three five millimetre pin pitch, or the trace can't leave the pin. Wide classes must neck down at the pins."),
    ]),
    dict(chapter="Floorplan", title="Floorplan before placement", image=A + "s0_floorplan.png", steps=[
        ("Connectors fixed to edges by function", "Placement starts with a floorplan. Connectors are fixed first: U S B C on the left, Ethernet on the right, camera and UART on the top, S D and GPIO on the bottom."),
        ("Power block in one corner, near the input", "The power section takes the top left corner, close to the U S B C input and away from the camera and Ethernet."),
        ("SoC in the centre, every interface fans out", "The SoC goes in the centre, so every interface has a short, direct path to its connector."),
        ("Keepouts: no copper under the RJ45 magnetics", "Keepouts are drawn early: no copper under the RJ45 magnetics, and clear zones around fiducials and mounting holes."),
    ]),
    dict(chapter="Placement", title="Placement: the SoC neighbourhood", image=A + "zoom_placement_soc.png", steps=[
        ("Decoupling on the bottom, under the pin ring", "With pins at zero point three five millimetre pitch there is no room for capacitors beside the SoC, so the four oh two decoupling goes on the bottom, right under the pin ring."),
        ("Each cap within ~1-2 mm of its power pin", "Each capacitor sits within a millimetre or two of its power pin, keeping the loop inductance tiny."),
        ("Thermal vias in the exposed pad stay free", "The area under the exposed pad stays clear for the thermal vias into the ground plane."),
        ("Crystal + loads within 4 mm of XIN/XOUT", "The crystal and its load capacitors sit within four millimetres of the oscillator pins, away from switching regulators."),
    ]),
    dict(chapter=None, title="Placement: power section", image=A + "zoom_power.png", steps=[
        ("Input cap -> IC -> inductor -> output cap: tight loop", "In a buck converter, the hot loop is input capacitor, switch and ground. Keep it as small as possible: input cap right at the V IN and ground pins."),
        ("Switch node: short, wide, no vias, away from feedback", "The switch node is the noisiest copper on the board. Keep it short and wide, with no vias, and away from the feedback network."),
        ("Feedback divider at the FB pin, sensed at the output cap", "The feedback divider sits at the F B pin and senses the voltage at the output capacitor."),
        ("Four cells laid out identically", "All four cells use the same orientation and the same relative positions. This is a hallmark of a professional layout."),
    ]),
    dict(chapter=None, title="Placement result with ratsnest", image=A + "s1_placement.png", steps=[
        ("Ratsnest = intent check before routing", "This is the full placement with the ratsnest. Lines show unrouted connections, and long crossing lines warn about placement problems."),
        ("Flash next to the FSPI pins, SD near SDMMC", "The flash sits next to its pins, the S D slot near its port, and the camera connector directly above the MIPI pins."),
        ("Bottom side: only small passives + test pads", "Tall and through hole parts stay on top. The bottom only has small passives and test pads, which keeps assembly cost down."),
    ]),
    dict(chapter="Routing: critical nets first", title="Route the critical nets first", image=A + "s2_critical.png", steps=[
        ("Order: clock -> switch nodes -> power input -> diff pairs", "Routing follows priorities, not the netlist order. First the crystal, then the buck switch nodes, then the high current input path, then the differential pairs."),
        ("Crystal: short, guarded by ground, no vias", "Crystal traces are short, surrounded by ground and free of vias."),
        ("VBUS / VSYS: 0.4 mm and wide pours", "V BUS and V SYS use wide traces into the regulators."),
        ("Lock critical copper before bulk routing", "These critical routes are then locked, so the bulk router has to work around them."),
    ]),
    dict(chapter="Routing: differential pairs", title="Differential pairs done right", image=A + "zoom_pairs_eth.png", steps=[
        ("Route both legs together, constant gap", "Differential pairs are routed as one: both legs side by side with a constant gap, over the solid ground plane."),
        ("Equal via count on both legs", "If a pair changes layer, both legs change together, with the same number of vias placed side by side."),
        ("ETH: TX 0/0, RX 1/1 vias", "Here the Ethernet transmit pair stays on one layer, and receive changes layers once on each leg, to cross the transmit pair before the jack."),
        ("Avoid the keepout under the magnetics", "Both pairs approach the RJ45 pins directly, without running under the magnetics keepout."),
    ]),
    dict(chapter=None, title="Length matching with mitred meanders", image=A + "zoom_pairs_csi.png", steps=[
        ("Skew target: 0.5 mm (CSI), 1 mm (ETH, USB)", "Each pair has a length mismatch budget: half a millimetre for MIPI, one millimetre for Ethernet and U S B."),
        ("Meanders on the shorter leg, near the mismatch", "Meanders are added to the shorter leg, close to where the mismatch occurs, with mitred corners."),
        ("Result: CSI D0 0.30, D1 0.16, CK 0.09 mm", "The camera pairs end up within zero point three, zero point one six and zero point zero nine millimetres."),
        ("Tune last, after all smoothing", "Always tune last. Any later clean up that cuts corners shortens the meanders and undoes the tuning."),
    ]),
    dict(chapter="Routing: power and bulk", title="Power distribution and bulk routing", image=A + "s3_power.png", steps=[
        ("Rails into SoC through In2 pours + short vias", "Power reaches the SoC mainly through the inner layer two pours, with short vias down to the capacitors and pins."),
        ("Trace width matched to current (IPC-2221)", "Each power trace's width is checked against its current using the I P C two two two one rules."),
        ("Bulk signals: 45-degree, layer direction discipline", "Then the remaining signals are routed with forty five degree corners, preferred directions on each layer, and as few vias as possible."),
        ("Neck down only at the fine-pitch pins", "Traces narrow only where they enter the fine pitch pins, and widen again right away."),
    ]),
    dict(chapter=None, title="Fully routed", image=A + "s4_routed.png", steps=[
        ("1103 tracks, 374 vias", "Here is the fully routed board: about eleven hundred tracks and three hundred and seventy four vias, on both outer layers."),
        ("Red = top, blue = bottom, inner layers for power", "Red is the top layer and blue is the bottom. The inner layers are reserved for the ground plane and power."),
        ("Look for: right angles, acute corners, long detours", "Now review it like an expert: look for right angles, acute corners, long detours and isolated stubs, and fix them before moving on."),
    ]),
    dict(chapter="Copper pours on every layer", title="Copper pours on all four layers", image=A + "pcb_pours_all_layers.png", steps=[
        ("GND pour on F.Cu and B.Cu", "An expert four layer board has copper wherever there are no signals. The top and bottom get ground pours."),
        ("In1 solid GND, In2 power regions", "The first inner layer is solid ground, and the second is divided into the power regions."),
        ("Coverage: F 57%, In1 83%, In2 63%, B 74%", "Final coverage is fifty seven percent on top, eighty three on the ground plane, sixty three on the power layer and seventy four on the bottom."),
    ]),
    dict(chapter=None, title="Stitching vias and islands", image=A + "zoom_soc.png", steps=[
        ("Via fence along the board edge", "Ground pours are stitched together with a via fence along the board edge, which also contains radiated noise."),
        ("~5 mm stitching grid across the interior", "A grid of stitching vias, roughly every five millimetres, ties the outer pours to the ground plane."),
        ("Every floating island gets a via, or is removed", "Any isolated scrap of copper either gets its own ground via or is removed. Floating copper acts like an antenna."),
        ("Return vias next to signal layer changes", "And wherever a fast signal changes layers, a ground via nearby gives its return current a short path."),
    ]),
    dict(chapter=None, title="Layer by layer", image=A + "layer_F_Cu.png", steps=[
        ("F.Cu: signals + GND pour", "Let's look at each layer. The top layer carries most signals, with the ground pour filling every gap.", A + "layer_F_Cu.png"),
        ("In1.Cu: unbroken GND plane", "Inner one is the unbroken ground plane, interrupted only by via clearances.", A + "layer_In1_Cu.png"),
        ("In2.Cu: VSYS, 3V3 and 0V9 regions", "Inner two holds the power regions. No high speed pair crosses a split here, because the pairs reference the ground plane directly below them.", A + "layer_In2_Cu.png"),
        ("B.Cu: signals, decoupling, GND pour", "And the bottom layer carries the remaining signals, the SoC decoupling and another ground pour.", A + "layer_B_Cu.png"),
    ]),
    dict(chapter="Finishing for manufacturing", title="DFM finishing touches", image=A + "pcb_3d_bottom.png", steps=[
        ("3 fiducials (fine-pitch assembly)", "Before release, add three fiducials so the pick and place machine can align the fine pitch SoC."),
        ("Silkscreen: labels clear of pads, connector names, pin 1", "Clean up the silkscreen: designators clear of pads, every connector labelled, and pin one marked."),
        ("Title, revision, labelled test pads", "Add the board title and revision, and label the test pads, as shown on the bottom side here."),
        ("4 x M3 mounting holes, rounded corners", "Four M three mounting holes and rounded corners finish the mechanics."),
    ]),
    dict(chapter="Verification", title="Gate 2: DRC and expert review", image=A + "checks.png", steps=[
        ("KiCad DRC: 0 errors, 0 warnings, 0 unconnected", "Verification is not optional. KiCad's design rule check must report zero errors, zero warnings and zero unconnected items."),
        ("Pairs: equal vias, skew within tolerance", "Check that every pair has equal vias and stays within its skew budget."),
        ("Pours, stitching, 45-degree routing, fiducials, test points", "Review the pours, stitching, routing angles, fiducials and test points."),
        ("Then look at the renders yourself", "And always look at the 3D renders yourself. Many problems are easier to spot visually than in a report."),
    ]),
    dict(chapter="Fabrication outputs", title="Fabrication outputs", image=A + "pcb_3d_top.png", steps=[
        ("Gerbers + drill (zip for the fab)", "For manufacturing, export Gerbers and drill files in a single zip for the board house."),
        ("BOM + pick-and-place (CPL) for assembly", "Export a bill of materials and a pick and place file for assembly on both sides."),
        ("IPC-D-356 netlist for electrical test", "Include an I P C D three five six netlist so the fab can electrically test the bare boards."),
        ("Before ordering: verify the QFN-128 land pattern", "And before you order, check the SoC footprint against the vendor's recommended land pattern. That is the one thing no automated check can confirm."),
    ]),
    dict(chapter="Recap", title="Recap: the expert workflow", image=None, layout="text", steps=[
        ("Facts -> schematic -> ERC", "To recap: start from datasheet facts and a reference design, capture a clean schematic, and pass E R C."),
        ("Stackup + net classes + floorplan", "Set the stackup and net classes, then floorplan the connectors and blocks before placing a single part."),
        ("Place for loops: decoupling, bucks, crystal", "Place for small current loops: decoupling at the pins, tight buck cells, and the crystal next to the SoC."),
        ("Critical routes first, then pairs, then bulk", "Route critical nets first, then differential pairs with matched vias and lengths, then everything else."),
        ("Pour, stitch, verify, release", "Then pour, stitch, verify and release. The full KiCad project for this board is open source, linked in the description. Thanks for watching."),
    ]),
]
