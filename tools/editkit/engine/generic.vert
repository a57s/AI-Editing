#version 330
in vec3 p,n,dir;in vec2 uv;in vec4 color;
uniform mat4 M; uniform float flip,parts;
out vec3 P,Q,N;out vec2 U;out vec4 V;
void main(){
 float k=parts*(1.+.18*dir.y);
 P=p; Q=p+dir*k;
 N=n;U=uv;V=color;gl_Position=M*vec4(Q.x,Q.y*flip,Q.z,1.);
}
