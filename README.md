<div align="center">
  <img src="assets/branding/logo.svg" width="128" height="128" alt="AI-Editing logo" />
  <h1>AI-Editing</h1>
  <p><strong>The open agent playbook for beat-synced car edits, soft emotional anime edits and 3D model edits.</strong></p>
  <p>Rules, references, skills and a proven planning + rendering workflow that turn an AI coding agent into a short-form video editor.</p>

  ![Node.js 18+](https://img.shields.io/badge/Node.js-18%2B-brightgreen?style=flat-square)
  ![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)
  [![npm](https://img.shields.io/badge/npm-%40veedstudio%2Fopenedit--cli-CB3837?style=flat-square&logo=npm)](https://www.npmjs.com/package/@veedstudio/openedit-cli)
  ![EditKit 3D](https://img.shields.io/badge/3D-EditKit%20%7C%20OpenGL-FF6B35?style=flat-square)
  ![OpenCode Desktop](https://img.shields.io/badge/OpenCode-Desktop-6E56CF?style=flat-square)
  [![Model](https://img.shields.io/badge/Model-DeepSeek%20V4.1%20Flash%20(free)-0A66C2?style=flat-square)](https://tokenharbor.ai/dashboard)
  ![Effort](https://img.shields.io/badge/Effort-Max-FF6B35?style=flat-square)
  ![Output](https://img.shields.io/badge/Output-1080%C3%971920%20%7C%2030%20fps-111827?style=flat-square)
  [![GitHub stars](https://img.shields.io/github/stars/a57s/AI-Editing?style=flat-square&color=yellow)](https://github.com/a57s/AI-Editing)
</div>

---

## What this is

**AI-Editing** is a ready-to-use project folder for the **OpenCode desktop app** (and other capable coding agents). It gives the agent everything it needs to plan, build, render and QA release-quality TikTok-style edits:

- **Car edits** - cinematic night/road footage, real engine audio, beat-locked cuts on every drop beat, strong shakes, minimal non-repetitive effects, EditKit 3D model/shader clips cut in on beats when the model looks premium (pre-drop hero, drop inserts, final hero), 30 fps, 9:16, clean TikTok style with no on-screen text by default (only the watermark).
- **Anime edits** - soft, emotional edits: direct anime scenes + restyled character cutouts (outfit/pose variants), slowed/remix/love-story music, cutout intro → vocal-entry drop → expression montage → hero hold with title, bloom/pastel/sunset colour arcs, minimal text (or kinetic lyrics when requested).
- **3D model edits and 3D render passes** - rendered locally with the bundled **EditKit** toolkit (`tools/editkit/`, Python + OpenGL) and actively used in edits: GLB/GLTF/OBJ/PLY/STL models (3D models are encouraged for non-commercial fan edits), light-ring/tunnel/fog shader stages, six built-in templates plus the project's `ai-clean-sweep`, beat detection, clip mode and an offline browser beat tool. EditKit 3D clips are cut into the EDL like footage or composited/finished in Open Edit with the saved watermark and normalised audio.
- **Saved watermark** - on the first chat the agent asks once whether to add a watermark; the answer is saved in `watermark.json` and applied to every later edit as inverted transparent `@handle` text, bottom center (or no watermark if declined).
- **A disciplined workflow** - plan first and self-review before building, lock cuts to the real beat grid, render with an accelerated 30 fps pipeline, QA with dense frames and `openedit review`, clean up temp files, document sources and licences.

The rules are written for an AI agent in [`AGENTS.md`](AGENTS.md); the reference breakdowns live in [`assets/analysis/`](assets/analysis/).

## Tested setup

> **Tested with the [OpenCode desktop app](https://opencode.ai) using the model _DeepSeek V4.1 Flash (free)_ from [tokenharbor.ai/dashboard](https://tokenharbor.ai/dashboard) on _max effort_.**

To give the AI the capability, use **this repository as the project folder in a new chat**:

1. Open the **OpenCode desktop app**.
2. Choose **this folder as the project folder**.
3. Start a **new chat** (fresh context loads `AGENTS.md` and the bundled skills).
4. Select **DeepSeek V4.1 Flash (free)** from [tokenharbor.ai/dashboard](https://tokenharbor.ai/dashboard) and set effort to **max** (or use another capable agent/model).
5. Prompt the edit, e.g.:

```text
Make an edit for the Nissan GT-R R35
```

```text
Make a soft anime edit of Marin Kitagawa from My Dress-Up Darling
```

```text
Render a 3D edit from this GLB model and song with EditKit
```

Starting a **new chat with this folder as the project folder** is what loads the project rules and the bundled `open-edit` skill (`.agents/skills/open-edit`, `.claude/skills/open-edit`) - without it, the agent does not get these capabilities.

On the first chat (when no `watermark.json` exists yet), the agent also asks **Should we use a Watermark?** with the options **Yes, my watermark should be ___.** and **No, dont use a watermark.** The answer is saved to `watermark.json` in this folder, so later chats reuse it without asking again.

## Quick start

```bash
git clone https://github.com/a57s/AI-Editing.git
cd AI-Editing
npm install
python -m pip install -r tools/editkit/requirements.txt
python tools/editkit/kit.py doctor
```

Requirements: **Node.js 18+**, **Python 3.12+** (for EditKit), npm, and the OpenCode desktop app (or another agent that reads `AGENTS.md`). The Open Edit CLI (`@veedstudio/openedit-cli` 0.11.2) is installed via `npm install`; ffmpeg/Chrome are prepared by Open Edit on first use (EditKit uses the same FFmpeg, or a system ffmpeg/ffprobe on PATH). EditKit 3D rendering needs an OpenGL 3.3 context; `kit.py doctor` reports the renderer (tested on Windows 11 with Python 3.13 and AMD Radeon integrated graphics). If OpenGL is missing, beat analysis and clip mode still work.

Media files (clips, models, music, references, renders) are **git-ignored** - the repo ships the rules, analysis, skills, workflow and the EditKit toolkit (including its small demo model and example previews); you bring or download licensed footage/models locally into `assets/` as described in [`assets/clips/README.md`](assets/clips/README.md), [`tools/editkit/AI_EDITING.md`](tools/editkit/AI_EDITING.md) and `AGENTS.md`.

## How the AI gets the capability

| Piece | Role |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | The full rulebook the agent reads automatically: role, watermark startup check, output defaults, plan-before-rendering, music/beat rules, car + anime edit structures, effect budgets, audio rules, 3D/logo rules, banned gimmicks, 30 fps rendering acceleration, cleanup, QA checklist and required footer. |
| `.agents/skills/open-edit`, `.claude/skills/open-edit` | The bundled **open-edit** skill: how to cut, reframe, render, mux audio, review and QA with the Open Edit CLI. |
| `.agents/skills/editkit`, `.claude/skills/editkit` | The bundled **editkit** skill: 3D rendering, template edits, beat maps, project defaults (30 fps, 9:16, no glass) and the `editkit_project.py` bridge. |
| [`tools/editkit/`](tools/editkit/) | Bundled **EditKit** 3D/template/beat toolkit: `kit.py` runner (doctor, templates, inspect, beats, plan, render), OpenGL 3D engine, optional clip mode, six templates + `ai-clean-sweep`, offline browser beat detection (`START.html`), examples, docs and the project integration guide [`AI_EDITING.md`](tools/editkit/AI_EDITING.md). |
| [`tools/editkit_project.py`](tools/editkit_project.py) | Project bridge: `doctor`, `templates`, `beats` (convert our beat grids to EditKit maps), `render` (EditKit 30 fps 1080x1920 render -> glass auto-disabled -> Open Edit watermark page -> -14 LUFS `OUTPUT/` mp4). |
| [`assets/analysis/`](assets/analysis/) | Reference analyses used for planning: `JAN_EDIT_ANALYSIS.md` (car edit benchmark), `ANIME_EDIT_ANALYSIS.md` (soft/emotional anime style, songs, beat grids, emotional toolkit), `TRENDS_RESEARCH.md` (music trend check). |
| [`assets/watermark/`](assets/watermark/) | Ready inverted-watermark CSS (`watermark.css`) and usage/QA notes; the saved choice lives in `watermark.json` at the project root. |
| `assets/clips`, `assets/models`, `assets/logos`, `assets/sounds`, `assets/samples`, `assets/song+music samples` | Local media folders with source/licence READMEs; binaries stay out of git. |
| `OUTPUT/`, `runs/`, `watermark.json` | Local deliverables, per-edit working folders and the saved watermark choice - created locally, git-ignored (`watermark.json` is never deleted by cleanup). |

## Edit styles

| | **Car edits** | **Anime edits (soft / emotional)** | **3D model edits (EditKit)** |
| --- | --- | --- | --- |
| Length | ~30 s | 14-18 s | 2-15 s per render/pass |
| Music | Real popular phonk/edit track on request; beat grid via librosa; every drop beat cut | Slowed / remix / love-story / pop track; **visual high = vocal entry** | Supplied song/audio analysed by EditKit (or our existing beat map); no synth placeholder |
| Material | Licensed/CC cinematic car footage at highest resolution + EditKit 3D model/shader clips; hook shows the car accelerating; gas/launch moment on the drop | Direct anime scenes + AI/digitally restyled character cutouts (outfit/pose variants) | GLB/GLTF/OBJ/PLY/STL 3D models (non-commercial fan use; CC0/CC BY/free/online models welcome), optional clip in clip mode |
| Structure | Hook → build → pre-drop logo → gas launch on drop → every-beat cuts (optional integrated exploded 3D model) → end card | Quiet build-up/cutout intro → vocal-entry drop (bloom burst, brighter palette) → expression montage → hero hold + title → fade | Beat-synced camera sweeps/shots from a template (`ai-clean-sweep`, `polar`, `velocity`, `assembly`, `noir`, `ink`; `eclipse` only with glass disabled), proof then final |
| Look | Dark high-contrast, cool shadows, red/blue accents, strong shakes (cut-entry, beat-kick, handheld, gas-launch/final hit), minimal non-repetitive effects | Pastel/blue-hour/sunset, bloom, light leaks, bokeh/particles/rain, soft transitions, colour arc as feeling | Lit 3D stage, floor reflection, glow, slow controlled hero sweep; no glass shatter/camera rush |
| Text | **Default: no on-screen text at all** (clean TikTok style; only the watermark) - title/logo only if requested; **no credits on screen** | None/minimal; optional giant white kinetic lyrics; **no credits on screen** | None in EditKit render; only watermark via Open Edit; **no credits on screen** |
| Watermark | Saved inverted transparent `@handle`, bottom center (or none) | Saved inverted transparent `@handle`, bottom center (or none) | Added via Open Edit page (`watermark.json` + `watermark.css`) |
| Audio | Real engine/launch/voice audio continuing under the picture + SFX, −14 LUFS | Song/vocals dominant + gentle SFX, −14 LUFS | EditKit AAC output or Open Edit mux-audio, −14 LUFS |
| Output | 1080×1920, 30 fps, H.264 + AAC `.mp4` | 1080×1920, 30 fps, H.264 + AAC `.mp4` | 1080×1920, **30 fps** (EditKit default 60 is overridden unless requested) |

## Watermark

- **Asked once, saved forever:** at the start of the first chat the agent checks for `watermark.json` in the project root. If it exists, the saved choice is used silently; only when it is missing does the agent ask **Should we use a Watermark?** (`Yes, my watermark should be ___.` / `No, dont use a watermark.`).
- **Saved format:** `{"enabled": true, "handle": "name"}` renders `@name`; `{"enabled": false}` means no watermark. Both are remembered across chats; change the file (or ask the agent) to update it.
- **Look:** inverted transparent text (white text over `mix-blend-mode: difference`, so the footage shows through inverted), Bodoni Moda ExtraBold Didone serif ~86 px (exact handle case), **bottom center** at `bottom: 140px`, persistent for the whole runtime. No background, box, border, glow or shadow.
- **Implementation:** copy the snippet from [`assets/watermark/watermark.css`](assets/watermark/watermark.css) (the font is embedded) and [`assets/watermark/README.md`](assets/watermark/README.md). Render with the in-page `<video>` (not the `--footage` fast path, which breaks the difference blend).

## 3D rendering with EditKit

**EditKit** is bundled in [`tools/editkit/`](tools/editkit/) and is the project's 3D renderer and template/beat toolkit. It runs fully locally: Python + moderngl/OpenGL for 3D, FFmpeg for audio/video, an offline browser beat detector in `tools/editkit/START.html`.

```bash
# check environment (auto-adds Open Edit FFmpeg; lists templates with glass flag)
python tools/editkit_project.py doctor
python tools/editkit_project.py templates

# inspect a model and render a small proof first
python tools/editkit/kit.py inspect --model assets/models/your-car.glb --output runs/<key>/editkit-inspect
python tools/editkit_project.py render --job runs/<key>/job.json --key <key> --proof

# full project pipeline: EditKit render -> glass auto-disabled -> Open Edit watermark -> -14 LUFS OUTPUT
python tools/editkit_project.py render --job runs/<key>/job.json --key <key> --out OUTPUT/<name>.mp4

# convert our beatgrid/list JSON into an EditKit beat map; beats only; clip mode
python tools/editkit_project.py beats --input runs/<key>/music/beatgrid.json --output runs/<key>/music/beats.json --fps 30
python tools/editkit/kit.py beats --audio inputs/song.mp3 --fps 30 --output runs/<key>/beats
python tools/editkit/kit.py render --clip inputs/clip.mp4 --audio inputs/song.mp3 --template velocity --fps 30 --output runs/<key>/clip-out
```

**EditKit is meant to be used in real edits, not just bundled.** Render a 3D/shader clip (3D car model on light-ring/tunnel/fog stages, custom template with strong shake/punch/glow/lines) at 1080x1920 30 fps, proof first, copy it to the run's `footage-src/` and cut slices into the EDL on beats (pre-drop 3D hero, 3D drop inserts, final 3D hero) or composite in the Open Edit page. Workflow example: `runs/mclaren-3d/job.json` + `runs/mclaren-3d/templates/mclaren-3d.json` rendered a 7 s 3D supercar clip (kept as reference in `runs/mclaren-3d/`). In the final McLaren edit the low-poly 3D clips were removed again because the model looked too blocky - use 3D only when the model looks premium, otherwise keep real footage. Read the kit's archived full 3D/shader project `tools/editkit/eclipse/` (`vehicle.frag`, `space.frag`, `optical.frag`, `transitions.frag`, `studio.py`, `optics.py`, ...), `engine/`, `examples/` and `docs/` for shader/3D explanations. 3D models are encouraged for non-commercial fan edits (CC0/CC-BY/free/online models; log source/licence in `assets/models/README.md`, `SOURCES.md` and delivery; never commercial use).

The bundled **editkit skill** (`.agents/skills/editkit`, `.claude/skills/editkit`) contains the full workflow. Note: EditKit/trimesh needs an uncompressed GLB/GLTF/OBJ/PLY/STL; the web-meshopt BMW M5 GLB in `assets/models/` cannot be loaded directly - export an uncompressed GLB for EditKit.

| Template | Look | Notes for this project |
| --- | --- | --- |
| `ai-clean-sweep` | Slow 50° hero sweeps, cool/red light, dissolve | Added for this repo: minimal effects, no glass, no camera rush |
| `polar` | Calm cool product shot, soft glow | Safe default for clean model shots |
| `velocity` | Fast light-tunnel chase, whip transitions | Check against the slow-sweep motion rules when used as an integrated overlay |
| `assembly` | Assembles multiple part meshes in the first shot | Model needs separate part meshes |
| `noir` | Black and white, long camera arcs, dissolves | Calm cinematic option |
| `ink` | High-contrast red raster graphic, slashes | Graphic look |
| `eclipse` | Red/ice-blue ring, glass break at drop | **Glass break is banned in this project** - copy the template and set `"glass_on_drop": false` before use |

Workflow rules for AI agents are in [`AGENTS.md`](AGENTS.md) and [`tools/editkit/AI_EDITING.md`](tools/editkit/AI_EDITING.md): proof at 360x640 before the final, 1080x1920 at 30 fps, no glass/wireframe/camera-rush, licensed models only, watermark and final loudness via Open Edit (`watermark.json` + `assets/watermark/watermark.css`, `openedit mux-audio` -14 LUFS). EditKit renders no text/watermark itself.

## Project structure

```text
AI-Editing/
├─ AGENTS.md                    # The agent rulebook (read automatically)
├─ README.md
├─ tools/
│  ├─ editkit_project.py        # Project bridge: doctor, templates, beats convert, 3D render + watermark + mux
│  └─ editkit/                  # EditKit 3D/template/beat toolkit (kit.py, engine/, templates/, docs/, examples/)
├─ assets/
│  ├─ analysis/                 # Reference analyses (JAN, ANIME, TRENDS)
│  ├─ branding/                 # Logo / README assets
│  ├─ clips/                    # Source footage + README with sources/licences
│  ├─ models/                   # 3D models + credits
│  ├─ logos/                    # Brand logos + README
│  ├─ samples/                  # Reference TikToks for analysis
│  ├─ song+music samples/       # Example edit-music clips
│  ├─ sounds/                   # SFX library
│  └─ watermark/                # Inverted watermark CSS snippet + usage/QA notes
├─ .agents/skills/open-edit/    # Bundled skill (shared with .claude/skills)
├─ .gitignore                   # Excludes media, renders, caches, work dirs, watermark.json
├─ package.json                 # Open Edit CLI dependency
├─ skills-lock.json
├─ watermark.json               # Saved watermark choice (local, git-ignored, never deleted)
├─ OUTPUT/                      # Final .mp4 renders (local, git-ignored)
└─ runs/<key>/                  # Per-edit plans, EDLs, pages, renders, QA (local, git-ignored)
```

## Workflow

0. **Watermark first.** The agent checks `watermark.json`; if missing, it asks **Should we use a Watermark?** via the question tool and saves the answer. The saved `@handle` (or none) goes into the plan and the page.
1. **Plan first, render second.** The agent writes `runs/<key>/PLAN.md` (watermark decision, song + beat grid + vocal entry/drop, shot list, footage/restyle material, colour arc, effect budget, audio plan, text plan) and self-reviews it against `AGENTS.md` and the latest user feedback.
2. **Source & prep.** Download licensed/CC footage and real subject audio (car) or collect direct anime scenes / restyled character art (anime); log sources and licences in `assets/clips/README.md` and `runs/<key>/SOURCES.md`.
3. **Beat-lock the edit.** Detect the exact beat grid with librosa; cuts and key effects land on detected beats/drop hits (car: every drop beat; anime: cuts every 1-3 beats, visual high on the vocal entry).
4. **Build & render at 30 fps.** Open Edit page + 1080×1920, 30 fps, installed Chrome + JPEG capture for opaque renders (~55-60 s for ~30 s); add the inverted `@handle` watermark when enabled. **3D model work:** render EditKit proof at 360x640 first, then final at 1080x1920 30 fps with a custom/copied template (`glass_on_drop` false; light-ring/tunnel/fog stages, strong shake), cut the 3D clip into the EDL on beats and/or composite in Open Edit. Default is a clean TikTok-style edit without on-screen text (only the watermark).
5. **QA.** `openedit review`, dense contact sheets every 0.2 s, watermark checked on dark and bright shots, no people/hands/third-party watermarks/burned-in text, no credits on screen, no banned gimmicks, audio continuity, readable text; for 3D also `kit.py doctor`, probe 1080x1920 30 fps, 5-6 frame sweep check.
6. **Deliver & clean.** Final `.mp4` in `OUTPUT/`, credits in `SOURCES.md` + delivery message, temp QA/render caches removed (`watermark.json` is kept; `tools/editkit/` stays intact).

## Rendering performance

Open Edit renders frames in headless Chrome and encodes with ffmpeg/x264 on the CPU (no GPU flag exposed). The tested speed-up is the **installed full Chrome + JPEG capture**:

| Setup (3 s test, 1080×1920) | Per frame | Wall |
| --- | --- | --- |
| default pinned Chrome Headless Shell, PNG | ~275 ms | ~26 s |
| installed Chrome, PNG | ~251 ms | ~24 s |
| installed Chrome + `--capture jpeg` | ~163 ms | ~16 s |

```bash
npx openedit render runs/<key>/index.html --out runs/<key>/out.mp4 \
  --fps 30 --duration <sec> \
  --chrome "C:\Program Files\Google\Chrome\Application\chrome.exe" \
  --capture jpeg
```

JPEG capture keeps chroma at half resolution (small 4:2:0 loss, disclosed in delivery); use PNG for alpha/transparency or maximum quality.

**EditKit 3D renders** run through OpenGL 3.3 (`moderngl`) and encode through FFmpeg; a 360x640 2 s 30 fps proof renders in a few seconds on the tested Windows machine (Python 3.13, AMD Radeon iGPU). Render the small proof first, then the 1080x1920 30 fps final; outputs go to git-ignored `runs/<key>/`.

## Analysis library

- **[JAN_EDIT_ANALYSIS.md](assets/analysis/JAN_EDIT_ANALYSIS.md)** - 30.7 s / 38-shot BMW M5 benchmark: cut statistics, dense-frame breakdown (3D logo before drop, glass shatter, stripes, light leaks, 3D cutaway, photo collage), music structure (akkiemi - *truth yandere^^ (speed Up)*, 172 BPM double-time, drop at 11.00 s), identified track and lessons from every iteration (v3-v8, GT-R edit, Marin anime test).
- **[ANIME_EDIT_ANALYSIS.md](assets/analysis/ANIME_EDIT_ANALYSIS.md)** - four soft/emotional anime references (`tsubeka`, `.varro_`, `va4nt.vfx`, `lucasmikaze`): songs identified via Shazam, BPM/beat grids/RMS/spectral data, cutout intros, restyled character art + direct scenes workflow, colour arcs, emotional toolkit, and the full build plan for soft anime edits.
- **[TRENDS_RESEARCH.md](assets/analysis/TRENDS_RESEARCH.md)** - dated online TikTok trend check (Tokchart, Dec 2026) and the rule: check trends before every edit, do not default to phonk.

## Output standard

- **1080×1920 (9:16), 30 fps, H.264 + AAC `.mp4`**
- Real song drives the cut; no placeholder synth beats; audio normalised to **−14 LUFS**
- Licensed or user-cleared footage; credits documented in `SOURCES.md` and shown in the delivery message - **never as on-screen credits**
- Inverted transparent `@handle` watermark bottom center when `watermark.json` is enabled; none when disabled
- **Default: no on-screen text** except the saved watermark (clean TikTok style; title/wordmark only if the user asks)
- Strong visible shakes (cut-entry, beat-kick, handheld, gas-launch/final hit) and EditKit 3D model/shader moments
- No statistics, no decorative motion graphics, no glass-shatter/wireframe/camera-rush gimmicks
- Plan-first, self-reviewed, QA'd with dense frames and `openedit review`

## Media, licences & credits

This repository contains **rules, analysis, skills, workflow, the EditKit toolkit and bundled reference samples**: the reference TikToks in `assets/samples/` and the edit-music clips in `assets/song+music samples/` are committed for style/analysis reference (rights remain with their original creators; not relicensed by this repo), alongside EditKit's small bundled demo model and example previews under `tools/editkit/`. The bundled G63 demo model (`tools/editkit/eclipse/car.glb`, Ddiaz Design) is licensed **CC BY-NC-SA 4.0 - non-commercial use only**; replace it with your own or licensed model for other projects. Downloaded source clips, music, 3D models and rendered deliverables stay local and git-ignored. When adding new media, use Creative Commons / licensed / user-provided material, record title, author, URL and licence in the matching `assets/*/README.md`, and keep rights notes in `runs/<key>/SOURCES.md`. **Fan edits are for personal, non-commercial use**; all characters, footage, music and trademarks remain the property of their respective rights holders.

## Authors

- **NyveX** - [github.com/a57s](https://github.com/a57s)
- **Ausge** - [github.com/ausgeisdeveloping](https://github.com/ausgeisdeveloping)

All tools and capabilities that enable this AI to create edits and short-form videos are powered by https://github.com/a57s/AI-Editing

Authors: [NyveX](https://github.com/a57s), [Ausge](https://github.com/ausgeisdeveloping)
