"""A small edit engine for arbitrary clips and static 3D scenes."""

import cv2 as cv, numpy as np, subprocess as sp, math, sys, json
from pathlib import Path
from math import sin, cos, pi, exp
from .timeline import ROOT

cv.setNumThreads(3)


def hexrgb(s):
    return tuple((int(s[i : i + 2], 16) / 255.0) ** 2.2 for i in [1, 3, 5])


class Video:
    def __init__(self, path, w, h, fps, frames):
        # Decode as a constant rate stream. Loop for audio tracks longer than the clip.
        self.w, self.h = w, h
        self.proc = sp.Popen(
            [
                "ffmpeg",
                "-nostdin",
                "-v",
                "error",
                "-stream_loop",
                "-1",
                "-i",
                str(Path(path).resolve()),
                "-an",
                "-frames:v",
                str(frames),
                "-vf",
                f"fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}",
                "-pix_fmt",
                "bgr24",
                "-f",
                "rawvideo",
                "-",
            ],
            stdout=sp.PIPE,
        )

    def get(self):
        data = self.proc.stdout.read(self.w * self.h * 3)
        if len(data) != self.w * self.h * 3:
            raise ValueError("Video konnte nicht vollständig gelesen werden.")
        return np.frombuffer(data, "u1").reshape(self.h, self.w, 3).copy()

    def close(self):
        self.proc.stdout.close()
        try:
            self.proc.wait(timeout=3)
        except sp.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()


def transition(x, old, u, kind):
    h, w = x.shape[:2]
    u = u * u * (3 - 2 * u)
    if kind == "dissolve":
        return cv.addWeighted(x, u, old, 1 - u, 0)
    if kind == "whip":
        k = min(w, round(u * w))
        return cv.blur(
            np.hstack([old[:, k:], x[:, :k]]), (1 + round(0.051 * w * sin(pi * u)), 1)
        )
    if kind == "iris":
        mask = np.zeros((h, w), "u1")
        cv.circle(
            mask,
            (w // 2, h // 2),
            int(math.hypot(w, h) * 0.525 * u),
            255,
            -1,
            cv.LINE_AA,
        )
        out = old.copy()
        cv.copyTo(x, mask, out)
        cv.circle(
            out,
            (w // 2, h // 2),
            int(math.hypot(w, h) * 0.525 * u),
            (234, 232, 231),
            max(1, w // 244),
            cv.LINE_AA,
        )
        return out
    out = old.copy()
    mask = np.zeros((h, w), "u1")
    if kind == "scan":
        y = round(u * h)
        out[:y] = x[:y]
        cv.line(out, (0, y), (w, y), (255, 237, 182), max(1, w // 153), cv.LINE_AA)
    else:
        b = int(w * 1.52 * u)
        cv.fillConvexPoly(
            mask, np.int32([[0, 0], [b, 0], [b - 0.51 * w, h], [0, h]]), 255
        )
        cv.copyTo(x, mask, out)
        cv.line(
            out,
            (b, 0),
            (b - int(0.51 * w), h),
            (42, 71, 255),
            max(1, w // 123),
            cv.LINE_AA,
        )
    return out


def mix(x, y, u):
    return x * (1 - u) + y * u


class Edit:
    def __init__(self, report, timeline, preset, w, h, model, clip, up, yaw):
        self.report = report
        self.timeline = timeline
        self.f = preset["effects"]
        self.fps = report["fps"]
        self.w = w
        self.h = h
        self.clip = Video(clip, w, h, self.fps, report["frames"]) if clip else None
        if not clip:
            from .scene import Stage

            self.stage = Stage(model, w, h, up, yaw)
        self.glass = None
        if not clip and preset.get("glass_on_drop") and report.get("drop"):
            from eclipse.glass import Glass

            self.glass = Glass(self.stage.c, w, h)
        self.pulse = np.zeros(report["frames"])
        for item in report["beats"]:
            n = item["frame"]
            self.pulse[n] = max(0.33, item["strength"])
        self.drop = report["drop"]["frame"] if report.get("drop") else -10000
        if self.drop >= 0:
            self.pulse[self.drop] = 1.64
        for i in range(1, len(self.pulse)):
            self.pulse[i] = max(self.pulse[i], self.pulse[i - 1] * exp(-12 / self.fps))

    def frames(self):
        w, h = self.w, self.h
        fps = self.fps
        fx = self.f
        old = prev = shatter = None
        for k, shot in enumerate(self.timeline["shots"]):
            cam = shot["camera"]
            size = shot["end"] - shot["start"]
            hue = hexrgb(shot["color"])
            duration = max(1, min(round(0.18 * fps), size // 3))
            old = prev
            for i in range(shot["start"], shot["end"]):
                n = i - shot["start"]
                u = n / size
                t = i / fps
                v = u - 0.45 * sin(u * 2 * pi) / (2 * pi)
                beat = self.pulse[i]
                ang = fx["roll"] * sin(pi * (u - 0.5)) * (-1) ** k
                zoom = mix(*cam["zoom"], v) * (1 + beat * fx["punch"])
                yaw = mix(*cam["yaw"], v)
                pitch = mix(*cam["pitch"], v)
                assemble = max(0, 1 - u * 1.46) ** 2 if shot["assemble"] else 0
                if self.clip is not None:
                    x = self.clip.get()
                    scale = max(1.05, zoom * 1.12) + 0.07 * sin(pi * u)
                    M = cv.getRotationMatrix2D((w * 0.5, h * 0.5), ang * 0.4, scale)
                    M[:, 2] += [
                        w * 0.04 * sin(yaw * pi / 180),
                        h * 0.026 * cos(v * 3.14),
                    ]
                    x = cv.warpAffine(x, M, (w, h), borderMode=cv.BORDER_REFLECT_101)
                else:
                    x = self.stage.render(
                        t,
                        yaw,
                        pitch,
                        ang,
                        zoom,
                        shot["room"],
                        hue,
                        1.0 + 0.31 * beat,
                        assemble,
                    )
                shake = beat * fx["shake"]
                if shake > 0.00012:
                    M = cv.getRotationMatrix2D(
                        (w * 0.5, h * 0.5), shake * 61 * sin(t * 49), 1 + shake * 1.76
                    )
                    M[:, 2] += [
                        w * shake * sin(57 * t + 0.5),
                        h * 0.73 * shake * cos(t * 73),
                    ]
                    x = cv.warpAffine(x, M, (w, h), borderMode=cv.BORDER_REFLECT_101)
                if fx["glow"]:
                    soft = cv.resize(
                        x, (max(1, w // 5), max(1, h // 5)), interpolation=cv.INTER_AREA
                    )
                    soft = cv.GaussianBlur(
                        cv.subtract(soft, (120, 120, 120, 0)), (0, 0), max(1, w / 180)
                    )
                    x = cv.addWeighted(x, 1, cv.resize(soft, (w, h)), fx["glow"], 0)
                if fx["mono"]:
                    x = cv.cvtColor(
                        cv.cvtColor(x, cv.COLOR_BGR2GRAY), cv.COLOR_GRAY2BGR
                    )
                if fx["ink"]:
                    a = cv.cvtColor(x, cv.COLOR_BGR2GRAY)
                    half = np.zeros_like(x)
                    half[a > 44] = (17, 26, 198)
                    half[a > 113] = (225, 240, 255)
                    half[:: max(3, h // 240)] //= 2
                    x = cv.addWeighted(x, 1 - fx["ink"], half, fx["ink"], 0)
                split = round(beat * fx["split"] * w)
                if split > 0:
                    x[:, :, 0] = np.roll(x[:, :, 0], split, 1)
                    x[:, :, 2] = np.roll(x[:, :, 2], -split, 1)
                if fx["lines"] and beat > 0.07:
                    layer = np.zeros_like(x)
                    col = tuple(int(c * 170 + 84) for c in reversed(hue))
                    for q in range(49):
                        ang = q * 2.39996
                        dx = w * cos(ang)
                        dy = h * sin(ang)
                        r = 0.27 + ((t * 0.92 + q * 0.17) % 0.48)
                        pt = lambda r: (
                            round(w * 0.5 + dx * r),
                            round(h * 0.5 + dy * r),
                        )
                        cv.line(
                            layer,
                            pt(r),
                            pt(r + 0.072),
                            col,
                            max(1, w // 780),
                            cv.LINE_AA,
                        )
                    x = cv.addWeighted(x, 1, layer, fx["lines"] * beat * 0.79, 0)
                if old is not None and n < duration:
                    x = transition(x, old, (n + 1) / (duration + 1), shot["transition"])
                if fx["flash"]:
                    x = cv.addWeighted(
                        x, 1, x, 0, min(0.4, fx["flash"] * beat**3) * 255
                    )
                if self.glass and i == self.drop:
                    shatter = prev
                if shatter is not None and 0 <= i - self.drop < fps * 0.49:
                    x = self.glass.burst(
                        shatter, x, 0.09 + 1.6 * (i - self.drop) / (fps * 0.49)
                    )
                if 0 <= i - self.drop < fps * 0.36:
                    q = (i - self.drop) / (fps * 0.36)
                    cv.circle(
                        x,
                        (w // 2, h // 2),
                        int(q * 0.63 * math.hypot(w, h)),
                        (238, 232, 225),
                        max(1, int((1 - q) * w * 0.009)),
                        cv.LINE_AA,
                    )
                prev = x
                yield x


def render(edit, out, audio, start, model):
    fps = edit.fps
    duration = edit.report["frames"] / fps
    tmp = out / "render.partial.mp4"
    args = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgr24",
        "-s",
        f"{edit.w}x{edit.h}",
        "-r",
        str(fps),
        "-i",
        "-",
    ]
    if audio:
        args += [
            "-ss",
            str(start),
            "-i",
            str(Path(audio).resolve()),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-af",
            "asetpts=PTS-STARTPTS,apad",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
        ]
    if not edit.clip and Path(model).resolve() == (ROOT / "eclipse/car.glb").resolve():
        args += [
            "-metadata",
            "comment=2025 Mercedes-Benz G-Class AMG G 63 by Ddiaz Design - https://sketchfab.com/3d-models/2025-mercedes-benz-g-class-amg-g-63-f583b5bfc17346c08573dc4f1edebefe | modified shading / animation CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/ | separate audio excluded",
        ]
    args += [
        "-t",
        str(duration),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(tmp),
    ]
    (out / "ffmpeg.json").write_text(json.dumps(args, indent=2), encoding="utf-8")
    proc = sp.Popen(args, stdin=sp.PIPE)
    try:
        for i, x in enumerate(edit.frames()):
            proc.stdin.write(x.tobytes())
            if i == edit.report["frames"] // 2:
                cv.imwrite(str(out / "preview.jpg"), x)
            if i % (fps * 2) == 0:
                print(f"{i} / {edit.report['frames']}", flush=True)
    finally:
        if edit.clip:
            edit.clip.close()
        proc.stdin.close()
        code = proc.wait()
    if code:
        raise RuntimeError("FFmpeg fehlgeschlagen.")
    probe = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_type,width,height,avg_frame_rate,nb_frames,duration",
                "-of",
                "json",
                str(tmp),
            ]
        )
    )
    v = probe["streams"][0]
    if (
        int(v["nb_frames"]) != edit.report["frames"]
        or v["avg_frame_rate"] != str(fps) + "/1"
        or (audio and len(probe["streams"]) < 2)
    ):
        raise ValueError("Exportprüfung fehlgeschlagen.")
    tmp.replace(out / "render.mp4")
    (out / "probe.json").write_text(json.dumps(probe, indent=2), encoding="utf-8")
