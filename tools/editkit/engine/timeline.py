from pathlib import Path
import math, json

ROOT = Path(__file__).resolve().parents[1]


def template(name):
    p = Path(name)
    if not p.is_file():
        p = ROOT / "templates" / (name + ".json")
    a = json.loads(p.read_text(encoding="utf-8-sig"))
    if not all(
        a.get(k) for k in ("palette", "shots", "room", "beats_per_shot", "effects")
    ):
        raise ValueError("Vorlage unvollständig.")
    if a["transition"] not in ("iris", "whip", "slash", "scan", "dissolve"):
        raise ValueError("Unbekannter Übergang.")
    if not all(type(v) == int and 0 < v <= 64 for v in a["beats_per_shot"]):
        raise ValueError("beats_per_shot erwartet ganze Zahlen von 1 bis 64.")
    if not all(v in (0, 1, 2, 3) for v in a["room"]):
        raise ValueError("room erwartet 0 bis 3.")
    for c in a["palette"]:
        if not (len(c) == 7 and c.startswith("#") and int(c[1:], 16) >= 0):
            raise ValueError("Farbe als #RRGGBB angeben.")
    for shot in a["shots"]:
        for k in ["yaw", "pitch", "zoom"]:
            if len(shot[k]) != 2 or not all(math.isfinite(v) for v in shot[k]):
                raise ValueError("Kamerafeld " + k + " erwartet zwei Zahlen.")
        if min(shot["zoom"]) <= 0 or max(map(abs, shot["pitch"])) >= 89:
            raise ValueError("Zoom muss positiv sein, Neigung unter 89 Grad.")
    return a


def read_map(path, fps):
    a = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    dur = float(a["duration_sec"])
    if not 0 < dur or not math.isfinite(dur):
        raise ValueError("Ungültige Länge der Beatmap.")
    a["fps"] = fps
    a["frames"] = max(1, round(dur * fps))

    def mark(b, i):
        t = float(b["seconds"])
        if not 0 <= t < dur:
            raise ValueError("Beatmap enthält Zeit außerhalb der Dauer.")
        return dict(
            b,
            index=i,
            frame=min(a["frames"] - 1, round(t * fps)),
            strength=float(b.get("strength", 1.0)),
        )

    for k in ["beats", "attacks"]:
        a[k] = [
            mark(b, i)
            for i, b in enumerate(sorted(a.get(k, []), key=lambda q: q["seconds"]))
        ]
    if a.get("drop") is not None:
        a["drop"] = mark(a["drop"], 0)
    a["tempo_source"] = "map"
    return a


def build(a, preset):
    fps = a["fps"]
    end = a["frames"]
    bs = sorted(set(b["frame"] for b in a["beats"]))
    seq = preset["beats_per_shot"]
    cut = [0]
    j = 0
    limit = max(2, round(fps * 0.16))
    if bs and bs[0] < limit:
        bs = bs[1:]
    while j < len(bs):
        j += seq[(len(cut) - 1) % len(seq)]
        if j > len(bs):
            break
        if bs[j - 1] - cut[-1] >= limit and end - bs[j - 1] >= limit:
            cut.append(bs[j - 1])
    drop = a.get("drop")
    if drop and limit < drop["frame"] < end - limit:
        cut = sorted(
            [c for c in cut if abs(c - drop["frame"]) >= limit] + [drop["frame"]]
        )
    cut.append(end)
    shots = []
    for k, (b, e) in enumerate(zip(cut, cut[1:])):

        def at(key):
            return preset[key][k % len(preset[key])]

        shots.append(
            dict(
                start=b,
                end=e,
                seconds=round(b / fps, 5),
                length=round((e - b) / fps, 5),
                camera=at("shots"),
                color=at("palette"),
                room=at("room"),
                transition=preset["transition"] if k else "start",
                assemble=k == 0 and preset["assemble_first"],
            )
        )
    return dict(
        schema_version=1,
        fps=fps,
        frames=end,
        template=preset["id"],
        bpm=a.get("bpm"),
        drop=drop,
        shots=shots,
    )
