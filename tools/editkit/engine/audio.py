"""Tempo and transient analysis. The engine is independent of the G63 example."""

from pathlib import Path
import math, csv, json, subprocess
import numpy as np
from scipy.signal import correlate, find_peaks
from scipy.ndimage import gaussian_filter1d

SR = 24000
HZ = 200


def decode(path, start=0, duration=None):
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-ss",
        str(start),
        "-i",
        str(Path(path).resolve()),
        "-map",
        "0:a:0",
    ]
    if duration is not None:
        cmd += ["-t", str(duration)]
    p = subprocess.run(
        cmd + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True
    )
    if p.returncode:
        raise ValueError(
            "Keine lesbare Tonspur. " + p.stderr.decode(errors="replace")[-480:]
        )
    x = np.frombuffer(p.stdout, dtype="<f4")
    if len(x) < SR * 0.25:
        raise ValueError("Weniger als 0,25 Sekunden Audio ab Start.")
    return x


def features(x):
    # Bounded spectral working set, 5 ms spacing, 60 ms Hann windows.
    size = 1440
    win = np.hanning(size).astype("f4")
    frames = np.lib.stride_tricks.sliding_window_view(
        np.pad(x, (size // 2, size // 2)), size
    )[:: SR // HZ]
    out = []
    prev = np.zeros((1, 1 + size // 2))
    for lo in range(0, len(frames), 1024):
        s = abs(np.fft.rfft(frames[lo : lo + 1024] * win))
        z = np.log1p(s * 1.1)
        flux = np.maximum(0, np.diff(z, axis=0, prepend=prev))
        prev = z[-1:]
        out.append(
            np.stack(
                [
                    np.linalg.norm(s[:, 1:10], axis=1),
                    flux[:, 1:16].sum(1),
                    flux[:, 16:130].sum(1),
                    flux[:, 130:].sum(1),
                ]
            )
        )
    bass, low, mid, high = np.hstack(out)

    def scale(v):
        return np.clip(v / max(1e-6, np.percentile(v, 98), np.max(v) * 0.06), 0, 1.4)

    kick = scale(np.maximum(0, bass - np.roll(bass, 6)))
    kick[:6] = scale(bass)[:6]
    pulse = 0.48 * kick + 0.23 * scale(low) + 0.16 * scale(mid) + 0.13 * scale(high)
    return gaussian_filter1d(pulse, 1.9), scale(bass)


def period_fit(env, bpm):
    a = np.maximum(0, env - np.median(env))
    sm = gaussian_filter1d(a, 2.4)
    if bpm is not None:
        return 60 * HZ / bpm
    ac = correlate(sm, sm, mode="full", method="fft")[len(sm) - 1 :]
    ac /= max(1e-8, ac[0])
    # A preference for the basic pulse over distant multiples and subdivision peaks.
    steps = np.arange(
        math.floor(HZ * 60 / 185), min(len(ac) - 1, math.ceil(HZ * 60 / 65)) + 1
    )
    if len(steps) < 3:
        return None
    score = ac[steps].copy()
    for j, w in [(2, 0.46), (3, 0.24), (4, 0.16)]:
        ok = steps * j < len(ac)
        score[ok] += w * ac[j * steps[ok]]
    score *= 1.0 - 0.035 * abs(np.log2(steps / 100.0))
    i = int(steps[np.argmax(score)])
    if i >= len(ac) - 1:
        return float(i)
    m, c, p = ac[i - 1 : i + 2]
    return i + np.clip(0.5 * (p - m) / max(1e-9, 2 * c - m - p), -0.5, 0.5)


def analyze(x, fps=60, bpm=None, offset=None, drop=None):
    duration = len(x) / SR
    if bpm is not None and not 20 <= bpm <= 360:
        raise ValueError("BPM müssen zwischen 20 und 360 liegen.")
    for t in (offset, drop):
        if t is not None and not 0 <= t < duration:
            raise ValueError("Zeitmarke außerhalb des Ausschnitts.")
    env, bass = features(x)
    pad = np.r_[0, env, 0]
    peaks = (
        find_peaks(pad, distance=HZ * 0.092, prominence=max(0.04, np.max(env) * 0.095))[
            0
        ]
        - 1
    )
    peaks = peaks[(peaks >= 0) & (peaks < len(x) * HZ / SR)]
    strong = peaks[env[peaks] >= max(0.065, np.max(env) * 0.27)]
    detected = len(strong) >= 3 and np.max(np.abs(x)) > 1e-5
    T = period_fit(env, bpm) if detected or bpm is not None else None
    times = []
    confidence = 0
    if T is not None:
        if offset is None:
            # Circular phase vote on repeated attacks
            grid = np.arange(max(1, round(T)))
            scores = np.zeros(len(grid))
            for pk in strong:
                delta = (pk - grid + T / 2) % T - T / 2
                scores += env[pk] ** 2 * np.exp(-0.5 * (delta / 4.5) ** 2)
            start = float(np.argmax(scores))
            if start > T - 4:
                start = 0
        else:
            start = offset * HZ
        # Fit small tempo errors and long tracks with local correction
        tm = start
        matched = 0
        total = 0
        lock = offset is not None
        while tm < len(x) * HZ / SR:
            total += 1
            ok = strong[(strong >= tm - 0.116 * T) & (strong <= tm + 0.116 * T)]
            hit = None
            if len(ok):
                hit = int(
                    ok[
                        np.argmax(
                            env[ok] * np.exp(-0.5 * ((ok - tm) / (0.08 * T)) ** 2)
                        )
                    ]
                )
                matched += 1
            fitted = tm if lock or hit is None else hit
            if fitted < len(x) * HZ / SR:
                times.append((fitted / HZ, hit))
            if hit is not None and not lock:
                tm += 0.48 * (hit - tm)
            tm += T
        confidence = matched / max(total, 1)
        if bpm is None and (len(times) < 3 or confidence < 0.34):
            T = None
            times = []
    total_frames = max(1, round(duration * fps))

    def mark(t):
        return dict(
            seconds=round(float(t), 5),
            frame=min(total_frames - 1, round(float(t) * fps)),
        )

    beats = []
    for i, (t, hit) in enumerate(times):
        beats.append(
            dict(
                index=i,
                **mark(t),
                strength=(
                    round(float(env[hit] / max(env.max(), 1e-8)), 3)
                    if hit is not None
                    else 0.0
                ),
                matched=hit is not None
            )
        )
    attacks = [
        dict(**mark(pk / HZ), strength=round(float(env[pk] / max(env.max(), 1e-8)), 3))
        for pk in strong
    ]
    # Find bass re-entry after a quieter region. Report it as a candidate, never a certainty.
    best = 0.0
    candidate = None
    for pk in strong:
        if pk < HZ * 1.45 or pk > len(env) - 0.55 * HZ:
            continue
        before = bass[pk - int(1.2 * HZ) : pk - 6]
        after = bass[pk : pk + int(1.25 * HZ)]
        if len(after) < 5:
            continue
        score = (np.mean(after) - np.mean(before)) * env[pk] / max(1e-8, env.max())
        if np.max(bass[pk : pk + 40]) > 0.6 and score > best:
            best = score
            candidate = pk / HZ
    if best < 0.068 or not detected:
        candidate = None
    if drop is None and candidate is not None and beats:
        b = min(beats, key=lambda b: abs(b["seconds"] - candidate))
        if abs(b["seconds"] - candidate) < 0.09:
            candidate = b["seconds"]
    value = drop if drop is not None else candidate
    return dict(
        schema_version=1,
        duration_sec=round(duration, 6),
        fps=fps,
        frames=total_frames,
        bpm=round(float(60 * HZ / T), 3) if T else None,
        tempo_source="manual" if bpm else "estimate" if T else "unknown",
        match_ratio=round(confidence, 3),
        beats=beats,
        attacks=attacks,
        drop=(
            {**mark(value), "source": "manual" if drop is not None else "candidate"}
            if value is not None
            else None
        ),
    )


def save(report, directory):
    out = Path(directory)
    out.mkdir(parents=True, exist_ok=True)
    (out / "beats.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    with (out / "beats.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["type", "index", "seconds", "frame", "strength", "matched"])
        rows = []
        for key in ["beats", "attacks", "drop"]:
            arr = (
                report[key] if key != "drop" else ([report[key]] if report[key] else [])
            )
            for i, b in enumerate(arr):
                rows.append(
                    [
                        key,
                        i,
                        b["seconds"],
                        b["frame"],
                        b.get("strength", ""),
                        b.get("matched", ""),
                    ]
                )
        w.writerows(sorted(rows, key=lambda x: x[2]))
