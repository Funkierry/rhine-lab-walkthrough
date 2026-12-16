"""05 / 359 main induction chamber. Camera one is composed through a sealed vestibule."""
from central_model import *
CAMS=[
 ((-.23,-16.32,1.77),(-.23,0,2.55),19.1,(-.17,-15.05,1.75),(-.17,0,2.47),18.5,'屏蔽玻璃后的主实验室'),
 ((-1.71,-6.66,1.40),(.2,.04,3.12),24.,(-.65,-5.31,1.28),(.10,0,3.83),23.,'从操作台仰望悬阵'),
 ((1.67,-2.94,2.00),(.08,0,2.43),39.,(.17,-3.21,2.73),(-.12,0,2.35),41.,'中央黑球与定位针'),
 ((-4.49,-3.81,1.61),(-4.74,-.97,1.48),45.,(-3.13,-2.71,1.69),(-4.19,-.49,1.49),49.,'仪表的横向视差'),
 ((2.11,-.81,3.97),(.09,.72,6.48),26.,(2.27,.66,4.33),(.26,1.42,6.78),30.,'悬阵黄铜端面'),
 ((5.15,3.72,4.97),(-.15,-.5,2.29),21.,(4.34,4.72,4.71),(-.24,-.56,2.17),23.,'检修平台上回望主室'),
 ((.19,4.8,1.43),(-.54,.17,2.12),25.,(-1.2,4.11,1.49),(-.64,.18,2.27),28.,'中央装置背面的玻璃'),
]
LIGHTS=[((0,-12,5.89),'fffae3',2160,6.6),((0,-5.2,7.7),'fff9ed',2300,5.3),((0,4.2,7.55),'fff8ea',1800,5.8)]
LIGHTS+=[((8.68*cos(i*pi/6),8.68*sin(i*pi/6),8.94),'fffada',2550,3.3) for i in range(-1,8)]
LIGHTS+=[((s*4.12,7.91,8.23),'ffffed',1120,2.69) for s in [-1,1]] + [((0,-10.87,5.57),'fffefd',1760,3.47)]
LIGHTS+=[((1.73,-9.84,1.04),'fffcde',535,1.92)]
def build(g):
 rng=random.Random(35905)
 tile=mat('P05 Ceramic','b7b4a9',.115,.217,kind=1)
 joint=mat('P05 Graphite grout','5a554c',.62)
 white=mat('P05 Bone white','e6e1cc',.38,.12)
 pearl=mat('P05 Pearlescent enamel','d0c9b1',.36,.22)
 concrete=mat('P05 Concrete','bdb8a7',.73,kind=3)
 mineral=mat('P05 Warm aggregate','aba58e',.81,kind=3)
 sand=mat('P05 Acoustic sandstone','c1b097',.65,kind=3)
 steel=mat('P05 Lathed steel','99988f',.31,.72,kind=4)
 blue=mat('P05 Blue steel','43515a',.33,.58,kind=4)
 coal=mat('P05 Soot enamel','252322',.24,.51,kind=4)
 rubber=mat('P05 Gasket','181718',.51,.01)
 chrome=mat('P05 Nickel','c8c3b4',.15,.92,kind=8)
 racksteel=mat('P05 Hammer enamel','767364',.35,.4,kind=4)
 tube=mat('P05 Blued barrels','1d1b19',.49,.13,kind=4)
 tube2=mat('P05 Charcoal barrels','2b2825',.52,.13,kind=4)
 electrode=mat('P05 Carbon electrode','0c0b0a',.78,.001,kind=3)
 gold=mat('P05 Coupling brass','a2874b',.31,.64,kind=4)
 end=mat('P05 Electrode faces','a79f55',.39,.46,.026,kind=4)
 yellow=mat('P05 Handrail','dfae37',.42,.28)
 amber=mat('P05 Saffron','e68517',.26,.19,.14)
 mint=mat('P05 Status','77fbbb',.25,.18,.7)
 red=mat('P05 Red switch','c14213',.25,.1,.26)
 lit=mat('P05 Perimeter lamps','fffbea',.36,.0,2.75)
 screen=mat('P05 Observation barrier','dce2db',.075,.025,glass=.958)
 gauge=mat('P05 White dial','e8ddc3',.52,.02,.078)
 glow=mat('P05 Phosphor','7cceb2',.32,.18,.25)
 silk=mat('P05 Indirect grid','fffcde',.32,.06,.385)
 bb=g.box;cc=g.cyl
 pal=(pearl,coal,steel,white,gold,mint,red,rubber)
 g.group('05.1 / Shielded atrium')
 gridfloor(g,21.6,32.4,.54,.54,tile,joint,-5.4)
 # Back wall made from 24 bays, split vertically for shuttering marks.
 for i in range(24):
  a=(i+.5)*pi/24
  g.push((10.32*cos(a),10.32*sin(a),0),a-pi/2)
  for j in range(5):
   bb('Cast shutter',(0,0,1+j*2),(1.35,.28,1.991),rng.choice([concrete,concrete,mineral]),.004)
  g.pop()
 batch=Batch(g,'Tie bolt impressions')
 for i in range(24):
  a=(i+.5)*pi/24
  for j in range(10):
   if j==4 or j>8:continue
   for s in [-.044,.044]:
    batch.box(joint,10.16*cos(a+s),10.16*sin(a+s),j+.48,.04,.048,.052,(0,0,a+s))
 for s in [-1,1]:
  for i in range(13):
   y=-.675-1.35*i
   for j in range(5):
    bb('Cast shutter',(10.32*s,y,1+j*2),(.28,1.345,1.991),rng.choice([concrete,concrete,mineral]),.005)
  for y in [-8.99,-4.07,2.55]:
   bb('Masonry pier',(s*9.92,y,5),(.44,.51,10),pearl,.026)
   for k in range(23):
    batch.box(white,s*9.64,y,.21+.43*k,.18,.56,.411)
  for y in [-8.4,-7.2,-6.,-.1,1.1,2.3]:
   bb('Laminated damping panel',(s*9.85,y,1.08),(.34,1.18,2.16),sand,.012)
   for k in range(18):
    for l in range(5):
     batch.box(rng.choice([sand,pearl,mineral]),9.66*s,y+(l-2)*.23,.06+.116*k,.034,.218,.101)
     batch.box(joint,9.641*s,y+(l-2)*.23,.06+.116*k,.012,.133,.029)
  for y in [-8.45,-2.12,1.51]:
   for k in range(5):
    batch.box(joint,s*10.15,y,4.36+k,.033,.046,.039)
 batch.flush()
 # Three continuous rails and a back-lit grid at the upper walkway.
 for z,h,w,m in [(2.69,1.36,.05,white),(2.18,.05,.115,steel),(2.97,.073,.108,pearl),(3.45,.22,.20,pearl),(3.76,.32,.19,white),(4.13,.36,.18,white),(4.41,.12,.135,pearl),(7.13,.052,.081,racksteel),(9.21,.1,.12,lit),(9.48,.41,.46,lit)]:
  v=lambda radius,bar:[(radius, -17.55,bar)]+[(radius*cos(k*pi/72),radius*sin(k*pi/72),bar) for k in range(73)]+[(-radius,-17.55,bar)]
  stack(g,'Concentric perimeter', [v(10.2,z-h/2),v(10.15-w,z-h/2),v(10.15-w,z+h/2),v(10.2,z+h/2)],m,False)
 # Expansion joints, cassettes and the glass-block perimeter under the service deck.
 for i in range(17):
  a=(i-8)*.0835
  g.push((9.86*sin(a),9.86*cos(a),0),-a)
  bb('Acoustic infill',(0,0,1.014),(.796,.107,1.948),concrete,.008)
  if abs(i)<=3:
   bb('Return panel',(0,-.091,1.506),(.751,.085,.912),pearl,.013)
   bb('Setting block',(0,-.103,.908),(.72,.087,.076),steel,.01)
  else:
   for j in range(6):bb('Service grille',(0,-.069,.489+j*.126),(.754,.084,.054),steel,.011)
  g.pop()
 for i in range(44):
  a=(i-21.5)*.035
  g.push((9.82*sin(a),9.82*cos(a),0),-a)
  for k in range(2):
   bb('Peripheral light tile',(0,0,3.744+k*.344),(.322,.05,.32),silk if (k+i)%3 else white,.011)
   bb('Fritted core',(0,-.03,3.744+k*.344),(.283,.013,.276),silk,.004)
  g.pop()
 # White circular relief is offset in the drawing.
 cc('Concrete reveal',(-2.11,9.44,6.66),2.18,.25,white,112,(pi*.5,0,0))
 cc('Recess',(-2.11,9.29,6.66),.876,.065,mineral,100,(pi*.5,0,0))
 bb('Bisector',(-2.11,9.24,6.66),(.106,.09,4.32),coal,.014)
 bb('Fluted canopy',(0,-5.4,9.89),(22,32.4,.44),pearl)
 bb('Vestibule end',(0,-18.18,4.6),(21.4,.36,9.6),concrete)
 bb('Immersion hatch',(0,-17.92,2.8),(13,.28,5.65),white,.09)
 for s in [-1,1]:
  for k in range(5):
   bb('Recessed rib',(s*(1.7+k*1.07),-17.745,2.8),(.028,.086,5.45),steel)
  bb('Entry slab',(s*.78,-17.714,1.77),(1.536,.122,3.5),steel,.052)
  bb('Entry light',(s*.88,-17.62,3.77),(1.56,.04,.084),lit)
  bb('Entry frame',(s*1.67,-17.61,1.8),(.18,.2,3.6),coal,.011)
 for z in [4.3,5.45]:
  bb('Entry light',(0,-17.58,z),(12,.14,.24),lit,.03)
 bb('Transom',(0,-13.66,6.19),(20.96,8.7,.32),white,.01)
 for x in [-6,-3,0,3,6]:bb('Apron light',(x,-13.77,5.985),(1.36,6.82,.095),lit,.01)
 g.push((-.185,.711,0),.042)
 for y in [-9.69,-9.495]:
  bb('Floor track',(0,y,.033),(20.6,.086,.066),steel,.005)
 bb('Lower guide',(0,-9.69,.087),(20.56,.12,.062),blue,.006)
 bb('Nickel bead',(0,-9.755,.128),(20.55,.038,.025),chrome,.006)
 bb('Track opal',(.88,-9.723,.066),(9.95,.077,.018),lit,.004)
 for x in (.058,.257,.391):
  bb('Shoe screw plate',(x,-9.775,.1),(.086,.036,.067),gold,.005)
 joints=(-10.11,-5.09,6.592,10.11)
 for a,b in zip(joints,joints[1:]):
  bb('Observation pane',((a+b)*.5,-9.58,3.046),(b-a-.007,.036,5.985),screen,.001)
 for x in joints:
  # A staggered support rhythm with very thin mullions.
  bb('Glazing joint',(x,-9.58,3.12),(.014,.042,6.094),steel)
  for z in [.17,6.001]:
   bb('Splice',(x,-9.61,z),(.182,.151,.253),blue,.011)
   for i in [-1,1]:cc('Bolt',(x+.054*i,-9.698,z),.022,.04,gold,8,(pi/2,0,0))
   if z<1:bb('Spacer',(x,-9.61,.493),(.018,.053,.45),yellow)
 g.pop()
 g.group('05.2 / Suspended array')
 cc('Vault seat',(0,.16,9.576),6.82,.208,coal,10)
 cc('Cut face',(0,.16,9.424),6.66,.164,racksteel,10)
 cc('Lower baffle',(0,.16,9.265),6.19,.201,rubber,14)
 for k in range(16):
  t=tau*k/16
  g.push((7.47*cos(t),.16+7.47*sin(t),0),t-pi/2)
  bb('Return air recess',(0,0,9.54),(2.02,.828,.22),coal,.039)
  for i in range(10):bb('Baffle',(0,(i-4.5)*.066,9.434),(1.83,.027,.061),steel)
  cc('Heat sensor',(1.22,-.13,9.549),.15,.24,coal,16)
  g.pop()
 # A compact hexagonal array with offset bays and irregular, tapered centre.
 b=Batch(g,'End ferrules')
 # Lathed lips at the optical centre of the drum. Linked, with profile normals.
 turned={}
 def ferrule(name,x,y,z,profile,m,n):
  key=(name,m,n,tuple(profile))
  if key in turned:
   return g.place(name,turned[key],(x,y,z))
  rows=[[(rr*cos(tau*j/n),rr*sin(tau*j/n),zz) for j in range(n)] for rr,zz in profile]
  o=stack(g,name,rows,m,caps=True,smooth=True)
  o.location=(x,y,z);turned[key]=o.data
  return o
 count=0
 skipped=[]
 for j in range(-17,18):
  y=.3075*j
  for i in range(-15,16):
   x=.355*(i+.5*(j%2))
   r=math.hypot(x,y)
   if r>5.345 or (rng.random()<.12 and r>1.31):
    if 2.85<r<5.36:skipped.append((x,y,r))
    continue
   if 1.47<r<4.65 and ((abs(y)<.19 and abs(x)>2.5) or (abs(x)<.26 and r>2)): continue
   if r<.16:z=3.49
   elif r<1.5:z=3.88+r*1.89+.24*rng.randrange(4)
   else:z=7.186+r*.052+.019*rng.randrange(10)+.052*sin(2.4*atan2(y,x)+r*.3)
   z=round(z/.06)*.06
   m=rng.choice([tube,tube,tube,tube2,coal])
   rr=.131 if count%7==4 else .163
   # The lower rows are within close focus. Use denser radial spacing there.
   near=r<2.64
   n=80 if near else 36
   cc('Suspended pickup',(x,y,(z+9.2)*.5),rr,9.2-z,m,n)
   if near:
    ferrule('Brass skirt',x,y,z,[(rr-.005,-.006),(rr+.001,-.004),(rr+.005,.002),(rr+.005,.012),(rr+.002,.0135),(rr+.002,.017),(rr+.005,.0185),(rr+.005,.047),(rr+.004,.052),(rr,.056)],gold,n)
    ferrule('Face insert',x,y,z,[(rr-.026,-.017),(rr-.020,-.016),(rr-.017,-.013),(rr-.017,-.005)],end,n)
    ferrule('Contact socket',x,y,z,[(rr*.315,-.031),(rr*.35,-.028),(rr*.36,-.025),(rr*.36,-.016)],coal,56)
    ferrule('Inset contact',x,y,z,[(rr*.186,-.038),(rr*.22,-.035),(rr*.22,-.029)],gold,48)
    b.pin(steel,x,y,z-.0385,rr*.082,.003,28,'Z')
    b.pin(rubber,x,y,z+.061,rr+.0008,.008,n,'Z')
    for t in range(3):
     a=t*tau/3+.17;px=x+rr*.716*cos(a);py=y+rr*.716*sin(a)
     b.pin(rubber,px,py,z-.0176,.0063,.0018,16,'Z')
     b.pin(gold,px,py,z-.0188,.0049,.0018,12,'Z')
     b.pin(coal,px,py,z-.0199,.00245,.0012,6,'Z')
   else:
    cc('Array sleeve',(x,y,z+.025),rr+.005,.062,gold,n)
    cc('Array end',(x,y,z-.01),rr-.017,.014,end,n)
    b.pin(coal,x,y,z-.022,rr*.36,.019,22,'Z')
    if count%5==0:b.pin(gold,x,y,z-.034,rr*.22,.013,16,'Z')
   count+=1
 b.flush()
 b2=Batch(g,'Supplementary outer contacts')
 for j,(x,y,r) in enumerate(skipped):
  z=7.212+.035*(j%5)+.092*(r-3)
  cc('Outer pickup',(x,y,(z+9.17)*.5),.154,9.17-z,tube,22)
  cc('Contact',(x,y,z),.156,.054,gold,22)
  b2.pin(end,x,y,z-.033,.145,.018,18,'Z')
  b2.pin(coal,x,y,z-.043,.059,.021,12,'Z')
 b2.flush()
 g.group('05.3 / Electrode and plinth')
 for r,z,h,m in [(2.18,.018,.035,chrome),(2.066,.047,.035,coal),(1.94,.069,.018,lit),(1.857,.092,.035,coal),(.91,.122,.066,racksteel),(.782,.182,.093,coal),(.677,.228,.028,gold),(.532,.248,.02,tube),(.266,.278,.059,chrome),(.136,.345,.11,steel),(.09,.506,.256,coal),(.047,1.15,1.2,gold)]:
  cc('Concentric seal',(0,0,z),r,h,m,112 if r>1 else 48)
 for i in range(24):
  a=i*tau/24
  bb('Locating index',(1.635*cos(a),1.635*sin(a),.116),(.195,.041,.01),gold if i%6==0 else steel,0,(0,0,a))
  cc('Dowel',(.725*cos(a),.725*sin(a),.236),.026,.029,chrome,8)
 g.sphere('Spherical electrode',(0,0,2.37),.706,electrode)
 g.ring('Equatorial gasket',.706,2.37,.005,rubber,108)
 for a in [0,pi/2]:
  g.tube('Ceramic joint',[(.706*cos(i*tau/108)*cos(a),.706*cos(i*tau/108)*sin(a),2.37+.706*sin(i*tau/108)) for i in range(109)],.0048,coal,5)
 cc('Ball ferrule',(0,0,1.664),.086,.063,steel,32)
 g.group('05.4 / Bridge and rails')
 for s in [-1,1]:
  g.push((s*1.023,-1.375,0),0)
  # 22 step dogleg access to an offset inspection tower
  for run in [0,1]:
   h=.163;n=11;start=.11+run*1.793;d=.233;u=(1-2*run)*s;cx=s*(5.01 if run==0 else 7.57);y=4.64+run*1.37
   for j in range(n):
    z=start+j*h;x=cx+u*d*j
    bb('Open riser',(x,y,z),(.289,1.22,.057),blue,.008)
    bb('Anti slip edge',(x-u*.119,y,z+.03),(.036,1.217,.019),yellow,.002)
   for side in [-1,1]:
    v=y+side*.59
    g.rod('Stringer',(cx-u*.12,v,start-.16),(cx+u*d*10.5,v,start+10.5*h-.153),.083,blue,8)
    for j in [0,5,10]:g.rod('Newel',(cx+u*d*j,v,start+h*j),(cx+u*d*j,v,start+h*j+.98),.028,yellow)
    for z in [.49,.982]:g.rod('Handrail',(cx,v,start+z),(cx+u*d*10,v,start+10*h+z),.031,yellow)
  for x,y,z,w,d in [(7.87,5.32,1.77,.81,2.52),(5.44,6.20,3.6,1.82,2.21),(5.44,6.20,6.43,2.19,2.01)]:
   x*=s
   bb('Service landing',(x,y,z-.083),(w,d,.166),blue,.012)
   for side in [-1,1]:
    c=x+side*(w*.5-.046)
    if z>3:bb('Tower support',(c,y+.62,z*.5),(.125,.17,z),blue,.008)
    for q in [-1,1]:
     bb('Post',(c,y+q*d*.488,z+.497),(.045,.045,.997),yellow)
    for h in [.5,1]:bb('Landing railing',(x,y+d*.488,z+h),(w,.05,.05),yellow)
    if z>6:
     for h in [.5,1]:
      bb('Landing railing',(x,y-d*.488,z+h),(w,.05,.05),yellow)
      bb('Landing railing',(c,y,z+h),(.05,d,.05),yellow)
     bb('Post',(c,y-d*.41,5.048),(.113,.131,2.91),blue,.005)
  for x in [4.51,5.13]:bb('Ladder side',(s*x,5.013,5.48),(.046,.068,3.79),blue)
  for k in range(13):bb('Ladder rung',(s*4.82,5.013,3.85+.282*k),(.63,.047,.039),yellow)
  for x in [4.96,5.92]:bb('Marker',(s*x,5.29,6.316),(.571,.095,.046),lit)
  for y in [5.335,6.82]:
   for q in [-1,1]:
    g.rod('Sway brace',((5.44+.818*q)*s,y,3.646),((5.44-.818*q)*s,y,4.561),.037,blue,8)
    for z in [3.64,6.314]:
     bb('Connection plate',((5.44+.86*q)*s,y,z),(.233,.128,.295),steel,.014)
     for u in [-1,1]:cc('Stud',((5.44+.864*q)*s,y-.072,z+u*.069),.028,.032,blue,6,(pi/2,0,0))
  for k in range(4):
   g.tube('Umbilical',[(s*(5.538+.089*k),6.761,6.744),(s*(5.524+.089*k),6.582,5.948),(s*(5.343+.096*k),6.458,5.443),(s*(5.318+.091*k),6.432,4.49),(s*(5.692+.086*k),6.352,3.754)],.031,rubber,8)
  g.pop()
  for j in range(3):rack(g,(s*9.145,-4.065+j*1.325,.001),-s*pi/2,pal,5)
  # A long low bank of light-coloured spare-part drawers in front of each dark rack.
  g.push((8.927*s,-6.678,0),-s*pi/2)
  bb('Parts library case',(0,0,.935),(3.612,1.014,1.869),white,.016)
  bb('Flushed toe kick',(0,-.495,.088),(3.533,.105,.157),blue,.014)
  bb('Library worktop',(0,-.061,1.912),(3.67,1.202,.089),pearl,.011)
  b=Batch(g,'Porcelain drawers')
  for j in range(12):
   x=(j-5.5)*.297
   for k in range(10):
    z=.231+.171*k
    m=[sand,white,white,pearl,pearl][(j*12+k+int(s))%5]
    b.box(m,x,-.55,z,.288,.091,.16)
    b.box(gold,x,-.602,z+.012,.164,.019,.047)
    b.box(gauge,x,-.615,z+.012,.124,.009,.021)
    b.box(racksteel,x,-.621,z-.044,.119,.067,.015)
    for q in [-1,1]:b.pin(steel,x+.118*q,-.603,z+.011,.008,.022,8)
   b.box(steel,x+.147,-.537,.993,.009,.082,1.762)
  b.flush()
  if s>0:
   bb('Notice board',(-.538,-.692,1.366),(.707,.038,.76),white,.014)
   for d in [-1,1]:
    g.tube('Moulded relief',[(-.538+d*(.135+.107*cos(t*tau/52)),-.725,1.366+.117*sin(t*tau/52)) for t in range(53)],.017,amber,10)
  g.pop()
  g.push((1.513*s,3.34,0),-.612*s)
  for i in [0,1,2]:
   px=s*(2.879+i*1.476)
   g.push((px,-.488+i*.046,0),-.024*s)
   bb('Base casting',(0,0,.271),(1.36,1.86,.489),racksteel,.069)
   bb('Apron',(0,0,.131),(1.269,1.91,.184),coal,.039)
   bb('Trunk',(0,.25,.91),(1.376,1.29,1.576),racksteel,.085)
   bb('Control ledge',(0,-.575,.959),(1.441,1.113,.145),white,.033)
   bb('Slope',(0,-.492,1.39),(1.397,.492,.839),coal,.044,(-.58,0,0))
   bb('Top rail',(0,.063,1.823),(1.426,.619,.327),pearl,.03)
   bb('Monitor',(0,-.264,1.818),(.623,.057,.248),coal,.013)
   bb('Phosphor',(0,-.301,1.818),(.561,.041,.204),blue,.019)
   for q in [-1,1]:
    bb('Valve shroud',(.495*q,-.284,1.816),(.326,.132,.285),steel,.018)
    cc('Dial',(.484*q,-.371,1.825),.101,.112,coal,20,(pi*.5,0,0))
    cc('Dial centre',(.484*q,-.438,1.825),.055,.026,gold,20,(pi*.5,0,0))
    cc('Glass pipe',(.475*q,.04,2.071),.096,.227,amber if q<0 else mint,44)
    cc('Heat shield',(.475*q,.04,2.191),.105,.044,steel,44)
    cc('Fresnel cap',(.475*q,.04,2.216),.092,.021,blue,40)
    cc('Bakelite seat',(.475*q,.04,2.001),.113,.061,coal,42)
    for r in range(3):
     cc('Optical rib',(.475*q,.04,2.046+.039*r),.0975,.007,amber if q<0 else glow,40)
    bb('Cable box',(.314*q,-.915,.661),(.314,.426,.463),pearl,.032)
   b=Batch(g,'Console inserts')
   for j in range(4):
    x=(j-1.5)*.321
    b.box(steel,x,-.713,1.485,.29,.064,.409,(-.58,0,0))
    b.box(tube,x,-.747,1.51,.239,.049,.38,(-.58,0,0))
    for l in range(5):
     for k in range(3):
      b.box(rng.choice([pearl,rubber,steel,pearl,racksteel,red]),x+(k-1)*.074,-1.062+l*.056,1.045,.056,.046,.041)
    # Everything on this meter is parameterized in millimetres along the inclined face.
    def front(dx,dy,dz):
     return (x+dx,-.747+dy*cos(.58)+dz*sin(.58),1.51+dz*cos(.58)-dy*sin(.58))
    def strip(m,dx,dy,dz,w,d,h,angle=0):
     v=front(dx,dy,dz)
     if angle:
      rot=(Euler((-.58,0,0)).to_matrix()@Euler((0,angle,0)).to_matrix()).to_euler()
      R=rot.to_matrix()
      vs=[Vector(v)+R@Vector((u*w*.5,s0*d*.5,t*h*.5)) for t in (-1,1) for u,s0 in [(-1,-1),(1,-1),(1,1),(-1,1)]]
      b.add(m,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
     else:b.box(m,*v,w,d,h,(-.58,0,0))
    strip(gauge,0,-.038,.035,.201,.026,.179)
    strip(rubber,0,-.053,-.069,.214,.021,.024)
    strip(steel,0,-.053,.136,.213,.021,.013)
    for sign in [-1,1]:
     strip(steel,sign*.107,-.053,.033,.009,.021,.201)
     for ht in [0,.218]:strip(gold,sign*.088,-.057,-.153+ht*.197,.019,.016,.019)
    for k in range(17):
     a=(k-8)*.085
     strip(rubber if k<14 else red,sin(a)*.131,-.054,-.033+.131*cos(a),.0038,.004,.029 if k%4==0 else .013,a)
    a=.52*sin(17*i+j*3.9+1.45)
    strip(red,.062*sin(a),-.061,-.032+.062*cos(a),.006,.006,.141,a)
    strip(blue,0,-.066,-.037,.031,.012,.024)
    strip(coal,0,-.054,-.137,.106,.011,.048)
    for k in range(3):
     strip([amber,glow,rubber][(i+j+k)%3],.031*(k-1),-.064,-.134,.018,.014,.015)
    for k in range(7):
     b.box(coal,x,-.97,.36+.024*k,.22,.023,.011)
   for k in range(12):b.box(rng.choice([mint,amber,rubber]),(k-5.5)*.041,-.325,1.808,.022,.006,.088*(.45+.55*sin(k*.7)**2))
   b.flush();g.pop()
  bb('Cabinet cheek',(s*6.43,-.531,1.00),(.819,2.21,1.999),pearl,.042)
  for j in range(4):
   bb('Drawer',(s*6.43,-1.672,.266+j*.492),(.781,.066,.459),white,.022)
   bb('Inset pull',(s*6.43,-1.722,.291+j*.492),(.271,.057,.048),steel,.012)
  for k in range(6):
   # Set of connectors along the return feeds
   x=s*(3.014+k*.53)
   g.tube('Return lead',[(x,.476,1.68),(x,.84,1.47),(x,.94,.394),(x,1.28,.12),(x+.087,1.57,.051),(s*5.93,2.19+.091*k,.06)],.034,coal)
  g.pop()
