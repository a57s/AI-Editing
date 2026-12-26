import os, sys, cv2 as cv, numpy as np, moderngl as m
from PIL import Image
from math import *
from mesh import load

cv.setNumThreads(3)
W = int(os.environ.get("WIDTH", 1080))
H = W * 16 // 9
C = m.create_standalone_context(backend="egl")
from trails import Ribbons

ribbons = Ribbons(C)
AA = C.simple_framebuffer((W, H), samples=4)
out = C.simple_framebuffer((W, H))
refl = C.texture((W // 2, H // 2), 4)
refl.repeat_x = refl.repeat_y = False
MF = C.framebuffer([refl], C.depth_renderbuffer(refl.size))
car = C.program(
    vertex_shader=open("vehicle.vert").read(),
    fragment_shader=open("vehicle.frag").read(),
)
bg = C.program(
    vertex_shader="""#version 330
out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,0,1);}""",
    fragment_shader=open("space.frag").read(),
)
quad = C.vertex_array(bg, [])


def texture(x):
    if isinstance(x, str):
        x = cv.imread(x, -1)[:, :, ::-1]
    if isinstance(x, Image.Image):
        x = np.array(x.convert("RGB"))
    tx = C.texture(
        x.shape[1::-1],
        x.shape[2],
        x.tobytes(),
        dtype="f4" if x.dtype == np.float32 else "f1",
    )
    tx.build_mipmaps()
    return tx


rng = np.random.default_rng(413)
field = np.zeros((1024, 1024), np.float32)
for i in range(8):
    n = 7 * 2**i
    field += (
        cv.resize(
            rng.standard_normal((n, n), dtype="f4"),
            (1024, 1024),
            interpolation=cv.INTER_CUBIC,
        )
        * 0.65**i
    )
dust = np.clip(field * 0.145 + 0.5, 0, 1)[:, :, None]
slots = [
    (car, "hd", texture("studio.hdr")),
    (bg, "asph", texture("diff.jpg")),
    (bg, "normalmap", texture("nor_gl.jpg")),
    (bg, "dust", texture(dust)),
    (bg, "mir", refl),
]
groups = {}
ao = np.load("ao.npy")
q = 0
for idx, i, g in load():
    mat = g.visual.material
    if i == 6 and "em" not in groups:
        em = mat.emissiveTexture
    if i not in groups:
        groups[i] = [
            texture(mat.baseColorTexture or Image.new("RGB", (1, 1), "#777777")),
            [],
        ]
    x, y, z = g.bounds.mean(0) * 100
    side = 1 if x > 0 else -1
    motion = (0, 0, 0, 0)
    if idx >= 260:
        motion = (side * 2.7, 0.58, 0.67 * np.sign(z), 0.18 + 0.056 * side)
    elif idx == 157:
        motion = (0, 3.8, 0.7, 0.88)
    elif 158 <= idx <= 163:
        motion = (0, 0.34, 3.2, 0.96)
    elif idx in (0, 3, 4, 5, 6, 7):
        motion = (0, 2.4, 0, 0.49)
    elif idx != 164 and abs(x) > 0.61:
        motion = (side * 2.3, 1.08, 0, 0.68)
    elif idx != 164:
        motion = (0, 1.65, -0.45, 0.1)
    N = len(g.vertices)
    groups[i][1].append(
        np.c_[
            g.vertices * 100,
            g.vertex_normals,
            np.tile(motion, (N, 1)),
            g.visual.uv if g.visual.uv is not None else np.zeros((N, 2)),
            ao[q : q + N],
        ][g.faces.ravel()]
    )
    q += N
slots.append((car, "em", texture(em)))
for k, (pr, name, tx) in enumerate(slots, 1):
    tx.use(k)
    pr[name].value = k
cars = [
    (
        i,
        tx,
        C.vertex_array(
            car,
            [
                (
                    C.buffer(np.vstack(v).astype("f4")),
                    "3f 3f 4f 2f 1f",
                    "p",
                    "n",
                    "motion",
                    "uv",
                    "ao",
                )
            ],
        ),
    )
    for i, (tx, v) in groups.items()
]


def unit(x):
    return x / np.linalg.norm(x)


def frame(
    j,
    a,
    d,
    y,
    roll=0,
    mode=1,
    target=(0, 0.95, 0),
    lens=1.88,
    power=1.0,
    lamps=1.0,
    hue=None,
    index=0,
):
    if hue == None:
        hue = (1, 0.009, 0.002) if mode in [1, 2] else (0.36, 0.68, 1.0)
    a, roll = map(radians, (a, roll))
    eye = np.array([sin(a) * d, y, cos(a) * d])
    z = unit(eye - target)
    x = unit(np.cross([0, 1, 0], z))
    x = x * cos(roll) + np.cross(z, x) * sin(roll)
    R = np.array([x, np.cross(z, x), z])
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = -R @ eye
    M = (
        np.array(
            [
                [lens * H / W, 0, 0, 0],
                [0, lens, 0, 0],
                [0, 0, -1.002, -0.1001],
                [0, 0, -1, 0],
            ]
        )
        @ M
    )
    for pr in [car, bg]:
        pr["eye"].value = tuple(eye)
        pr["hue"].value = hue
        pr["j"].value = j
        pr["mode"].value = mode
        pr["lamps"].value = lamps
        pr["power"].value = power
    bg["back"].value = tuple(unit(np.array([-eye[0], 0.0, -eye[2]])))
    car["M"].write(M.T.astype("f4").tobytes())
    bg["inv"].write(np.linalg.inv(M).T.astype("f4").tobytes())
    for flip, fb in [(-1, MF), (1, AA)]:
        fb.use()
        fb.clear(0, 0, 0, 0)
        if flip == 1:
            C.disable(m.DEPTH_TEST)
            quad.render(vertices=3)
        C.enable(m.DEPTH_TEST)
        car["flip"].value = flip
        for i, tx, va in cars:
            car["id"].value = i
            tx.use()
            va.render()
        ribbons.draw(M, index, flip, mode, hue)
    C.copy_framebuffer(out, AA)
    points = (
        np.array(
            [
                [x, y, z, 1]
                for x, y, z in [
                    (-0.636, 0.877, 2.25),
                    (0.636, 0.877, 2.25),
                    (-0.713, 0.72, -2.105),
                    (0.713, 0.72, -2.105),
                    (0, 0.88, 2.32),
                ]
            ]
        )
        @ M.T
    )
    frame.anchors = np.c_[
        points[:, 0] / points[:, 3] * 0.5 + 0.5,
        0.5 - points[:, 1] / points[:, 3] * 0.5,
        points[:, 3],
    ]
    return (
        np.frombuffer(out.read(components=3), dtype="uint8")
        .reshape(H, W, 3)[::-1, :, ::-1]
        .copy()
    )
