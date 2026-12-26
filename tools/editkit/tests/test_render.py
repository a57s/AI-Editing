"""One small independent model plus clip-only test. Requires the full environment."""

import sys, subprocess as sp, tempfile, os
from pathlib import Path
import trimesh as tr
import json

base = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory() as temp:
        d = Path(temp)

        def cli(*args):
            sp.run(
                [sys.executable, str(base / "kit.py"), *map(str, args)],
                cwd=d,
                check=True,
            )

        def verify(run):
            video = d / run / "render.mp4"
            sp.run(
                [
                    "ffmpeg",
                    "-xerror",
                    "-v",
                    "error",
                    "-i",
                    str(video),
                    "-f",
                    "null",
                    "-",
                ],
                check=True,
            )
            return json.loads((d / run / "probe.json").read_text())["streams"]

        geo = tr.creation.box([2.0, 1.0, 0.75])
        geo.visual.vertex_colors = [232, 90, 30, 255]
        for ext in ["glb", "ply", "stl", "obj"]:
            path = d / ("test." + ext)
            geo.export(path)
            cli("inspect", "--model", path, "--up", "Z", "--output", "info-" + ext)
        cli(
            "render",
            "--model",
            d / "test.glb",
            "--size",
            "320x180",
            "--fps",
            24,
            "--duration",
            1.25,
            "--template",
            "polar",
            "--output",
            "obj",
        )
        assert verify("obj")[0]["nb_frames"] == "30"
        cli(
            "render",
            "--clip",
            d / "obj/render.mp4",
            "--template",
            "velocity",
            "--size",
            "180x320",
            "--fps",
            30,
            "--duration",
            2,
            "--output",
            "clip",
        )
        assert verify("clip")[0]["nb_frames"] == "60"
        cli(
            "render",
            "--clip",
            d / "clip/render.mp4",
            "--map",
            d / "obj/beats.json",
            "--template",
            "noir",
            "--fps",
            60,
            "--size",
            "180x320",
            "--output",
            "mapped",
        )
        assert verify("mapped")[0]["nb_frames"] == "75"
        print("PASS: model formats, clip loop, beatmap remapping")


if __name__ == "__main__":
    main()
