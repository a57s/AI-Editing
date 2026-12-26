from intro import *
from timing import *

rng = np.random.default_rng(986)
seeds = rng.random((635, 5))


def particles(x, j, style):
    # perspective droplets or streaks at different depths
    p = np.zeros_like(x)
    t = j / 60.0
    if style == 2:
        for a, b, d, h, k in seeds[:280]:
            z = (d - t * 0.9) % 1.0
            r = (0.1 + k * 0.59) / (z + 0.1)
            u = cos(a * tau) * r
            v = sin(a * tau) * r
            X = int(540 + 870 * u)
            Y = int(960 + 1080 * v)
            if (
                not -120 < X < 1200
                or not -120 < Y < 2040
                or abs(X - 540) < 322
                and abs(Y - 960) < 310
            ):
                continue
            length = 0.07 + 0.17 * b
            cv.line(
                p,
                (X, Y),
                (int(X + u * length * 870), int(Y + v * length * 1080)),
                (97, 133, 173) if k > 0.5 else (57, 69, 250),
                1 + int(h > 0.91),
                cv.LINE_AA,
            )
        return cv.addWeighted(x, 1, p, 0.38, 0)
    # rain
    action = 1.0 if style == 1 else 0.27
    for a, b, d, h, k in seeds:
        if a < 0.28 and style == 1:
            u = (b - 0.5) * 1400
            v = (h + t * (0.24 + k * 0.15)) % 1
            X = int(540 + u + 52 * sin(t * 2 + b * 31))
            Y = int(1920 * (1 - v))
            if abs(X - 540) < 400 and abs(Y - 960) < 286 and d < 0.94:
                continue
            cv.line(
                p,
                (X, Y),
                (X + round(10 * sin(t * 4 + b * 30)), Y + int(14 * d**4)),
                (50, 85 + 139 * k, 248),
                1 + int(2 * k**6),
                cv.LINE_AA,
            )
        else:
            X = round((a * 1590 - (t * (93 + 130 * d) + b * 188)) % 1320 - 120)
            Y = round((b * 2150 + t * (510 + 1300 * d)) % 2100 - 120)
            if Y > 1430 or (abs(X - 540) < 450 and abs(Y - 960) < 265 and d < 0.85):
                continue
            l = round(4 + 60 * d**4)
            cv.line(
                p,
                (X, Y),
                (X - l // 7, Y + l),
                (156, 151, 154),
                1 + int(h > 0.97),
                cv.LINE_AA,
            )
    p = cv.GaussianBlur(p, (3, 3), 0.65)
    return cv.addWeighted(x, 1, p, 0.60 if style == 1 else 0.46, 0)


def echo(x, dx, alpha):
    # off-axis exposures
    a = edges(x)
    for d in [1, -1]:
        y = np.roll(a, dx * d, axis=1)
        if d == 1:
            y[:, :dx] = 0
        else:
            y[:, -dx:] = 0
        x = cv.addWeighted(x, 1, y, alpha, 0.0)
    return x


def light(x, j, k, u):
    pts = np.load("renders/%04d.npy" % j)
    rear = k in [11, 17, 18]
    for i, (a, b, depth) in enumerate(pts[2:4] if rear else pts[:2]):
        if depth < 1 or a < -0.06 or a > 1.06 or b < 0 or b > 1:
            continue
        if (
            not rear
            and k in [9, 10, 12, 19, 22]
            and i == np.argmax(pts[:2, 2])
            and abs(pts[0, 2] - pts[1, 2]) > 0.58
        ):
            continue
        r = min(340, 1320 / (depth + 1))
        amt = 0.56 + 0.16 * sin(j * 0.19)
        if k == 7:
            amt *= 1.6 + 0.94 * cos(6 * pi * u)
        if k in [8, 23]:
            amt *= 1.54
        if rear:
            amt *= 0.71
        flare(
            x,
            a * W,
            b * H,
            r,
            amt,
            (
                (0.04, 0.095, 1.0)
                if rear or k in [0, 8, 9, 22, 23, 24]
                else (1.0, 0.79, 0.58)
            ),
        )
    return x


def spark(x, i, px, py, sign=1, heat=1.0):
    r = random.Random(44)
    p = np.zeros_like(x)
    for _ in range(153):
        t = (r.random() + 0.05 * i) % 1
        vx = r.uniform(210, 1190)
        vy = r.uniform(194, 536)
        tip = (int(px + sign * vx * t), int(py - vy * t + 390 * t * t))
        cv.line(
            p,
            tip,
            (int(tip[0] + sign * vx * 0.07), int(tip[1] + (780 * t - vy) * 0.079)),
            (28, r.randint(66, 201), 250),
            r.randint(1, 3),
            cv.LINE_AA,
        )
    v = cv.resize(cv.GaussianBlur(cv.resize(p, (270, 480)), (9, 9), 2.3), (W, H))
    return cv.addWeighted(x, 1, cv.addWeighted(p, 1, v, 1.66, 0), heat, 0)


def bolts(x, i, k):
    seed = i // 5
    r = random.Random(seed + 1)
    # tracking fractal discharge
    p = np.zeros_like(x)

    def build(a, b, w):
        length = hypot(a[0] - b[0], a[1] - b[1])
        if length < 14:
            cv.line(p, a, b, (247, 246, 255), w, cv.LINE_AA)
            return
        m = (
            round(0.5 * (a[0] + b[0]) + r.uniform(-0.135, 0.135) * length),
            round(0.5 * (a[1] + b[1]) + r.uniform(-0.14, 0.14) * length),
        )
        build(a, m, w)
        build(m, b, w)
        if w > 1 and length > 45 and r.random() < 0.38:
            build(m, (m[0] + r.randint(-134, 134), m[1] + r.randint(60, 234)), 1)

    if k in [4, 5]:
        build((0, r.randrange(50, 530)), (420, 989), 3)
        build((1079, r.randrange(140, 650)), (756, 968), 3)
    else:
        build((r.randint(420, 910), 0), (90, 848), 4)
        build((r.randint(520, 1060), 0), (991, 1069), 3)
    small = cv.resize(gray(p), (360, 640), interpolation=cv.INTER_AREA)
    corona = cv.addWeighted(
        cv.GaussianBlur(small, (15, 15), 3),
        3.7,
        cv.GaussianBlur(small, (47, 47), 11),
        3.3,
        0,
    )
    c = (1, 0.72, 0.32) if k in [4, 5, 16, 21] else (0.065, 0.13, 1.0)
    return cv.addWeighted(
        x,
        1,
        cv.add(p, mono(cv.resize(corona, (W, H)), c)),
        0.66 + 0.23 * cos(i * 1.6),
        0,
    )


def draw(i):
    k, u = section(i)
    n = i - cuts[k]
    if k == 1:
        # accelerating camera across the monochrome stock clip
        src = street(round(6 + 132 * (0.56 * u + 0.44 * (1 - (1 - u) ** 3))))
        x = crop(mono(contrast(gray(src))), 1.11 + 0.081 * u, -4.5 + 9 * u, 0, -66)
        if n > 21:
            off = round((n - 21) * 26)
            x[:off] = mono(255 - gray(x[:off]), (0.045, 0.054, 0.91))
            x[-off:] = mono(255 - gray(x[-off:]), (0.05, 0.06, 0.87))
            x[off - 4 : off + 4] = 0
            x[H - off - 4 : H - off + 4] = 0
        return x
    if k == 2:
        return strip(n)
    if k == 3:
        return cutout(84 + u * 34)
    x = render(i).copy()
    if k in [0, 7, 8, 9, 10, 11, 12, 17, 18, 19, 22, 23, 24]:
        light(x, i, k, u)
    if k in [0, 8, 9, 14, 15, 22, 23, 24]:
        x = particles(x, i, 1)
    if k in [10, 11, 16, 21]:
        x = particles(x, i, 3)
    if k in [12, 13, 17, 18, 19, 20]:
        x = particles(x, i, 2)
    if k == 4 and n < 34:
        x = glass.burst(
            cutout(84 + 41 / 42 * 34),
            x,
            0.053 + 1.29 * (n / 34) ** 0.78,
            (0.51, 0.85, 1.0),
        )
    if k in [4, 5, 6]:
        # rolling lidar plane
        y = int((i - 182) * 37) % 2400 - 220
        sl = slice(max(0, y - 270), min(y + 140, H))
        if 0 < y < H + 250:
            edge = edges(x[sl], (0.98, 0.69, 0.32))
            x[sl] = cv.addWeighted(x[sl], 1.0, edge, 0.92, 0)
        if i in range(207, 216) or i in range(245, 251):
            x = bolts(x, i, k)
    if k == 7 and n >= 30:
        x = cv.addWeighted(
            x, max(0.05, 1 - (n - 30) / 11), edges(x, (0.91, 0.73, 0.47)), 0.29, 0
        )
    if k == 8 and n < 32:
        af = render(332)
        x = glass.burst(af, x, 0.075 + 1.26 * (n / 32) ** 0.83, (1.0, 0.18, 0.06))
    if k == 9 and 11 <= n <= 19:
        x = bolts(x, i, k)
    if k == 12 and n < 17:
        x = echo(x, int((17 - n) * 18), 0.41 * (17 - n) / 17)
    if k == 13:
        x = spark(x, i, 514, 1250 + int(u * 170), 1, min(1, u * 7))
    if k == 14 and n < 26:
        # shards of the wheel arc over the roof
        x = glass.burst(render(594), x, 0.18 + u * 1.49, (1.0, 0.21, 0.055), 0.11)
    if k == 15 and n > 9:
        x = echo(x, int(sin(pi * u) * 229), 0.58 * sin(pi * u))
    if k == 16 and (n < 9 or 22 <= n <= 27):
        x = bolts(x, i, k)
    if k == 18:
        h = int(492 * min(1, u * 4, (1 - u) * 7))
        if h:
            for pos in (0, H - h):
                x[pos : pos + h] = x[960 - h // 2 : 960 + (h + 1) // 2, ::-1]
                if pos:
                    x[pos : pos + 7] = 0
                else:
                    x[h - 7 : h] = 0
    if k == 20 and 6 < n < 35:
        x = echo(x, round(250 * sin(pi * u)), 0.29 * sin(pi * u))
    if k == 21 and (6 <= n < 11 or 26 <= n < 31):
        x = bolts(x, i, k)
    if k == 22 and n < 4:
        x = cv.addWeighted(x, 0.26, edges(x, (0.176, 0.25, 1)), 0.84, 0)
    return x


transitions = {
    1: 5,
    2: 1,
    3: 3,
    10: 3,
    11: 2,
    12: 4,
    13: 5,
    17: 4,
    18: 3,
    19: 5,
    20: 2,
    21: 1,
    22: 3,
}


def composite(i):
    # both shots in motion throughout the overlap
    k, u = section(i)
    n = i - cuts[k]
    r = cuts[k + 1] - i
    gate = 7
    cut = k if n < gate else k + 1 if r <= gate else -1
    if cut in transitions:
        w = i - cuts[cut]
        a = cuts[cut] + min(-1, round((w - gate) * 0.5))
        b = cuts[cut] + max(0, round((w + gate) * 0.5))
        return wipe(draw(a), draw(b), (w + gate) / (gate * 2), transitions[cut])
    return draw(i)


def main(i):
    k, u = section(i)
    n = i - cuts[k]
    left = cuts[k + 1] - i
    sign = 1 if k % 2 else -1
    x = composite(i)
    m = exp(-n * 0.142)
    v = exp(-n * 0.29)
    phase = 2 * pi * u
    strength = 0.44 if k in (0, 1, 2, 3, 5, 6, 7, 9, 15, 23, 24) else 0.91
    m *= strength
    v *= strength
    angle = 0.054 * m * sign * sin(1.02 * n + 0.12)
    dx = m * 0.028 * sign * cos(0.92 * n)
    dy = 0.043 * m * sin(1.21 * n + 0.73)
    scale = 1 + 0.168 * m + 0.014 + 0.022 * sin(pi * u) ** 2
    spin = 0.0
    blur = 0.0
    swipe = (0, 0)
    distort = -0.024
    flash = 0.0
    ca = 0.002 + 0.012 * m
    leak = 0.0
    gain = 1.08
    wave = 0.0
    pr = 0.0
    st = 0.0
    color = (1.0, 0.86, 0.79)
    # sub-beat recoil
    for a in [11, 21, 32]:
        if 0 <= n - a <= 7:
            e = exp(-0.51 * (n - a))
            scale += (0.042 if a == 21 else 0.016) * e
            dy += 0.011 * sign * e
            ca += 0.0025 * e
    if k == 0:
        scale += 0.16 * u**4
        leak = 0.4 * u**4
    if k in [1, 2, 3]:
        gain = 0.979
        if k == 3:
            blur = 0.3 * max(0.0, (u - 0.76) / 0.24) ** 2
    if k in [4, 5, 6]:
        gain = 1.48 - 0.12 * u
        st = 0.59
        if k == 4:
            spin = -0.13 * v
    if k == 7:
        gain = 1.28 * (1.0 - 0.6 * max(0.0, (u - 0.75) / 0.25))
        scale += 0.14 * u**3
        blur += 0.12 * u**7
    if k in [4, 5, 7, 8, 11, 14, 16, 19, 22] and n < 19:
        wave = (n + 1.0) / 20
    if k in [8, 11, 12, 13, 14, 16, 17, 19, 21, 22]:
        st = 1.45 - 0.66 * u
    if k in [4, 6, 8, 11, 12, 14, 16, 17, 19, 21, 22]:
        flash = (0.56 if k in [8, 11, 16, 22] else 0.282) * v**1.65
        color = (0.67, 0.88, 1.0) if k in [4, 6, 11, 12, 16, 21] else (1.0, 0.54, 0.35)
    if k == 10 and u > 0.59:
        a, b, _ = np.load("renders/%04d.npy" % i)[1]
        q = ((u - 0.59) / 0.41) ** 2.1
        scale += q * 3.1
        dx += (a - 0.5) * q
        dy += (b - 0.5) * q
        angle -= 0.74 * q
        spin = -0.19 * q
        blur = 0.16 * q
    if k == 11:
        angle += 0.42 * v
        spin = -0.21 * v
    if k == 14 or k == 15:
        angle += (-0.03 if k == 14 else 0.19) * sin(u * pi)
    if k == 15 and n > 26:
        q = (n - 26) / 16
        angle += q * q * 1.73
        spin += 0.21 * q * q
        scale += q * 0.23
    if k == 16 and n < 16:
        q = 1.0 - n / 16
        angle -= q * q * 1.44
        spin += 0.19 * q * q
        scale += q * 0.23
    if k == 20 and u > 0.63:
        q = ((u - 0.63) / 0.37) ** 2
        scale += 1.52 * q
        spin += 0.11 * q
        blur += 0.24 * q
    if k == 21:
        pr = min(1.0, u * 6, (1.0 - u) * 7)
        st = 2.3
    if k == 24:
        scale = 1.014 + 0.075 * (1 - u) ** 2
        dx *= 0.3
        dy *= 0.3
        angle *= 0.4
    if k in transitions and n < 7 or k + 1 in transitions and left < 7:
        idx = k if n < 7 else k + 1
        z = 1 - min(n, left) / 7
        if transitions[idx] == 4:
            swipe = (0.23 * z * z, 0.0)
        elif transitions[idx] == 2:
            spin -= 0.092 * z
        elif transitions[idx] == 1:
            swipe = (0.082 * z, 0.0)
        else:
            blur += 0.059 * z
        ca += 0.009 * z
        leak += 0.14 * z
    if n < 5 and k not in [0, 24]:
        blur += 0.116 * v
        distort -= 0.172 * v
    return optical(
        x,
        i,
        angle,
        scale,
        distort,
        spin,
        blur,
        ca,
        gain,
        flash,
        0.022,
        leak,
        (dx, dy),
        swipe,
        color,
        wave,
        st,
        pr,
    )
