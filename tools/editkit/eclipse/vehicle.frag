#version 330
in vec3 P,N,Q;in vec2 U;in float AO,energy;
uniform sampler2D tex,hd,em;uniform int id,mode;uniform vec3 eye,hue;
uniform float flip,j,power,lamps;out vec4 col;
const float pi=3.14159265;
vec3 film(vec3 c){c=max(c,vec3(0));return sqrt(clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.));}
void main(){
 vec3 v=normalize(eye*vec3(1.,flip,1.)-Q),n=normalize(N),r=reflect(-v,n);
 float a=atan(r.z,r.x),t=j/30.;
 vec3 d=texture(tex,U).rgb;
 float A=clamp(AO*1.23,.08,1.);float f=pow(1.-clamp(abs(dot(n,v)),0.,1.),4.);
 float theta=a+.87*t-.16*Q.z;
 vec2 coords=vec2(.5+theta/6.2831853,acos(clamp(r.y,-1.,1.))/pi);
 vec3 studio=min(textureLod(hd,coords,(id==5?2.7:4.15)).rgb,vec3(24.));
 vec3 ice=vec3(.69,.84,1.);
 vec3 env=(.09*studio+.015)*ice*smoothstep(-.43,.28,r.y);
 float str=cos(theta*3.+r.y*2.);
 env+=ice*(1.85*smoothstep(.953,.99,str)*smoothstep(.2,.6,r.y)+
       .95*exp(-abs(r.y-.23)*27.)*smoothstep(-.4,.2,str));
 vec3 pt=Q+r*(5.-Q.y)/max(r.y,.001);
 float lines=smoothstep(.94,.99,cos((pt.z+t*18.)*2.));
 if(mode==2)env+=ice*lines*smoothstep(.3,.39,r.y)*1.6;
 float beam=pow(max(0.,cos(2.*theta+.7)),12.);
 env+=hue*(beam*.72+.24*exp(-abs(r.y-.04)*6.)+.05)*(.6+power);
 if(mode==2)env+=hue*.56*smoothstep(.93,.99,cos(14.*r.y+Q.y*2.))*smoothstep(.6,.9,abs(r.x));
 vec3 key=vec3(.66,.8,1.)*(.06+.34*max(0.,n.y)+.08*max(0.,n.x)+.055*abs(n.z));
 key+=hue*.12*max(0.,-n.z+.1);
 vec3 base=d*d;
 vec3 c=key*base+env*(.018+.15*f);
 if(id==4)c=vec3(.125,.14,.172)*key+env*(.082+.36*f);
 if(id==5)c=vec3(.001,.002,.003)+env*(.041+.35*f);
 if(id==0||id==3||id==2)c=base*(key*.74+env*.18)+env*(.026+.14*f);
 if(id==1||id==9)c=base*key*.31+env*(.006+.026*f);
 if(id==7||id==8)c=base*(key+env*.45)+env*(.012+.14*f);
 if(id==6)c=base*(key+env*.072)+env*.04;
 c*=A*A;
 float rim=pow(clamp(1.-abs(dot(n,v)),0.,1.),4.);
 c+=hue*(.1+power)*rim*max(.1,A)*.32;
 c*=power;
 c*=mix(.53,1.,smoothstep(.0,.44,P.y));
 if(id==4)c+=ice*.21*pow(max(0.,cos(P.z*1.67+P.x*.94+j*.18+P.y*.73)),25.)*power*max(.063,f)*A;
 if(id==6){
   vec3 e=texture(em,U).rgb;
   c+=e*e*lamps*vec3(2.,1.12,1.)*.88;
 }
 if(id==5&&P.z>2.10&&abs(P.x)>.48&&abs(P.x)<.84&&P.y>.76&&P.y<1.12){
   vec2 xy=vec2(abs(P.x)-.6355,P.y-.876);
   float rd=length(xy);
   if(rd<.126){
     float ring=1.-smoothstep(.004,.0065,abs(rd-.085));
     float center=1.-smoothstep(.017,.027,rd);
     float bar=(1.-smoothstep(.003,.009,abs(xy.y)))*step(abs(xy.x),.079);
     vec3 LED=mode==1?vec3(1.,.034,.003):vec3(.66,.86,1.);
     c=env*.034+vec3(.023,.026,.032)*power+.12*ice*exp(-abs(rd-.052)*290.)+.085*vec3(step(0.,sin(rd*700.)))*step(rd,.044)+lamps*(LED*(4.4*ring+.15*bar)+ice*center*1.35);
   }
 }
 if(id==5&&P.z< -2.03&&P.y>.66&&P.y<.78&&abs(P.x)>.57) {
 vec2 da=abs(vec2(abs(P.x)-.712,P.y-.72))-vec2(.093,.014);
 float r=length(max(da,0.))+min(max(da.x,da.y),0.);
 c=vec3(.084,.001,.002)+vec3(3.,.008,.0003)*lamps*(exp(-abs(r-.013)*230.)+step(abs(P.y-.72),.005)*step(abs(abs(P.x)-.712),.079));
 }
 if(P.z< -2.05&&P.y<.69&&P.y>.53&&abs(P.x)>.49&&id==6)c+=vec3(2.,.008,.001)*lamps;
 c+=energy*vec3(.45,.017,.002)*(.13+.9*rim);
 if(j>202.&&j<230.)c+=vec3(3.,.04,.002)*exp(-abs(P.y-(j-202.)*.083)*25.);
 col=vec4(film(c),1);
}
