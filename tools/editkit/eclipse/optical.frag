#version 330
in vec2 uv;uniform float wave,streaks,printmix;uniform sampler2D src,halo,veil;uniform float angle,scale,distort,spin,blur,ca,gain,flash,grain,j,leak;uniform vec2 offset,swipe;uniform vec3 color;out vec4 col;
vec2 aspect=vec2(.5625,1.);
float hash(vec2 p){vec3 a=fract(p.xyx*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec2 mir(vec2 p){return 1.-abs(mod(p,2.)-1.);}
void main(){
 vec2 d=(uv-.5)*aspect;
 vec2 r=rot(angle)*d/scale;
 float len=length(d);
 r*=1.+distort*dot(d,d);
 float line=0.;
 if(wave>0.){
   float w=len-wave*.68;line=exp(-abs(w)*50.)*(1.-wave);
   r*=1.+line*.192;
 }
 vec2 p=r/aspect+.5+offset;vec2 ab=ca*r/aspect;
 vec2 b=(blur*r+spin*vec2(r.y,-r.x))/aspect+swipe;
 vec3 c=vec3(0);
 if(dot(b,b)>.0000006){
  float t=hash(gl_FragCoord.xy+j);
  for(int k=0;k<11;k++)c+=texture(src,mir(p+b*((float(k)+t)/11.-.5))).bgr;
  c/=11.;
 }else c=texture(src,mir(p)).bgr;
 if(ca>.00001){
  vec3 c1=texture(src,mir(p+ab)).bgr,c2=texture(src,mir(p-ab)).bgr;
  c.rb=mix(c.rb,vec2(c1.r,c2.b),.66);
 }
 vec3 glow=texture(halo,mir(p)).bgr*.48+texture(veil,mir(p)).bgr*.47;
 c+=glow*(1.-c*.61);
 c=(c-.17)*1.046+.17;
 if(streaks>.0){
   float a=atan(d.x,d.y);
   float seed=hash(vec2(floor(330.*a),3.7));
   float speed=fract(seed*11.3+j*.039);
   float trail=pow(max(0.,1.-abs(speed-len*1.64)*5.),3.);
   float stripe=step(.82,seed)*pow(abs(cos(a*730.)),8.);
   c+=color*stripe*trail*smoothstep(.156,.44,len)*streaks;
 }
 c+=color*line*.19;
 if(printmix>0.){
   float f=dot(c,vec3(.29,.57,.14));vec2 p=gl_FragCoord.xy*.115;
   float dots=length(fract(rot(.52)*p)-.5);
   float val=smoothstep(.0,.08,f*1.46-dots);
   vec3 ink=mix(vec3(.015,.021,.029),vec3(.95,.024,.002),val);
   ink=mix(ink,vec3(1.,.967,.9),smoothstep(.42,.52,f+val*.06));
   c=mix(c,ink,printmix);
 }
 c*=gain;
 float v=1.-smoothstep(.215,.696,len)*.42;
 c*=v;
 float g=hash(gl_FragCoord.xy+vec2(j*141.,j*23.))-.5;
 c+=g*grain;
 c+=color*flash+vec3(1.,.15,.023)*leak*exp(-abs(uv.x+.38*uv.y-1.2)*4.5);
 col=vec4(c.bgr,1.);
}
