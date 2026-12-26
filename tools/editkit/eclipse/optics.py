import cv2 as cv, moderngl as gl, numpy as np
from glass import Glass

W, H = 1080, 1920
cv.setNumThreads(3)
C = gl.create_standalone_context(backend="egl")
F = C.simple_framebuffer((W, H))
F.use()
glass = Glass(C, W, H)
pr = C.program(
    vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,0,1);}""",
    fragment_shader=open("optical.frag").read(),
)
quad = C.vertex_array(pr, [])
tex = [C.texture((W // i, H // i), 3) for i in [1, 4, 8]]
for k, name in enumerate(["src", "halo", "veil"]):
    pr[name].value = k
    tex[k].repeat_x = tex[k].repeat_y = False


def optical(
    x,
    j,
    angle=0,
    scale=1,
    distort=0,
    spin=0,
    blur=0,
    ca=0.0017,
    gain=1,
    flash=0,
    grain=0.034,
    leak=0,
    offset=(0.0, 0.0),
    swipe=(0.0, 0.0),
    color=(1.0, 0.89, 0.8),
    wave=0.0,
    streaks=0.0,
    printmix=0.0,
):
    for name, v in locals().copy().items():
        if name != "x":
            pr[name].value = v
    F.use()
    bright = cv.subtract(
        cv.resize(x, (W // 4, H // 4), interpolation=cv.INTER_AREA), (112, 112, 112, 0)
    )
    bloom = cv.GaussianBlur(bright, (15, 15), 2.65)
    wide = cv.GaussianBlur(cv.resize(bright, (W // 8, H // 8)), (31, 31), 7)
    for k, im in enumerate([x, bloom, wide]):
        tex[k].write(im.tobytes())
        tex[k].use(k)
    quad.render(vertices=3)
    return np.frombuffer(F.read(), np.uint8).reshape(H, W, 3).copy()


blend = C.program(
    vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2(gl_VertexID==1?2.:0.,gl_VertexID==2?2.:0.);gl_Position=vec4(uv*2.-1.,0,1);}""",
    fragment_shader=open("transitions.frag").read(),
)
other = C.texture((W, H), 3)
blend["past"].value = 0
blend["future"].value = 1
wipequad = C.vertex_array(blend, [])


def wipe(past, future, u, style):
    F.use()
    tex[0].write(past.tobytes())
    tex[0].use(0)
    other.write(future.tobytes())
    other.use(1)
    blend["style"].value = style
    blend["u"].value = u
    wipequad.render(vertices=3)
    return np.frombuffer(F.read(), np.uint8).reshape(H, W, 3).copy()
