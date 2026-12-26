# Thin helical strips with bright heads, additive falloff and real depth testing.
import moderngl as gl
import numpy as np


class Ribbons:
    def __init__(self, C):
        self.C = C
        self.pr = C.program(
            vertex_shader="""#version 330
  uniform mat4 M; uniform float frame,flip,sweep;uniform int mode;
  out float edge,along,light; flat out int num;
  void main(){
   int i=gl_InstanceID;num=i;float h=float(i);
   float t=float(gl_VertexID/2)/152.;
   edge=float(gl_VertexID%2)*2.-1.;along=t;
   float f=frame/60.;float n=mod(h,5.);float side=floor(h/5.);
   float a=side*3.14159+f*5.15+n*.07-t*(2.88+.24*n);
   float rad=3.0+.083*n+.14*sin(a*2.+f*4.);
   vec3 p=vec3(rad*cos(a),.90+.56*sin(a+f*3.4+side)+.096*n,rad*sin(a));
   if(mode==0){
    p.xz*=1.32;p.y+=.97+.54*cos(a*.9+f);
   }
   if(mode==2){
    p=vec3((side*2.-1.)*(2.24+n*.36),.22+n*.39+.1*sin(t*4.+f*2.),9.-26.*t);
    p.x+=.26*sin(p.z*.24+f*3.);
   }
   float size=(i%5==1?.132:.061)*(.25+.75*sweep);
   p.y+=size*edge;
   light=(.56+.44*sin(9.*f+n))*sweep;
   gl_Position=M*vec4(p.x,p.y*flip,p.z,1.);
  }""",
            fragment_shader="""#version 330
  in float edge,along,light;flat in int num;uniform vec3 hue;uniform float flip;
  out vec4 col;
  void main(){
   float x=abs(edge),tail=pow(1.-along,1.58)*smoothstep(0.,.02,along);
   float strength=light*tail*(flip<0.?.43:1.);
   vec3 tint=mix(hue,vec3(1),float(num%5==0)*.62);
   col=vec4((tint*(.61*exp(-5.*x)+.09*(1.-x))+mix(tint,vec3(1),.47)*exp(-21.*x)*2.8)*strength,0.);
  }""",
        )
        self.va = C.vertex_array(self.pr, [])

    def draw(self, M, i, flip, mode, hue):
        sweep = 0
        for lo, hi in [
            (2, 42),
            (177, 245),
            (252, 300),
            (374, 429),
            (510, 556),
            (592, 714),
            (723, 768),
            (842, 894),
            (918, 971),
        ]:
            if lo <= i < hi:
                sweep = min(1.0, (i - lo) / 11.0, (hi - i) / 12.0)
        if not sweep:
            return
        for k, v in [
            ("flip", flip),
            ("frame", i),
            ("mode", mode),
            ("sweep", sweep),
            ("hue", hue),
        ]:
            self.pr[k].value = v
        self.pr["M"].write(M.T.astype("f4").tobytes())
        self.C.enable(gl.BLEND)
        self.C.blend_func = gl.ONE, gl.ONE
        self.C.fbo.depth_mask = False
        self.va.render(mode=gl.TRIANGLE_STRIP, vertices=306, instances=10)
        self.C.fbo.depth_mask = True
        self.C.disable(gl.BLEND)
