from optics import *
from math import *
from functools import lru_cache
import random


@lru_cache(12)
def render(j):
    return cv.imread("renders/%04d.jpg" % j)


@lru_cache(6)
def street(j):
    x = cv.imread("real/%03d.jpg" % j)
    return x


def crop(x, k=1, angle=0, dx=0, dy=0):
    M = cv.getRotationMatrix2D((W / 2, H / 2), angle, k)
    M[:, 2] += [dx, dy]
    return cv.warpAffine(x, M, (W, H), borderMode=cv.BORDER_REFLECT_101)


def gray(x):
    return cv.cvtColor(x, cv.COLOR_BGR2GRAY)


def mono(x, tint=(1.03, 1.0, 0.98), shift=0):
    return cv.merge([cv.addWeighted(x, tt, x, 0, shift) for tt in tint])


def contrast(x):
    return cv.addWeighted(x, 1.18, x, 0, -12)


def rectglow(x, y):
    for hh, b in [(28, 13), (10, 46), (3, 160)]:
        l, r = max(0, y - hh), min(H, y + hh)
        if l < r:
            x[l:r] = cv.add(x[l:r], (b * 0.13, b * 0.18, b, 0))


def flare(x, cx, cy, r, gain, col):
    # local anamorphic star and core
    cx, cy = int(cx), int(cy)
    r = min(int(r), 350)
    l = max(0, cx - 3 * r)
    rr = min(W, cx + 3 * r)
    t = max(0, cy - r)
    b = min(H, cy + r)
    if l >= rr or t >= b:
        return
    yy, xx = np.ogrid[t:b, l:rr]
    yy = np.float32(yy - cy) / r
    xx = np.float32(xx - cx) / r
    a = xx * xx + yy * yy
    val = (
        0.34 * np.exp(-a * 5)
        + 0.57 * np.exp(-a * 72)
        + 0.76 * np.exp(-abs(yy) * 74 - abs(xx) * 1.5)
        + 0.32 * np.exp(-abs(xx) * 120 - abs(yy) * 7)
    ) * gain
    x[t:b, l:rr] = cv.add(x[t:b, l:rr], mono(np.uint8(np.clip(val * 255, 0, 255)), col))


def edges(x, col=(0.06, 0.15, 1)):
    ed = cv.Canny(gray(x), 80, 155)
    d = cv.dilate(ed, np.ones((2, 2), np.uint8))
    blur = cv.GaussianBlur(cv.resize(d, (W // 4, max(1, len(d) // 4))), (7, 7), 2)
    return mono(cv.addWeighted(d, 0.91, cv.resize(blur, (W, len(d))), 2.55, 0), col)


def jitterblocks(x, seed, k):
    rng = random.Random(seed)
    for i in range(23):
        y = rng.randrange(0, H)
        h = rng.choice([2, 4, 8, 33, 78, 96])
        x[y : y + h] = np.roll(x[y : y + h], int(rng.uniform(-k, k)), axis=1)
    return x


def streak(x, j, r=1.0):
    # briefly splinter into RGB exposure strips
    for a, b, off in [
        (0, 357, -47),
        (610, 750, 31),
        (1048, 1132, 58),
        (1545, 1670, -63),
    ]:
        x[a:b] = np.roll(x[a:b], round(off * r), axis=1)
    return x


def strip(k):
    # separate moving crops with independent tracking
    x = np.zeros((H, W, 3), np.uint8)
    for i in range(3):
        im = street([510 - 4 * k, 135 + 4 * k, 421 - 3 * k][i])
        f = [1.6, 1.0, 1.55][i]
        cy = [1060, 973, 1030][i]
        cx = [505, 540, 532][i]
        m = cv.getRotationMatrix2D((cx, cy), 0, f)
        m[:, 2] += [540 - cx, 320 - cy]
        y = cv.warpAffine(im, m, (W, 632))
        a = contrast(gray(y))
        if i == 1:
            y = mono(a, (1.0, 1.0, 1.0))
        else:
            y = mono(cv.addWeighted(a, 1.63, a, 0, -28), (0.055, 0.058, 0.89))
        n = max(0, 6 - k + i)
        y = np.roll(y, (-1) ** i * int(n * n * 15), axis=1)
        if n:
            y = cv.blur(y, (n * 11 + 1, 1))
        x[i * 640 + 4 : i * 640 + 636] = y
    return x


def matte():
    mask = np.zeros((H, W), np.uint8)
    poly = [
        [82, 583],
        [78, 576],
        [85, 506],
        [89, 492],
        [109, 482],
        [111, 468],
        [121, 460],
        [164, 455],
        [166, 440],
        [149, 437],
        [149, 423],
        [158, 416],
        [170, 416],
        [183, 374],
        [181, 370],
        [189, 355],
        [367, 351],
        [374, 366],
        [370, 371],
        [383, 414],
        [393, 411],
        [406, 417],
        [409, 431],
        [387, 436],
        [391, 453],
        [421, 455],
        [432, 464],
        [433, 482],
        [457, 487],
        [466, 501],
        [473, 575],
        [468, 582],
        [473, 630],
        [467, 674],
        [457, 688],
        [411, 689],
        [398, 680],
        [380, 620],
        [163, 617],
        [153, 681],
        [139, 687],
        [101, 686],
        [87, 676],
        [82, 637],
    ]
    cv.fillPoly(mask, [np.int32(poly) * 2], 255)
    return cv.GaussianBlur(mask, (3, 3), 1)


mask = matte()


@lru_cache(4)
def cutout(j):
    u = (j - 84) / 34
    src = street(336)
    r = contrast(gray(src))
    fg = mono(r, (1.025, 1.0, 0.99))
    # high key negative with two smooth vertical tracking layers
    bgr = mono(
        255 - gray(street(min(542, 336 + int(5 * (j - 84))))), (0.032, 0.026, 1.05)
    )
    ratio = 0.98 - 0.49 * min(1.0, u * 2)
    im = np.zeros_like(src)
    im[:] = (8, 7, 10)
    w = int(540 * ratio)
    h = int(914 * ratio)
    im[960 - h : 960 + h, 540 - w : 540 + w] = cv.resize(bgr, (w * 2, h * 2))
    for k in [-1, 1]:
        layer = crop(
            mono(mask, (0.004, 0.012, 0.91)),
            1 - u * 0.15,
            0,
            k * min(1, u * 2) * 353,
            65,
        )
        im = cv.addWeighted(im, 1, layer, 0.69, 0)
    scale = 1.0 + 0.11 * sin(u * pi) + 2.5 * max(0.0, (u - 0.68) / 0.32) ** 2
    M = cv.getRotationMatrix2D((540, 1006), -4.1 * sin(pi * u), scale)
    a = cv.warpAffine(mask, M, (W, H))
    f = cv.warpAffine(fg, M, (W, H))
    for rad, b in [(6, 255), (24, 38)]:
        edge = cv.subtract(
            cv.dilate(a, cv.getStructuringElement(cv.MORPH_ELLIPSE, (rad, rad))), a
        )
        im = cv.add(
            im,
            mono(edge, (0.92, 0.94, 1)) if rad == 6 else mono(edge, (0.03, 0.04, 0.45)),
        )
    cv.copyTo(f, a, im)
    if j > 91:
        v = (j - 92) / 25.0
        for px in (278, 800):
            m = M @ np.array([px, 992, 1])
            flare(
                im,
                *m,
                178 * scale,
                0.85 * (0.61 + 0.28 * cos(j * 0.45) + v),
                (0.04, 0.08, 1.0)
            )
    if 98 <= j <= 108:
        y = int(320 + 134 * (j - 98))
        rectglow(im, y)
        sl = slice(max(0, y - 185), y)
        im[sl] = cv.addWeighted(im[sl], 0.44, edges(im[sl]), 1.0, 0)
    return im
