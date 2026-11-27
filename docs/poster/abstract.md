**The LLM Decides, Engines Draw, KiCad Judges: Agentic PCB Design from a Spec to Fab-Ready Gerbers**
Track 3: Hardware Architecture, Silicon & Edge Systems (AI-assisted CAD)

LLMs can reason about circuits, but they cannot reliably produce the thousands of exact coordinates a printed circuit board requires, so asking them to draw boards yields designs that fail manufacturing checks. We propose splitting the work the way a hardware team does. The LLM makes only the engineering decisions: parts, connections, design rules, floorplan and which signals are critical. Deterministic engines turn those decisions into geometry, and KiCad's own design-rule checker verifies every result and feeds compact diagnostics back to the LLM. We implement this as kicad-mcp, an open-source Model Context Protocol server. Using it, an LLM agent designed a 130-part, 4-layer Linux single-board computer from specification to manufacturing files with zero design-rule errors, without writing a single coordinate. On the PCBWorld routing benchmark, the same verification-driven loop raises existing routers, including RL policies, from 0.10 to 0.80 clean pass on the hardest split.

**Keywords:** AI-Assisted CAD, LLM Agents, PCB Design Automation, Verifier-in-the-Loop, Model Context Protocol

Code: https://github.com/nikhilrayaprolu/kicad-mcp
