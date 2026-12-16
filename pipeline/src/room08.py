"""08 / Garden cafeteria. Elliptic café islands and a glasshouse wall."""
from forms import *
from arb_geometry import *
CAMS=[
 ((-.42,-15.36,1.34),(-.22,.15,1.38),21.24,(-.17,-14.28,1.36),(-.51,.14,1.31),21.46,'椭圆天灯下的休憩岛'),
 ((-.02,-11.52,1.56),(-1.23,-8.62,.97),42,(-.65,-11.56,1.55),(-1.33,-8.61,1.03),45,'白瓷与托盘的微光'),
 ((1.82,-9.69,1.67),(5.32,-6.48,1.32),26,(1.87,-8.95,1.52),(5.21,-6.74,1.25),29,'叶片、靠垫与坐凳'),
 ((-4.48,-5.15,1.57),(-1.72,-3.19,1.68),26,(-3.92,-5.82,1.92),(-1.91,-3.19,1.71),27,'双层花槽的滴灌管'),
 ((1.92,.22,1.18),(-1.18,8.73,1.35),25,(1.28,1.74,1.43),(-2.03,8.91,1.44),27,'越过灯带看向吧台'),
 ((6.8,-11.57,1.58),(-1.31,-7.5,1.36),27,(5.24,-11.74,1.41),(-1.78,-7.61,1.32),29,'沿沙发反看灯岛')]
LIGHTS=[((-1.51,-8.2,3.31),'fff1e7',1030,4.2),((5.72,-7.74,3.27),'ffece0',980,3.91),((-7.5,-8.21,3.4),'ffebdf',995,4),((-1.66,-2.71,3.53),'fffae6',1050,3.52),((7.69,-1.48,3.21),'fff6e2',990,4.5),((-9.05,1.07,3.11),'ffefe6',1160,4.1),((-1.67,6.26,3.24),'fff9f3',1200,4.2),((5.86,8.23,3.35),'fff5ec',1230,3.7),((-7.61,8.09,3.29),'ffebdf',950,4.12),((13,-5,3.71),'fff4cc',1310,4.7),((11.98,4.58,3.8),'fffbd9',1690,4.91)]
def build(g):
 floor=mat('C08 | Warm stone','bba496',.23,.146,kind=1)
 cocoa=mat('C08 | Aubergine rug','412f2b',.69,.0,kind=6)
 wool=mat('C08 | Ribbed weave','60504a',.59,.0,kind=6)
 body=mat('C08 | Walnut dish','916b42',.285,.13,kind=2)
 timber=mat('C08 | Coffee brown','704e3a',.33,.09,kind=2)
 rim=mat('C08 | Rosé silver','dbb894',.17,.78,kind=4)
 edge=mat('C08 | Brushed frame','9a8170',.26,.568,kind=4)
 cream=mat('C08 | Biscuit','ebdace',.33,.053)
 plaster=mat('C08 | Travertine','c4b0a0',.64,kind=3)
 cord=mat('C08 | Seam','504546',.34,.33)
 steel=mat('C08 | Mirror lip','dad8d1',.16,.88,kind=8)
 tray=mat('C08 | Graphite porcelain','504549',.22,.21)
 ceramic=mat('C08 | Porcelain','ffefe6',.213,.061)
 blush=mat('C08 | Blush enamel','ebd1c7',.33,.11)
 graphite=mat('C08 | Leather','302c34',.36,.052,kind=6)
 rose=mat('C08 | Piping','c73864',.31,.047,kind=6)
 pewter=mat('C08 | Pedestal','a7a09a',.31,.36,kind=4)
 glass=mat('C08 | Counter glass','787679',.144,.13,glass=.22)
 frost=mat('C08 | Smoked sightglass','ddd4cd',.184,.21,glass=.66)
 olive=mat('C08 | Drop','8b682d',.245,.13)
 black=mat('C08 | Plenum','2f292b',.374,.21)
 soft=mat('C08 | Opal','fff5ef',.33,emit=1.08)
 glow=mat('C08 | Skylight','fff3d2',.26,emit=2.31)
 red=mat('C08 | Indicator','ff647b',.23,emit=.91)
 plants=[mat('C08 | Fern '+s,s,.53,kind=5) for s in ('4a5021','53602a','70752a','8c963c','989a40','b8b656')]
 veins=mat('C08 | Leaf vein','99a64d',.53,kind=5)
 stem=mat('C08 | Rhizome','4e5023',.59,kind=5)
 def ellipse(name,rr,profile,ma,n=72,sm=False):
  rx,ry=rr
  skin(g,name,[[(rx*r*cos(tau*i/n),ry*r*sin(tau*i/n),z) for r,z in profile] for i in range(n)],ma,sm,True,True)
 def eline(name,rr,z,w,m,n=80,sides=7):
  rx,ry=rr;g.tube(name,[(rx*cos(tau*j/n),ry*sin(tau*j/n),z) for j in range(n+1)],w,m,sides)
 def broadleaves(pos,seed,h=1.0,count=17,hero=False):
  rng=Random(seed);o=Vector(pos);stemB=Batch();vB=Batch();batches=[Batch() for _ in plants]
  for j in range(count):
   a=j*2.4+seed
   k=h*rng.uniform(.79,1.24)
   z=Vector((0,0,1));d=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0))
   p=o+d*rng.uniform(0,.09)*k
   ln=(j+.5)/count
   mid=p+d*(.09+.12*ln)*k+z*(.11+.37*ln)*k
   stemB.line(p,mid,.011*k,5,.008*k)
   def spine(t):return mid+k*(d*((.621-.45*ln)*t)+z*((.61+.25*ln)*t-(.723-.395*ln)*t*t))
   def leaf(t,s):
    return spine(t)+k*((u*s+z*(.28-.93*t+.31*s))*sin(pi*t)**.74*(.174-.066*ln)+.011*s*z*sin(t*13+j))
   steps=9 if hero else 6
   b=batches[rng.randrange(len(plants))]
   for i in range(steps):
    t=i/steps;t1=(i+1)/steps
    for side in (-1,1):
     # serrated edges and a lifted central rib
     a1=leaf(t+.001,side);a2=leaf(t1-.001,side)
     b.insert([spine(t),a1,a2,spine(t1)],[(0,1,2),(0,2,3)])
     if hero and i%2 and i<steps-1:vB.line(spine(t),leaf(t+.07,side*.79),.0016*k,3,.0005*k)
    if hero:vB.line(spine(t),spine(t1),.004*k,4,.003*k)
  stemB.show(g,'Rhizome bundle',stem,True);vB.show(g,'Leaf veins',veins)
  for b,m in zip(batches,plants):b.show(g,'Broad serrated blade',m,True)
 def service(x,y,seed,mini=False):
  g.push((x,y,.867),seed*.37)
  g.box('Serving tray',(0,0,.012),(.782,.434,.024),tray,.012)
  for s in (-1,1):
   g.box('Tray lip',(s*.38,0,.026),(.018,.431,.023),rim,.009)
   g.box('Tray lip',(0,s*.209,.026),(.742,.014,.024),rim,.006)
  for i in range(2):
   g.push((-.24+i*.202,-.042,.023),.083)
   g.cyl('Saucer',(0,0,.007),.09,.014,ceramic,32)
   lathe(g,'Teacup',[(.036,.014),(.057,.088),(.059,.098),(.064,.098),(.059,.074),(.043,.014)],ceramic,28)
   g.cyl('Coffee',(0,0,.083),.058,.007,timber,28)
   g.tube('Enamel handle',[(.053+.032*sin(pi*j/12),0,.059+.027*cos(pi*j/12)) for j in range(13)],.007,ceramic,6)
   if not mini:g.rod('Tea spoon',(-.066,.037,.021),(-.027,.107,.021),.004,steel,6)
   g.pop()
  g.push((.211,.018,.023),-.25)
  lathe(g,'Tea press',[(.031,.0),(.036,.314),(.056,.316),(.106,.174),(.107,.066),(.084,.024)],ceramic,42,smooth=True)
  g.cyl('Tea press cover',(0,0,.314),.054,.024,edge,24)
  g.cyl('Knob',(0,0,.334),.023,.027,steel,20)
  g.tube('Hollow spout',[(.072,0,.104),(.125,0,.161),(.162,0,.245),(.179,0,.263)],.019,ceramic,8)
  g.tube('Handle',[(-.058,0,.266),(-.132,0,.277),(-.166,0,.24),(-.152,0,.163),(-.084,0,.103)],.014,ceramic)
  g.pop();g.pop()
 def island(x,y,a,seed,hero=False):
  g.push((x,y,.0),a)
  g.oval('Cocoa circular rug',(0,0,.003),(3.21,2.82,.012),cocoa,54)
  for i in range(3):eline('Woven edge',(3.186-.04*i,2.8-.04*i),.008,.007,wool)
  ellipse('Moulded bowl / laminated bamboo',(2.25,1.48),[(.5,.061),(.684,.145),(.826,.279),(.933,.482),(.991,.688),(1,.773),(.997,.806),(.96,.85),(.86,.832),(.63,.448)],body if seed%2 else blush,94,True)
  g.oval('Recessed plinth',(0,0,.091),(1.37,.958,.091),tray,40)
  cap=g.cyl('Inset counter',(0,0,.839),1,.054,glass,96)
  cap.scale=(2.147,1.404,1)
  eline('Polished edge',(2.189,1.441),.838,.016,rim,96)
  eline('Bowl waist',(2.04,1.335),.419,.016,edge,92)
  g.oval('Under-glass shadowboard',(0,0,.791),(2.199,1.426,.024),tray,54)
  if hero:
   service(.41,-.42,1)
   g.box('Reed cache',(.104,.34,.987),(.339,.367,.248),cream,.032)
   broadleaves((.104,.34,1.105),seed,.397,11,True)
   for j in range(17):
    x=.104+.18*cos(j*2.41);y=.34+.18*sin(j*2.41);z=1.426+.18*sin(j*4.167)
    g.rod('Tea blossom',(.104,.34,1.05),(x,y,z),.0038,olive,6)
    for i in range(5):
     a=i*1.256
     g.oval('Petal',(x+.014*cos(a),y+.014*sin(a),z),(.025,.011,.018),blush if j%3 else ceramic,8,(.03,-.43,a))
    g.oval('Pollen',(x,y,z+.008),(.015,.015,.014),rim,8)
   service(-.78,.151,4,True)
   for j in range(3):g.box('Bar napkin',(.91+.03*j,.177,.875+.015*j),(.301,.372,.015),blush if j==1 else ceramic,.004,(0,0,j*.16))
  else:service(.23,-.25,seed,True)
  for t in (-.06,.674,1.437,2.23,3.03):
   if hero and t<.3:continue
   g.push((2.538*cos(t),1.82*sin(t),.014),t+pi/2)
   lathe(g,'Service stool / shell',[(.121,.012),(.145,.357),(.277,.372),(.263,.273),(.169,.021)],cream,24,smooth=True)
   g.cyl('Stool cap',(0,0,.399),.289,.122,graphite,26)
   g.oval('Berry velvet seat',(0,0,.464),(.281,.281,.055),rose,14)
   g.pop()
  # Suspended oval diffuser, fed by two rods; exit slots around the rim
  g.push((0,0,3.562),.095)
  ellipse('Light cowl',(2.9,1.75),[(.931,.0),(.938,.402),(.989,.511),(1,.428),(1,.053),(.993,.0)],pewter,88)
  g.oval('Opal pendant lens',(0,0,.014),(2.86,1.734,.045),soft,62)
  eline('Light trim',(2.88,1.744),.013,.022,steel)
  for s in (-1,1):g.rod('Hanger',(1.37*s,0,.305),(1.37*s,0,1.09),.027,edge)
  g.pop();g.pop()
 def booth(x,y,theta,seed,plantsBehind=True):
  g.push((x,y,0),theta)
  g.oval('Carpet',(0,0,.004),(3.68,2.46,.013),cocoa,54)
  eline('Welt',(3.635,2.43),.008,.011,wool)
  ellipse('Seat shell',(3.06,1.665),[(.5,.091),(.861,.156),(.956,.361),(1,.59),(.994,.664),(.968,.703),(.82,.68),(.72,.25)],cream,94,True)
  g.oval('Seat',(0,0,.634),(2.9,1.545,.145),blush,50)
  eline('Seat rim',(3.05,1.659),.6,.016,rim,92)
  for j in range(4):
   a=.46+.811*j
   g.oval('Raked backrest',(2.08*cos(a),.997*sin(a),.968),(.877,.408,.326),graphite,22,(.0,.091,a+pi/2))
   g.oval('Rose piping',(2.08*cos(a),.997*sin(a),.964),(.896,.428,.071),rose,22,(.0,.091,a+pi/2))
   g.oval('Seat pad',(2.37*cos(a),1.119*sin(a),.729),(.876,.422,.069),rose,20,(.0,.0,a+pi/2))
  if plantsBehind:
   g.box('Bed liner',(0,.1,1.066),(3.216,.681,.826),plaster,.084)
   g.box('Planted slot',(0,.1,1.47),(3.124,.622,.053),timber,.021)
   for i in range(5):broadleaves((-1.29+i*.635,.108,1.48),seed+i,.821 if i%2 else .717,14)
  for j in range(3):
   a=.704+j*.881
   g.push((2.46*cos(a),-1.15*sin(a),.725),a)
   g.cyl('Table ring',(0,0,.026),.378,.08,rose,44)
   lathe(g,'Condiment bowl',[(.099,.059),(.111,.079),(.163,.154),(.166,.154),(.152,.103),(.113,.054)],ceramic,27)
   g.cyl('Porcelain base',(0,0,.07),.11,.024,ceramic,27)
   g.pop()
  for j in range(3):
   x=j*1.56-1.56
   g.push((x,-1.798,.017),.1)
   lathe(g,'Side stool',[(.088,.007),(.116,.374),(.246,.376),(.23,.235),(.134,.009)],blush,22)
   g.cyl('Inset',(0,0,.346),.256,.101,tray,24)
   g.oval('Round stool',(0,0,.421),(.267,.267,.052),rose,15)
   g.pop()
  for i,s in enumerate((-1,1)):
   g.push((s*1.28,.11,3.52),theta*.21)
   b=.231*s
   g.cyl('Raked lamp',(0,0,0),1.373,.267,pewter,54,(0,b,.0))
   g.cyl('Diffuser',(s*-.032,0,-.138),1.341,.037,soft,54,(0,b,.0))
   g.cyl('Stem',(0,0,.624),.039,1.121,edge,12)
   g.pop()
  g.pop()
 g.group('08 / Public dining floor')
 g.box('Polished stone',(0,0,-.086),(32,37,.172),floor)
 g.box('Ceiling / plenum',(0,0,4.845),(32,37,.21),black)
 for s in (-1,1):
  g.push((0,18.5*s,0),0 if s==1 else pi)
  g.box('Rear enclosure',(0,.145,2.38),(32,.29,4.76),plaster)
  for i in range(-8,9):
   x=i*1.868
   g.box('Reeded wall panel',(x,-.032,2.38),(1.854,.076,4.72),blush if i%7 else timber,.029)
   if i%5==0:
    g.box('Lobby surround',(x,-.193,1.55),(2.74,.39,3.1),edge,.053)
    g.box('Service panel',(x,-.441,1.5),(2.54,.106,2.968),plaster,.048)
    g.box('Gasket',(x,-.497,1.5),(.018,.021,2.919),cord)
    g.box('Switch',(x+.95,-.534,1.115),(.194,.091,.186),graphite,.017)
    g.box('Reader',(x+.95,-.583,1.115),(.168,.009,.043),red)
  g.box('Linear niche',(0,-.116,3.495),(31,.33,.058),glow,.02)
  g.pop()
  g.box('Lightbox side',(16.111*s,0,2.385),(.225,37,4.77),cream if s<0 else soft)
  for j in range(14):
   y=-17+j*2.621
   g.box('Reeded piers',(15.632*s,y,2.388),(.683,.426,4.776),blush,.06)
   for k in range(6):
    g.box('Light baffle',(15.782*s,y+.443+.351*k,2.336),(.475,.03,4.67),timber,.015,(0,0,.19))
  g.box('Low sideboard',(14.78*s,0,.604),(1.21,36.84,1.208),plaster,.038)
  for j in range(16):broadleaves((14.783*s,-16.62+2.184*j,1.21),j*3+33,1.36,11)
 for x in (-12.99,-10.42,-4.84,1.98,9.41,12.31):
  for j in range(2):
   g.box('Apron',(x,0,4.259+j*.028),(.532-j*.273,36.9,.673+j*.037),plaster if j==0 else edge,.012)
  g.box('Cove glow',(x,0,3.92),(.097,36.8,.041),soft,.014)
  g.box('Reflected stripe',(x,0,-.012),(.286,36.9,.044),cream,.017)
  for s in (-1,1):
   g.box('Inlay',(x+s*.189,0,-.004),(.018,36.93,.021),rim)
 for j in range(-43,44):g.box('Slatted ceiling',(0,.425*j,4.671),(32,.055,.212),edge,.008)
 for i in (-12,-6,0,6,12):
  g.box('Recessed panel',(0,i,4.44),(31.94,.381,.457),plaster,.027)
  g.box('Recessed light',(0,i,4.211),(31.94,.182,.05),soft,.021)
 for x,y in ((-1.44,-3.14),(-8.36,-2.46),(6.27,7.52),(-8.36,7.82)):
  g.box('Square ceiling light',(x,y,4.31),(4.33,2.13,.171),pewter,.064)
  g.box('Square ceiling lens',(x,y,4.19),(4.21,2,.081),soft,.033)
 g.group('08 / Counter islands')
 island(-1.51,-8.39,.029,11,True)
 island(-8.56,.18,.091,9)
 island(5.84,7.46,-.7,7)
 island(-1.55,5.21,-.112,8)
 g.group('08 / Conversation booths')
 booth(5.47,-7.43,-.135,22)
 booth(-5.82,-10.98,1.462,31,False)
 booth(11.2,-.97,1.374,45)
 booth(-9.16,7.89,.02,52)
 # suspended herb box with upper beds and lower irrigation manifold
 g.group('08 / Suspended garden and leaf wall')
 for x,y in ((-3.18,-3.64),(-10.87,-5.38),(10.88,10.4)):
  g.push((x,y,0),0)
  for j,z in enumerate((1.092,2.565)):
   g.box('Suspended garden trough',(0,0,z),(4.234,1.033,.42),plaster,.048)
   g.box('Growing medium',(0,0,z+.206),(4.028,.972,.068),timber,.024)
   g.box('Polished brass flange',(0,0,z+.19),(4.251,1.044,.033),rim,.012)
   for i in range(6):broadleaves((-1.679+i*.66,0,z+.237),104+i+32*j,1.131 if j==0 else 1.18,13,x>-3 and x<0 and j==0)
   for s in (-1,1):
    g.rod('Drip feed',(s*1.917,.248,z-.421),(s*1.917,.248,4.66),.021,edge,8)
    g.rod('Wire',(s*1.929,-.412,z+.147),(s*1.929,-.412,4.66),.011,steel,6)
   if j==1:g.box('Grow strip',(0,-.241,z-.212),(3.942,.131,.038),glow,.014)
  g.box('Base',(0,0,.532),(3.83,.82,.864),cream,.067)
  g.pop()
 g.push((-2.38,-10.24,0),0)
 g.cyl('Ceramic planter',(0,0,.069),.35,.129,tray,48)
 for x,y,h in ((0,0,1.28),(.162,.061,.812),(-.174,.13,.841),(.236,-.047,.56),(-.24,-.038,.4)):
  g.oval('Upright blade',(x,y,.12+h*.502),(.068+h*.044,.084,.511*h),plants[int(h*41)%4],16,(.08,x*.48,x*.93))
  g.rod('Central vein',(x*.78,y-.083,.139),(x*1.18,y-.087,.09+h*.898),.006,veins,5)
 g.pop()
 g.box('Near plant trough',(2.29,-13.25,.37),(2.244,1.033,.74),plaster,.051)
 for j in range(3):broadleaves((1.36+.793*j,-13.31,.749),j+42,.635,19,True)
 g.group('08 / Café bar')
 for x,y,a in ((5.74,1.56,-.17),(-1.37,12.58,0),(-12.59,2.88,pi/2)):
  g.push((x,y,0),a)
  g.box('Servery apron',(0,0,.578),(6.46,1.273,1.156),cream,.139)
  g.box('Countertop',(0,0,1.168),(6.667,1.47,.107),steel,.047)
  g.box('Counter face',(0,-.624,.62),(6.145,.102,.444),timber,.044)
  g.box('Underlighting',(0,-.649,.916),(6.22,.09,.039),glow,.011)
  for i in range(5):
   X=-2.54+i*1.27
   for j in range(4):g.cyl('Saucer',(X,-.33,1.23+j*.019),.147,.019,ceramic,20)
   g.box('Espresso body',(X,.11,1.594),(.734,.511,.734),edge if i%2 else blush,.082)
   g.box('Espresso recess',(X,-.153,1.558),(.671,.074,.424),tray,.012)
   for s in (-1,1):
    g.cyl('Spout',(X+s*.15,-.221,1.692),.041,.113,steel,12)
    g.box('Switch light',(X+s*.15,-.153,1.874),(.093,.038,.043),red,.014)
   g.cyl('Foot ring',(X,-1.048,.07),.234,.043,steel,22)
   g.cyl('Bar stool',(X,-1.048,.365),.056,.56,pewter,14)
   g.oval('Stool cushion',(X,-1.048,.69),(.293,.293,.102),graphite,16)
  for dx in (-1.48,1.48):
   for radius,ma,dep in (((.825,rim,.046),(.77,glow,.039),(.72,cream,.013)) if x>0 else ()):
    g.tube('Floating eclipse',[ (dx+radius*cos(j*tau/96),-.47+.33*radius*sin(j*tau/96),2.253+.87*radius*sin(j*tau/96)) for j in range(97)],dep,ma,10)
   if x>0:g.rod('Eclipse mount',(dx,-.202,2.965),(dx,-.19,3.362),.036,rim)
   for k in (-1,1):
    g.box('Gilded foot',(dx+k*.626,-.684,.343),(.031,.021,.471),rim,.006)
   g.cyl('Hanging drum',(dx,-.19,3.49),1.03,.31,pewter,54)
   g.cyl('Lens',(dx,-.19,3.331),.981,.036,soft,54)
   g.rod('Pendant',(dx,-.19,3.551),(dx,-.19,4.64),.023,steel)
  g.pop()
