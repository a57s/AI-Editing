#!/usr/bin/env python3
"""AI-Editing bridge for EditKit.

Commands:
  doctor      check Python/FFmpeg/OpenGL setup (adds Open Edit's ffmpeg dir to PATH)
  templates   list EditKit templates incl. glass_on_drop flag
  beats       convert any beat list/beatgrid JSON into an EditKit beats.json map
  render      3D job -> EditKit render -> Open Edit watermark page -> -14 LUFS OUTPUT mp4

Project rules enforced automatically by `render`:
  - 30 fps / 1080x1920 by default (override with --fps 60 only when the user asks)
  - templates with glass_on_drop=true are copied to the run with the glass break disabled
  - mandatory watermark from watermark.json (Bodoni Moda signature style via assets/watermark/watermark.css)
  - final audio normalised to -14 LUFS with `openedit mux-audio`
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KIT_DIR = ROOT / "tools" / "editkit"
KIT_PY = KIT_DIR / "kit.py"
WM_DIR = ROOT / "assets" / "watermark"


def build_env():
    env = os.environ.copy()
    ff = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
    if shutil.which("ffmpeg", path=env.get("PATH", "")) is None:
        candidates = [
            os.path.expandvars(r"%APPDATA%\veed-openedit\ffmpeg\bin"),
            os.path.expandvars(r"%LOCALAPPDATA%\veed-openedit\ffmpeg\bin"),
            "/usr/local/bin",
            "/usr/bin",
        ]
        for c in candidates:
            if Path(c, ff).exists():
                env["PATH"] = c + os.pathsep + env.get("PATH", "")
                break
    return env


ENV = build_env()


def run(cmd, cwd=None):
    cmd = [str(c) for c in cmd]
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=str(cwd or ROOT), env=ENV, check=True)


def npx():
    for name in ("npx.cmd", "npx") if os.name == "nt" else ("npx",):
        p = shutil.which(name, path=ENV.get("PATH", ""))
        if p:
            return p
    raise SystemExit("npx not found (install Node.js 18+).")


def find_chrome():
    if os.name == "nt":
        p = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        if p.exists():
            return str(p)
    return None


def probe(video):
    exe = shutil.which("ffprobe", path=ENV.get("PATH", "")) or "ffprobe"
    out = subprocess.check_output(
        [exe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video)],
        env=ENV,
    )
    data = json.loads(out.decode("utf-8", "replace"))
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v:
        raise SystemExit(f"No video stream in {video}")
    a = [s for s in streams if s.get("codec_type") == "audio"]
    rate = v.get("avg_frame_rate") or v.get("r_frame_rate") or "30/1"

    def frac(x):
        try:
            if "/" in x:
                n, d = x.split("/", 1)
                return float(n) / float(d) if float(d) else 30.0
            return float(x)
        except Exception:
            return 30.0

    return {
        "width": int(v["width"]),
        "height": int(v["height"]),
        "fps": round(frac(rate), 3),
        "fps_raw": rate,
        "duration": float(data.get("format", {}).get("duration", 0.0)),
        "audio": bool(a),
    }


def resolve_template(job, job_path):
    name = job.get("template", "eclipse")
    if str(name).endswith(".json"):
        p = Path(name)
        return p if p.is_absolute() else (job_path.parent / p)
    return KIT_DIR / "templates" / (str(name) + ".json")


def cmd_doctor(_a):
    run([sys.executable, KIT_PY, "doctor"])


def cmd_templates(_a):
    for p in sorted((KIT_DIR / "templates").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        glass = "yes (BANNED - auto-disabled by editkit_project.py)" if d.get("glass_on_drop") else "no"
        print(f"{d.get('id', p.stem)} | glass_on_drop: {glass} | {d.get('description', '')}")


def cmd_beats(a):
    src = Path(a.input)
    data = json.loads(src.read_text(encoding="utf-8-sig"))
    bpm = a.bpm if a.bpm is not None else (data.get("bpm") if isinstance(data, dict) else None)
    dur = a.duration if a.duration is not None else (
        (data.get("duration_sec") if isinstance(data, dict) else None)
        or (data.get("duration") if isinstance(data, dict) else None)
    )
    raw = data.get("beats", data.get("beat_times", [])) if isinstance(data, dict) else data
    if not raw:
        raise SystemExit("No beats found in input (expected a list or a 'beats'/'beat_times' array).")
    marks = []
    for b in raw:
        if isinstance(b, (int, float)):
            marks.append({"seconds": float(b), "strength": 1.0})
        elif isinstance(b, dict) and "seconds" in b:
            marks.append({"seconds": float(b["seconds"]), "strength": float(b.get("strength", 1.0))})
    if not marks:
        raise SystemExit("No valid beat entries with 'seconds'.")
    marks.sort(key=lambda x: x["seconds"])
    if dur is None:
        dur = max(m["seconds"] for m in marks) + 1.0
    dur = float(dur)
    fps = int(a.fps)
    frames = max(1, round(dur * fps))
    marks = [m for m in marks if 0.0 <= m["seconds"] < dur]
    drop = None
    draw = data.get("drop") if isinstance(data, dict) else None
    if isinstance(draw, dict) and "seconds" in draw:
        drop = {"seconds": float(draw["seconds"]), "strength": float(draw.get("strength", 1.0))}
    elif isinstance(draw, (int, float)):
        drop = {"seconds": float(draw), "strength": 1.0}

    def pack(items):
        out = []
        for i, m in enumerate(items):
            t = m["seconds"]
            out.append({
                "index": i,
                "seconds": round(t, 6),
                "frame": min(frames - 1, round(t * fps)),
                "strength": m["strength"],
                "matched": True,
            })
        return out

    out = {
        "schema_version": 1,
        "duration_sec": dur,
        "fps": fps,
        "frames": frames,
        "bpm": float(bpm) if bpm is not None else None,
        "tempo_source": "project_beatmap",
        "match_ratio": 1.0,
        "beats": pack(marks),
        "attacks": pack(marks),
        "drop": None,
    }
    if drop is not None and 0.0 <= drop["seconds"] < dur:
        out["drop"] = {
            "seconds": round(drop["seconds"], 6),
            "frame": min(frames - 1, round(drop["seconds"] * fps)),
            "strength": drop["strength"],
        }
    dest = Path(a.output)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"beats: {dest} | {len(out['beats'])} beats | {dur:.3f}s @ {fps} fps | bpm {out['bpm']} | drop {out['drop']['seconds'] if out['drop'] else None}")


def cmd_render(a):
    job_path = Path(a.job).resolve()
    if not job_path.exists():
        raise SystemExit(f"Job file not found: {job_path}")
    wm_path = ROOT / "watermark.json"
    if not wm_path.exists():
        raise SystemExit("watermark.json is missing. Run the watermark check first (AGENTS.md -> Watermark startup check), or create it with {\"enabled\": false}.")
    wm = json.loads(wm_path.read_text(encoding="utf-8-sig"))
    wm_enabled = bool(wm.get("enabled")) and not a.no_watermark
    handle = str(wm.get("handle", "")).lstrip("@")

    job = json.loads(job_path.read_text(encoding="utf-8-sig"))
    key = a.key
    if not key:
        key = job_path.parent.name if job_path.parent.name not in ("", "runs") else job_path.stem
    run_dir = ROOT / "runs" / key
    run_dir.mkdir(parents=True, exist_ok=True)

    fps = int(a.fps)
    size = a.size
    template_arg = None
    tpath = resolve_template(job, job_path)
    if tpath.exists():
        tdata = json.loads(tpath.read_text(encoding="utf-8-sig"))
        if tdata.get("glass_on_drop"):
            safe_dir = run_dir / "templates"
            safe_dir.mkdir(parents=True, exist_ok=True)
            tdata["glass_on_drop"] = False
            safe_t = safe_dir / (tpath.stem + ".json")
            safe_t.write_text(json.dumps(tdata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            template_arg = str(safe_t)
            print(f"note: glass_on_drop disabled (banned by project rules) -> {safe_t.relative_to(ROOT)}")

    base = [sys.executable, KIT_PY, "render", "--config", job_path, "--fps", fps, "--size", size]
    if template_arg:
        base += ["--template", template_arg]

    if a.proof:
        proof_dir = run_dir / "proof"
        if proof_dir.exists():
            shutil.rmtree(proof_dir)
        cmd = base + ["--output", proof_dir]
        if "map" not in job:
            cmd += ["--duration", str(a.proof_duration)]
        run(cmd)
        print(f"proof ready: {proof_dir / 'preview.jpg'} (and render.mp4, timeline.json, probe.json)")
        return

    out_dir = run_dir / "editkit-out"
    if out_dir.exists():
        shutil.rmtree(out_dir)
    run(base + ["--output", out_dir])
    render = out_dir / "render.mp4"
    if not render.exists():
        raise SystemExit("EditKit did not produce render.mp4")
    info = probe(render)
    print(f"EditKit render: {info['width']}x{info['height']} @ {info['fps']} fps, {info['duration']:.3f}s, audio={info['audio']}")

    # Open Edit watermark page (in-page video, no --footage: mix-blend-mode difference needs the real video)
    page_dir = run_dir / "watermark-page"
    if page_dir.exists():
        shutil.rmtree(page_dir)
    page_dir.mkdir(parents=True)
    shutil.copy2(render, page_dir / "footage.mp4")
    shutil.copy2(WM_DIR / "watermark.css", page_dir / "watermark.css")
    w, h = info["width"], info["height"]
    wm_html = f'  <div id="watermark" data-safe>@{handle}</div>\n' if (wm_enabled and handle) else ""
    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>EditKit render + watermark</title>
<link rel="stylesheet" href="watermark.css">
<style>
  html, body {{ margin: 0; padding: 0; background: #000; }}
  #stage {{ position: relative; overflow: hidden; width: {w}px; height: {h}px; background: #000; }}
  #footage {{ position: absolute; left: 0; top: 0; width: {w}px; height: {h}px; object-fit: fill; display: block; }}
</style>
</head>
<body>
<div id="stage" data-stateless>
  <video id="footage" src="footage.mp4" muted playsinline webkit-playsinline preload="auto"></video>
{wm_html}</div>
<script>
(function () {{
  const v = document.getElementById('footage');
  window.__seek = function (t) {{ try {{ v.currentTime = Math.min(t, {max(0.0, info['duration'] - 0.04):.4f}); }} catch (e) {{}} }};
}})();
</script>
</body>
</html>
"""
    (page_dir / "index.html").write_text(html, encoding="utf-8")

    page_out = page_dir / "out.mp4"
    cmd = [npx(), "openedit", "render", page_dir / "index.html", "--out", page_out,
           "--fps", fps, "--duration", f"{info['duration']:.4f}", "--capture", "jpeg"]
    chrome = a.chrome or find_chrome()
    if chrome:
        cmd += ["--chrome", chrome]
    try:
        run(cmd)
    except subprocess.CalledProcessError:
        print("note: Open Edit render failed once, retrying with --workers 4 ...", flush=True)
        run(cmd + ["--workers", "4"])

    out_path = Path(a.out).resolve() if a.out else ROOT / "OUTPUT" / (key.replace("_", "-") + ".mp4")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if info["audio"]:
        run([npx(), "openedit", "mux-audio", "--video", page_out, "--audio", render, "--out", out_path])
    else:
        shutil.copy2(page_out, out_path)
        rec = page_out.with_name(page_out.name + ".text.json")
        if rec.exists():
            shutil.copy2(rec, out_path.with_name(out_path.name + ".text.json"))
        print("note: EditKit render has no audio track -> silent output copied.")

    print("final:", out_path)
    print("editkit render:", render)
    print("watermark:", (f"@{handle}" if wm_enabled and handle else "none"))
    print("note: watermark page rendered with Open Edit + installed Chrome JPEG capture (small 4:2:0 loss).")


def main():
    p = argparse.ArgumentParser(description="AI-Editing bridge for EditKit (doctor, templates, beats, 3D render pipeline)")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("templates")
    b = sub.add_parser("beats")
    b.add_argument("--input", required=True, help="Beat list / beatgrid JSON")
    b.add_argument("--output", required=True, help="EditKit beats.json output path")
    b.add_argument("--fps", type=int, default=30)
    b.add_argument("--duration", type=float, default=None)
    b.add_argument("--bpm", type=float, default=None)
    r = sub.add_parser("render")
    r.add_argument("--job", required=True, help="EditKit job JSON (model/audio/map/template)")
    r.add_argument("--key", default=None, help="Run folder name under runs/ (default: job parent folder)")
    r.add_argument("--out", default=None, help="Final mp4 path (default: OUTPUT/<key>.mp4)")
    r.add_argument("--fps", type=int, default=30, choices=[30, 60])
    r.add_argument("--size", default="1080x1920")
    r.add_argument("--chrome", default=None)
    r.add_argument("--proof", action="store_true", help="Only render a small 360x640 proof and stop")
    r.add_argument("--proof-duration", type=float, default=3.0)
    r.add_argument("--no-watermark", action="store_true", help="Do not draw the saved watermark (rare override)")
    a = p.parse_args()
    try:
        if a.command == "doctor":
            cmd_doctor(a)
        elif a.command == "templates":
            cmd_templates(a)
        elif a.command == "beats":
            cmd_beats(a)
        elif a.command == "render":
            cmd_render(a)
    except subprocess.CalledProcessError as e:
        print(f"editkit_project: command failed (exit {e.returncode})", file=sys.stderr)
        sys.exit(e.returncode)


if __name__ == "__main__":
    main()
