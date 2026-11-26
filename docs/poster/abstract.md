**The LLM Decides, Engines Draw, KiCad Judges: agentic PCB design from a spec to fab-ready Gerbers**
Track 3: Hardware Architecture, Silicon & Edge Systems (AI-assisted CAD)

Large language models can read datasheets and reason about circuits, but a printed circuit board is thousands of exact coordinates under hard physical rules. Existing approaches fall short:
- LLM CAD tool servers make the model invent geometry.
- Classical autorouters ignore design intent.
- RL routing policies reach only 0.10 clean pass on PCBWorld's hard D3-C split.

We present kicad-mcp, an open-source MCP server built on a strict split. The LLM decides only what an engineer decides: parts, pins by datasheet function, netclasses, floorplan, critical nets and rail budgets. It never sets a coordinate. Deterministic engines draw all geometry:
- parallel-annealing placement with rigid cluster macros;
- our own C++ router with coupled differential pairs, combined with Freerouting;
- a DC IR-drop power review;
- a DRC-scored rip-up/re-route repair loop.

KiCad 10's own checkers are the judge.

The agent designed a 130-part, 4-layer RV1106 Linux single-board computer end to end, reaching ERC 0 and DRC 0 errors/0 unconnected and passing all 15 expert-review checks. The LLM wrote zero coordinates.

On PCBWorld, the repair loop lifts every baseline: the RL router goes from 0.10 to 0.80 clean pass on D3-C and from 0.80 to 1.00 on D3-B. A learned supervisor did no better than random action choice, which shows that diversity, not prediction, is what pays.

Code: https://github.com/nikhilrayaprolu/kicad-mcp
