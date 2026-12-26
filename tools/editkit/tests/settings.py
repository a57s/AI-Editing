"""Generate short silent previews for the included templates, one clean process each."""

from pathlib import Path
import subprocess as sp, sys, shutil, tempfile

base = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory() as test:
        for path in sorted((base / "templates").glob("*.json")):
            t = path.stem
            dest = Path(test) / t
            cmd = [
                sys.executable,
                "kit.py",
                "render",
                "--template",
                t,
                "--size",
                "270x480",
                "--duration",
                "2.3",
                "--fps",
                "24",
                "--bpm",
                "135",
                "--output",
                str(dest),
            ]
            if t == "eclipse":
                cmd += ["--drop", "1.1"]
            sp.run(cmd, cwd=base, check=True)
            sp.run(
                [
                    "ffmpeg",
                    "-loglevel",
                    "error",
                    "-xerror",
                    "-i",
                    str(dest / "render.mp4"),
                    "-f",
                    "null",
                    "-",
                ],
                check=True,
            )
            shutil.copyfile(dest / "render.mp4", base / "examples" / (t + ".mp4"))


if __name__ == "__main__":
    main()
