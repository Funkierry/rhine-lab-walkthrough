#version 450
in vec3 xyz,normal,rgb;
in vec4 params;
in float glass;
uniform mat4 vp,bridges[4];uniform vec4 gates[4];
out vec3 pos,N,albedo;
out vec4 attr;
out float glazing;
flat out int bridge;
out vec3 pLoc;
void main(){
 bridge=-1;pLoc=vec3(0);
 pos=xyz;glazing=glass;
 if(glass<0.){
  int c=int(-glass+.5);glazing=c>=500?.91:0.;c=(c>=500?c-500:c-100);
  bridge=c/20;int end=(c%20)/6;
  mat4 M=bridges[bridge];vec4 g=gates[bridge];float stroke=float(c%20%6-2)*.57*g[end];
  pLoc=transpose(mat3(M))*(pos-M[3].xyz)+vec3(stroke,0.,0.);
  pos+=M[0].xyz*stroke+vec3(0.,0.,g.z);
 }
 N=normal;albedo=rgb;attr=params;gl_Position=vp*vec4(pos,1.);
}
