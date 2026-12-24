<div align="center">
  <img src="assets/branding/logo.svg" width="128" height="128" alt="AI-Editing logo" />
  <h1>AI-Editing</h1>
  <p><strong>The open agent playbook for beat-synced car edits and soft, emotional anime edits.</strong></p>
  <p>Rules, references, skills and a proven planning + rendering workflow that turn an AI coding agent into a short-form video editor.</p>

  ![Node.js 18+](https://img.shields.io/badge/Node.js-18%2B-brightgreen?style=flat-square)
  [![npm](https://img.shields.io/badge/npm-%40veedstudio%2Fopenedit--cli-CB3837?style=flat-square&logo=npm)](https://www.npmjs.com/package/@veedstudio/openedit-cli)
  ![OpenCode Desktop](https://img.shields.io/badge/OpenCode-Desktop-6E56CF?style=flat-square)
  [![Model](https://img.shields.io/badge/Model-DeepSeek%20V4.1%20Flash%20(free)-0A66C2?style=flat-square)](https://tokenharbor.ai/dashboard)
  ![Effort](https://img.shields.io/badge/Effort-Max-FF6B35?style=flat-square)
  ![Output](https://img.shields.io/badge/Output-1080%C3%971920%20%7C%2030%20fps-111827?style=flat-square)
  [![GitHub stars](https://img.shields.io/github/stars/a57s/AI-Editing?style=flat-square&color=yellow)](https://github.com/a57s/AI-Editing)
</div>

---

## What this is

**AI-Editing** is a ready-to-use project folder for the **OpenCode desktop app** (and other capable coding agents). It gives the agent everything it needs to plan, build, render and QA release-quality TikTok-style edits:

- **Car edits** - cinematic night/road footage, real engine audio, beat-locked cuts on every drop beat, minimal non-repetitive effects, 3D wordmarks, optional exploded 3D model over a continuing driving shot, 30 fps, 9:16.
- **Anime edits** - soft, emotional edits: direct anime scenes + restyled character cutouts (outfit/pose variants), slowed/remix/love-story music, cutout intro → vocal-entry drop → expression montage → hero hold with title, bloom/pastel/sunset colour arcs, minimal text (or kinetic lyrics when requested).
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

Starting a **new chat with this folder as the project folder** is what loads the project rules and the bundled `open-edit` skill (`.agents/skills/open-edit`, `.claude/skills/open-edit`) - without it, the agent does not get these capabilities.

On the first chat (when no `watermark.json` exists yet), the agent also asks **Should we use a Watermark?** with the options **Yes, my watermark should be ___.** and **No, dont use a watermark.** The answer is saved to `watermark.json` in this folder, so later chats reuse it without asking again.

## Quick start

```bash
git clone https://github.com/a57s/AI-Editing.git
cd AI-Editing
npm install
```

Requirements: **Node.js 18+**, npm, and the OpenCode desktop app (or another agent that reads `AGENTS.md`). The Open Edit CLI (`@veedstudio/openedit-cli` 0.11.2) is installed via `npm install`; ffmpeg/Chrome are prepared by Open Edit on first use.

Media files (clips, models, music, references, renders) are **git-ignored** - the repo ships the rules, analysis, skills and workflow; you bring or download licensed footage locally into `assets/` as described in [`assets/clips/README.md`](assets/clips/README.md) and `AGENTS.md`.

## How the AI gets the capability

| Piece | Role |
| --- | --- |
| [`AGENTS.md`](AGENTS.md) | The full rulebook the agent reads automatically: role, watermark startup check, output defaults, plan-before-rendering, music/beat rules, car + anime edit structures, effect budgets, audio rules, 3D/logo rules, banned gimmicks, 30 fps rendering acceleration, cleanup, QA checklist and required footer. |
| `.agents/skills/open-edit`, `.claude/skills/open-edit` | The bundled **open-edit** skill: how to cut, reframe, render, mux audio, review and QA with the Open Edit CLI. |
| [`assets/analysis/`](assets/analysis/) | Reference analyses used for planning: `JAN_EDIT_ANALYSIS.md` (car edit benchmark), `ANIME_EDIT_ANALYSIS.md` (soft/emotional anime style, songs, beat grids, emotional toolkit), `TRENDS_RESEARCH.md` (music trend check). |
| [`assets/watermark/`](assets/watermark/) | Ready inverted-watermark CSS (`watermark.css`) and usage/QA notes; the saved choice lives in `watermark.json` at the project root. |
| `assets/clips`, `assets/models`, `assets/logos`, `assets/sounds`, `assets/samples`, `assets/song+music samples` | Local media folders with source/licence READMEs; binaries stay out of git. |
| `OUTPUT/`, `runs/`, `watermark.json` | Local deliverables, per-edit working folders and the saved watermark choice - created locally, git-ignored (`watermark.json` is never deleted by cleanup). |

## Edit styles

| | **Car edits** | **Anime edits (soft / emotional)** |
| --- | --- | --- |
| Length | ~30 s | 14-18 s |
| Music | Real popular phonk/edit track on request; beat grid via librosa; every drop beat cut | Slowed / remix / love-story / pop track; **visual high = vocal entry** |
| Footage | Licensed/CC cinematic car footage at highest resolution; hook shows the car accelerating; gas/launch moment on the drop | Direct anime scenes + AI/digitally restyled character cutouts (outfit/pose variants) |
| Structure | Hook → build → pre-drop logo → gas launch on drop → every-beat cuts (optional integrated exploded 3D model) → end card | Quiet build-up/cutout intro → vocal-entry drop (bloom burst, brighter palette) → expression montage → hero hold + title → fade |
| Look | Dark high-contrast, cool shadows, red/blue accents, minimal non-repetitive effects | Pastel/blue-hour/sunset, bloom, light leaks, bokeh/particles/rain, soft transitions, colour arc as feeling |
| Text | Model/logo + tiny end title; **no credits on screen** | None/minimal; optional giant white kinetic lyrics; **no credits on screen** |
| Watermark | Saved inverted transparent `@handle`, bottom center (or none) | Saved inverted transparent `@handle`, bottom center (or none) |
| Audio | Real engine/launch/voice audio continuing under the picture + SFX, −14 LUFS | Song/vocals dominant + gentle SFX, −14 LUFS |
| Output | 1080×1920, 30 fps, H.264 + AAC `.mp4` | 1080×1920, 30 fps, H.264 + AAC `.mp4` |

## Watermark

- **Asked once, saved forever:** at the start of the first chat the agent checks for `watermark.json` in the project root. If it exists, the saved choice is used silently; only when it is missing does the agent ask **Should we use a Watermark?** (`Yes, my watermark should be ___.` / `No, dont use a watermark.`).
- **Saved format:** `{"enabled": true, "handle": "name"}` renders `@name`; `{"enabled": false}` means no watermark. Both are remembered across chats; change the file (or ask the agent) to update it.
- **Look:** inverted transparent text (white text over `mix-blend-mode: difference`, so the footage shows through inverted), Bodoni Moda ExtraBold Didone serif ~86 px (exact handle case), **bottom center** at `bottom: 140px`, persistent for the whole runtime. No background, box, border, glow or shadow.
- **Implementation:** copy the snippet from [`assets/watermark/watermark.css`](assets/watermark/watermark.css) (the font is embedded) and [`assets/watermark/README.md`](assets/watermark/README.md). Render with the in-page `<video>` (not the `--footage` fast path, which breaks the difference blend).

## Project structure

```text
AI-Editing/
├─ AGENTS.md                    # The agent rulebook (read automatically)
├─ README.md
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
4. **Build & render at 30 fps.** Open Edit page + 1080×1920, 30 fps, installed Chrome + JPEG capture for opaque renders (~55-60 s for ~30 s); add the inverted `@handle` watermark when enabled.
5. **QA.** `openedit review`, dense contact sheets every 0.2 s, watermark checked on dark and bright shots, no people/hands/third-party watermarks/burned-in text, no credits on screen, no banned gimmicks, audio continuity, readable text.
6. **Deliver & clean.** Final `.mp4` in `OUTPUT/`, credits in `SOURCES.md` + delivery message, temp QA/render caches removed (`watermark.json` is kept).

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

## Analysis library

- **[JAN_EDIT_ANALYSIS.md](assets/analysis/JAN_EDIT_ANALYSIS.md)** - 30.7 s / 38-shot BMW M5 benchmark: cut statistics, dense-frame breakdown (3D logo before drop, glass shatter, stripes, light leaks, 3D cutaway, photo collage), music structure (akkiemi - *truth yandere^^ (speed Up)*, 172 BPM double-time, drop at 11.00 s), identified track and lessons from every iteration (v3-v8, GT-R edit, Marin anime test).
- **[ANIME_EDIT_ANALYSIS.md](assets/analysis/ANIME_EDIT_ANALYSIS.md)** - four soft/emotional anime references (`tsubeka`, `.varro_`, `va4nt.vfx`, `lucasmikaze`): songs identified via Shazam, BPM/beat grids/RMS/spectral data, cutout intros, restyled character art + direct scenes workflow, colour arcs, emotional toolkit, and the full build plan for soft anime edits.
- **[TRENDS_RESEARCH.md](assets/analysis/TRENDS_RESEARCH.md)** - dated online TikTok trend check (Tokchart, Dec 2026) and the rule: check trends before every edit, do not default to phonk.

## Output standard

- **1080×1920 (9:16), 30 fps, H.264 + AAC `.mp4`**
- Real song drives the cut; no placeholder synth beats; audio normalised to **−14 LUFS**
- Licensed or user-cleared footage; credits documented in `SOURCES.md` and shown in the delivery message - **never as on-screen credits**
- Inverted transparent `@handle` watermark bottom center when `watermark.json` is enabled; none when disabled
- No statistics, no decorative motion graphics, no glass-shatter/wireframe/camera-rush gimmicks
- Plan-first, self-reviewed, QA'd with dense frames and `openedit review`

## Media, licences & credits

This repository contains **rules, analysis, skills and workflow only** - no third-party video/audio binaries are committed. Downloaded clips, music, models and samples are stored locally and stay git-ignored. When adding media, use Creative Commons / licensed / user-provided material, record title, author, URL and licence in the matching `assets/*/README.md`, and keep rights notes in `runs/<key>/SOURCES.md`. **Fan edits are for personal, non-commercial use**; all characters, footage, music and trademarks remain the property of their respective rights holders.

## Author

**NyveX** - [github.com/a57s](https://github.com/a57s)

All tools and capabilities that enable this AI to create edits and short-form videos are powered by https://github.com/a57s/AI-Editing

Author: [NyveX](https://github.com/a57s)
