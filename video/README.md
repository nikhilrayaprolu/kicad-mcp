# Video: designing the RV1106 SBC

A 15:54 narrated walkthrough of [`designs/rv1106-sbc`](../designs/rv1106-sbc). It covers the schematic block by block, the stackup and net classes, floorplan, placement, critical-first routing, differential pairs, pours and stitching, verification and fab outputs.

[![thumbnail](out/thumbnail.png)](out/rv1106_sbc_pcb_design.mp4)

| File | What it is |
|---|---|
| `out/rv1106_sbc_pcb_design.mp4` | 1920x1080, 30 fps, H.264 + AAC |
| `out/rv1106_sbc_pcb_design.srt` | English captions |
| `out/chapters.txt`, `out/youtube_description.txt` | chapter timestamps and a ready-to-paste description |
| `out/thumbnail.png` | 1280x720 thumbnail |
| `assets/` | every image used: KiCad 3D renders, 300 dpi schematics and crops, staged layout views, diagrams |
| `src/script.py` | the narration and slide list. Edit this to change the video. |

The board has not been fabricated. Verify the QFN-128 land pattern and the power sequencing on hardware.

## Rebuild

The narration uses [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache-2.0), run locally through `kokoro-onnx`. The model is about 315 MB and is not committed. Download it once:

```bash
cd video && mkdir -p models
curl -L -o models/kokoro-v1.0.onnx https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/onnx/model.onnx
curl -L -o models/af_heart.bin https://huggingface.co/onnx-community/Kokoro-82M-v1.0-ONNX/resolve/main/voices/af_heart.bin
pixi run python -c "import numpy as np; np.savez('models/v.npz', af_heart=np.fromfile('models/af_heart.bin', dtype=np.float32).reshape(-1,1,256))" && mv models/v.npz models/voices-v1.0.bin
```

Then:

```bash
# optional: regenerate board/schematic visuals (from the repo root, KiCad env)
source tools/env.sh && pixi run python video/src/make_visuals.py && pixi run python video/src/floorplan.py
# diagrams + schematic crops, then TTS, slides, encode, captions
cd video && pixi run python src/make_diagrams.py && pixi run python src/build.py && pixi run python src/captions.py
```

`SPEED=1.15 pixi run python src/build.py` shortens the narration, and `VOICE=am_michael` changes the voice (add that voice's `.bin` to the npz). Audio clips are cached per step, so only edited lines are re-synthesised.
