  // Gallery-local light model. All positions in metres, fixed to the panels and real fixture axes.
  float side=mov.y,ax=abs(p.x);
  bool gate=L<.01,node=side==3.,isHall=abs(side)<=1. && !gate;
  bool office=style==1,lab=style==2,leaf=style==6;
  vec3 r=reflect(-v,t);
  float u=max(p.z,0.),wall=1.-abs(t.z),edge=pow(1.-nv,4.);
  float pitch=(L-.5)/max(1.,round((L-.5)/2.89));
  float sep=gate?1.:node?4.:pitch;
  float zbay=node?p.y-2.:gate?p.x:mod(p.y-.25,sep)-.5*sep;
  float sy=abs(zbay);
  float dx=abs(ax-1.86);
  float aos=occl(pos,n);
  float ao=mix(.63,1.,aos);
  float foot=exp2(-10.8*u);
  float cove=exp2(-10.*abs(u-3.125));
  float margin=exp2(-9.*abs(ax-1.905));
  float trim=(1.-.39*foot*wall)*(1.-.54*margin*(1.-abs(t.x)))*(1.-.22*cove*wall);
  float light=.317+.069*t.z;
  vec3 fill=vec3(0.);
  float glint=0.;
  vec2 ceiling=p.xy+r.xy*(3.1-p.z)/max(.05,r.z);
  vec3 warm=lab?vec3(.68,.94,1.):vec3(1.,.823,.55);
  if(gate){
    light=.445+.09*t.z+.287*exp2(-.6*dot(p.xz-vec2(0,1.82),p.xz-vec2(0,1.82)));
    light+=.238*exp2(-3.*abs(p.z-2.63));
    fill+=warm*(.28*exp2(-7.*abs(ax-1.19))+.08*foot);
    glint=.35*exp2(-8.*abs(abs(r.x)-.5))+.23*exp2(-4.*abs(r.z-.65));
  }else{
    float lat=node?abs(p.y-2.):abs(zbay);
    float reach=clamp((3.13-p.z)*.34,.085,1.12);
    float down=1./(reach*reach);
    float lensY=node?abs(lat-1.237):lat;
    float lensX=node?abs(ax-1.237):abs(ax-1.56);
    float wash=exp2(-(lensX*lensX+.92*lensY*lensY)*1.51*down);
    float inward=node?max(ax,lat):ax;
    float cut=.5*exp2(-6.6*abs(u-3.10))+.31*exp2(-7.1*abs(u-.137));
    // Broad indirect skylight and the narrower recessed wall lights have separate penumbras.
    float reachCeil=3.14-u;
    float skylight=exp2(-.22*ax*ax-.39*lat*lat);
    float rib=exp2(-10.*abs(sy-.5*sep));
    light+=.225+.174*skylight+.109*sat(t.z);
    light+=.068*max(0.,dot(t,normalize(vec3(-p.x,-zbay,reachCeil+.1))));
    light-=.151*rib*(.48+.52*wall);
    light*=.89+.11*sat(u+.4);
    float graze=exp2(-1.62*lensY*lensY*down-1.8*abs(inward-1.86))*wall;
    fill+=warm*(.98*graze+.34*wash+.71*cut*sat(inward-.9));
    if(!node){
     float beam=exp2(-10.*abs(sy-.364*sep)-2.55*abs(u-1.967));
     fill+=warm*.56*beam*margin;
     // A soft contact shadow where wall fittings project beyond the dado.
     trim*=1.-.19*exp2(-9.*abs(u-.88)-1.6*sy*sy)*margin;
     if(office)light*=.942;
    } else {
     float circ=length(vec2(ax,lat));
     light+=.28*exp2(-.64*circ*circ)-.17*smoothstep(1.8,2.5,circ);
     fill+=warm*.31*exp2(-3.8*abs(inward-1.87))*exp2(-2.*abs(p.z-2.74));
    }
    if(isHall && abs(side)>.5 && !lab){
     // Project high side light through the clerestory, frame and braces to the opposite wall.
     float gap=1.956-side*p.x;
     float screenY=p.y-.47*gap;
     float screenZ=p.z+.727*gap;
     float soft=.019+.038*abs(gap);
     float window=smoothstep(.24,.24+soft,screenY)*smoothstep(.24,.24+soft,L-screenY)
                 *smoothstep(.234,.234+soft,screenZ)*(1.-smoothstep(3.04-soft,3.04+soft,screenZ));
     float bay=mod(screenY-.25,sep);
     float post=smoothstep(.068-soft,.083+soft,min(bay,sep-bay));
     float transom=smoothstep(.04-soft,.07+soft,abs(screenZ-1.035));
     float shade=mix(.19,1.,post*transom);
     float blade=abs(fract((screenY-.25)/sep*3.)-.5)*sep/3.;
     shade*=.50+.50*smoothstep(.025-.36*soft,.066+soft,blade);
     if(style==0){
      float brace=abs((bay/sep-.5)*.994-(screenZ-1.68)*.29)*sep;
      shade*=.26+.74*smoothstep(.035-soft,.061+soft,brace);
     }
     float bright=window*shade*max(0.,dot(t,vec3(.743*side,-.35,.54)));
     vec3 sun=vec3(1.,.881,.652);
     fill+=sun*(2.24*bright+.22*smoothstep(-1.35,1.87,side*p.x));
     light*=.671+.162*smoothstep(-.46,1.82,side*p.x);
     if(side*p.x>2.){
       light+=.27*smoothstep(.16,2.93,u);
       if(ax>3.025)base*=mix(vec3(.42,.55,.64),vec3(1.,1.,.95),smoothstep(.15,3.09,u));
     }
    }else if(isHall && !office && !lab){
      float shadow=abs(fract((p.y+.34*p.x+.27*p.z-.25)*3./sep)-.5);
      light+=.428*smoothstep(.028,.15,shadow)*sat(t.z)*exp2(-.43*p.x*p.x);
    }
    if(lab)fill+=vec3(.13,.317,.332)*exp2(-3.4*abs(ax-1.732)-4.6*abs(u-2.835));
    float strip=exp2(-24.*pow(abs(abs(ceiling.x)-1.68),2.))*smoothstep(-.25,.45,ceiling.y)*smoothstep(-.25,.45,L-ceiling.y);
    float ceilingBay=mod(ceiling.y-.25,sep)-.5*sep;
    float oval=exp2(-.98*ceiling.x*ceiling.x-2.61*ceilingBay*ceilingBay);
    glint+=(strip*.81+oval*.64)*smoothstep(.10,.52,r.z);
    glint+=.124*pow(abs(r.y),6.);
    if(k==2){
      float grain=noise(p*vec3(65.,53.,1.25))-.5;
      base*=1.+grain*.35+.09*sin(p.y*139.+6.2*grain);
    }
    if(k==1||k==3){
      float strata=noise(p*vec3(2.7,2.46,4.1))-.5;
      base*=1.+.085*strata+.034*micro;
    }
    if(abs(t.z)>.975 && u<.017 && isHall){
      float slab=L/max(1.,round(L/1.48));
      float joint=abs(fract(p.y/slab+.5)-.5)*slab;
      light*=1.-.215*(1.-smoothstep(.002,.010,joint));
      float scratch=noise(p*vec3(57.,62.,8.))-.5;
      base*=1.+.131*scratch+.068*(noise(p*5.)-.5);
    }
  }
  // Match the leg, reveal and shelf spacing of each built-in furniture bay.
  if(isHall){
    float bayId=clamp(floor((p.y-.25)/sep),0.,round((L-.5)/sep)-1.);
    float feat=mod(bayId+((side==0.&&p.x>0.)?1.:0.),3.);
    float benchId=leaf?2.:(office?1.:0.);
    float toward=p.y-.25-(bayId+.5)*sep;
    float edgeDist=abs(abs(toward)-.5*sep);
    bool closed=(p.x*side<=0.);
    float under=0.;
    if(closed&&!lab&&feat==benchId){
      float w=min((sep-.008)*.84,2.86);
      float seat=(1.-smoothstep(w*.5-.14,w*.5+.19,abs(toward)))*smoothstep(1.14,1.592,ax);
      float brace=exp2(-38.*abs(abs(toward)-.38*w))*smoothstep(1.435,1.53,ax);
      under+=seat*.57+brace*.49;
      trim*=1.-.41*seat*exp2(-7.*abs(p.z-.265));
    }
    if(closed&&((office&&feat==0.)||((style==0&&feat==1.)||(leaf&&feat==0.)))){
      float fac=office?.42:.66;
      float inset=office?.765:1.06;
      float contact=exp2(-5.8*abs(p.z-inset)-17.*abs(ax-1.91))*(1.-smoothstep(.32*sep,.48*sep,sy));
      trim*=1.-fac*contact;
    }
    if(u<.035){
      under+=.32*exp2(-5.63*abs(ax-1.927))+.25*exp2(-11.*edgeDist-5.9*abs(ax-1.842));
      under+=.38*exp2(-7.*abs(min(p.y,L-p.y)-.18));
      trim*=max(.18,1.-under);
    }
    if(closed&&wall>.86)trim*=1.-.24*exp2(-9.35*edgeDist);
    if(lab&&ax>2.281){
      fill+=vec3(.03,.39,.38)*(.69*exp2(-5.4*abs(p.z-2.315))+.37*exp2(-5.1*abs(p.z-.355)));
      light+=.32*max(0.,-side*t.x);
    }
  }
  if(node&&u<.065)trim*=1.-.39*exp2(-3.*min(abs(ax-1.89),abs(abs(p.y-2.)-1.89)));
  if(gate)trim*=1.-.24*exp2(-3.*abs(ax-1.15))-.28*exp2(-4.28*abs(p.z-.021));
  vec3 lit=(base*(light*hue+fill)*mix(1.,.81,metal)*trim*ao
     +(.046+.48*metal+.152*edge)*(glint+.074*abs(r.y))*mix(vec3(1.),base,.62*metal)*hue)+base*attr.z;
  if(mode==0&&abs(t.z)>.97&&p.z<.035&&abs(pos.z-floorLevel)<.045&&!gate){
    float amt=.102+.265*edge;
    vec3 refl=textureLod(mirror,gl_FragCoord.xy/res+vec2(.00056,.00034)*micro,2.4+2.07*attr.x).rgb;
    lit=mix(lit,refl,amt);
  }
  if(glazing>.0){color=vec4(vec3(.61,.71,.673)+glint*.26,(style==4?.112:.046)+.32*edge);return;}
  if(albedo.g>albedo.r*1.9&&attr.z>1.2)lit+=vec3(.1,.5,.33)*mov.x;
  if(style==2||style==4)lit*=.83;
  if(style==3)lit*=.86;
  color=vec4(max(vec3(.001),lit),1.);
