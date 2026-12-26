#version 330
in vec2 q;uniform mat4 inv;uniform vec3 eye,hue,back;uniform float j,power,lamps;
uniform int mode;uniform sampler2D mir,asph,normalmap,dust;out vec4 col;
const vec3 ice=vec3(.58,.78,1.);
float noise(vec2 p){return texture(dust,p).r;}
vec3 film(vec3 c){c=max(c,vec3(0));return sqrt(clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.));}
vec3 sky(vec3 r){
 float t=j/30.;
 vec3 N=back;
 vec3 D=eye+r*((8.5-dot(eye,N))/max(.001,dot(r,N)));
 vec2 uv=vec2(dot(D,cross(N,vec3(0,1,0))),D.y);
 float fog=noise(uv*.059+vec2(.027*t,0.))*.81+noise(uv*.16-vec2(.041*t,0.))*.19;
 float y=max(.0,uv.y);
 float f=.4+fog*fog*3.;
 float radius=4.15+.14*sin(j*.36);
 float L=length(uv-vec2(0.,2.34));
 float dist=abs(L-radius);
 vec3 color=vec3(.0013,.0019,.003);
 color+=ice*.032*exp(-.24*y)*f*power;
 color+=hue*(.045+.64*exp(-.65*abs(uv.x)))*f*exp(-.32*y)*power;
 if(mode==1 ||mode==3){
  color+=hue*power*f*(.32*exp(-dist*1.2)+.55*exp(-dist*5.));
  color*=mix(.16,1.,smoothstep(radius-.28,radius+.06,L));
  color+=hue*power*7.*(1.-smoothstep(.068,.095,dist));
  float theta=atan(uv.x,uv.y-2.34);
  float unroll=pow(max(0.,cos(theta*3.-t*6.)),6.);
  color+=hue*power*(.34+unroll)*exp(-abs(L-radius-.52)*105.)*smoothstep(.26,.64,sin(theta*116.+.02));
  color+=mix(hue,ice,.65)*power*unroll*(1.9*exp(-abs(L-radius+.03)*13.)+.6*exp(-abs(L-radius+.33)*90.));
  color+=hue*power*(.86*exp(-abs(L-radius-.32)*180.));
 }
 if(mode==2){
  float k=1./max(.00001,abs(r.x));
  vec3 wall=eye+r*((6.-sign(r.x)*eye.x)*k);
  vec3 ceilp=eye+r*((5.-eye.y)/max(.00001,r.y));
  float fall=exp(-abs(wall.z)*.035);
  float z=wall.z+t*24.;
  float top=ceilp.z+t*24.;
  float h=wall.y;
  color=ice*(.006+.063*fog);
  if(h<5.){
   color+=vec3(.019)*(.55+.35*sin(z*1.25))*fall;
   color+=hue*fall*(3.*(1.-smoothstep(.035,.07,abs(h-1.05)))+exp(-abs(h-1.05)*2.)*.54);
   color+=ice*fall*.8*smoothstep(.90,.96,cos(z*1.25))*smoothstep(1.7,2.,h);
   color*=.45+.55*smoothstep(.005,.12,abs(fract(z*.2)-.5));
  }else{
   float strip=abs(abs(ceilp.x)-2.5);
   color+=ice*exp(-abs(ceilp.z)*.028)*((1.-smoothstep(.17,.24,strip))*3.+.16*exp(-strip));
   color+=hue*(.02+.1*smoothstep(.75,.95,cos(top*2.5)));
   color*=.35+.65*smoothstep(.0,.09,abs(fract(top*.2)-.5));
  }
  color+=ice*.34*exp(-abs(h-1.6)*11.)*smoothstep(-.5,.4,sin(z*.86))*fall;
  color+=hue*.26*exp(-abs(r.y)*6.)*f;
 }
 return film(color);
}
void main(){
 vec4 z=inv*vec4(q,1.,1.);vec3 r=normalize(z.xyz/z.w-eye);
 vec3 c;
 if(r.y>=-.00001)c=sky(r);
 else{
   vec2 p=eye.xz-eye.y*r.xz/r.y;
   float mov=mode==2?j*.8:0.;
   vec2 uv=(p+vec2(0.,mov))*.256;
   vec2 a=texture(normalmap,uv).xy*2.-1.;
   vec2 b=texture(normalmap,uv*.23).xy*2.-1.;
   float grit=texture(asph,uv).g;
   float wet=smoothstep(.28,.65,noise(uv*.45));
   vec2 off=(a*.64+b*.24)*(.38+.45*wet);
   vec3 rr=normalize(vec3(r.x+off.x*.28,abs(r.y+off.y*.37),r.z));
   vec3 env=sky(rr);
   vec4 mirror=texture(mir,q*.5+.5+off*vec2(.036,.16));
   float ao=smoothstep(.76,1.35,max(abs(p.x),abs(p.y)*.45));
   float feet=length(vec2(abs(p.x)-.856,abs(p.y-.105)-1.456));
   float fres=pow(max(0.,1.+r.y),2.7);
   c=mix(env,mirror.rgb,mirror.a)*(.14+fres*.54+.22*wet)*(.57+grit);
   c+=grit*(ice*.14+hue*.055)*power;
   c*=mix(.12,1.,ao)*smoothstep(.01,.5,feet);
   float beam=exp(-abs(abs(p.x)-.65)*(6.-min(4.,abs(p.y)*.6)))*smoothstep(2.,2.7,abs(p.y));
   c+=beam*lamps*(p.y<0.||mode==1?hue:ice)*(.55+off.y)*(.24+.54*wet)*exp(-.17*abs(p.y));
   if(mode==2)c+=smoothstep(.052,.031,abs(abs(p.x)-2.))*.44;
   c=mix(c,env,smoothstep(.0,.998,exp(14.*r.y)));
 }
 col=vec4(c,1.);
}
