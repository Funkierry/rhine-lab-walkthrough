"""06,12 / Glazed instrumentation annex. Two supplied stills depict this same room."""
from central_model import *
CAMS=[
 ((-1.11,-6.76,1.292),(1.32,7.20,1.17),20.4,(-1.027,-6.055,1.292),(1.17,7.2,1.18),20.8,'玻璃控制室 · 无人值守'),
 ((-.24,-3.01,1.27),(1.68,.64,1.78),38.,(.05,-1.61,1.35),(1.81,1.27,1.76),39.,'观察舱的悬臂与密封条'),
 ((-1.12,-3.76,1.24),(-2.47,-2.36,1.59),43.,(-1.41,-2.03,1.37),(-2.68,-1.30,1.56),42.,'仪表机柜与指针'),
 ((-.43,1.25,1.69),(-.96,7.51,2.39),37.,(-.98,2.57,1.53),(-1.08,7.48,2.24),41.,'舱门视窗与缓冲圈'),
 ((-.25,4.27,1.09),(2.45,5.35,1.25),38.,(.37,4.01,1.21),(2.48,5.78,1.38),40.,'模拟信号台'),
 ((3.84,1.62,1.48),(1.01,-1.55,1.18),24.,(3.64,.62,1.59),(.57,-2.42,1.35),25.,'隔着安全玻璃回看机柜'),
]
LIGHTS=[((x,y,4.22),'fffae4',1080,3.65) for x in [-1.8,1.55] for y in [-5,-1.22,2.25,5.64]]+[((4.47,-2.85,3.89),'e4e6cf',678,2.6),((4.28,2.84,3.99),'f4f4e3',655,2.6)]
LIGHTS += [((-.72,5.0,3.74),'fff4d9',980,2.05)]
def build(g):
 R=random.Random(611)
 white=mat('P06 Ivory coating','cdc8a6',.38,.1)
 panel=mat('P06 Signal enamel','b7af8f',.46,.1)
 ceiling=mat('P06 Gypsum','b7af94',.62,kind=3)
 wood=mat('P06 Auburn plywood','b28c51',.47,.0,kind=2)
 tile=mat('P06 Glazed ceramic','b4b29c',.089,.247,kind=1)
 stripe=mat('P06 Smoked insert','68694c',.32,.27)
 brass=mat('P06 Yellow bronze','af9562',.35,.69,kind=4)
 metal=mat('P06 Tin','888778',.34,.66,kind=4)
 steel=mat('P06 Chrome alloy','c9c7ac',.20,.86,kind=8)
 edge=mat('P06 Extrusion','58574b',.29,.62,kind=4)
 grey=mat('P06 Wire drawer','7d7868',.42,.34,kind=4)
 black=mat('P06 Dark steel','262521',.27,.52,kind=4)
 rubber=mat('P06 EPDM','171719',.62)
 chair=mat('P06 Leather seat','23211d',.39)
 tube=mat('P06 CRT','183428',.16,.46,.19)
 lamp=mat('P06 Fluorescent','fffefa',.39,.01,1.9)
 red=mat('P06 Rocker switch','be3620',.42,.09,.15)
 green=mat('P06 Green pilot','85cc65',.28,.21,.74)
 frost=mat('P06 Observation insignia','eeeee6',.36,.11,.22)
 glass=mat('P06 Optical glass','515243',.092,.13,glass=.771)
 smoke=mat('P06 Door glazing','625c4b',.19,.12,glass=.48)
 pal=(panel,black,metal,white,brass,green,red,rubber)
 bb=g.box;cc=g.cyl;rx=(pi/2,0,0)
 g.group('06.1 / Test bay · luminous ceiling')
 gridfloor(g,12.96,17.28,.72,.72,tile,stripe,-.72)
 bb('Roof',(0,-.72,4.97),(13.31,17.66,.31),ceiling)
 capx,capy=.11,-.94
 layers=[(12.99,17.3,1.7,4.357,ceiling),(6.97,11.62,2.15,4.357,white),(6.80,11.45,2.08,4.39,white),(6.73,11.38,2.05,4.47,edge),(6.73,11.38,2.05,4.66,panel),(6.16,10.81,1.77,4.67,white),(6.,10.65,1.73,4.69,metal),(5.96,10.61,1.7,4.715,edge)]
 # Moulded cove is a real opening, not a flat light box.
 def row(w,d,r,z,m):return [(capx+x*(1 if w>10 else .826),capy+y,z) for x,y in roundrect(w,d,r,16)]
 for u,v in zip(layers,layers[1:]):stack(g,'Cove moulding',[row(*v),row(*u)],u[-1],smooth=True)
 slab(g,'Glass diffuser',(capx,capy,4.75),5.094,10.71,.056,1.497,lamp)
 b=Batch(g,'Open cell grid')
 def clip(q,D,H,r):return H-r+math.sqrt(max(0,r*r-max(0,abs(q)-D+r)**2))
 for i in range(-4,5):
  x=.641*i
  b.box(grey,capx+.826*x,capy,4.706,.016,2*clip(x,2.98,5.305,1.7),.029)
 for i in range(-7,8):
  y=.705*i
  b.box(grey,capx,capy+y,4.706,1.652*clip(y,5.305,2.98,1.7),.016,.029)
 b.flush()
 cc('Circular air intake',(-.55,1.45,4.635),.52,.119,white,72)
 cc('Gasket',(-.55,1.45,4.57),.476,.033,stripe,72)
 cc('Air intake fascia',(-.55,1.45,4.55),.431,.041,panel,72)
 for s in [-1,1]:
  bb('Insulated flank',(s*6.54,-.72,2.36),(.17,17.46,4.82),ceiling)
  for i in range(12):
   bb('Wall lining',(s*6.402,-8.62+i*1.435,2.11),(.07,1.426,4.19),wood if i>9 else panel,.004)
  for z,h,m in [(.125,.25,edge),(.32,.075,steel),(3.41,.13,metal),(4.16,.26,white)]:
   bb('Datum inlay',(s*6.35,-.72,z),(.047,17.18,h),m,.004)
 for y in [7.82,-9.275]:
  bb('Masonry core',(0,y+.08,2.33),(13.38,.18,4.686),stripe)
  for i in range(9):
   for z,h in [(1.574,3.132),(3.91,1.18)]:
    bb('Plywood liner',((i-4)*1.43,y, z),(1.416,.112,h),wood,.005)
  for z,h,m in [(.148,.296,metal),(3.23,.145,metal),(4.33,.104,brass)]:
   bb('Surround',(0,y-.08 if y>0 else y+.19,z),(12.97,.077,h),m)
 g.group('06.2 / Interlock')
 g.push((-1.25,7.341,0),0)
 bb('Transom frame',(0,.145,3.858),(2.88,.28,.812),grey,.047)
 for k in range(9):
  bb('Vent fin',((k-4)*.271,-.028,3.862),(.14,.132,.437),panel,.024,(0,0,-.22))
 bb('Airlock backing',(0,.167,1.918),(3.041,.392,3.707),edge,.074)
 for i,(w,h,y,r,m) in enumerate([(2.96,3.37,-.114,.518,panel),(2.78,3.196,-.20,.462,metal),(2.646,3.014,-.277,.417,white),(2.483,2.858,-.355,.381,edge),(2.41,2.789,-.42,.365,grey),(1.504,2.288,-.493,.401,rubber),(1.354,2.117,-.564,.368,steel),(1.248,2.016,-.61,.333,black),(.997,1.71,-.676,.324,tile),(.958,1.62,-.748,.302,smoke)]):
  slab(g,'Airlock reveal',(0,y,2.046),w,h,.151,r,m,rx)
 for s in [-1,1]:
  bb('Lock recess',(s*1.08,-.555,2.146),(.089,.131,1.011),rubber,.018)
  bb('Pull',(s*1.08,-.633,2.146),(.036,.057,.758),steel,.012)
  for z in [1.2,2.95]:cc('Latch',(s*.894,-.575,z),.041,.044,steel,8,rx)
 bb('Safety sill',(0,-.38,.268),(2.785,.88,.26),white,.06)
 slab(g,'Vision port',(0,-.82,2.046),.858,1.448,.055,.279,black,rx)
 slab(g,'Inner backing',(0,-.858,2.046),.747,1.373,.022,.236,white,rx)
 for q in [-1,1]:
  for p in [-1,1]:
   cc('Retainer',(.31*q,-.884,2.04+.459*p),.045,.037,metal,8,rx)
   cc('Locator',(.31*q,-.911,2.04+.459*p),.019,.018,black,8,rx)
 g.logo('Compression ring',(0,-.923,2.059),.532,black)
 for j in range(4):
  for s in [-1,1]:
   bb('Cup spring',(.12*s,-.899,1.472+.054*j),(.183,.041,.021),edge)
 g.pop()
 g.group('06.3 / Serial interconnects')
 for i in range(7):
  y=-3.284+i*1.131
  rack(g,(-3.114,y,.015),pi/2,pal,6+i%2)
  if i<4:
   bb('Distribution head',(-3.095,y,3.21+i%2*.24),(.73,1.115,.835),grey,.025)
   bb('Braided ferrule',(-2.66,y,3.23+i%2*.24),(.17,.719,.33),stripe,.02)
   for k in range(5):
    bb('Power cable',(-2.499,y-.282+.142*k,3.222+i%2*.24),(.193,.09,.213),black,.026)
   for z in [1.599,3.15]:bb('Support rail',(-3.32,y,z),(.416,1.26,.09),black,.01)
 for y in [4.601,5.732]:
  rack(g,(-2.9,y,0),pi/2,pal,4)
 for i in range(2):rack(g,(-3.012+1.248*i,5.127,0),0,pal,3)
 bb('Full height flank',(-2.574,-3.918,1.948),(1.176,.529,3.896),edge,.031)
 for j,z in enumerate([.443,1.354,2.274,3.378]):
  h=.883 if j<3 else 1.277
  bb('Shielding plate',(-2.536,-4.218,z),(1.065,.062,h),grey if j==2 else edge,.025)
  bb('Latching bar',(-2.04,-4.256,z),(.077,.043,h-.013),black,.009)
  for side in [-1,1]:
   cc('Cap screw',(-2.038,-4.296,z+(h*.5-.097)*side),.022,.043,steel,8,rx)
   bb('Recess',(-2.086,-4.259,z+side*.226),(.092,.041,.039),rubber)
 for x in [-2.482,-2.551]:
  g.tube('Interlock cable',[(x,-4.266,2.82),(x,-4.307,2.328),(x-.136,-4.332,2.14),(x-.186,-4.278,1.958),(x-.186,-4.246,.926)],.013,black,10)
 for k in range(6):bb('Side grille',(-1.967,-3.913,2.392+k*.044),(.041,.368,.022),black,.005)
 for j in [0,1,2,3]:
  rack(g,(2.613+j*1.141,2.236+j*.037,.235),.127,pal,4+j%2)
 for i in range(4):rack(g,(5.9,-4.61+i*1.12,0),-pi/2,pal,5)
 # Tensioned leads over the rack brackets
 for i in range(3):
  v=[(-3.05,-4.24,3.91),(-3.01,-4.,4.11),(-3.03,-3.47,4.13),(-3.08,.991,4.13),(-3.07,1.451,4.08),(-3.09,1.59,3.91),(-3.12,1.59,3.14)]
  g.tube('Overhead feeder',[(x+i*.068,y,z) for x,y,z in v],.022,black,9)
 # Sidewall headphone coils and exposed conduits
 for i in range(5):
  x=-3.148+i*.051
  g.tube('Panel shunt',[(x,-4.081,2.539),(x,-4.163,2.488),(x,-4.212,2.27),(x,-4.298,1.965),(x,-4.293,1.36),(x,-4.176,1.04),(x,-4.075,.993)],.014,black)
 g.group('06.4 / Signal console')
 def stool(pos,a):
  g.push(pos,a)
  cc('Pedestal',(0,0,.281),.037,.298,steel,18)
  cc('Pneumatic piston',(0,0,.358),.053,.159,black,18)
  for j in range(5):
   r=j*tau/5
   x,y=.337*cos(r),.337*sin(r)
   g.rod('Swivel foot',(0,0,.149),(x,y,.093),.023,steel,8)
   cc('Stem',(x,y,.072),.024,.072,metal,8)
   cc('Castor',(x,y,.044),.044,.042,black,16,(pi/2,0,r))
  slab(g,'Seat pan',(0,-.062,.462),.587,.597,.133,.11,black)
  g.oval('Padded wedge',(0,-.073,.543),(.288,.309,.078),chair,24)
  bb('Seat back',(0,.242,.817),(.582,.106,.615),chair,.042,(-.22,0,0))
  for s in [-1,1]:
   bb('Moulded return',(s*.282,-.032,.632),(.057,.59,.428),black,.022,(-.062,0,0))
   bb('Armrest',(s*.287,-.042,.846),(.067,.575,.031),metal,.012,(-.062,0,0))
  g.pop()
 stool((-1.591,-3.633,.003),-1.66)
 stool((-1.869,-.85,.003),-1.32)
 for x in [.696,2.237,4.029]:
  cc('Foot disc',(x,4.821,.037),.294,.058,black,36)
  cc('Spindle',(x,4.821,.265),.051,.476,steel,20)
  g.oval('Shell',(x,4.824,.538),(.389,.339,.153),chair,32)
  g.oval('Shell back',(x,4.581,.789),(.39,.158,.392),black,36,(.326,0,0))
  for s in [-1,1]:
   g.tube('Polished rim',[(x+s*.34*cos(i*pi/24),4.779+.219*sin(i*pi/24),.678+.165*sin(i*pi/24)) for i in range(22)],.018,steel)
 stool((4.734,-.77,.002),pi/2)
 g.push((.288,.369,-.082),0)
 bb('Bench left',(-2.74,-5.826,.516),(1.02,1.739,.981),stripe,.04)
 bb('Countertop',(-2.683,-5.816,1.039),(1.237,1.803,.079),black,.019)
 # Bakelite comms monitor on the foreground desk
 bb('Signal receiver',(-2.552,-5.146,1.331),(.568,.519,.483),edge,.043,(0,-.18,0))
 cc('Optical collar',(-2.237,-5.146,1.343),.24,.217,black,40,(0,pi/2,0))
 cc('Chromium ring',(-2.124,-5.146,1.343),.223,.031,steel,40,(0,pi/2,0))
 cc('Lens',(-2.101,-5.146,1.343),.204,.023,rubber,72,(0,pi/2,0))
 cc('Diaphragm',(-2.086,-5.146,1.343),.183,.018,black,72,(0,pi/2,0))
 cc('Eyepiece',(-2.072,-5.146,1.343),.149,.016,tube,72,(0,pi/2,0))
 for k in range(7):cc('Focusing grip',(-2.291+.022*k,-5.146,1.343),.244,.009,black,88,(0,pi/2,0))
 g.pop()
 bb('Console toe',(2.65,6.34,.41),(4.84,.896,.82),black,.062)
 bb('Desk',(2.65,6.31,.887),(5.065,1.37,.167),white,.022)
 bb('Display bank',(2.65,6.59,1.245),(4.912,.831,.793),panel,.061)
 bb('Deep scope',(2.76,6.148,1.321),(2.779,.077,.487),tube,.017)
 b=Batch(g,'Indicators')
 for i in range(36):
  x=.314+i*.131
  for j in range(3):b.box(R.choice([white,metal,black,green if i%3==2 else panel]),x,5.776+j*.091,.991,.101,.067,.043)
  if 9<=i<30:
   b.box(edge,x,6.103,1.347,.006,.019,.433)
  else:
   for j in range(2):
    b.pin(R.choice([black,metal,metal,red]),x,6.121,1.257+.19*j,.046,.121,14)
 b.box(red,.746,6.089,1.427,.264,.08,.166)
 b.flush()
 # Floor lead coiled loosely into the foot of the bench.
 g.tube('Trailing wire',[(-.69+.42*sin(i*.276)+i*.021,3.21+i*.051,.019) for i in range(54)]+[(.47,6.14,.092),(.57,6.148,.442)],.021,rubber)
 g.group('06.5 / Full-height observer cell')
 x0=1.947;ya=-7.854;pitch=1.797;yb=ya+pitch*6
 bb('Sill',(4.024,(ya+yb)*.5,.094),(4.64,yb-ya,.184),edge,.016)
 for j in range(6):
  y=ya+(j+.5)*pitch
  bb('Raised slab',(4.124,y,.167),(4.587,pitch-.018,.092),panel if j>=4 else grey,.009)
  bb('Observation pane',(x0,y,1.773),(.018,pitch-.011,3.241),glass,.001)
  bb('Seal',(x0,y,.192),(.062,pitch,.041),steel)
  bb('Service guide',(5.343,y,.23),(.055,pitch,.036),lamp)
  if 0<j<4:
   for k in range(4):bb('Floating tread',(2.99,y+(k-1.5)*.402,.261),(1.795,.376,.095),white,.015)
 for j in range(7):
  y=ya+j*pitch
  bb('Glazing bead',(x0,y,1.776),(.026,.025,3.171),black)
  cc('Spandrel',(x0,y,3.805),.034,.967,black,12)
  cc('Locking shoe',(x0,y,3.434),.052,.244,metal,12)
  g.rod('Overhead bracket',(x0,y,4.189),(x0+.972,y,4.189),.031,black)
  g.rod('Tension link',(x0,y,3.694),(x0+.835,y,4.189),.012,black)
  for z in [3.37,4.187]:cc('Screw',(x0,y,z),.051,.11,edge,18,rx)
  for z in [.262,.391,3.234]:
   cc('Pan head',(x0,y,z),.037,.084,metal,18,(0,pi*.5,0))
   cc('Recess',(x0-.046,y,z),.023,.011,black,8,(0,pi*.5,0))
 for q in [1,3]:g.logo('Etched sign',(x0-.025,ya+(q+.5)*pitch,1.97),.811,frost,-pi/2)
 pts=[(x0-.022,ya+2.506*pitch+.62*(k/40-.5),2+.063*sin(tau*k/40)) for k in range(41)]
 g.tube('Frost mark',pts,.026,frost,10)
 for j in range(3):
  x=x0+(j+.5)*1.54
  bb('End pane',(x,yb,1.774),(1.533,.024,3.244),glass,.003)
  bb('Trim',(x-.767,yb,1.776),(.033,.029,3.19),black)
  if j==1:bb('Rear touch plate',(x,yb-.033,.976),(.311,.077,.237),edge,.013)
 for i in range(4):
  bb('Spine',(4.641+i*.073,-2.53,3.827),(.027,10.8,.024),edge)
