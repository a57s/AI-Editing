---
name: editkit
description: Local 3D and template video rendering with EditKit (Python + OpenGL, bundled in tools/editkit). Use for 3D model edits, 3D render passes (hero sweeps, turntable, assembly/exploded view), clip-template edits, beat/tempo/drop detection from audio, browser beat maps (START.html), and the project bridge `tools/editkit_project.py` that renders a 3D job through EditKit, adds the mandatory Open Edit watermark and normalises audio to -14 LUFS.
---

# EditKit

EditKit is the project's **3D rendering and template edit toolkit** (`tools/editkit/`). Use it instead of ad-hoc WebGL/Three.js or raw 3D ffmpeg renders. Open Edit stays the main renderer for footage edits, compositing, titles/effects, the mandatory watermark and -14 LUFS muxing.

Project specifics are in `tools/editkit/AI_EDITING.md`; the original kit docs are `tools/editkit/README.md`, `AI_START.md`, `KIT.json`, `docs/MODELLE.md`, `docs/BEATS.md`, `docs/TEMPLATES.md`, `docs/SOURCES.md` (German).

## Setup and checks

```bash
python tools/editkit_project.py doctor
python tools/editkit_project.py templates
```

`doctor` adds Open Edit's FFmpeg directory to PATH automatically and checks Python packages + OpenGL 3.3 (tested on this Windows machine: Python 3.13, AMD Radeon iGPU). If OpenGL is unavailable, beat analysis and clip mode still work but 3D does not: tell the user and fall back to a `job.json` + exact local command instead of claiming a render.

Requires Python 3.12+ and `python -m pip install -r tools/editkit/requirements.txt` (numpy, scipy, opencv-python-headless, Pillow, trimesh, moderngl, glcontext).

## Project defaults (override EditKit defaults)

- **30 fps** (EditKit defaults to 60; use 60 only if the user explicitly asks), **1080x1920**.
- Outputs go under `runs/<key>/` (git-ignored); final deliverable goes to `OUTPUT/`.
- **Glass break is banned** in this project: the `eclipse` template has `glass_on_drop: true`. Use `ai-clean-sweep` / another template, or the helper `editkit_project.py render` which copies the template into the run with `glass_on_drop: false` automatically.
- EditKit renders no watermark/text. The mandatory saved watermark from `watermark.json` is added via an Open Edit page (`assets/watermark/watermark.css`, in-page `<video>`, no `--footage`).
- Licensed models only: CC0 / CC BY / own; log credits in `assets/models/README.md`, `SOURCES.md` and delivery. The bundled `tools/editkit/eclipse/car.glb` (G63, Ddiaz Design) is **CC BY-NC-SA 4.0 non-commercial demo only**. Note: the web-compressed BMW M5 GLB in `assets/models/` uses meshopt and cannot be loaded by trimesh/EditKit - export an uncompressed GLB for EditKit.

## Standard 3D workflow

```bash
# 1. inspect model (up-axis, yaw, dimensions, materials)
python tools/editkit/kit.py inspect --model <model.glb> --output runs/<key>/editkit-inspect

# 2. prepare job JSON (copy tools/editkit/ai-editing-job.json into runs/<key>/)
#    template, model, audio (or map), duration, fps 30, size 1080x1920, up, yaw

# 3. proof first (small 360x640, 3 s, 30 fps) - inspect preview.jpg + timeline.json
python tools/editkit_project.py render --job runs/<key>/job.json --key <key> --proof

# 4a. full project pipeline: EditKit 1080x1920 30 fps render -> Open Edit watermark page -> -14 LUFS output
python tools/editkit_project.py render --job runs/<key>/job.json --key <key> --out OUTPUT/<name>.mp4

# 4b. or raw EditKit commands (without the watermark/loudness wrapper)
python tools/editkit/kit.py plan --config runs/<key>/job.json --output runs/<key>/plan
python tools/editkit/kit.py render --config runs/<key>/job.json --fps 30 --size 1080x1920 --output runs/<key>/editkit-out
```

`tools/editkit_project.py render` enforces project defaults, disables `glass_on_drop`, requires `watermark.json`, draws the Bodoni Moda inverted `@handle` watermark via Open Edit (installed Chrome + JPEG capture), and muxes EditKit audio with `openedit mux-audio` to -14 LUFS. If the user declined a watermark (`{"enabled": false}`), the page renders without it. Run `openedit review` afterwards.

## Beats and beat maps

```bash
# beats only from audio (FFmpeg + numpy/scipy, no OpenGL needed)
python tools/editkit/kit.py beats --audio inputs/song.mp3 --fps 30 --duration 15 --output runs/<key>/beats

# convert our beatgrid/list JSON (beats/beat_times array, bpm, drop, duration) to EditKit beats.json
python tools/editkit_project.py beats --input runs/<key>/music/beatgrid.json --output runs/<key>/music/beats.json --fps 30
```

Use `"map": "beats.json"` in the job (and remove `duration`, `drop`, `bpm`, `offset`) when supplying a map. For standard car edits our librosa beat grid stays authoritative; keep cuts beat-locked. `tools/editkit/START.html` also does local browser beat detection (`#analyse`, downloads `beats.json`/`beats.csv`).

## Templates and motion rules

Built-ins: `ai-clean-sweep` (project addition: slow 50-degree hero sweeps, no glass, minimal effects, dissolve), `polar` (calm product), `velocity` (fast chase - check project motion rules), `assembly` (first-shot assembly of multiple part meshes), `noir`, `ink`, `eclipse` (glass break - banned, disable it).

Copy a template into `runs/<key>/templates/` before editing; adjust `palette`, `room`, `shots` (yaw/pitch/zoom), `beats_per_shot`, `effects` (0 disables a field). For car-edit integrated model moments keep the project motion rules: slow controlled 40-60 degree hero sweep, 3/4 view, ~1.3-1.5 s, no fast spins, no zoom into camera, no HUD/scan rings, no glass. Inspect 5-6 consecutive frames of the 3D moment; if it looks pasted or gimmicky, rework/remove it.

## Overlay / composite use

- Full 3D short edit: use the bridge pipeline above (watermark + audio included) or a minimal Open Edit page playing the EditKit `render.mp4` with the watermark.
- Integrated 3D overlay over live-action footage: render the 3D pass separately on a dark/black stage (for `screen`/`lighten` blending in the Open Edit page) or extract a clean pass, composite over the continuing driving clip in the Open Edit page with beat-synced pulses; do not use `openedit render --footage` when the page has the difference-blend watermark.
- Clip mode: `python tools/editkit/kit.py render --clip <clip.mp4> --audio <audio> --template velocity --fps 30 --output runs/<key>/clip-out` applies camera moves and transitions to one continuous clip; it is a quick template edit, not a replacement for the multi-shot Open Edit EDL workflow.

## Licensing and cleanup

- Bundled G63 demo (`tools/editkit/eclipse/car.glb`, Ddiaz Design) is CC BY-NC-SA 4.0 non-commercial; credit in `SOURCES.md`/`assets/models/README.md` and delivery, never on screen.
- Keep `tools/editkit/` intact; outputs under `runs/<key>/` are working files. Keep job JSON, template copy, `preview.jpg`, `timeline.json` and final `render.mp4` for the latest runs; delete temporary proofs/caches.
