from main import *
import subprocess as sp, glob

source = glob.glob("upload/Screen*.mp4")[0]
audio = "atrim=start=0.533333333:end=17.900,asetpts=PTS-STARTPTS,afade=t=in:d=0.005,afade=t=out:st=17.244:d=0.122,apad=whole_dur=17.366667"
rights = "3D: 2025 Mercedes-Benz G-Class AMG G 63 by Ddiaz Design, https://sketchfab.com/3d-models/2025-mercedes-benz-g-class-amg-g-63-f583b5bfc17346c08573dc4f1edebefe | model shading, assembly animation & visual effects CC BY-NC-SA 4.0 https://creativecommons.org/licenses/by-nc-sa/4.0/ | separate Pexels #15526409 footage and audio excluded"
args = [
    "ffmpeg",
    "-y",
    "-loglevel",
    "error",
    "-f",
    "rawvideo",
    "-pix_fmt",
    "bgr24",
    "-s",
    "1080x1920",
    "-r",
    "60",
    "-i",
    "-",
    "-i",
    source,
    "-map",
    "0:v",
    "-map",
    "1:a:0",
    "-t",
    "17.366667",
    "-af",
    audio,
    "-c:v",
    "libx264",
    "-preset",
    "veryfast",
    "-crf",
    "16",
    "-maxrate",
    "36M",
    "-bufsize",
    "54M",
    "-threads",
    "5",
    "-pix_fmt",
    "yuv420p",
    "-vf",
    "scale=out_color_matrix=bt709",
    "-colorspace",
    "bt709",
    "-color_primaries",
    "bt709",
    "-color_trc",
    "bt709",
    "-c:a",
    "aac",
    "-b:a",
    "256k",
    "-movflags",
    "+faststart",
    "-metadata",
    "comment=" + rights,
    "G63-Eclipse-60fps.mp4",
]
if __name__ == "__main__":
    import time

    start = time.time()
    p = sp.Popen(args, stdin=sp.PIPE)
    try:
        for i in range(1042):
            x = main(i)
            p.stdin.write(x.tobytes())
            if i % 60 == 0:
                print(i, round(time.time() - start, 2), flush=True)
    finally:
        p.stdin.close()
        assert p.wait() == 0
