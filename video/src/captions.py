"""Rebuild SRT + chapters from the generated wavs, with captions in written form (USB, RV1106, ...)."""
import re, sys, textwrap
from pathlib import Path
import soundfile as sf
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from script import SLIDES
from build import fmt, GAP_SLIDE, GAP_STEP

CAP = [("R V eleven oh six", "RV1106"), ("U S B C", "USB-C"), ("U S B", "USB"), ("V SYS", "VSYS"), ("V BUS", "VBUS"),
       ("V IN", "VIN"), ("F B pin", "FB pin"), ("E R C", "ERC"), ("I P C D three five six", "IPC-D-356"),
       ("I P C two two two one", "IPC-2221"), ("T I T L V six two five six nine", "TI TLV62569"), ("U S B L C six", "USBLC6"),
       ("S P I", "SPI"), ("S D M M C zero", "SDMMC0"), ("F S P I", "FSPI"), ("S D", "SD"), ("I O", "IO"), ("F P C", "FPC"),
       ("R J forty five", "RJ45"), ("DRAM Z Q", "DRAM_ZQ"), ("Z Q", "ZQ"), ("C C pin", "CC pin"), ("R C", "RC"), ("M three", "M3"),
       ("G three", "G3"), ("DDR three L", "DDR3L"), ("RISC V", "RISC-V"), ("Cortex A seven", "Cortex-A7"), ("P C B", "PCB"),
       ("I squared C", "I2C"), ("four oh two", "0402"), ("ten / one hundred", "10/100")]


def cap(t):
    for a, b in CAP:
        t = re.sub(r"\b" + re.escape(a) + r"\b", b, t)
    return t


t, srt, chapters, n = 0.0, [], [], 1
for si, s in enumerate(SLIDES):
    for ti, st in enumerate(s["steps"]):
        dur = sf.info(str(ROOT / f"work/wav/{si:02d}_{ti:02d}.wav")).duration
        if ti == 0 and s.get("chapter"):
            chapters.append(f"{fmt(t, False)} {s['chapter']}")
        text = cap(st[1])
        sents = [x for x in re.split(r"(?<=[.!?])\s+", text) if x]
        speech = dur - 0.15 - (GAP_SLIDE if ti == len(s["steps"]) - 1 else GAP_STEP)
        tot = sum(len(x) for x in sents); c = t + 0.15
        for x in sents:
            parts = textwrap.wrap(x, 84)
            for part in parts:
                pd = speech * len(part) / tot
                srt.append(f"{n}\n{fmt(c)} --> {fmt(c + pd)}\n{part}\n"); n += 1; c += pd
        t += dur
(ROOT / "out/rv1106_sbc_pcb_design.srt").write_text("\n".join(srt))
(ROOT / "out/chapters.txt").write_text("\n".join(chapters) + "\n")
desc = (ROOT / "src/description_head.txt").read_text() + "\n".join(chapters) + "\n"
(ROOT / "out/youtube_description.txt").write_text(desc)
print("total", fmt(t, False)); print("\n".join(chapters))
