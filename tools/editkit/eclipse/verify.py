"""Decode the export, check pacing and measure the offset of the supplied song."""

import subprocess as sp, numpy as np, json
from beats import read, a
import glob
from scipy.signal import correlate

file = "G63-Eclipse-60fps.mp4"
tracks = json.loads(
    sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "stream=codec_name,width,height,avg_frame_rate,r_frame_rate,nb_frames,duration,sample_rate,channels",
            "-of",
            "json",
            file,
        ]
    )
)["streams"]
print(tracks)
assert tracks[0]["nb_frames"] == "1042" and tracks[0]["avg_frame_rate"] == "60/1"
assert abs(float(tracks[0]["duration"]) - float(tracks[1]["duration"])) < 0.017
b = read(file)[: 17 * 24000]
n = correlate(a, b, mode="valid").argmax()
corr = float(np.corrcoef(a[n : n + len(b)], b)[0, 1])
print("Tonversatz (s)", n / 24000, "Korrelation", corr)
# atrim refers to the source timeline. Raw decoded samples start at the first audio packet.
audio_start = float(
    sp.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "a:0",
            "-show_entries",
            "stream=start_time",
            "-of",
            "csv=p=0",
            glob.glob("upload/Screen*.mp4")[0],
        ]
    )
)
print(
    "Startzeit der Audioquelle (s)",
    audio_start,
    "Schnitt auf der Quellzeitachse (s)",
    n / 24000 + audio_start,
)
assert abs(n - (0.533333333 - audio_start) * 24000) < 12 and corr > 0.97
x = np.frombuffer(
    sp.check_output(
        [
            "ffmpeg",
            "-xerror",
            "-v",
            "error",
            "-i",
            file,
            "-an",
            "-vf",
            "scale=108:192:flags=area",
            "-pix_fmt",
            "gray",
            "-f",
            "rawvideo",
            "-",
        ]
    ),
    "uint8",
).reshape(-1, 108 * 192)
d = np.abs(np.diff(x.astype("i2"), axis=0)).mean(1)
print(
    "Bilder",
    len(x),
    "identische Nachbarbilder",
    sum(d == 0),
    "kleinster mittlerer Pixelunterschied",
    round(d.min(), 3),
)
print("Helligkeitsbereich der Bildmittelwerte", np.percentile(x.mean(1), [0, 50, 100]))
assert len(x) == 1042 and d.min() > 0
