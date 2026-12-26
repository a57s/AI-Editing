"""Model-independent OpenGL studio. No changes inside the archived project."""

from pathlib import Path
import math
import sys
import cv2 as cv
import moderngl as gl
import numpy as np
from PIL import Image
from .model import meshes

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "eclipse"


def context():
    errors = []
    for engine in (
        ["egl", None] if sys.platform.startswith("linux") else [None, "egl"]
    ):
        try:
            return gl.create_standalone_context(
                require=330, **({"backend": engine} if engine else {})
            )
        except Exception as ex:
            errors.append(str(ex))
    raise RuntimeError(
        "OpenGL 3.3 fehlt. Für ein Video ohne 3D --clip verwenden. "
        + " / ".join(errors)
    )


def unit(a):
    return a / max(np.linalg.norm(a), 1.0e-9)


def prepare(g, cache):
    from trimesh.visual.material import SimpleMaterial

    mat = getattr(g.visual, "material", None)
    if isinstance(mat, SimpleMaterial):
        mat = mat.to_pbr()

    def field(name, default):
        x = getattr(mat, name, None)
        return default if x is None else x

    im = field("baseColorTexture", None)
    factor = np.array(
        field(
            "baseColorFactor",
            [255, 255, 255, 255] if im is not None else [154, 157, 164, 255],
        ),
        dtype="f4",
    )
    if factor.max() > 1:
        factor /= 255
    if len(factor) == 3:
        factor = np.append(factor, 1.0)
    mr = (float(field("metallicFactor", 0.27)), float(field("roughnessFactor", 0.51)))
    emit = tuple(float(i) for i in field("emissiveFactor", [0, 0, 0]))
    col = np.tile(factor, (len(g.vertices), 1))
    if getattr(g.visual, "kind", None) in ("vertex", "face"):
        col = np.asarray(g.visual.vertex_colors, dtype="f4") / 255.0
    uv = getattr(g.visual, "uv", None)
    if uv is None:
        uv = np.zeros((len(col), 2))
    import hashlib

    key = id(im)
    if key not in cache:
        tex = (
            Image.new("RGBA", (1, 1), "white")
            if im is None
            else im.convert("RGBA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        )
        tex.thumbnail((2048, 2048))
        cache[key] = (tex, hashlib.sha256(tex.tobytes()).digest(), im)
    tex, token, _ = cache[key]
    return tex, token, mr, emit, col, uv


class Stage:
    def __init__(self, path, w, h, up, yaw):
        parts, self.info = meshes(path, up, yaw)
        self.w = w
        self.h = h
        builtin = (
            Path(path).resolve() == (OLD / "car.glb").resolve()
            and up == "Y"
            and yaw == 0
        )
        size = np.array(self.info["render_dimensions"])
        self.center = np.array([0.0, size[1] / 2, 0.0])
        self.size = size
        self.radius = np.linalg.norm(size) * 0.5
        c = self.c = context()
        self.main = c.simple_framebuffer((w, h), samples=min(c.max_samples, 4))
        self.out = c.simple_framebuffer((w, h))
        self.ref = c.texture((w // 2, h // 2), 4)
        self.ref.repeat_x = self.ref.repeat_y = False
        self.mirror = c.framebuffer([self.ref], c.depth_renderbuffer(self.ref.size))
        self.mesh = c.program(
            vertex_shader=(HERE / "generic.vert").read_text(),
            fragment_shader=(HERE / "generic.frag").read_text(),
        )
        self.bg = c.program(
            vertex_shader="""#version 330
  out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,0,1);}""",
            fragment_shader=(OLD / "space.frag").read_text(),
        )
        self.quad = c.vertex_array(self.bg, [])

        def tx(arr):
            t = c.texture(
                arr.shape[1::-1],
                arr.shape[2],
                arr.tobytes(),
                dtype="f4" if arr.dtype == np.float32 else "f1",
            )
            t.build_mipmaps()
            return t

        rng = np.random.default_rng(42)
        dust = sum(
            cv.resize(
                rng.standard_normal((n, n), dtype="f4"),
                (512, 512),
                interpolation=cv.INTER_CUBIC,
            )
            * 0.65**i
            for i, n in enumerate([8, 16, 32, 64, 128, 256, 512])
        )
        dust = np.block([[dust, dust[:, ::-1]], [dust[::-1], dust[::-1, ::-1]]])
        self.maps = []
        for k, (pr, key, file) in enumerate(
            [
                (self.mesh, "hd", "studio.hdr"),
                (self.bg, "asph", "diff.jpg"),
                (self.bg, "normalmap", "nor_gl.jpg"),
                (self.bg, "dust", "noise"),
                (self.bg, "mir", "ref"),
            ],
            1,
        ):
            if file == "ref":
                tex = self.ref
            elif file == "noise":
                tex = tx(np.clip(0.5 + 0.154 * dust, 0, 1)[:, :, None])
            else:
                tex = tx(cv.imread(str(OLD / file), -1)[:, :, ::-1])
            self.maps.append(tex)
            pr[key].value = k
            tex.use(k)
        self.groups = []
        groups = {}
        cache = {}
        import hashlib

        for i, g in enumerate(parts):
            im, token, mr, emit, col, uv = prepare(g, cache)
            tag = 0
            if builtin:
                if "CarPaint" in str(getattr(g.visual.material, "name", "")):
                    col[:, :3] = [0.275, 0.305, 0.36]
                if i == 162:
                    tag = 1
                if i == 6:
                    tag = 2
            key = (token, im.size, mr, emit, tag)
            if key not in groups:
                groups[key] = [tx(np.asarray(im)), []]
            center = g.bounds.mean(0) - self.center
            # Direct each submesh away from the original centre. A single mesh stays intact.
            direction = (
                unit(
                    center + np.array([0.008 * math.cos(i), 0.01, 0.008 * math.sin(i)])
                )
                * self.radius
                * 0.7
                if len(parts) > 1
                else np.zeros(3)
            )
            direction[1] = abs(direction[1])
            chunk = np.c_[
                g.vertices, g.vertex_normals, np.tile(direction, (len(col), 1)), uv, col
            ].astype("f4")
            groups[key][1].append(chunk[g.faces.ravel()])
        for (_, _, mr, emit, tag), (tex, chunks) in groups.items():
            v = c.buffer(np.concatenate(chunks))
            vao = c.vertex_array(
                self.mesh, [(v, "3f 3f 3f 2f 4f", "p", "n", "dir", "uv", "color")]
            )
            self.groups.append((tex, vao, mr, emit, tag))

    def render(self, t, yaw, pitch, roll, zoom, room, hue, power, parts):
        from math import sin, cos, radians

        c = self.c
        w, h = self.w, self.h
        a, b, r = map(radians, (yaw, pitch, roll))
        z = np.array([sin(a) * cos(b), sin(b), cos(a) * cos(b)])
        x = unit(np.cross([0, 1, 0], z))
        x = x * cos(r) + np.cross(z, x) * sin(r)
        y = np.cross(z, x)
        R = np.array([x, y, z])
        f = 1.84
        # Fit every corner of the rotated bounding box using its actual depth.
        corners = (
            np.array([[x, y, z] for x in [-1, 1] for y in [-1, 1] for z in [-1, 1]])
            * 0.5
            * self.size
            @ R.T
        )
        dist = (
            corners[:, 2]
            + 1.16 * np.maximum(abs(corners[:, 0]) * f * h / w, abs(corners[:, 1]) * f)
        ).max()
        dist = max(dist / zoom, self.radius * 1.14) + parts * 0.78 * self.radius
        eye = self.center + z * dist
        M = np.eye(4)
        M[:3, :3] = R
        M[:3, 3] = -R @ eye
        M = (
            np.array(
                [
                    [f * h / w, 0, 0, 0],
                    [0, f, 0, 0],
                    [0, 0, -1.001, -0.07],
                    [0, 0, -1, 0],
                ]
            )
            @ M
        )
        for pr in [self.mesh, self.bg]:
            pr["eye"].value = tuple(eye)
            pr["hue"].value = hue
            pr["j"].value = t * 30
            pr["power"].value = power
        self.bg["mode"].value = room
        self.bg["lamps"].value = 0.0
        self.bg["back"].value = tuple(unit(np.array([-eye[0], 0.0, -eye[2]])))
        self.bg["inv"].write(np.linalg.inv(M).T.astype("f4").tobytes())
        self.mesh["M"].write(M.T.astype("f4").tobytes())
        self.mesh["parts"].value = parts
        for fb, flip in [(self.mirror, -1.0), (self.main, 1.0)]:
            fb.use()
            fb.clear()
            if flip > 0:
                c.disable(gl.DEPTH_TEST)
                self.quad.render(vertices=3)
            c.enable(gl.DEPTH_TEST)
            self.mesh["flip"].value = flip
            for tex, vao, mr, em, tag in self.groups:
                self.mesh["tag"].value = tag
                self.mesh["mr"].value = mr
                self.mesh["emit"].value = em
                tex.use(0)
                vao.render()
        c.copy_framebuffer(self.out, self.main)
        return (
            np.frombuffer(self.out.read(components=3), dtype=np.uint8)
            .reshape(h, w, 3)[::-1, :, ::-1]
            .copy()
        )
