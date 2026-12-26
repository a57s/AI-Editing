#version 330
in vec3 p,n;in vec4 motion;in vec2 uv;in float ao;out vec3 P,N,Q;out vec2 U;out float AO,energy;
uniform mat4 M;uniform float flip,j;uniform int id,mode;
void main(){
 float u=j;
 float m=(1.-smoothstep(127.+motion.w*54.,165.+motion.w*54.,u));
 vec3 pp=p,nn=n;
 if(mode==2){
   if(id==0||id==3||id==2){
    vec2 h=vec2(.397,p.z<0.?-1.355:1.55);
    float a=j*1.07;
    mat2 w=mat2(cos(a),-sin(a),sin(a),cos(a));
    pp.yz=h+w*(pp.yz-h);nn.yz=w*nn.yz;
   }
 }
 float angle=m*motion.x*.21;
 mat2 rot=mat2(cos(angle),sin(angle),-sin(angle),cos(angle));
 pp.xz=rot*pp.xz;nn.xz=rot*nn.xz;
 pp+=motion.xyz*m;
 pp.y+=m*(1.-m)*.67;
 P=p;N=nn;Q=pp;U=uv;AO=ao;energy=4.*m*(1.-m);
 gl_Position=M*vec4(pp.x,pp.y*flip,pp.z,1);
}
