#version 330
in vec2 uv;out vec4 col;
uniform sampler2D past,future;uniform float u;uniform int style;
const vec2 ar=vec2(.5625,1.);
vec2 mir(vec2 p){return 1.-abs(mod(p,2.)-1.);}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
 float h=u*u*(3.-2.*u);float power=4.*h*(1.-h);
 vec2 p=(uv-.5)*ar,a=uv,b=uv;
 float l=length(p);
 float edge=0.,m=0.;
 vec3 tint=vec3(1.,.165,.026);
 if(style==1){
   float stripe=floor(uv.y*5.);
   float s=mod(stripe,2.)*2.-1.;
   float k=smoothstep(.03*stripe,.91+.022*stripe,u);
   a.x+=s*k;b.x-=s*(1.-k);
   edge=(s<0.?uv.x:1.-uv.x)-k;
   m=1.-smoothstep(-.012,.012,edge);
 }else if(style==2){
   float r=h*.8-.083;
   edge=l-r;
   m=1.-smoothstep(-.022,.022,edge);
   a=rot(-h*.91)*p*(1.-h*.83)/ar+.5;
   b=rot((1.-h)*.82)*p*(1.+(1.-h)*.69)/ar+.5;
   tint=vec3(.4,.84,1.);
 }else if(style==3){
   float strip=floor((uv.x+.265*uv.y)*11.);
   float v=sin(strip*42.1)*.067;
   edge=uv.y*.73+uv.x*.27-h*1.35+.143+v;
   a.y+=h*(.2+v*1.4);
   b.y-=(1.-h)*(.2+v*1.4);
   m=smoothstep(-.009,.014,-edge);
 }else if(style==4){
   float k=smoothstep(.06,.97,h);
   a.x+=k;b.x-=1.-k;
   edge=1.-uv.x-k;
   m=1.-smoothstep(-.11,.11,edge);
 }else{
   edge=abs(p.y+.32*p.x)+.05-.72*h;
   m=1.-smoothstep(-.012,.012,edge);
   a=rot(.26*h)*p*(1.-h*.3)/ar+.5;
   b=rot(-.26*(1.-h))*p*(.7+.3*h)/ar+.5;
 }
 vec3 c=mix(texture(past,mir(a)).bgr,texture(future,mir(b)).bgr,m);
 c+=power*(tint*exp(-abs(edge)*32.)*.88+exp(-abs(edge)*310.)*1.08);
 col=vec4(c.bgr,1.);
}
