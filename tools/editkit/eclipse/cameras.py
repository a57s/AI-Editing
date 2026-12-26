from studio import *
from timing import *

os.makedirs("renders", exist_ok=True)


# yaw, horizontal distance, height, bank, aim point, focal factor
def view(a, d, y, r=0, h=0.95, f=1.84, x=0, z=0):
    return np.array([a, d, y, r, x, h, z, f])


V = view
hero = V(-14, 7.88, 0.97, -7)
gather = V(-48, 15.2, 5.6, -14, 1.89, 1.74)
rise = V(41, 10.75, 2.4, 7, 1.39, 1.73)
front = V(0, 6.6, 0.74, 0, 0.92, 1.77)
rear = V(163, 8.35, 1.38, -2)
tilt = V(74, 10.65, 5.92, 36, 1.0, 1.7)
zenith = V(112, 10.85, 7.4, 64, 1.0, 1.79)
rig = {
    0: (1, hero, V(26, 7.6, 1.14, 16, 0.91, 1.66)),
    4: (0, V(-86, 17.4, 6.72, -43, 1.95, 1.69), gather),
    5: (0, gather, rise),
    6: (0, rise, front),
    7: (0, front, V(-3, 4.7, 0.74, -4, 0.898, 1.99)),
    8: (1, V(-9, 11.8, 2.54, -39), V(3, 5.98, 0.49, 2, 0.945, 1.79)),
    9: (1, V(3, 5.98, 0.49, 2, 0.945, 1.79), V(49, 9.12, 1.73, 14, 0.91, 1.78)),
    10: (
        3,
        V(47, 5.8, 1.52, 18, 0.91, 1.93, 0.62, 1.84),
        V(15.7, 3.38, 0.93, -4, 0.876, 2.32, 0.634, 2.24),
    ),
    11: (3, V(211, 8.82, 3.91, -17, 1.1), V(153, 8.45, 0.54, 7)),
    12: (2, V(-36, 8.82, 0.48, 10), V(5, 6.68, 0.78, -8)),
    13: (
        2,
        V(26, 5.7, 1.05, -10, 0.715, 1.93, 0.86, 1.34),
        V(63, 3.63, 0.43, 9, 0.44, 2.45, 0.88, 1.51),
    ),
    14: (1, V(15, 8.33, 0.79, -13, 1.0, 1.79), tilt),
    15: (1, tilt, zenith),
    16: (3, zenith, rear),
    17: (2, rear, V(148, 9.26, 0.65, 9)),
    18: (
        2,
        V(142, 5.21, 1.69, 14, 0.81, 2.1, 0.56, -1.96),
        V(160, 3.42, 0.84, -8, 0.714, 2.85, 0.706, -2.085),
    ),
    19: (2, V(-29, 8.25, 0.33, -14), V(18, 7.25, 0.76, 9)),
    20: (
        2,
        V(-17, 4.66, 1.06, 12, 0.87, 2.2, -0.44, 2.23),
        V(0, 3.62, 0.92, 0, 0.88, 2.3, 0, 2.35),
    ),
    21: (3, V(-61, 10.8, 3.7, 27), V(-113, 10.27, 0.85, -8)),
    22: (1, V(50, 10.4, 4.1, -13), V(16, 7.55, 0.61, 7)),
    23: (1, V(16, 7.55, 0.61, 7), V(0, 6.34, 1.02, 0)),
    24: (1, V(0, 6.34, 1.02, 0), hero),
}


def plan(i):
    k, u = section(i)
    mode, s, e = rig[k]
    a, b = (
        [(116, 152), (152, 199), (199, 219), (219, 238)][k - 4]
        if 4 <= k < 8
        else (240 + 21.18 * (k - 8), 240 + 21.18 * (k - 7))
    )
    j = a + (b - a) * u if k > 0 else 600 + u * 21.0
    if k == 24:
        j = 600.0 - (1.0 - u) * 12
    # gentle ramp through center, accelerate at the seam
    v = u - 0.56 * sin(2 * pi * u) / (2 * pi)
    if k in [0, 4, 8, 11, 12, 17, 19, 21, 22]:
        v = 0.5 * u + 0.5 * (1 - (1 - u) ** 5)
    if k in [10, 13, 18, 20, 7]:
        v = 0.45 * u + 0.55 * u**3
    if k == 5:
        v = 0.61 * u + 0.39 * (u * u * (3 - 2 * u))
    if k == 24:
        v = u
    a, d, y, roll, x, h, z, f = s * (1 - v) + e * v
    y += 0.16 * sin(u * pi) * (1 if k % 2 else -1)
    l = 1.0
    p = 1.0 + 0.21 * cos(2 * pi * u)
    if 4 <= k <= 7:
        l = np.clip((i - 295) / 5, 0, 1)
        p = 0.58 + 0.19 * cos(j * 0.31)
        if k == 7:
            p = 0.24 + 0.21 * sin(u * 7.0) ** 2
    if k == 15:
        p = 0.94 - 0.56 * u
    if k == 24:
        p = 1.2
    hue = None
    if k in [12, 13]:
        hue = (0.18, 0.52, 1.0)
    if k == 21:
        hue = (0.66, 0.84, 1.0)
    return (j, a, d, y, roll, mode, (x, h, z), f, p, l, hue, i)


def make(i):
    im = frame(*plan(i))
    np.save("renders/%04d" % i, frame.anchors)
    cv.imwrite(
        "renders/%04d.jpg" % i,
        im,
        [
            cv.IMWRITE_JPEG_QUALITY,
            97,
            cv.IMWRITE_JPEG_SAMPLING_FACTOR,
            cv.IMWRITE_JPEG_SAMPLING_FACTOR_444,
        ],
    )


if __name__ == "__main__":
    import time

    start = time.time()
    select = [int(i) for i in sys.argv[1:]]
    frames = [i for i in range(1042) if section(i)[0] in rig]
    for i in select or frames:
        make(i)
        if i % 50 == 0:
            print(i, round(time.time() - start, 1), flush=True)
