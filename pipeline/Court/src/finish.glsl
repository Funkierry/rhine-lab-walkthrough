#version 450
in vec2 raster;
uniform float neutral;
uniform sampler2D plate,depth,response;
uniform vec2 res;
uniform vec4 lens,params,tx;
uniform vec3 mult,offset,ambient;
uniform float frame;
uniform int room;
out vec4 outpx;
const vec3 y709=vec3(.2126,.7152,.0722);
float hash(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float lum(vec3 v){return dot(v,y709);}
vec3 mapTone(vec3 col){
 vec3 x=pow(max(col*mix(params.x,1.,neutral),vec3(.00001)),vec3(.988));
 vec3 y=pow(x/(x+.69)*1.326,vec3(.572));
 vec3 shoulder=max(y-.80,vec3(0.));
 return min(y,vec3(.80))+.217*(1.-exp(-shoulder/.217));
}
void main(){
 vec2 q=raster*2.-1.;
 // Restrained barrel distortion with optical overscan. Colour fringing stays below one 4K pixel.
 vec2 ray=q*vec2(1.,.5625);
 float radius=dot(ray,ray);
 vec2 uv=.5+.5*q*(.9838+.0118*radius);

 float r2=dot(q,q),scale=log2(res.x/960.);
 float z=texelFetch(depth,ivec2(uv*res),0).r;
 float dist=lens.w*.035/(lens.w-z*(lens.w-.035));
 float dof=abs(1./max(.15,dist)-1./lens.y)*lens.x*lens.x/(36.*lens.z*1000.)*res.x;
 float blur=clamp(log2(max(1.,dof*.83)),0.,3.9);
 blur=max(blur,(tx.x*tx.x+tx.y*tx.y)*min(7.,log2(res.x/42.)));
 vec3 x=textureLod(plate,uv,blur).rgb;
 vec2 fringe=q*radius*.000117;
 x.r=mix(x.r,textureLod(plate,uv+fringe,blur).r,.67);
 x.b=mix(x.b,textureLod(plate,uv-fringe,blur).b,.67);
 // Soft lens diffusion in scene-linear light before the photographic response.
 vec3 a=textureLod(plate,uv,max(blur,1.12+scale)).rgb;
 vec3 b=textureLod(plate,uv,max(blur,3.13+scale)).rgb;
 vec3 c=textureLod(plate,uv,max(blur,4.89+scale)).rgb;
 vec3 d=textureLod(plate,uv,6.95).rgb;
 float spread=mix(params.z,.143,neutral);
 vec3 halation=.22*max(a-.96,0.)+.29*max(b-.83,0.)+.35*max(c-.61,0.)+.14*max(d-.58,0.);
 x+=spread*(min(halation,vec3(1.93))*vec3(1.05,1.,.945)+.038*(b+c));
 x=mix(x,min(x+vec3(.34),a),.084);
 float fall=room==11?.194:room==3?.133:room==4?.147:room==10?.178:.104;
 x*=1.-mix(fall,.12,neutral)*smoothstep(.18,1.75,r2);
 vec3 y=mapTone(x);
 // Broad soft forms and fine contour edges. The shadow side of a step carries the contour.
 vec3 low=mapTone(b*.58+c*.42);
 vec3 mid=mapTone(a);
 float boundary=smoothstep(.024,.23,lum(mid-y));
 y+=clamp(y-low,vec3(-.16),vec3(.16))*.083;
 y-=boundary*.013*(1.-smoothstep(.7,1.,lum(y)));
 float l=lum(y);
 vec3 plain=mix(vec3(l),y,1.08);
 y=mix(vec3(l),y,params.y)*mult+offset;
 l=lum(y);
 vec4 curve=textureLod(response,vec2((clamp(l,0.,1.)*255.+.5)/256.,.5),0.);
 vec3 chroma=y-l;
 float chromaGain=clamp((curve.r+.25)/(max(.0,l)+.25),.78,1.19);
 y=curve.rrr+chroma*chromaGain+curve.gba;
 // Diffusion and restrained paper grain. Retain fixed high-frequency structure during the dolly.
 float grit=hash(floor(gl_FragCoord.xy));
 float fine=hash(floor(gl_FragCoord.xy)+mod(floor(frame*.25),83.));
 float fibre=hash(floor(gl_FragCoord.xy*.5));
 float paper=((grit-.5)*.016+(fine-.5)*.007+(fibre-.5)*.005)*(room==5?1.18:.97);
 // A restrained directional veil around bright apertures, in photo space.
 float bloom=clamp(lum(c)-.41,.0,1.0);
 float scatter=room==11?.136:room==10?.12:room==8?.079:room==4?.095:room==2?.137:room==1?.065:room==5?.047:.06;
 float veil=(bloom*.51+.49*clamp(lum(d)-.30,.0,.87))*clamp(dist*.12,.42,1.);
 y=mix(y,vec3(1.,.983,.921),scatter*veil);
 if(room==11) y=mix(y,vec3(.96,1.,.805),.067*exp2(-dot(q,q)*3.25));
 if(room==3) y+=vec3(.056,.041,.022)*exp2(-dot((q-vec2(-.41,-.309))*vec2(1.81,6.9),(q-vec2(-.41,-.309))*vec2(1.81,6.9)))*smoothstep(14.,38.,dist);
 y+=paper*(.63+.37*smoothstep(.03,.33,curve.r));
 if(tx.x>0.){
  float halo=exp(-dot(q-vec2(.18,.33),q-vec2(.18,.33))*.74);
  y=mix(y,vec3(1.,.982,.904),tx.x*(.31+.69*halo));
 }
 if(tx.y>0.)y=mix(y,ambient,tx.y);
 y=mix(y,plain+vec3(paper),neutral);
 outpx=vec4(clamp(y,0.,1.)*params.w,1.);
}
