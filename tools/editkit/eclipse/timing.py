# 60 fps, first transient 0.56 s, trim 32 frames. 85 BPM
from math import *

hits = [round(1.7 + n * 3600 / 85) for n in range(25)]
cuts = [0] + hits[1:] + [1042]


def section(i):
    k = next(n for n, v in enumerate(cuts[1:]) if i < v)
    return k, (i - cuts[k]) / (cuts[k + 1] - cuts[k])
