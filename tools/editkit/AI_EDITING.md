# EditKit in AI-Editing

EditKit is the project's **3D rendering and template edit toolkit** (`tools/editkit/`, Python + OpenGL). It renders 3D model edits from GLB/GLTF/OBJ/PLY/STL files, can retime/edit a video clip with six built-in looks, detects beats/tempo/drop from audio, and includes a local browser tool for beat detection (`START.html`).

It is used together with Open Edit:

- **EditKit** renders 3D model scenes/passes, template clips and beat maps.
- **Open Edit** stays the main page/EDL renderer for footage edits, compositing EditKit passes, titles/effects and the mandatory inverted watermark (`watermark.json` + `assets/watermark/watermark.css`), plus `mux-audio` loudness normalisation (-14 LUFS) and final QA.

The original kit documentation is in `README.md`, `AI_START.md`, `KIT.json`, `docs/MODELLE.md`, `docs/BEATS.md`, `docs/TEMPLATES.md`, `docs/SOURCES.md` (German).


## Active use in edits (required, user decision 2026-12-27)

- **3D models are encouraged** for this project's **non-commercial fan edits**: use CC0/CC-BY/free/online/downloadable/bundled models without worrying about copyright for this non-commercial fan use; still log source/author/licence in `assets/models/README.md`, `SOURCES.md` and the delivery message (never on screen; never commercial). Example: `assets/models/mclaren-3d-supercar.glb` (Quaternius "Sports Car", CC0, poly.pizza) used in the McLaren edit.
- **EditKit must be actively used in edits** - read its examples and shader/3D explanations and use them, do not ignore/refuse them:
  - `tools/editkit/eclipse/` - archived full 3D/shader project (`main.py`, `studio.py`, `optics.py`, `mesh.py`, `glass.py`, `intro.py`, `trails.py`, `timing.py`, `cameras.py`, `beats.py`, `finish.py`, `vehicle.frag`, `vehicle.vert`, `space.frag`, `optical.frag`, `transitions.frag`, `studio.hdr`, `car.glb`): light-ring stage, tunnel, volumetric fog, reflections, camera logic.
  - `tools/editkit/engine/` (`scene.py`, `edit.py`, `model.py`, `timeline.py`, `audio.py`, `generic.frag`, `generic.vert`), `tools/editkit/templates/`, `tools/editkit/examples/` (6 preview MP4s), `START.html`, docs.
- **Car-edit pattern (workflow reference, `runs/mclaren-3d/`):** render a 7 s 3D/shader clip at 1080x1920 30 fps with a custom template on light-ring/tunnel/fog stages (`runs/mclaren-3d/templates/mclaren-3d.json`, `runs/mclaren-3d/job.json`, model `assets/models/mclaren-3d-supercar.glb`; effects include strong shake/punch/glow/lines, no glass), copy `render.mp4` to the edit run as `footage-src/...-9x16.mp4`, add it as an EDL source and cut slices on beats (pre-drop 3D hero, 3D drop beats, final 3D hero) or composite in Open Edit. **Quality gate:** the low-poly orange supercar clip rendered this way was removed from the final McLaren edit (user feedback 2026-12-27: looked too blocky / "aus 12 Pixeln bestehendes 3D Model") and replaced with real footage - only keep 3D clips when the model looks premium; no on-screen text, only the Open Edit watermark.
- **Default no on-screen text (TikTok style):** do not add title cards, model-name wordmarks or end-card text unless the user explicitly asks; only the saved watermark stays on screen.
- **Strong shakes:** cut-entry shake (~12-18 px), continuous handheld micro-shake, beat-kick shake on every drop beat, strong impact shake on gas launch/final hit; templates use `effects.shake`/`punch`/`roll`.

## Requirements and setup

- Python 3.12+ (tested here with Python 3.13 on Windows).
- FFmpeg and ffprobe on PATH (the Open Edit install under `%APPDATA%\veed-openedit\ffmpeg\bin` works).
- Python packages: `python -m pip install -r tools/editkit/requirements.txt`
  (numpy, scipy, opencv-python-headless, Pillow, trimesh, moderngl, glcontext).
- 3D rendering needs an OpenGL 3.3 context. Check with:

```bash
python tools/editkit/kit.py doctor
```

Tested output on this machine (Windows, AMD Radeon integrated graphics):

```text
Python 3.13.14
ffmpeg ... ffprobe ...
numpy ... scipy ... cv2 ... trimesh ... moderngl ... PIL ...
OpenGL AMD Radeon(TM) Graphics
```

If OpenGL is unavailable: beat analysis and clip mode still work; 3D rendering does not. Tell the user and offer the text-only fallback (`job.json` + command from `AI_START.md`) instead of claiming a render.

## Project defaults (AI-Editing overrides EditKit defaults)

| Setting | EditKit default | AI-Editing default |
| --- | --- | --- |
| Frame rate | 60 fps | **30 fps** (60 only if the user explicitly asks) |
| Size | 1080x1920 | 1080x1920 |
| Output folder | `out/` next to the kit | `runs/<key>/editkit-out/` or similar inside the run (git-ignored) |
| Watermark | none added by EditKit | mandatory from `watermark.json` (`@handle`, inverted transparent, bottom center) added via Open Edit |
| Glass break | `eclipse` template has `glass_on_drop: true` | **banned** by project rules - copy the template and set `"glass_on_drop": false`, or use a template without it |

Always pass `--fps 30` (or `"fps": 30` in the job JSON) unless the user explicitly wants 60 fps. EditKit's Windows/Linux docs use `python kit.py ...` from inside the kit folder; from the project root use `python tools/editkit/kit.py ...`.

## Project bridge: `tools/editkit_project.py`

The bridge script adds the project rules on top of `kit.py`:

```bash
# environment + template checks (auto-adds Open Edit's FFmpeg to PATH; flags glass_on_drop)
python tools/editkit_project.py doctor
python tools/editkit_project.py templates

# convert our beatgrid / beat list JSON into an EditKit beat map (for "map": "beats.json")
python tools/editkit_project.py beats --input runs/<key>/music/beatgrid.json --output runs/<key>/music/beats.json --fps 30

# proof first (360x640, 3 s, 30 fps) -> runs/<key>/proof
python tools/editkit_project.py render --job runs/<key>/job.json --key <key> --proof

# full pipeline: EditKit render (30 fps, 1080x1920, glass auto-disabled) -> Open Edit watermark page -> -14 LUFS OUTPUT
python tools/editkit_project.py render --job runs/<key>/job.json --key <key> --out OUTPUT/<name>.mp4
```

What `editkit_project.py render` does:

1. Needs `watermark.json` (saved watermark); if `{"enabled": true, "handle": "..."}` it draws `@handle` with `assets/watermark/watermark.css` in a minimal Open Edit page playing the EditKit render as an in-page `<video>` (no `--footage`, so `mix-blend-mode: difference` works); if `{"enabled": false}` the page has no watermark.
2. Forces the project defaults `--fps 30 --size 1080x1920` (override only with `--fps 60` when the user explicitly asks).
3. Copies any template with `glass_on_drop: true` (eclipse) into `runs/<key>/templates/` with glass disabled, because glass break is banned in this project.
4. Runs `kit.py render --config <job> ...` into `runs/<key>/editkit-out`, then renders the watermark page with installed Chrome + JPEG capture (retries once with `--workers 4` if a render stalls), then `openedit mux-audio` normalises the EditKit audio to -14 LUFS into `OUTPUT/`.
5. Prints the final path, the EditKit render path and the watermark handle. Run `openedit review <out>` afterwards.

The bundled skill `.agents/skills/editkit/SKILL.md` (copy in `.claude/skills/editkit/SKILL.md`) describes this workflow to the agent.

Note: EditKit/trimesh loads uncompressed GLB/GLTF/OBJ/PLY/STL. The existing web-compressed BMW M5 model in `assets/models/bmw-m5-f90-2018.glb` uses meshopt compression and cannot be loaded by trimesh - export an uncompressed GLB for EditKit.

## Raw EditKit commands

```bash
# environment check and template list
python tools/editkit/kit.py doctor
python tools/editkit/kit.py templates

# inspect a model (mesh count, triangles, dimensions, materials)
python tools/editkit/kit.py inspect --model assets/models/your-car.glb --output runs/<key>/editkit-inspect

# beat map only (no video)
python tools/editkit/kit.py beats --audio inputs/song.mp3 --fps 30 --duration 15 --output runs/<key>/beats

# plan (timeline JSON, no render)
python tools/editkit/kit.py plan --config runs/<key>/job.json --output runs/<key>/plan

# proof first: small and short
python tools/editkit/kit.py render --config runs/<key>/job.json --size 360x640 --duration 3 --fps 30 --output runs/<key>/proof

# final 3D edit: 9:16, 30 fps
python tools/editkit/kit.py render --config runs/<key>/job.json --output runs/<key>/editkit-out
```

CLI options override values from the job JSON. Paths inside a job JSON are relative to that JSON file. Use only one visual source per render (`model` or `clip`).

Starter job: `tools/editkit/ai-editing-job.json` (fps 30, 1080x1920, `polar` template). Copy it into `runs/<key>/` and point `model`, `audio` and `output` at your files.

## 3D model pipeline (car edits / 3D model moments)

1. **Source a licensed model** (CC0 / CC BY / own model; log author, URL, licence in `assets/models/README.md` and the run's `SOURCES.md`). Save the GLB under `assets/models/` or copy it into the run.
2. **Inspect it:** `kit.py inspect --model ...`; check up-axis/yaw. Fix orientation in the job with `"up": "Y|Z|X"` / `"yaw": <deg>`.
3. **Pick a template:**
   - `ai-clean-sweep` - added for this project: slow 50-degree hero sweeps, no glass break, no flash/lines/split/ink, low shake/roll, dissolve transition. Best for car-edit model inserts where the project motion rules apply (slow controlled 40-60 degree sweep, 3/4 view, no camera rush).
   - `polar` - cool product shot, restrained glow.
   - `velocity` - fast chase style; check against project rules (no camera rush for integrated model moments).
   - `assembly` - first shot assembles separate part meshes (model needs multiple meshes); good for exploded/assembly moments.
   - `noir` - black and white, slow arcs.
   - `ink` - high-contrast red raster graphic.
   - `eclipse` - red/ice-blue light ring; **contains `glass_on_drop: true`** (banned in this project) - copy to `runs/<key>/templates/` and set it to `false` before use.
   Copy the template into the run, adjust `palette`, `room`, `shots` (yaw/pitch/zoom), `beats_per_shot` and `effects` (set fields to 0 to disable). Keep the project effect budget and motion rules.
4. **Beat map/audio:** use `--audio` (EditKit analyzes the excerpt) or supply our existing beat grid with `--map runs/<key>/music/beats.json` (no `bpm`, `offset`, `drop`, `duration` in the job when `map` is used). For the standard car-edit track our detected librosa grid in `runs/<key>/music/beatgrid.json` remains authoritative; keep cuts beat-locked.
5. **Proof first:** render `--size 360x640 --duration 3 --fps 30` and inspect `preview.jpg`, `timeline.json`, `probe.json`. Only then render the final 1080x1920 30 fps version.
6. **Finish with Open Edit:** EditKit renders no watermark or on-screen text.
   - For a full 3D edit: use the EditKit `render.mp4` as the video in a minimal stateless Open Edit page (`<video src="editkit-out/render.mp4">`), add the inverted watermark from `watermark.json` (`assets/watermark/watermark.css`), optionally the 3D model name/end card, render at 30 fps with installed Chrome + JPEG capture, then `openedit mux-audio` (or keep EditKit AAC and normalise with Open Edit) to -14 LUFS.
   - For an integrated model overlay over live-action footage: render the 3D pass separately (dark/black stage, or a clean background suitable for `mix-blend-mode: screen`/`lighten` in the Open Edit page), composite it over the continuing driving clip in the Open Edit page with beat-synced pulses, and keep the model sweep slow and controlled as specified in `AGENTS.md`. Do not use `openedit render --footage` for pages with the difference-blend watermark.
7. **QA:** probe the final MP4 (1080x1920, 30 fps), review dense frames, check the watermark on dark and bright shots, no credits on screen, no glass/wireframe/HUD/camera-rush, audio continuous and normalised, and log credits.

## Clip mode and browser beat tool

- Clip mode (`--clip inputs/clip.mp4 --audio ... --template velocity --fps 30`) applies camera moves, zooms, transitions and beat accents to one continuous clip; it is a quick template edit, not a replacement for the Open Edit multi-shot EDL workflow. Use it for tests or extra passes.
- `START.html` works offline in a browser for previews and local beat detection (`START.html#analyse`, downloads `beats.json` / `beats.csv`). Use `--map beats.json` to import them.

## Bundled demo assets and licences

- `tools/editkit/eclipse/car.glb` is the G63 demo model by Ddiaz Design, licensed **CC BY-NC-SA 4.0 (non-commercial)**; its visual edit is also restricted to non-commercial use. It is only a demo/starter asset: do not use it in commercial edits, and replace it with your own or licensed model for other subjects. Credits go in `SOURCES.md`, `assets/models/README.md` and the delivery message, never on screen.
- The six example previews in `tools/editkit/examples/` are part of the kit's documentation.
- EditKit runs fully locally; no API keys or online services are required at render time.

## Cleanup

- `runs/editkit-*` / `runs/<key>/editkit-*` outputs are working files: keep the job JSON, template copy, final `render.mp4` when it is part of the latest run, `preview.jpg`, `beats.json`, `timeline.json`; delete temporary proofs/caches when done.
- Never commit renders there; `tools/editkit/out/`, `tools/editkit/.venv/` and `__pycache__` are git-ignored.
