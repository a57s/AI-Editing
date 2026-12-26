#version 330
uniform int tag;in vec3 P,Q,N;in vec2 U;in vec4 V;out vec4 col;
uniform vec3 eye,hue,emit;uniform vec2 mr;uniform sampler2D tex,hd;
uniform float flip,j,power;
vec3 film(vec3 c){c=max(c,vec3(0));return sqrt(clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.));}
void main(){
 vec3 v=normalize(eye*vec3(1.,flip,1.)-Q);
 vec3 n=normalize(N);vec3 r=reflect(-v,n);
 vec4 d=texture(tex,U)*V;
 if(d.a<.12)discard;
 float f=pow(1.-clamp(abs(dot(n,v)),0.,1.),4.);
 float t=j/30.;
 float a=atan(r.z,r.x)+t*.72+Q.x*.14;
 vec3 ice=vec3(.69,.85,1.);
 vec3 env=textureLod(hd,vec2(.5+a/6.2831853,acos(clamp(r.y,-1.,1.))/3.1416),2.+mr.y*4.).rgb;
 env=min(env,vec3(9.))*.14*ice+.045*ice;
 env+=ice*(1.15*smoothstep(.93,.99,cos(3.*a+2.*r.y))*smoothstep(.0,.56,r.y)+
     .72*exp(-abs(r.y-.24)*24.)*smoothstep(-.4,.2,cos(a*3.)));
 env+=hue*(.86*pow(max(0.,cos(a*2.)),12.)+.48*exp(-abs(r.y-.08)*6.)+.04);
 float key=.29+.55*max(0.,dot(n,normalize(vec3(.38,1.,.51))))+.09*abs(n.z);
 vec3 albedo=d.rgb*d.rgb;
 vec3 c=key*albedo*(.97-.63*mr.x)+env*(.038+mr.x*(albedo*.56+.043)+.28*f)*(.97-.48*mr.y);
 c+=hue*(.34*f+.06*max(0.,-n.z));
 c*=power*mix(.44,1.,smoothstep(.0,.36,Q.y));
 if(tag==1&&P.z>2.0) {
  float dist=length(vec2(abs(P.x)-.63,P.y-.87));
  if(dist<.115)c+=ice*(4.*(1.-smoothstep(.004,.008,abs(dist-.084)))+2.*(1.-smoothstep(.018,.034,dist)));
 }
 if(tag==2&&P.z< -2.13&&abs(P.x)>.55&&abs(P.y-.714)<.043)c+=vec3(1.,.006,.002);
 col=vec4(film(c+emit),1);
}
