#version 450
in vec3 pos,N,albedo;
flat in int bridge;
in vec3 pLoc;
uniform mat4 bridges[4];uniform vec4 gates[4];
in vec4 attr;
in float glazing;
uniform vec3 eye;
uniform int mode,room,countL;
uniform vec3 origin,span,tint;
uniform vec4 lamp[16],power[16];
uniform sampler2DShadow shade;
uniform samplerCube probe;
uniform sampler2D mirror;
uniform sampler3D vol0,vol1,vol2,vol3;
uniform vec2 res;
uniform float floorLevel,env;
out vec4 color;
float sat(float t){return clamp(t,0.,1.);}
float hash(vec3 x){
 vec3 a=fract(x*vec3(.1031,.11369,.13787));a+=dot(a,a.yzx+19.19);
 return fract((a.x+a.y)*a.z);
}
float noise(vec3 x){
 vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 vec3 c=vec3(0,1,2);
 return mix(mix(mix(hash(i),hash(i+c.yxx),f.x),mix(hash(i+c.xyx),hash(i+c.yyx),f.x),f.y),
 mix(mix(hash(i+c.xxy),hash(i+c.yxy),f.x),mix(hash(i+c.xyy),hash(i+c.yyy),f.x),f.y),f.z);
}
float spot(vec2 v){return exp2(-dot(v,v));}
float vis(int i,vec3 d,float r,float size){
 if(d.z<.085)return .18;
 vec2 q=-d.xy/(2.7*d.z);
 float edge=max(abs(q.x),abs(q.y));
 if(edge>=.997)return .23;
 vec2 st=(vec2(i%4,i/4)+.5+.5*q)*.25;
 float z=1.00050025-.060030015/max(.061,d.z-.019-r*.012);
 float p=mix(.8,2.,min(size*.3,1.))/6144.;
 float a=texture(shade,vec3(st+vec2(.91,.37)*p,z));
 a+=texture(shade,vec3(st+vec2(-.37,.91)*p,z));
 a+=texture(shade,vec3(st+vec2(-.91,-.37)*p,z));
 a+=texture(shade,vec3(st+vec2(.37,-.91)*p,z));
 return mix(.1+.9*a*.25,.23,smoothstep(.81,1.,edge));
}
float occl(vec3 p, vec3 n){
 vec3 center=(p-origin)/span;
 vec3 d=normalize(n/span)/(2.*vec3(textureSize(vol0,0)));
 float a=texture(vol0,center+d*1.53).r;
 float b=texture(vol1,center+d*2.9).r;
 float c=texture(vol2,center+d*5.7).r;
 float e=texture(vol3,center+d*10.).r;
 return max(.14,exp2(-(a*1.72+b*2.55+c*4.05+e*5.8)));
}
void main(){
 if(mode==1&&pos.z<floorLevel+.023)discard;
 vec3 V=normalize(eye-pos);
 vec3 n=normalize(N);if(dot(n,V)<0.)n=-n;
 float nv=sat(dot(n,V)),grazing=pow(1.-nv,4.);
// A common analytic light rig in bridge space prevents a change of lighting at the local origin change.
 if(bridge>=0){
  vec4 mov=gates[bridge];int style=int(mov.w+.5);mat4 M=bridges[bridge];float L=max(M[3].w,2.5);
  vec3 p=pLoc,v=transpose(mat3(M))*V,t=transpose(mat3(M))*n;
  vec3 hue=style==3?vec3(1.,.844,.619):style==1?vec3(.875,.976,1.):style==2?vec3(.95,1.,.921):vec3(1.,.957,.851);
  float metal=attr.y;int k=int(attr.w+.5);
  vec3 grainP=k==2?p*vec3(49.,8.,1.6):k==4?p*vec3(4.,7.,106.):p*19.;
  float micro=(noise(grainP)-.5);
  vec3 base=albedo*(1.+micro*(k==2?.39:k==4?.18:.069));
  float trim=1.-.39*exp2(-7.1*max(0.,p.z))*(1.-abs(t.z));
  trim*=1.-.35*smoothstep(1.4,1.876,abs(p.x))*(1.-abs(t.x));
  float along=abs(.5*L-p.y);
  float occl=1.-.30*smoothstep(.5*L-.59,.5*L+.14,along)*(1.-abs(t.y));
  vec3 r=reflect(-v,t);
  float light=.34+.054*t.z;
  float glint=0.;
  for(int a=0;a<2;a++){
   vec3 ray=vec3(0.,L*(.26+.48*float(a)),2.73)-p;
   float d=dot(ray,ray);
   vec3 dir=normalize(ray);
   light+=3.36*(.11+max(0.,dot(t,dir)))/(2.25+d);
   glint+=.33*pow(max(0.,dot(dir,r)),mix(28.,5.,attr.x));
  }
  float scroll=smoothstep(0.,1.,abs(r.y));
  vec2 ceiling=p.xy+r.xy*(2.88-p.z)/max(.05,r.z);
  float square=exp2(-1.95*dot(ceiling-vec2(0.,L*.5),ceiling-vec2(0.,L*.5)));
  float strip=exp2(-53.*pow(abs(ceiling.x)-1.26,2.))*smoothstep(-.1,.25,ceiling.y)*smoothstep(-.1,.25,L-ceiling.y);
  glint+=(square*.53+strip*.49)*smoothstep(0.,.46,r.z);
  float edge=pow(1.-nv,4.);
  vec3 lit=hue*(base*light*mix(1.,.81,metal)*trim*occl+(.044+.57*metal+.19*edge)*(glint+.136*scroll)*mix(vec3(1.),base,.66*metal))+base*attr.z;
  if(glazing>.0){color=vec4(vec3(.65,.69,.63)+glint*.3,.054+.38*edge);return;}
  if(albedo.g>albedo.r*1.9&&attr.z>1.2)lit+=vec3(.1,.5,.33)*max(mov.x,mov.y);
  color=vec4(max(vec3(.001),lit),1.);
  return;
 }

 float rough=max(.055,attr.x),metal=attr.y;
 int k=int(attr.w+.5);
 vec3 base=albedo;
 float dist=length(eye-pos);
 bool wood=k==2;
 float grain=0.;
 if(k==3||k==1||wood||k==6||k==4){
  vec3 coord=pos;
  float close=1.-smoothstep(.3,1.,length(fwidth(pos))*39.);
  if(wood)coord*=vec3(1.8,33,34.);
  else if(k==4)coord*=abs(n.z)>.78?vec3(4.,112.,2.):vec3(2.,4.,151.);
  else coord*=k==3?12.:4.;
  grain=noise(coord)-.5;
  float fine=(noise(pos*97.)-.5)*close;
  base*=max(.5,1.+grain*(wood?.31:k==3?.17:k==4?.085:.042)+fine*(k==3?.32:.1));
  float wide=noise(pos*vec3(.93,.93,.41))-.5;
  if(k==3){
   float grain2=noise(pos*vec3(9.,9.,1.1))-.5;
   float pore=(1.-smoothstep(.08,.25,noise(pos*44.)))*close;
   base*=max(.54,1.+wide*.23+grain2*.18+grain*.16-.24*pore);
  }
  if(k==1)base*=1.+.11*wide+.022*(noise(pos*19.)-.5);
  if(wood)base*=vec3(1.,.977,.955)*(1.+wide*.16+.034*sin(79.*pos.z+9.*grain));
  if(k==6)base*=1.+.15*wide+.10*grain+.056*close*sin(902.*pos.x)*sin(885.*pos.z);
  rough=clamp(rough+grain*.066+fine*.085+wide*.072,.066,.95);
 }
 float ao=occl(pos,n);
 if(room==9&&attr.x>.53&&attr.z>.09)ao=mix(.715,ao,.23);
 if(room==4&&pos.z>7.)ao=mix(.818,ao,.42);
 vec3 R=reflect(-V,n);
 vec3 ir=vec3(0.),shine=vec3(0.);
 for(int i=0;i<countL;i++){
  vec3 d=lamp[i].xyz-pos;float radius=lamp[i].w*.5;
  float r2=dot(d,d);vec3 l=d*inversesqrt(max(.0001,r2));
  float nd=dot(n,l);
  float cosL=sat((nd+.17)/1.17);
  if(k==5)cosL=.4+.6*abs(nd);
  float attenuation=power[i].w/(r2+radius*radius*2.1+1.5);
  if(attenuation<.001)continue;
  float s=vis(i,d,1.-cosL,radius);
  vec3 flux=power[i].rgb*attenuation*(.32+.68*sat(l.z));
  ir+=flux*(.075+s*cosL);
  float w=clamp(radius*inversesqrt(r2+1.)*.64+rough*rough,.035,1.);
  float d2=1.-dot(R,l);
  shine+=s*flux*exp2(-d2*2.8/(w*w))/(.21+2.8*w*w);
 }
 float night=room==3?1.:0.;
 float hemi=mix(.79,1.03,n.z*.5+.5);
 vec3 bounce=env*tint*hemi*mix(vec3(1.),vec3(.86,.94,1.09),max(0.,n.z));
 // Large soft sources, indirect light and local pools retain their world-space anchors.
 vec3 spill=vec3(0.);
 float well=0.;
 if(room==3){
  float portico=spot((pos.xy-vec2(-3.,1.2))/vec2(2.65,2.46));
  float skyline=spot((pos.xy-vec2(-3.,32.))/vec2(14.,13.));
  float low=exp2(-abs(pos.z-2.)*.32);
  spill+=vec3(1.,.81,.61)*(1.19*portico+.68*skyline)*low;
  spill+=vec3(.29,.21,.135)*exp2(-abs(pos.z-6.)*.17)*smoothstep(13.,28.,pos.y);
 }else if(room==4){
  well=spot((pos.xy-vec2(.31,4.))/vec2(8.,15.));
  float pattern=.5+.5*cos(.81*pos.x+.49*pos.y+.38*pos.z);
  ir*=.68+.47*well;
  if(pos.z<.065)ir*=.54+.68*well;
  spill+=vec3(.97,1.,1.06)*(.38+.53*pattern)*well*max(0.,n.z);
  if(k==5)spill+=vec3(.25,.31,.115)*(1.+pattern);
 }else if(room==5){
  float outside=smoothstep(10.8,12.3,-pos.y);
  float rim=spot((vec2(abs(pos.x),pos.y)-vec2(4.6,-2.1))/vec2(2.45,3.05));
  float crown=exp2(-.27*abs(pos.z-8.75))*smoothstep(6.8,10.,length(pos.xy));
  spill+=vec3(1.,.978,.863)*(rim*1.02+.91*crown+outside*.72+spot((pos.xy-vec2(0.,-8.5))/vec2(5.1,1.1))*.95);
  if(pos.z<.055)ir*=.36+.52*outside;
  if(pos.z>3.&&length(pos.xy)<6.5){
   ir*=.51;bounce*=.64;
   if(max(base.r,base.g)<.053)base*=.49;
  }
  if(pos.z>4.)spill*=.77;
  if(pos.z<3.5&&abs(pos.x)>3.&&abs(pos.x)<5.5)spill*=.63;
 }else if(room==1){
  spill+=vec3(1.,.93,.71)*.44*exp2(-.12*abs(pos.y-1.5));
 }else if(room==8){
  spill+=vec3(1.,.93,.82)*(.65*spot(pos.xy/vec2(4.,5.))+.58*smoothstep(5.,15.,pos.y));
 }else if(room==2){
  spill+=vec3(1.,.98,.93)*(.96*exp2(-1.4*abs(pos.x+2.18))+.45*smoothstep(3.,13.,pos.y));
 }else if(room==6){
  spill+=vec3(.94,1.,.94)*.55*spot((pos.xy-vec2(-1.,1.))/vec2(3.,5.));
 }else if(room==10){
  ir*=.85;
  spill+=vec3(1.,.921,.753)*1.51*spot((pos.xy-vec2(-.7,-1.2))/vec2(5.3,4.6));
 }else if(room==11){
  well=spot((pos.xy-vec2(0.,2.))/vec2(11.,12.));
  ir*=.66+.64*well;
  spill+=vec3(.96,1.,.835)*1.08*well;
  if(k==5)spill+=vec3(.32,.36,.08);
 }else if(room==13){
  float slit=1.-smoothstep(.026,.129,abs(pos.x-.56*pos.z-.046*pos.y-.109));
  float back=1.-smoothstep(.018,.15,abs(pos.y-.94-.12*pos.z));
  spill+=vec3(.95,.91,.63)*(.78*slit+.2*back)*smoothstep(-1.8,-.22,pos.y);
 }
 vec3 diff=(bounce*.86+ir+spill)*pow(ao,1.08);
 vec3 refl=mode==2?bounce*1.05:textureLod(probe,R,rough*6.2).rgb;
 float spec=(.013+.29*grazing)*(1.-metal)+metal*.77;
 if(mode==0&&pos.z<floorLevel+.034&&abs(n.z)>.97&&pos.z>floorLevel-.05){
  vec2 st=gl_FragCoord.xy/res;
  float lod=max(.1,rough*7.+log2(res.x/1920.));
  refl=textureLod(mirror,st+vec2(grain*.0006,grain*.0009),lod).rgb;
  spec=mix(.054,.36,grazing)+metal*.094;
  if(room==6 || room==8 || room==10 || room==5 || room==2 || room==11 || room==4 || room==9 || room==1){
   float wet=clamp(.5+1.25*(noise(pos*vec3(2.,4.7,1.))-.43)+.37*grain,0.,1.);
   float coat=room==6?.39:room==5?.41:room==2?.37:room==10?.35:room==8?.31:room==4?.096:.155;
   float w=coat*(.53+.58*wet);
   if(room==10)w*=.75;
   if(room==5)w*=mix(1.0,.27,smoothstep(9.7,11.5,-pos.y));
   if(room==4)w*=.57;
   if(room==2)w*=.68;
   diff*=1.-w*.84;
   float streak=(noise(pos*vec3(8.,2.,2.))-.5)*.0027;
   float mip=clamp(lod+(room==4?2.85:room==10?2.75:1.18)-1.15*wet,.3,4.85);
   vec2 pt=st+vec2(grain*.0022+streak,.0016*grain);
   vec2 v=vec2(.00013,.0019)*(1.+rough*4.);
   refl=(textureLod(mirror,pt,mip).rgb*2.+textureLod(mirror,pt+v,mip).rgb+textureLod(mirror,pt-v,mip).rgb)*.25;
   spec+=w;
   if(room==5&&pos.y< -9.8)spec*=.31;
   if(room==4)spec*=.36;
   if(room==4)diff*=.69+.76*spot((pos.xy-vec2(3.,-7.))/vec2(5.,6.));
   if(room==5)diff*=1.+.43*spot((pos.xy-vec2(2.,-9.5))/vec2(4.1,1.18));
   shine*=.41;
   if(room==2)shine+=vec3(1.,.98,.96)*1.18*spot((pos.xy-vec2(-1.42,-2.82))/vec2(.51,3.63));
  }
 }
 if(room==5&&k==3&&all(lessThan(abs(pos-vec3(0.,0.,2.37)),vec3(.73)))){
  refl+=vec3(.58,.52,.44)*pow(1.-nv,2.5);
  spec=spec*.69+.026;
 }
 if(room==11&&abs(n.z)<.76)spec*=.38;
 vec3 light=base*diff*(1.-.71*metal)+mix(vec3(1.),base,sqrt(metal))*spec*(refl*sqrt(ao)+shine*1.15);
 if(k==5)light+=base*vec3(.22,.26,.09)*env;
 if(glazing>.001){
  float f=mix(.008,.56,grazing);
  vec3 col=mix(base*diff*.84,refl,clamp(f+.15,.0,.92))+.20*shine;
  col+=.20*refl*pow(1.-nv,1.5);
  if(room==2)col+=vec3(.46,.47,.49)*exp2(-abs(pos.z-1.1));
  color=vec4(col+base*attr.z,sat((1.-glazing)*mix(.67,.14,smoothstep(.82,.95,glazing))+f));return;
 }
 light+=base*attr.z;
 float density=room==3?.010:room==2?.0041:room==11?.0027:room==10?.0033:room==4?.0023:room==8?.0023:room==9?.0032:room==5?.00069:.00145;
 float fog=1.-exp(-max(dist-1.4,0.)*density);
 vec3 haze=night>.5?vec3(.045,.058,.089):bounce*1.42;
 if(room==3)haze+=vec3(.205,.162,.115)*exp2(-.18*abs(pos.z-3.))*smoothstep(9.,33.,dist);
 if(room==10)haze+=vec3(.105,.098,.073);
 if(room==11)haze+=vec3(.33,.37,.237);
 if(room==2)haze+=vec3(.31,.30,.31);
 vec3 ar=mix(max(light,vec3(.0001)),haze,fog);
 if(room==3){
  float nearH=exp2(-.23*abs(pos.z-2.2));
  float mist=exp2(-.012*(pos.x+5.)*(pos.x+5.))*nearH*smoothstep(12.,33.,pos.y);
  ar+=mist*vec3(.138,.089,.046);
  if(pos.z<.48)ar*=1.-.32*smoothstep(1.,10.,pos.x);
 }
 if(room==11){
  float canopy=spot((pos.xy-vec2(1.,3.))/vec2(10.5,5.));
  ar+=vec3(.12,.15,.073)*canopy*smoothstep(11.,23.,dist)*exp2(-.31*abs(pos.z-3.6));
  if(pos.z<.21)ar*=.63+.79*spot((pos.xy-vec2(1.,-4.))/vec2(8.,9.4));
 }
 if(room==13){
  float slit=1.-smoothstep(.02,.082,abs(pos.x-.64*pos.z+.126));
  ar+=vec3(.325,.293,.19)*slit*smoothstep(-2.,-1.68,pos.y)*(1.-smoothstep(-1.54,-.83,pos.y));
 }
 if(room==10&&pos.z>5.)ar*=.83+.4*spot(pos.xy/vec2(6.,6.));
 if(room==5&&glazing<.001&&length(pos.xy)<6.2&&pos.z>3.&&pos.z<9.2&&base.r<.1)ar*=.52;
 color=vec4(ar,1.);
}
