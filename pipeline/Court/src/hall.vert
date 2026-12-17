#version 450
in vec3 xyz,normal,rgb;
in vec4 params;
in float glass;
uniform mat4 vp,bridges[64];uniform vec4 gates[64];
out vec3 pos,N,albedo;
out vec4 attr;
out float glazing;
flat out int bridge;
out vec3 pLoc;
void main(){
 bridge=-1;pLoc=vec3(0);
 pos=xyz;glazing=glass;
 if(glass<0.){
  int code=int(-glass+.5)-1;bridge=code>>5;
  int flags=code&31;glazing=(flags&16)!=0?.92:0.;
  mat4 M=bridges[bridge];vec4 g=gates[bridge];float stroke=float((flags&7)-2)*.57*g.x;
  pLoc=transpose(mat3(M))*(pos-M[3].xyz);
  pos+=M[0].xyz*stroke+vec3(0.,0.,(flags&8)!=0?g.z:0.);
 }
 N=normal;albedo=rgb;attr=params;gl_Position=vp*vec4(pos,1.);
}
