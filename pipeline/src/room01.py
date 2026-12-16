"""01 / Sunken reception salon, full-width clerestories and marble marquetry."""
from central_model import *
CAMS=[
 ((.07,-8.81,1.414),(-1.148,2.82,1.204),17.56,(.013,-8.035,1.5),(-1.121,3.35,1.208),17.82,'前厅 · 两侧天光与下沉座席'),
 ((-3.90,-5.41,1.23),(-1.71,-2.46,.03),36.,(-2.81,-5.48,1.15),(-.87,-2.24,.07),39.,'下沉沙发与边灯'),
 ((-4.77,-4.66,1.26),(-8.742,-1.24,1.96),33.,(-5.33,-3.3,1.38),(-8.59,-.72,1.82),34.,'门上发光的无穷标记'),
 ((2.37,-3.99,1.22),(5.879,-1.138,1.25),32.,(3.507,-3.799,1.39),(6.61,-1.25,1.40),36.,'接待区的静置终端'),
 ((1.91,3.85,1.03),(-.51,10.88,1.923),21.,(.053,5.46,1.274),(-.18,11.10,1.93),25.,'角砾岩的纹路'),
 ((-.08,1.71,1.884),(-.715,-4.37,1.585),23.,(-1.214,.486,1.616),(-.69,-5.58,1.472),20.,'从前台看向下沉座席'),
]
LIGHTS=[((x,y,3.556),'fff7e5',1280,3.68) for x in [-2.58,2.58] for y in [-8.42,-4.,.41,4.82,9.23]]
LIGHTS+=[((i*7.14,.04,3.47),'fff3d4',1150,3.7) for i in [-1,1]]
def build(g):
 rng=random.Random(11041)
 bone=mat('P01 Biscuit','eadfc2',.34,.07)
 white=mat('P01 Hard porcelain','f8f3e2',.22,.09)
 tile=mat('P01 Limestone','eee4c9',.099,.176,kind=1)
 golden=mat('P01 Yellow travertine','e5cea1',.118,.13,kind=1)
 gasket=mat('P01 Marble putty','978e74',.58)
 brass=mat('P01 Golden trim','9c7744',.25,.72,kind=4)
 steel=mat('P01 Nickel frame','bdb398',.23,.7,kind=4)
 brown=mat('P01 Oxide stripe','8f4d21',.39,.33)
 chrome=mat('P01 Chrome furniture','dbd5c1',.16,.84,kind=8)
 black=mat('P01 Brownish carbon','2c2824',.42)
 chair=mat('P01 Asphalt satin','605b53',.61,kind=6)
 cushion=mat('P01 Dark cotton','746f61',.68,kind=6)
 slate=mat('P01 Coffee marble','584834',.26,.16,kind=1)
 light=mat('P01 Skylight','fffdf5',.27,.01,1.85)
 cold=mat('P01 Electric white','eff5ff',.22,.05,1.81)
 smoked=mat('P01 Brushed champagne','827960',.136,.68,kind=4)
 glaze=mat('P01 Privacy glass','a69c76',.10,.31,glass=.44)
 glass=mat('P01 Display glass','ddd9c7',.08,.1,glass=.86)
 key=mat('P01 Black brass','514430',.29,.48)
 red=mat('P01 Red marker','e55b39',.36,.15,.24)
 bb=g.box;cc=g.cyl;rx=(pi*.5,0,0)
 g.group('01.1 / Lowered reception pit')
 px,py=-.78,-2.536
 # Level floor formed in four independent wings, broken around the actual sunken room.
 def deck(x1,x2,y1,y2):
  bb('Edge stone',((x1+x2)/2,(y1+y2)/2,-.384),(x2-x1,y2-y1,.745),gasket)
  n=math.ceil((x2-x1)/1.211);m=math.ceil((y2-y1)/1.211)
  w=(x2-x1)/n;d=(y2-y1)/m
  b=Batch(g,'Veined limestone')
  for i in range(n):
   for j in range(m):
    x=x1+(i+.5)*w
    b.box(golden if (x>-.48 and x<.71) else tile,x,y1+(j+.5)*d,-.029,w-.004,d-.004,.058)
  b.flush()
 deck(-8.88,8.88,-11.7,py-2);deck(-8.88,8.88,py+2,11.78)
 deck(-8.88,px-3.45,py-2,py+2);deck(px+3.45,8.88,py-2,py+2)
 g.push((px,py,0),0)
 bb('Lower salon floor',(0,0,-.673),(6.9,4.,.414),bone,.029)
 for s in [-1,1]:
  for sep,w,m in [(0,.042,white),(.137,.136,slate),(.578,.016,key),(.674,.008,brass)]:
   bb('Inlaid stone ribbon',((3.45+sep)*s,0,.002),(w,4+2*sep+w,.004),m)
   bb('Inlaid stone ribbon',(0,(2+sep)*s,.002),(6.9+2*sep-w,w,.004),m)
  for j in range(4):
   y=(j-1.5)*.991
   bb('Seat plinth',(s*2.764,y,-.353),(1.30,.991,.196),black,.037)
   bb('Side lounge',(s*2.679,y,-.139),(1.173,.985,.267),cushion,.092)
   bb('Low back',(s*3.263,y,-.031),(.355,.978,.528),chair,.099,(0,s*.115,0))
   bb('Piping',(s*3.104,y,.158),(.016,.917,.037),gasket,.007)
  # Mushroom side lights, turned as single spun-alloy pieces.
  x=s*1.415;y=-.222*s
  revolve(g,'Tulip base',x,y,[(-.461,.25),(-.434,.246),(-.385,.167),(-.306,.115),(-.19,.081),(-.089,.065),(-.053,.115),(-.039,.174),(-.027,.223),(-.016,.326)],brass,48,True,True)
  cc('Stone disc',(x,y,-.002),.349,.047,white,48)
  g.ring('Concealed light',.306,-.035,.012,light,44,(x,y))
 for j in range(3):
  bb('Step',(-.33,1.29+j*.28,-.456+(j+.48)*.153),(2.076,.298,.159),tile,.017)
  bb('Step capping',(-.33,1.174+j*.28,-.301+j*.153),(2.045,.021,.015),brass,.003)
 cc('Platter',(-.607,-.85,-.411),.642,.11,bone,72)
 cc('Platter cap',(-.607,-.85,-.339),.558,.041,white,72)
 g.pop()
 # Foreground half bowl, ceramic vessels and their open rims.
 x=-1.431;y=-5.886
 revolve(g,'Vestibule console',x,y,[(.006,.119),(.014,.129),(.043,.202),(.114,.278),(.238,.351),(.371,.383),(.419,.388),(.458,.388)],golden,80,True,True)
 cc('Smoked glass cover',(x,y,.465),.389,.023,glaze,72)
 for i,(dx,dy,h,r) in enumerate([(-.041,.094,.312,.118),(.12,-.027,.158,.086),(-.187,-.114,.072,.069)]):
  X=x+dx;Y=y+dy
  revolve(g,'Ivory tumbler',X,Y,[(.478,r*.92),(.489,r),(.476+h,r),(.481+h,r-.008),(.476+h,r-.014),(.49,r-.014)],white,48,True,True)
  if i<2:g.tube('Cup handle',[(X+r+.065*sin(pi*k/20),Y,.476+h*.531+h*.281*cos(pi*k/20)) for k in range(21)],.011,white)
 g.group('01.2 / Luminous rafts')
 bb('Exhaust slab',(0,0,3.988),(18.06,23.8,.27),bone)
 bb('Mechanical spine',(0,0,3.749),(2.519,23.72,.173),bone,.023)
 b=Batch(g,'Fluorescent dividers')
 for s in [-1,1]:
  bb('Diffuser rail',(s*1.262,0,3.637),(.061,23.61,.054),steel,.007)
  bb('Long prismatic band',(s*1.295,0,3.652),(.027,23.55,.017),light,.002)
  bb('Eave',(s*6.611,0,3.749),(4.876,23.66,.178),bone,.016)
  bb('Glass light rail',(s*2.719,0,3.755),(2.913,23.68,.073),cold)
  for i in range(3):
   b.box(steel,s*(1.273+i*1.449),0,3.684,.041,23.6,.051)
  for j in range(21):b.box(steel,s*2.719,(j-10)*1.17,3.684,2.899,.032,.061)
  for j in range(9):
   y=(j-4)*2.64
   cc('Pivot',(s*5.621,y,3.619),.12,.097,steel,20)
   cc('Accent optic',(s*5.621,y,3.484),.089,.199,white,20,(0,-.357*s,0))
   cc('Accent diffuser',(s*5.621+.038*s,y,3.391),.081,.018,light,20,(0,-.357*s,0))
  for j in range(6):
   y=(j-2.5)*3.875
   for k in range(12):b.box(brass,s*5.031,y+(k-5.5)*.057,3.65,.415,.017,.034)
 b.flush()
 for j in range(4):
  y=-4.67+4.173*j
  slab(g,'Cooling unit',(0,y,3.627),1.784,1.271,.129,.19,white)
  bb('Exhaust',(0,y-.333,3.552),(.916,.411,.061),black,.035)
  for k in range(7):bb('Louvre',(0,y-.333+(k-3)*.05,3.514),(.87,.016,.036),steel)
  for k in range(10):bb('Fin',((k-4.5)*.115,y+.195,3.555),(.022,.412,.034),gasket)
 x=-.857;y=-3.964
 cc('Ceiling foot',(x,y,3.616),.143,.099,steel,20)
 cc('Projector ball joint',(x,y,3.493),.054,.238,brass,18)
 slab(g,'Ceiling optic',(x,y,3.241),.741,.419,.356,.16,white,rx)
 slab(g,'Optical disc',(x,y-.184,3.241),.641,.346,.023,.157,steel,rx)
 for s in [-1,1]:
  cc('Sensor',(x+s*.176,y-.211,3.241),.109,.065,smoked,32,rx)
  cc('Coating',(x+s*.176,y-.246,3.241),.082,.011,key,32,rx)
  cc('Glass',(x+s*.176,y-.256,3.241),.073,.014,glaze,48,rx)
  cc('Iris',(x+s*.176,y-.268,3.241),.061,.013,black,48,rx)
  cc('Lens',(x+s*.176,y-.276,3.241),.047,.011,glaze,48,rx)
 for i in range(8):bb('Convection vent',(x-.192+.057*i,y-.011,3.054),(.019,.171,.019),smoked,.003)
 g.group('01.3 / Paired access')
 for s in [-1,1]:
  bb('Partition',(s*8.923,0,1.976),(.151,23.7,3.998),bone)
  for j in range(9):
   y=(j-4)*2.576
   bb('Stone inlay',(s*8.782,y,1.88),(.12,2.57,3.736),bone,.009)
   for z in [.172,2.991]:bb('Reveal',(s*8.718,y,z),(.025,2.57,.052),brass,.006)
  for y in [-8.404,-4.51,3.356,8.981]:
   bb('Column',(s*8.413,y,1.847),(.856,.774,3.717),tile,.016)
   for z in [.186,3.061]:
    bb('Datum line',(s*8.413,y,z),(.865,.785,.061),brown,.01)
  for y in [-6.983,-.379,6.016]:
   g.push((s*8.552,y,0),-s*pi/2)
   bb('Portal base',(0,0,1.516),(3.72,.184,3.035),white,.04)
   for d in [-1,1]:
    for z in [1.182,2.542]:
     bb('Glass pin',(1.521*d,-.215,z),(.144,.048,.071),chrome,.019)
    bb('Header',(d*.834,-.236,2.908),(1.652,.057,.027),brass,.004)
    bb('Door leaf',(d*.836,-.127,1.553),(1.664,.12,2.841),smoked,.006)
    bb('Door laminate',(d*.836,-.205,1.553),(1.641,.021,2.826),glaze,.003)
    bb('Leading edge',(d*.021,-.251,1.553),(.007,.024,2.814),black)
    bb('Upper light',(d*.905,-.243,2.745),(.37,.081,.166),gasket,.022)
    bb('Card receiver',(d*1.369,-.266,1.482),(.129,.073,.331),brass,.026)
    bb('Sensor slit',(d*1.369,-.305,1.52),(.082,.031,.052),cold,.007)
   g.logo('Ceramic frit',(0,-.292,1.883),1.265,key)
   g.logo('Electroluminescent seal',(0,-.341,1.883),1.086,cold)
   g.pop()
  for y in [2.979,7.884]:
   bb('Square post',(s*4.608,y,1.829),(.342,.356,3.653),white,.022)
   bb('Metal foot',(s*4.608,y,.099),(.364,.378,.196),steel,.012)
  bb('Glazed return',(s*4.599,5.421,1.643),(.022,4.778,3.266),glass)
  for k in range(4):
   bb('Fixed standoff',(s*4.567,3.451+k*1.365,2.697),(.114,.067,.076),brass,.019)
   bb('Glazed rib',(s*4.59,3.451+k*1.365,1.525),(.021,.024,2.551),steel,.004)
  for z in [.142,2.947]:bb('Glazing channel',(s*4.599,5.733,z),(.123,4.274,.168),white,.014)
  bb('Partition return',(s*5.62,7.92,2.071),(1.842,.72,3.543),tile,.019)
  bb('Inset recess',(s*5.636,7.477,1.721),(1.638,.282,1.307),smoked,.09)
 for y in [-11.842,11.855]:bb('Core',(0,y,1.854),(18.21,.251,3.734),bone)
 for j in range(14):
  bb('Entrance rib',((j-6.5)*1.26,-11.612,1.853),(1.24,.221,3.648),white if j not in [6,7] else smoked,.011)
 g.logo('Vestibule insignia',(0,-11.392,1.963),1.26,cold,pi)
 g.group('01.4 / Terminal')
 g.push((-.762,.446,0),0)
 bb('Signal cabinet',(6.843,-1.115,.521),(2.636,2.811,1.022),bone,.043)
 bb('Toe',(6.845,-1.112,.081),(2.738,2.932,.156),gasket,.022)
 bb('Control deck',(6.844,-1.115,1.08),(2.736,2.93,.116),white,.018)
 for j in range(3):
  bb('Drawer',(5.494,-2.091+.976*j,.561),(.133,.933,.746),white,.023)
  bb('Pull',(5.414,-2.091+.976*j,.718),(.073,.327,.089),brass,.009)
  for k in range(11):bb('Vent slit',(5.423,-2.091+.976*j+(k-5)*.059,.358),(.036,.014,.194),steel)
 for k in range(4):bb('File slot',(6.865,-2.562,.286+k*.195),(2.633,.093,.168),white,.01)
 for j in range(3):
  for k in range(2):
   bb('Cover plate',(5.389,-2.333+.976*j+k*.473,.562),(.021,.33,.348),bone,.009)
   for d in [-1,1]:
    cc('Fixing',(5.371,-2.333+.976*j+k*.473+d*.139,.439),.016,.022,brass,10,(0,pi/2,0))
  bb('Drawer label surround',(5.375,-2.091+.976*j,.83),(.033,.421,.075),steel,.005)
 bb('Control strip',(6.156,-1.111,1.226),(.797,2.796,.187),bone,.021,(0,-.181,0))
 bb('Terminal face',(6.155,-1.111,1.339),(.548,2.621,.023),steel,.008,(0,-.181,0))
 b=Batch(g,'Console keys')
 for i in range(6):
  for j in range(32):
   b.box(rng.choice([bone,smoked,steel,gasket,red if j%14==4 else bone]),5.97+i*.067,-2.328+j*.078,1.334+.012*i,.045,.057,.033,(0,-.181,0))
 b.flush()
 for j in range(3):
  bb('Display',(7.615,-1.962+j*.873,2.419),(.463,.85,2.057),white,.051)
  bb('Smoked panel',(7.368,-1.962+j*.873,2.718),(.039,.841,.944),key,.008)
  bb('Card bay',(7.328,-1.962+j*.873,1.873),(.143,.753,.323),bone,.018)
  bb('Reader',(7.25,-1.962+j*.873,1.921),(.02,.641,.078),smoked,.001)
 g.pop()
 # Non-repeating mineral intarsia, assembled from angular warped ribbons in a 9.2 m wide wall.
 g.group('01.5 / Breccia screen')
 minerals=[mat('P01 Breccia %02d'%i,h,.24,.16,kind=3) for i,h in enumerate(['d9ccac','ad9d74','bdaa84','877551','e9dfc7','f0e8ce','5c5341','ccbd92'])]
 bb('Reception backing',(0,10.854,1.929),(9.352,.414,3.813),slate)
 b=Batch(g,'Bookmatched mineral veins')
 def vertex(i,j):
  u=i/56;v=j/19
  u+=.119*sin(11*v)*sin(pi*u)
  v+=.114*cos(11*u)*sin(pi*v)
  u+=.061*sin(18*v)*sin(pi*u)
  x=4.61*u
  z=.135+v*3.524
  return x,z
 for s in [-1,1]:
  for i in range(56):
   for j in range(19):
    verts=[(s*x,10.575,z) for x,z in [vertex(i,j),vertex(i+1,j),vertex(i+1,j+1),vertex(i,j+1)]]
    q=round(8+2*sin(i/8+j/4)+5*cos(i*.16-j*.386)+2*sin(j*.6+i*.29))
    b.add(minerals[q%8],verts,[(0,1,2),(0,2,3)])
 b.flush()
 for j in range(7):bb('Gilt inlay',((j-3)*1.53,10.526,1.87),(.015,.088,3.595),brass)
 bb('Niche',(0,10.294,2.168),(4.088,.57,1.346),key,.051)
 bb('Recess light',(0,9.971,2.812),(4.077,.088,.053),light,.006)
 for j in [-1,1]:
  bb('Slate return',(j*1.141,9.977,2.218),(1.296,.063,.952),black,.014)
  bb('Pocket light',(j*2.839,10.527,2.89),(1.154,.103,.044),light,.009)
  bb('Niche cheek',(j*2.101,10.291,2.022),(.073,.57,1.687),brass,.006)
  bb('Base',(j*1.48,10.181,.576),(.139,.516,1.031),smoked,.022)
 bb('Work counter',(0,9.995,1.074),(5.129,.819,.159),white,.033)
 bb('Lower lighting',(0,10.06,.837),(3.816,.121,.07),light,.012)
