# Watermark

Every user can have one saved watermark for all edits. The agent checks `watermark.json` in the project root at the start of every chat, uses it if present, and only asks the user once if the file is missing.

## Saved setting: `watermark.json` (project root, local, git-ignored)

```json
{ "enabled": true, "handle": "name" }
```

Draws `@name` (always exactly one leading `@`).

```json
{ "enabled": false }
```

No watermark. Both states are saved, so the question is never repeated in later chats. Never delete this file during cleanup. If the user asks to change or remove the watermark, edit the file.

Only if the file is missing, ask with the question/poll tool as the first question of the chat:

- **Should we use a Watermark?**
  - `Yes, my watermark should be ___.`
  - `No, dont use a watermark.`

## Look (fixed signature style since 2026-12-24)

- Inverted transparent text (the footage shows through the letters, inverted) - white text with `mix-blend-mode: difference`.
- Typeface: **Bodoni Moda ExtraBold** (Didone display serif like the "HAVANA" reference, high contrast, thin serifs), exact handle case as saved (no case transform, so digits such as `1` stay readable), a bit bolder and a bit bigger: `86 px`, `letter-spacing: 1px`, `line-height: 1`.
- Bottom center of the 1080x1920 frame, `bottom: 140px`.
- No background, box, border, glow, shadow or opacity; persistent for the whole runtime, same position on every shot.
- Text is exactly `@<handle>` (one `@`).
- The font (Bodoni Moda 800, latin + latin-ext woff2) is embedded as base64 in `watermark.css`, so that single file is all a run needs; the source woff2 files are kept in `fonts/` for reference.

## Use in an Open Edit page

1. Add the element as a direct child of `#stage`, after the footage and effect layers, above titles but below any final fade-to-black layer:

```html
<div id="stage" data-safe-zone="9:16" data-stateless>
  <video id="footage" src="footage.mp4" muted playsinline preload="auto"></video>
  <!-- effect layers, titles ... -->
  <div id="watermark" data-safe>@name</div>
  <!-- final fade layer, higher z-index than the watermark -->
</div>
```

2. Include `watermark.css` (or paste its rules) after `safe-zone.css`. Its ID rules override the `[data-safe]` box from `safe-zone.css`, so the text sits freely at bottom center.
3. Do **not** wrap the watermark in `overflow: hidden`, `isolation: isolate`, `filter`, `opacity` or `transform` ancestors - the blend must see the `<video>` directly (same stacking context as `#stage`).
4. If the page has a final fade-to-black layer (`#fade`), give that fade a higher `z-index` than the watermark (e.g. watermark `z-index: 40`, fade `z-index: 60`) so the watermark fades out with the picture.
5. For very long handles (more than ~16 characters), reduce `font-size` to ~48 px so it fits within the 1080 px width.
6. Render with the real in-page `<video>` (no `--footage` fast path): `openedit render` composites the page over footage via ffmpeg, which breaks `mix-blend-mode: difference` and turns the text plain white.

## QA

Check at 100 % zoom on one dark and one bright shot, at the start, middle and end of the edit: inverted/see-through, bottom center, readable, not clipped, exactly one `@`, not covering faces or important text, persistent across the runtime. Enabled in `watermark.json` means the video must show it; disabled means the video must have none.
