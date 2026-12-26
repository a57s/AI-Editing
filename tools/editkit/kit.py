"""Portable entry point for local edits. No online services required."""

import argparse, json, sys, shutil, subprocess
from pathlib import Path
from engine.timeline import ROOT, template, build, read_map


def save(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def doctor():
    print("Python", sys.version.split()[0])
    for prog in ["ffmpeg", "ffprobe"]:
        print(prog, shutil.which(prog) or "fehlt")
    for mod in ["numpy", "scipy", "cv2", "trimesh", "moderngl", "PIL"]:
        try:
            print(mod, getattr(__import__(mod), "__version__", "OK"))
        except Exception as e:
            print(mod, "fehlt", str(e))
    try:
        from engine.scene import context

        c = context()
        print("OpenGL", c.info["GL_RENDERER"])
        c.release()
    except Exception as e:
        print("3D nicht verfügbar:", e)


def folder(p):
    p = Path(p)
    base = p
    num = 1
    while p.exists() and (not p.is_dir() or any(p.iterdir())):
        num += 1
        p = base.with_name(base.name + "-" + str(num))
    p.mkdir(parents=True, exist_ok=True)
    print("Output:", p)
    return p


def args():
    p = argparse.ArgumentParser(description="EditKit | beats, shot lists and MP4")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor")
    sub.add_parser("templates")
    defaults = {
        "audio": None,
        "model": None,
        "clip": None,
        "map": None,
        "template": "eclipse",
        "start": 0.0,
        "duration": None,
        "fps": 60,
        "size": "1080x1920",
        "up": "Y",
        "yaw": 0.0,
        "bpm": None,
        "offset": None,
        "drop": None,
        "output": "out",
    }
    for cmd in ["inspect", "beats", "plan", "render"]:
        a = sub.add_parser(cmd)
        a.add_argument(
            "--config",
            type=Path,
            help="Project JSON. Relative paths start at its parent.",
        )
        for k, v in defaults.items():
            kind = (
                int
                if k == "fps"
                else (
                    float
                    if k in ("start", "duration", "yaw", "bpm", "offset", "drop")
                    else str
                )
            )
            a.add_argument("--" + k, type=kind, default=argparse.SUPPRESS)
    a = p.parse_args()
    if a.command in ("templates", "doctor"):
        return a
    opts = {}
    if a.config:
        opts = json.loads(a.config.read_text(encoding="utf-8-sig"))
        if set(opts) - set(defaults):
            raise ValueError("Unbekannte Felder: " + str(set(opts) - set(defaults)))
        for k in ("model", "audio", "clip", "map", "output", "template"):
            if opts.get(k) and (k != "template" or str(opts[k]).endswith(".json")):
                opts[k] = str(a.config.parent / opts[k])
    a.explicit_start = hasattr(a, "start") or "start" in opts
    for key, default in defaults.items():
        if not hasattr(a, key):
            setattr(a, key, opts.get(key, default))
    if not isinstance(a.fps, int) or not 1 <= a.fps <= 120:
        raise ValueError("fps muss ganzzahlig zwischen 1 und 120 liegen.")
    if a.start < 0 or (a.duration is not None and a.duration < 0.25):
        raise ValueError("start >= 0 und duration >= 0.25 erforderlich.")
    if a.model and a.clip:
        raise ValueError("Pro Render entweder --model oder --clip wählen.")
    a.model = a.model or str(ROOT / "eclipse/car.glb")
    return a


def main():
    a = args()
    if a.command == "doctor":
        return doctor()
    if a.command == "templates":
        for path in sorted((ROOT / "templates").glob("*.json")):
            t = template(str(path))
            print(t["id"], "-", t["description"])
        return
    if a.command == "inspect":
        from engine.model import meshes

        _, info = meshes(a.model, a.up, a.yaw)
        print(json.dumps(info, ensure_ascii=False, indent=2))
        save(folder(a.output) / "model.json", info)
        return
    from engine.audio import analyze, decode, save as save_beats

    if a.map:
        if any(k is not None for k in (a.bpm, a.offset, a.drop, a.duration)):
            raise ValueError(
                "Bei --map stehen BPM, Länge, Drop und Beatzeiten in der JSON-Datei."
            )
        report = read_map(a.map, a.fps)
        if not a.explicit_start:
            a.start = float(report.get("source_start", 0))
        if a.start < 0:
            raise ValueError("Ungültiger Start in der Beatmap.")
        if a.audio:
            from engine.audio import SR

            length = len(decode(a.audio, a.start, report["duration_sec"])) / SR
            if length < report["duration_sec"] - 0.05:
                raise ValueError("Ton kürzer als Beatmap.")
    elif a.audio:
        report = analyze(
            decode(a.audio, a.start, a.duration), a.fps, a.bpm, a.offset, a.drop
        )
    elif a.command == "beats":
        raise ValueError("Für beats bitte --audio DATEI angeben.")
    else:
        # No audio means silent render with an explicit grid. No music synthesized.
        from engine.audio import SR
        import numpy as np

        dur = a.duration or 6.0
        if dur > 3600:
            raise ValueError("Für lange Jobs bitte kürzere Abschnitte verwenden.")
        report = analyze(
            np.zeros(round(SR * dur), dtype="f4"),
            a.fps,
            a.bpm or 120,
            a.offset or 0,
            a.drop,
        )
        report["tempo_source"] = "silent_grid"
    report["source_start"] = a.start
    out = folder(a.output)
    save_beats(report, out)
    print(
        "BPM:",
        report.get("bpm"),
        "| Beats:",
        len(report["beats"]),
        "| Drop:",
        report.get("drop"),
    )
    if a.command == "beats":
        return
    if not report["beats"]:
        print(
            "Kein verlässlicher Takt. Durchgehende Einstellung, optional --bpm und --offset angeben."
        )
    preset = template(a.template)
    timeline = build(report, preset)
    save(out / "timeline.json", timeline)
    save(out / "template.json", preset)
    if a.command == "plan":
        return
    from engine.edit import Edit, render

    w, h = map(int, a.size.lower().split("x"))
    if min(w, h) < 96 or max(w, h) > 8192 or w % 2 or h % 2:
        raise ValueError("Gerade Bildabmessungen ab 96 bis 8192 wählen.")
    edit = Edit(report, timeline, preset, w, h, a.model, a.clip, a.up, a.yaw)
    if not a.clip:
        save(out / "model.json", edit.stage.info)
    render(edit, out, a.audio, a.start, a.model)
    print("OK:", out / "render.mp4")


if __name__ == "__main__":
    try:
        main()
    except (
        ValueError,
        TypeError,
        KeyError,
        RuntimeError,
        FileNotFoundError,
        subprocess.CalledProcessError,
        ImportError,
        BrokenPipeError,
    ) as e:
        print("EditKit:", e, file=sys.stderr)
        sys.exit(1)
