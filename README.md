# AI-Editing

A ready-to-use project folder that gives an AI coding agent the rules, workflow, references and skills to create beat-synced short-form TikTok car edits (9:16, 30 fps, release-quality MP4) — from sourcing footage and engine audio to the final render and QA.

## Tested setup

This project was tested with the **OpenCode desktop app** using the model **DeepSeek V4.1 Flash (free)** from **https://tokenharbor.ai/dashboard** on **max effort**.

## How to use it

1. Open the **OpenCode desktop app**.
2. Choose **this folder as the project folder** and start a **new chat**.
3. Use **DeepSeek V4.1 Flash (free)** from https://tokenharbor.ai/dashboard on **max effort** (or another capable agent/model).
4. Tell the agent which car/topic you want edited (e.g. “Mach mir ein Edit für den Nissan GT-R R35”).

Starting a **new chat with this folder as the project folder** is what gives the AI the capability: on load it reads `AGENTS.md` and picks up the bundled `open-edit` skill (`.agents/skills/open-edit`, `.claude/skills/open-edit`) plus the reference analyses in `assets/analysis/`. Without the project folder/new chat, the agent does not get these rules and skills.

## What is inside

- `AGENTS.md` — the full rulebook: plan-before-rendering, beat-locked cutting (every drop beat), minimal effect budget, real subject audio (engine/voice), logo/3D rules, banned gimmicks, 30 fps default, rendering acceleration, cleanup rules, required footer and QA checklist.
- `assets/analysis/` — reference edit analysis (`JAN_EDIT_ANALYSIS.md`) and trend research (`TRENDS_RESEARCH.md`).
- `assets/` — local media folders (`clips`, `models`, `logos`, `sounds`, `samples`, `song+music samples`) with source/licence READMEs. Media binaries are git-ignored and stay local.
- `OUTPUT/` — final renders (git-ignored; created locally).
- `runs/` — per-edit working folders, plans, EDLs, pages and QA (git-ignored; created locally).
- `package.json` / `skills-lock.json` — Open Edit CLI dependency and skill lockfile.

## Default output

- Vertical 9:16, 1080×1920, **30 fps**, H.264 + AAC `.mp4`
- Real licensed/CC footage and real subject sound (e.g. engine start / revs / launch), popular edit track, beat-locked cuts, minimal non-repetitive effects, no on-screen credits, no glass/wireframe/camera-rush gimmicks
- Written plan and self-review before building/rendering, `openedit review` QA before delivery

All tools and capabilities that enable this AI to create edits and short-form videos are powered by https://github.com/a57s/AI-Editing
