"""07 / Executive office. Curved sling chairs, nickel profiles and walnut library."""
from central_model import *
CAMS=[
 ((-2.468,-4.887,1.088),(1.271,.28,1.101),21.3,(-2.096,-4.683,1.093),(1.355,.32,1.098),21.72,'斜看书房与皮革座席'),
 ((-1.97,-2.119,1.072),(-.708,-1.13,.71),41.,(-1.313,-2.244,1.01),(-.576,-1.097,.698),43.,'会客椅的铬框'),
 ((.827,-2.43,1.24),(1.19,.45,.951),38.,(1.42,-2.18,1.147),(1.33,.553,.939),39.,'办公桌上的黄铜摆件'),
 ((1.156,.723,1.37),(4.582,-1.265,1.461),34.,(1.814,.479,1.27),(4.612,-1.275,1.596),34.,'壁柜嵌件和沙发边灯'),
 ((2.657,-3.306,1.574),(-.34,-.32,1.017),25.,(2.573,-2.52,1.458),(-.477,-.14,1.047),25.,'台灯与留空的座位')
]
LIGHTS=[((x,y,3.017),'fff2db',698,2.3) for x in [-2.37,.47,3.25] for y in [-4.15,-1.093,1.67]]
LIGHTS+=[((3.73,-.556,1.131),'ffe1b6',127,.54)]
def build(g):
 rnd=random.Random(701878)
 cream=mat('P07 Parchment','e7ddc7',.43)
 amber=mat('P07 Brass','9f7745',.29,.7,kind=4)
 chrome=mat('P07 High polish','ded9c7',.137,.91,kind=8)
 tin=mat('P07 Mercury frame','aaa59b',.33,.56,kind=4)
 walnut=mat('P07 Walnut','634431',.39,.03,kind=2)
 oak=mat('P07 Quarter cut oak','917154',.39,.07,kind=2)
 plank=mat('P07 Petrified oak','98774d',.501,.02,kind=2)
 espresso=mat('P07 Lacquer','4e3426',.261,.18,kind=2)
 carpet=mat('P07 Carpet','524438',.83,kind=6)
 stitch=mat('P07 Linen','635743',.94,kind=6)
 black=mat('P07 Anthracite','211e1b',.4,.32)
 cord=mat('P07 Leather','2b241f',.42,.03,kind=6)
 hide=mat('P07 Oxblood','362822',.4,.08,kind=6)
 edge=mat('P07 Piping','866146',.4)
 plaster=mat('P07 Cut gypsum','e5d9c5',.57,kind=0)
 fabric=mat('P07 Cotton upholstery','d8cbbb',.77,kind=6)
 light=mat('P07 Linen diffuser','fff3de',.36,0,2.165)
 lampshade=mat('P07 Pleated silk','ffdfac',.49,0,1.12,kind=6)
 optic=mat('P07 Jade top','9a8a77',.22,.41)
 leaf=[mat('P07 Leaf %d'%i,h,.46,.04,kind=5) for i,h in enumerate(['2b472c','465739','425034','182d22'])]
 ink=[mat('P07 Binder %d'%i,h,.62,.08,kind=6) for i,h in enumerate(['2a3125','2f2625','6f331a','955736','56382c','939057','226156','777366'])]
 bb=g.box;cc=g.cyl;rx=(pi/2,0,0)
 g.group('07.1 / Dark oak and skylights')
 bb('Floor',(0,-1.47,-.06),(10.94,9.3,.117),walnut)
 b=Batch(g,'Herringbone plank')
 for j in range(46):
  for k in range(6):
   b.box(plank,-5.2+k*2.131+.361*(j%3),-5.98+j*.202,-.016,2.129,.200,.032)
 b.flush()
 for x in [-5.392,5.308]:bb('Side wall',(x,-1.47,1.71),(.15,9.5,3.49),walnut)
 for y in [-6.113,2.969]:bb('End wall',(0,y,1.729),(10.92,.121,3.49),plaster)
 bb('Roof',(0,-1.47,3.346),(11,9.41,.21),walnut)
 for i in range(8):
  x=-4.69+1.339*i
  for j in range(6):
   y=-5.324+j*1.504
   bb('Ceiling cassette',(x,y,3.204),(1.327,1.49,.092),plaster,.008)
   if (j%2==1 and i not in [1,3]) or j in [2,4] and i==6:
    bb('Lamp shadow line',(x,y,3.134),(1.208,.49,.092),tin,.013)
    for k in [-1,1]:
     bb('Lamp panel',(x+k*.292,y,3.086),(.564,.425,.026),light,.006)
     for s in [-1,1]:bb('Divider',(x+k*.292+s*.076,y,3.071),(.017,.422,.008),cream)
 for y in [-6.003,2.878]:
  bb('Baseboard',(0,y,.101),(10.66,.172,.198),espresso,.017)
  bb('Coffer',(0,y,2.898),(10.67,.314,.362),cream,.061)
  bb('Cornice',(0,y,2.674),(10.599,.375,.027),tin,.009)
  bb('Light slot',(0,y,1.573),(10.59,.35,.281),cream,.039)
  for k in range(8):bb('Continuous strip',((k-3.5)*1.318,y-.194 if y>0 else y+.194,1.568),(1.181,.104,.168),light,.048)
 for x in [-4.591,-3.827,-3.056,-2.283,-1.512,-.741,.032,.807,1.579,2.353,3.126,3.898,4.671]:
  bb('File cabinet',(x,2.53,.416),(.771,.635,.677),espresso,.014)
  bb('Timber front',(x,2.192,.421),(.754,.045,.622),walnut,.008)
  bb('Pull',(x,2.16,.681),(.592,.052,.021),tin,.007)
 bb('Top trim',(0,2.472,.794),(10.21,.777,.075),cream,.016)
 bb('Wainscot',(0,2.681,1.116),(10.289,.205,.528),plaster,.02)
 for q in [-1,1]:
  bb('Air slot',(q*3.276,2.709,2.712),(1.31,.081,.166),cream,.023)
  for i in range(6):
   bb('Louvre',(q*3.276,2.662,2.658+.022*i),(1.195,.028,.011),tin,.003)
 for s in [-1,1]:
  bb('Front liner',(s*2.09,-5.872,1.314),(3.992,.228,2.64),walnut,.031)
  bb('Reveal door',(-5.27,-1.77+s*.676,1.357),(.168,1.34,2.691),oak,.016)
  bb('Door lever',(-5.16,-1.77+s*.158,1.201),(.083,.036,.524),chrome,.024)
 bb('Carpet',(.08,-.346,.012),(5.25,4.894,.024),carpet,.011)
 b=Batch(g,'Woven rib')
 for j in range(175):
  x=.08+(j-87)*.0298
  b.box(stitch if j%7==0 else carpet,x,-.346,.025,.008 if j%7==0 else .012,4.839,.003)
  for k in range(3):b.box(stitch,x,-2.653+k*.085,.03,.0295,.025,.003)
 for x in [-2.482,2.652]:b.box(stitch,x,-.346,.029,.017,4.844,.004)
 for y in [-2.739,2.045]:b.box(stitch,.08,y,.028,5.127,.023,.004)
 b.flush()
 g.group('07.2 / Studio seating')
 # Curved elastomer suspension and articulated metallic X supports.
 def sling(pos,a):
  g.push(pos,a)
  points=[(.407,.404),(.304,.381),(.176,.366),(.087,.362),(-.029,.36),(-.136,.37),(-.208,.418),(-.256,.507),(-.311,.645),(-.359,.824),(-.43,1.009),(-.494,1.065)]
  for i in range(11):
   x=(i-5)*.069
   rings=[]
   for j,(y,z) in enumerate(points):
    a=points[max(0,j-1)];b=points[min(len(points)-1,j+1)]
    t=atan2(b[1]-a[1],b[0]-a[0])
    rings.append([(x+.033*cos(k*tau/14),y-.056*sin(k*tau/14)*sin(t),z+.056*sin(k*tau/14)*cos(t)) for k in range(14)])
   stack(g,'Saddle seam',rings,cord if i%2 else hide,smooth=True,caps=True)
  for s in [-1,1]:
   x=.385*s
   g.tube('Sling contour',[(x,y,z) for y,z in points],.018,chrome,10)
   g.tube('Cantilever toe',[(x,-.185,.368),(x,-.046,.277),(x,.31,.068),(x,.285,.049),(0,.285,.049)],.014,chrome,10)
   g.tube('Cantilever heel',[(x,.281,.366),(x,.076,.252),(x,-.302,.065),(x,-.30,.049),(0,-.30,.049)],.014,chrome,10)
   cc('Hinge',(s*.393,.039,.232),.024,.036,amber,16,(0,pi/2,0))
  for y,z in (points[0],points[-1]):
   g.rod('Binding',(-.385,y,z),(.385,y,z),.048,cord,18)
  g.pop()
 sling((-.632,-1.167,.012),-.144)
 sling((.824,-1.13,.012),.198)
 # High backed leather swivel seat.
 cc('Piston',(-.173,1.167,.31),.055,.431,chrome,24)
 for j in range(5):
  x=-.173+.361*cos(tau*j/5);y=1.167+.361*sin(tau*j/5)
  g.rod('Star leg',(-.173,1.167,.21),(x,y,.096),.029,chrome)
  cc('Castor',(x,y,.075),.047,.063,black,12,rx)
 bb('Seat',(-.173,1.169,.527),(.782,.709,.216),black,.083)
 bb('Backrest',(-.173,1.536,.934),(.722,.18,.961),black,.072,(-.285,0,0))
 for s in [-1,1]:
  x=-.173+s*.376
  g.tube('Armrest',[(x,1.421,1.191),(x,1.242,.929),(x,.947,.852),(x,.858,.771),(x,.96,.52)],.031,chrome)
  bb('Arm pad',(x,1.114,.904),(.075,.329,.094),cord,.039,(.31,0,0))
 for i in range(4):bb('Headrest band',(-.173,1.445+i*.046,.899+i*.126),(.654,.123,.138),black,.05,(-.285,0,0))
 g.group('07.3 / Steel table')
 for x in [-1.517,1.514]:
  for y in [-.441,.44]:bb('Table leg',(x,y,.411),(.068,.138,.747),tin,.021)
  bb('Runner',(x,0,.061),(.066,1.021,.069),tin,.026)
 bb('Table apron',(0,.39,.638),(2.914,.081,.25),walnut,.018)
 bb('Table frame',(0,0,.783),(3.38,1.244,.119),tin,.035)
 bb('Writing desk',(0,0,.852),(3.45,1.28,.044),optic,.021)
 bb('Nickel return',(0,-.644,.843),(3.401,.02,.022),chrome,.008)
 for s in [-1,1]:
  bb('Polished foot',(s*1.517,0,.066),(.074,1.041,.046),chrome,.014)
  for q in [-1,1]:
   bb('Shelf end',(s*1.517,q*.444,.71),(.093,.166,.107),tin,.024)
   cc('Inset stud',(s*1.568,q*.444,.712),.029,.014,chrome,18,(0,pi/2,0))
 slab(g,'Leather mat',(.085,.14,.883),1.501,.744,.015,.065,cord)
 for j in range(3):
  slab(g,'Document tray',(.331,.063,.902+.009*j),.431,.283,.008,.012,cream,(0,0,-.015*j))
 # Adjustable gooseneck task lamp
 g.push((-.101,.103,0),.066)
 bb('Lamp base',(-1.201,.087,.903),(.399,.163,.054),black,.024)
 g.tube('Nickel neck',[(-1.262,.077,.934),(-1.398,.047,1.145),(-1.415,.022,1.297),(-1.286,.034,1.375),(-.745,.026,1.476),(-.592,.032,1.544)],.0065,black,12)
 bb('Softbox',(-.688,.054,1.542),(.335,.128,.025),cream,.012,(0,-.132,0))
 bb('Diode bar',(-.688,.054,1.525),(.301,.111,.011),light,.004,(0,-.132,0))
 g.pop()
 # A suspended balance sculpture and a stack of reference binders.
 cc('Plinth',(.883,.314,.919),.161,.069,espresso,36)
 for a in [0,.27,1.02]:
  g.tube('Kinetic brass arc',[(.883+.223*cos(tau*i/48)*cos(a),.314+.223*cos(tau*i/48)*sin(a),1.197+.252*sin(tau*i/48)) for i in range(49)],.011,amber,8)
 g.oval('Pendulum',(.883,.314,1.148),(.055,.055,.081),chrome,24)
 g.rod('Fine wire',(.883,.314,1.224),(.883,.314,1.451),.004,amber)
 for k in range(4):bb('Archive',(1.348,.251,.918+.078*k),(.441,.357,.073),ink[k],.006,(0,0,.028*k))
 # Back wall abstract prints, no readable inscriptions.
 for x in [-2.049,.607,.852,1.121]:
  bb('Picture frame',(x,2.431,1.091),(.389,.056,.498),black,.014,(-.068,0,0))
  bb('Print',(x,2.397,1.091),(.354,.016,.451),cream,.002,(-.068,0,0))
  for k in range(4):bb('Tone study',(x,2.375, .975+.081*k),(.258,.015,.055),ink[(k+2)%8],.002)
 g.group('07.4 / Library and reading couch')
 for y in [2.658,.739,-1.052,-2.832,-4.672]:
  bb('Library vertical',(4.807,y,2.107),(.734,.089,2.186),espresso,.01)
 for j in range(5):
  z=1.347+j*.461
  bb('Chestnut plank',(4.794,-1.54,z),(.788,8.819,.068),walnut,.013)
  bb('Frieze',(4.388,-1.54,z),(.027,8.79,.049),amber,.011)
  if j in [0,4]:bb('Accent lamp',(4.498,-1.54,z-.052),(.067,8.562,.036),light,.006)
 for z in [1.405,3.044]:
  bb('Backlit canopy',(4.597,-1.673,z),(.523,8.684,.106),espresso,.007)
 for i in range(4):
  y=1.676-i*1.814
  for j in range(4):
   start=y-.786
   if i==2 or (j+i)%5==2:continue
   b=Batch(g,'Library binding')
   for k in range(rnd.randrange(6,17)):
    w=rnd.uniform(.044,.096);h=rnd.uniform(.211,.39);z=1.388+j*.461
    m=rnd.choice(ink)
    b.box(m,4.677,start+w*.5,z+h*.5,.33,w-.003,h)
    b.box(cream,4.647,start+w*.5,z+h+.0003,.237,w-.011,.001)
    b.box(amber,4.509,start+w*.5,z+h*.804,.007,w-.004,.009)
    if k%3==2:b.box(amber,4.509,start+w*.5,z+h*.728,.007,w-.004,.006)
    start+=w
   b.flush()
 # Library imprints and stacked horizontal folios on the high shelves.
 for j,(yc,h,spread) in enumerate([(1.92,2.322,5),(.021,1.399,6),(-3.23,2.794,3),(-.462,2.307,4)]):
  for k in range(spread):
   g.push((4.753+.033*sin(k+j),yc+.038*cos(k-j),h+k*.051),.066*sin(k+j))
   bb('Vellum block',(0,0,.021),(.418,.564,.037),cream,.004)
   bb('Trim',(-.215,0,.021),(.028,.564,.048),ink[(k+j+1)%8],.004)
   for q in [-1,1]:bb('Copper detail',(-.232,q*.211,.021),(.004,.016,.037),amber)
   g.pop()
 for y in [1.856,1.666,1.484]:
  cc('Vase foot',(4.672,y,1.452),.071,.115,espresso,32)
  g.oval('Tapered stone',(4.672,y,1.547),(.092,.086,.136),cream if y<1.88 else optic,24)
  cc('Vase neck',(4.672,y,1.68),.046,.088,amber,28)
 # Radius study on a bronze-on-beech triptych.
 bb('Relief backing',(4.329,-1.931,2.312),(.106,1.812,1.199),black,.025)
 bb('Relief panel',(4.272,-1.931,2.312),(.018,1.773,1.155),plank,.005)
 for s in [-1,1]:
  for j in range(6):
   g.tube('Inlay',[(4.254,-2.799+1.728*i/48,2.31+s*(.054+j*.066+.128*cos(pi*i/48)+.047*sin(i*.169+j*.143))) for i in range(49)],.011,amber if j%2==0 else espresso)
 bb('Sofa',(4.141,-3.17,.241),(1.327,3.736,.392),fabric,.114)
 bb('Divan back',(4.671,-3.17,.711),(.332,3.644,.911),fabric,.121)
 for s in [-1,1]:bb('Divan arm',(4.164,-3.17+s*1.74,.537),(1.193,.229,.545),fabric,.091)
 for j in range(3):
  y=-4.211+j*1.047
  bb('Sofa bolster',(4.011,y,.492),(1.031,1.033,.24),cream,.091)
  bb('Back cushion',(4.411,y,.846),(.31,1.022,.694),cream,.119,(0,.176,0))
  for s in [-1,1]:
   g.tube('Cushion welting',[(4.016+dx,y+dy,.499+.087*s) for dx,dy in roundrect(1.027,1.024,.122,12)+[roundrect(1.027,1.024,.122,12)[0]]],.0068,stitch,8)
 for x in [3.614,4.29]:
  for y in [-.966,-.131]:bb('End table foot',(x,y,.305),(.039,.049,.571),black,.015)
 for z in [.216,.591]:bb('End table',(3.957,-.536,z),(.81,.973,.078),espresso,.018)
 for k in range(3):bb('Bound catalogue',(3.878,-.688,.29+k*.08),(.403,.606,.076),ink[k+1],.01,(0,0,.027*k))
 g.oval('Porcelain base',(3.94,-.546,.806),(.149,.149,.178),cream,28)
 cc('Lamp harp',(3.94,-.546,1.071),.023,.33,chrome,16)
 revolve(g,'Pleated shade',3.94,-.546,[(1.08,.259),(1.419,.176)],lampshade,64,True,False)
 for k in range(48):
  a=k*tau/48;g.rod('Shade pleat',(3.94+.259*cos(a),-.546+.259*sin(a),1.08),(3.94+.176*cos(a),-.546+.176*sin(a),1.418),.002,cream,6)
 for z,r in [(1.081,.26),(1.416,.178)]:g.ring('Shade binding',r,z,.005,cream,48,(3.94,-.546))
 g.group('07.5 / Ficus')
 def ficus(x,y,z,s):
  revolve(g,'Planter',x,y,[(z,.196*s),(z+.45*s,.297*s),(z+.47*s,.308*s),(z+.49*s,.287*s),(z+.462*s,.274*s)],espresso,36,True,True)
  for k in range(10):
   a=k*2.401;d=Vector((cos(a),sin(a),0));o=Vector((x,y,z+.442*s));up=Vector((0,0,1));side=Vector((-d.y,d.x,0))
   h=s*(.59+1.113*k/10)
   stem=[o+d*(.26*s*(i/11)**2)+up*h*i/11 for i in range(12)]
   g.tube('Stem',stem,.011*s,leaf[-1],8)
   b=Batch(g,'Ficus leaves')
   for j in range(4,12):
    p=stem[j];turn=d*.486+side*(1 if j%2==0 else -1)*.864;norm=turn.cross(up)
    verts=[];faces=[]
    for n in range(9):
     q=n/8;mid=p+turn*(.316*q*s)+up*((.195*sin(q*pi*.817)-.173*q*q)*s)
     w=.078*s*sin(q*pi)**.76
     verts.extend([tuple(mid-w*norm),tuple(mid+w*.293*up),tuple(mid+w*norm)])
     if n:
      i=n*3
      faces.extend([(i-3,i-2,i+1,i),(i-2,i-1,i+2,i+1)])
    b.add(rnd.choice(leaf),verts,faces)
   b.flush()
 ficus(2.834,1.708,.004,.991)
 ficus(-4.24,-4.147,.002,1.214)
