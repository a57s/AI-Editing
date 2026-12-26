import numpy as np, glob, subprocess as sp
from scipy.signal import find_peaks


def read(f):
    return np.frombuffer(
        sp.check_output(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                f,
                "-ar",
                "24000",
                "-ac",
                "1",
                "-f",
                "f32le",
                "-",
            ]
        ),
        "f4",
    )


a = read(glob.glob("upload/Screen*.mp4")[0])
if __name__ == "__main__":
    print(len(a) / 24000)
    x = np.lib.stride_tricks.sliding_window_view(np.pad(a, (720, 720)), 1440)[::120]
    s = np.abs(np.fft.rfft(x * np.hanning(1440)))
    for z in [s[:, 1:7], s[:, 7:30], s[:, 130:]]:
        y = np.linalg.norm(z, axis=1)
        print(
            " ".join(
                "%.3f:%d" % (j / 200, y[j] / y.max() * 100)
                for j in find_peaks(y, distance=26, prominence=0.13 * y.max())[0]
            )
        )
        print(
            " attacks",
            " ".join(
                "%.3f" % ((j + 2) / 200)
                for j in find_peaks(
                    y[5:] - y[:-5], distance=26, prominence=0.33 * y.max()
                )[0]
            ),
        )
    print(
        np.round(
            10 * np.log10(1e-10 + (a[:420000].reshape(70, -1) ** 2).mean(1))
        ).astype("i")
    )
