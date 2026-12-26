import moderngl as gl, numpy as np, cv2 as cv
from scipy.spatial import Delaunay


class Glass:
    def __init__(self, C, W, H):
        rng = np.random.default_rng(42)
        # two concentric fracture patterns, shared edges, tighter around strike
        r = [0.035, 0.10, 0.235, 0.44, 0.74, 1.05, 1.45, 2.1, 3.0]
        pts = [[0, 0]]
        for j, rad in enumerate(r):
            for i in range(24):
                a = (i + rng.uniform(-0.34, 0.34)) * np.pi / 12
                pts.append(
                    np.array([np.cos(a), np.sin(a)]) * rad * rng.uniform(0.78, 1.14)
                )
        xy = np.float32(pts)
        v = []
        for ids in Delaunay(xy).simplices:
            f = xy[ids]
            center = f.mean(0)
            if abs(center[0]) > 1.3 or abs(center[1]) > 2.1:
                continue
            info = rng.random(3)
            for p, b in zip(f, np.eye(3)):
                v.append([*p, *center, *info, *b])
        self.C = C
        self.t = C.texture((W, H), 3)
        self.t.repeat_x = False
        self.t.repeat_y = False
        self.pr = C.program(
            vertex_shader="""#version 330
  in vec2 point,center;in vec3 rand,bary;out vec2 uv;out vec3 baryc;flat out vec3 nn;flat out float shift;uniform float anim,spin;
  void main(){
   float d=max(.01,length(center));float u=max(0.,anim-.036*d);
   float thrust=u*(.67+1.07*rand.x);
   float a=thrust*(rand.y-.5)*8.+spin*rand.y;
   float b=thrust*(rand.z-.5)*9.+spin*rand.x;
   vec3 X=vec3(cos(a),0,sin(a));vec3 Y=vec3(sin(b)*sin(a),cos(b),-sin(b)*cos(a));
   vec2 local=point-center;vec3 p=X*local.x+Y*local.y;
   p.xy+=center+normalize(center)*thrust*(.65+.46*rand.z);
   p.y+=thrust*thrust*.28;
   p.z+=thrust*.7;
   nn=cross(X,Y);shift=rand.x;baryc=bary;uv=point*vec2(.5,.28125)+.5;
   gl_Position=vec4(p.xy*vec2(1.,.5625),-.11*p.z,max(.1,1.-p.z));
  }""",
            fragment_shader="""#version 330
  in vec2 uv;in vec3 baryc;flat in vec3 nn;flat in float shift;out vec4 col;uniform sampler2D img;uniform float anim,spin;uniform vec3 tint;
  void main(){
   vec3 d=baryc/max(fwidth(baryc),vec3(.00001));float l=min(d.x,min(d.y,d.z));
   vec3 c=texture(img,clamp(uv+nn.xy*.16,.001,.999)).rgb;
   float glint=pow(abs(dot(nn,normalize(vec3(.64,.26,.75)))),30.);
   float rim=1.-smoothstep(.0,1.8,l);
   col=vec4(c*(.55+.45*abs(nn.z))+tint*(glint*1.6+pow(1.-abs(nn.z),4.)*.52)+rim*(tint*.75+.23)*(.4+shift)*min(1.,anim*13.+spin*4.),1.);
  }""",
        )
        self.va = C.vertex_array(
            self.pr,
            [
                (
                    C.buffer(np.float32(v)),
                    "2f 2f 3f 3f",
                    "point",
                    "center",
                    "rand",
                    "bary",
                )
            ],
        )
        self.fb = C.simple_framebuffer((W, H))
        self.W = W
        self.H = H

    def burst(self, x, y, u, tint=(1, 0.62, 0.48), spin=0):
        self.t.write(x.tobytes())
        self.t.use(0)
        self.fb.use()
        self.fb.clear()
        self.pr["anim"].value = u
        self.pr["spin"].value = spin
        self.pr["tint"].value = tint[::-1]
        self.C.enable(gl.DEPTH_TEST)
        self.va.render()
        self.C.disable(gl.DEPTH_TEST)
        out = np.frombuffer(self.fb.read(components=4), np.uint8).reshape(
            self.H, self.W, 4
        )
        cv.copyTo(out[:, :, :3].copy(), out[:, :, 3].copy(), y)
        return y
