"""10 · 双层理事厅。悬吊螺旋灯带、环桌、悬臂皮椅与上层棕榈园。"""
from forms import *
from arb_geometry import *
CAMS=[
 ((.24,-12.62,1.43),(.03,0,2.10),21.8,(-.27,-11.81,1.64),(0,0,2.33),22.8,'螺旋吊灯下的空席'),
 ((3.4,-6.12,1.48),(1.4,.3,2.38),29,(2.52,-6.13,1.71),(.56,0,2.67),31,'穿过导光桌沿'),
 ((-3.91,-9.07,.89),(-2.68,-4.5,.69),43,(-3.28,-9.26,1.18),(-2.51,-4.63,.88),48,'悬臂椅与酒红皮革'),
 ((8.16,-1.2,6.38),(0,0,3.93),24,(8.2,1.25,6.91),(0,0,3.32),24,'金属环带的上下层'),
 ((1.19,1.4,1.38),(-.46,.05,6.17),19,(-.46,1.02,1.86),(.34,.04,6.85),19,'从环内看向穹灯'),
 ((-.63,7.74,2.42),(0,0,1.32),25,(1.05,7.97,2.13),(-.15,-1,1.61),26,'反看会议厅')]
LIGHTS=[((0,0,7.3),'ffefc9',1340,4),((-4,-3,7.8),'fff6e7',3020,5),((4,3,7.8),'fff2c9',1700,4),((9,0,6.6),'ffe4cd',890,4),((-11,3,7),'fff5d7',1220,4),((2,-9,8.8),'fff4e9',760,4),((0,9.5,8),'dbe7f6',1100,4)]
def build(g):
 floor=mat('C10 | Fumed parquet','504739',.24,.14,kind=2)
 edge=mat('C10 | Bronze dark','513420',.27,.76,kind=4)
 gold=mat('C10 | Aged gold','b58846',.24,.74,kind=4)
 pale=mat('C10 | Champagne metal','d1bf92',.26,.65,kind=4)
 bar=mat('C10 | Silk ribbon','d5b77e',.28,.52,kind=4)
 glint=mat('C10 | Mirror edge','ecd9b2',.15,.86,kind=8)
 white=mat('C10 | Casing','ded8c5',.4,.08)
 liner=mat('C10 | Tray','232025',.29,.27)
 light=mat('C10 | Warm neon','fff3c0',.26,emit=2.42)
 warm=mat('C10 | Luminous alabaster','ffefc5',.35,emit=.39)
 flux=mat('C10 | Violet display','bfa7ff',.21,.35,.55)
 shell=mat('C10 | Ivory leather','d4cdb4',.44,kind=6)
 leather=mat('C10 | Cordovan','8f3f2e',.47,kind=6)
 cushion=mat('C10 | Saddle','b86239',.45,kind=6)
 glass=mat('C10 | Suspended frit','cfc9a5',.16,.21,glass=.91)
 glassB=mat('C10 | Smoked glass','797579',.18,.23,glass=.31)
 plaster=mat('C10 | Acoustic wall','a29980',.65,kind=3)
 timber=mat('C10 | Walnut','806443',.44,kind=2)
 plants=garden(g,10)
 g.group('10 / Hall · ceiling coffers and apron')
 g.box('Timber high-gloss finish',(0,0,-.09),(32,36,.18),floor,.009)
 seams=Batch()
 for x in range(-15,16):
  seams.line((x,-18,.0003),(x,18,.0003),.004,4)
  for y in range(-15+x%4,18,4):seams.line((x,y,.0003),(x+1,y,.0003),.004,4)
 seams.show(g,'Walnut board joints',edge)
 for side in (-1,1):
  g.push((0,side*18,0),0 if side==1 else pi)
  g.box('Perimeter enclosure',(0,.13,5.5),(32,.25,11),plaster)
  g.box('Metal skirting',(0,-.03,.14),(32,.06,.28),pale)
  g.box('Inner balcony fascia',(-1.9,-4.63,1.32),(27.2,.68,2.64),white,.08)
  g.box('Balcony return',(11.53,-2.4,1.32),(.32,4.5,2.64),white,.075)
  g.box('Planted bed',(-2,-2.32,2.5),(27.1,4.5,.2),edge,.055)
  g.box('Recess uplight',(-1.7,-4.974,.11),(26.75,.045,.055),warm)
  for i in range(16):g.box('Vertical acoustic rebate',(-15+i*2,-.004,6.7),(.009,.008,8.6),edge)
  for i,x in enumerate((-12,-9.4,-6.3,-4.6,-1.5,2.33,5.24,7.68,9.01)):palm(g,(x,-2.3,2.53),3.94+(i*17%5)*.407,plants,191+i+side*9,29)
  g.box('Lobby door apron',(13.76,-8.26,2.32),(4.47,.46,4.64),white,.044)
  g.box('Lobby side',(11.58,-4.0,2.32),(.22,8.52,4.64),white,.056)
  g.mesh('Lift portal brow',[(11.31,-8.7,4.63),(15.96,-8.7,4.63),(15.96,-8.7,10.48),(15.51,-8.7,10.48)],[(0,1,2,3)],white)
  g.rod('Lift portal bevel',(11.31,-8.72,4.63),(15.51,-8.72,10.48),.063,pale)
  for i in range(8):
   g.box('Transom',(13.73,-8.51+i*.34,4.59),(4.6,.171,.15),pale,.012)
  g.push((.24,-8.42,0),0)
  # high portal with narrow leaves on the right
  g.box('Lobby door recess',(13.51,-.10,2.04),(4,.2,4.08),liner,.03)
  for s in (-1,1):
   x=13.51+s*.925
   g.box('Bronze framed lobby door',(x,-.23,1.97),(1.846,.115,3.94),pale,.024)
   for i in range(3):g.box('Satin inset',(x,-.295,.983+i*1.095),(1.64,.026,1.03),glassB,.013)
   g.rod('Recessed pull',(13.51+s*.15,-.36,1.15),(13.51+s*.15,-.36,2.38),.029,glint)
   g.box('Illuminated jamb',(13.51+s*1.89,-.25,2.01),(.039,.1,4.02),warm,.008)
  g.pop();g.pop()
  g.box('Acoustic side',(16.12*side,0,5.5),(.24,36,11),plaster)
  for j in range(22):
   y=-16.8+1.6*j
   g.box('Woven screens',(15.927*side,y,5.25),(.136,1.585,10.5),timber if j%6==0 else white,.032)
   for k in range(4):g.box('Fluting',(15.843*side,y-.6+k*.40,5.25),(.05,.056,10.5),plaster,.022)
  for a in (0,pi/2):arc(g,'Floor jamb inset',11.94+side*.02,.001,.012,pale,a,a+pi/2-.19)
 g.box('Acoustic plafond',(0,0,10.71),(32,36,.42),white)
 screen=mat('C10 | Soft grid','fff1ca',.56,emit=.32)
 g.box('Diffusing ceiling',(0,0,10.435),(30.3,34.1,.13),warm)
 for i in range(-12,13):
  g.box('Transverse brass ribs',(i*1.26,0,10.214),(.078,34.2,.16),pale,.01)
  for y in (-10.6,0,10.6):g.box('Slots of light',(i*1.26,y,10.122),(.048,9.6,.024),screen if (i+3*int(y))%5<3 else white)
 for j in range(-18,19):g.box('Ceiling crossbar',(0,j*.94,10.253),(30.4,.045,.20),white,.009)
 g.box('Silk ceiling scrim',(0,0,10.071),(30.41,34.1,.019),mat('C10 | Washed silk','e7dfcf',.65,.03,emit=.18,glass=.53))
 g.group('10 / Helical luminaire · two circuits')
 def spiral(t):return .84+t*(tau*2+.61)
 def lift(t):return .92+t*8.96
 def path(t,r,dz):return (r*cos(spiral(t)),r*sin(spiral(t)),lift(t)+dz)
 # Helical profile has a sloping metal enclosure and four independently inlaid optical fibre strips.
 profile=[(3.60,-.13),(3.61,.22),(3.66,.25),(3.96,.21),(4.2,-.11),(4.19,-.22),(4.16,-.24),(3.62,-.17)]
 skin(g,'Helix / rolled fascia',[[path(j/450,r,h) for r,h in profile] for j in range(451)],bar)
 for r,h,ma,d in [(3.95,-.234,light,.012),(3.72,.247,gold,.019),(3.58,.12,glint,.012),(4.19,-.222,glint,.031),(3.62,.23,glint,.028),(3.76,-.201,light,.036),(4.11,-.235,warm,.014),(3.61,-.118,light,.015)]:
  g.tube('Helix / piping',[path(j/360,r,h) for j in range(361)],d,ma,8)
 for j in range(136):
  t=j/136;r=4.20 if j%2 else 3.6;x,y,z=path(t,r,.03)
  g.rod('Structural filament',(x,y,z),(x,y,10.40),.006 if j%8 else .014,glint if j%2 else pale,6)
  if not j%4:g.cyl('Suspension ferrule',(x,y,z+.135),.033,.27,gold,10)
 lathe(g,'Fritted veil',[(4.27,.96),(4.27,10.38)],glass,160,closed=False)
 arc(g,'Upper retainer',4.31,10.32,.052,gold,n=144)
 arc(g,'Lower retainer',4.27,.967,.021,glint,n=144)
 # Orbital desk lamps, suspended independently of the twin-turn helix.
 for i,(x,y,h,a,b) in enumerate(((-.95,-.8,2.65,.35,.16),(1.48,.52,3.63,-.41,.65),(.77,-.05,3.94,.45,.32),(-.47,1.2,4.78,.24,.25))):
  u=Vector((cos(b),sin(b),.0));v=Vector((-sin(b)*sin(a),cos(b)*sin(a),cos(a)*.19));ctr=Vector((x,y,h))
  def pt(j):return ctr+1.04*u*cos(tau*j/80)+1.04*v*sin(tau*j/80)
  for m,r,dz in [(light,.026,0),(gold,.027,.036)]:g.tube('Floating lamp shade',[pt(j)+Vector((0,0,dz)) for j in range(81)],r,m)
  for j in (3,30,57):g.rod('Spoke',pt(j),(x,y,h+.37),.011,pale,6)
  g.rod('Feed',(x,y,h+.37),(x,y,10.28),.013,edge,6)
  g.cyl('Stem joint',(x,y,h+.42),.047,.2,gold,12)
 g.group('10 / Council ring · radial stations')
 lathe(g,'Tapered plinth',[(2.9,.005),(3.3,.62),(4.88,.74),(4.91,.69),(3.81,.1),(3.62,.005)],edge,144)
 lathe(g,'Tabletop',[(3.36,.745),(3.36,.82),(3.56,.86),(4.96,.855),(5.04,.815),(5.04,.74)],gold,160)
 lathe(g,'Meeting surface',[(3.5,.855),(3.55,.871),(4.96,.871),(5,.855)],pale,160)
 for r,h,w,m in [(4.99,.826,.022,glint),(4.998,.734,.023,glint),(3.71,.872,.012,flux),(3.65,.872,.01,flux),(4.36,.875,.01,light),(4.78,.874,.006,gold)]:
  arc(g,'Circular wiring',r,h,w,m,n=160)
 for j in range(112):
  a=tau*j/112;g.push((0,0,0),a)
  g.rod('Angled undercut',(3.78,0,.106),(4.84,.115,.715),.054,gold,7)
  g.pop()
 g.cyl('Mirror pool',(0,0,.041),3.57,.071,glassB,120)
 for j in range(14):
  a=tau*j/14
  g.push((4.51*cos(a),4.51*sin(a),.88),a+pi/2)
  g.box('Reader foot',(0,0,.009),(.6,.27,.018),edge,.007)
  g.box('Information prism',(0,.06,.085),(.57,.077,.175),glint,.022,(-.31,0,0))
  g.box('Blank optical face',(0,.014,.087),(.527,.01,.136),liner,.004,(-.31,0,0))
  for x in (.184,.211):g.box('Status bead',(x,-.01,.042),(.016,.016,.009),flux)
  g.pop()
 g.group('10 / Cantilever chairs')
 for j,deg in enumerate((-99,-116,-133,-151,-168,173,154,135,116,97,78,59,40,21,2,-17)):
  a=deg*pi/180;r=5.94+.28*sin(j*15.3)
  g.push((r*cos(a),r*sin(a),0),a+pi/2-.28*cos(j*4.3))
  for s in (-1,1):
   x=.356*s
   pts=[(x,.38,.013),(x,-.38,.013),(x,-.42,.033),(x,-.42,.06),(x,-.39,.088),(x,.23,.335),(x,.28,.384),(x,.307,.426),(x,.26,.439),(x,-.24,.45)]
   g.tube('Cantilevered brass leg',pts,.021,glint)
   g.rod('Underseat strut',(x,-.394,.074),(x,.25,.382),.017,pale,8)
  for y,z in ((-.411,.037),(.306,.426),(.38,.019)):g.rod('Bridge',(-.356,y,z),(.356,y,z),.019,pale)
  g.box('Bucket base',(0,.012,.491),(.911,.917,.132),shell,.061)
  g.box('Leather cushion',(0,.019,.573),(.843,.814,.166),leather,.071)
  prof=[(.015,.43),(-.353,.46),(-.493,.538),(-.638,.904),(-.674,1.04),(-.628,1.085),(-.551,1.065),(-.485,.933),(-.289,.604),(.018,.54)]
  skin(g,'Fan back and apron',[[(x,y+.201*x*x*(z+.14),z+.035*x*x) for y,z in prof] for x in (-.478,-.4,-.27,0,.27,.4,.478)],shell,True)
  for s in (-1,1):
   g.tube('Continuous brass edge',[(s*.481,y+.043*(z+.14),z+.009) for y,z in prof[1:7]],.011,pale)
   g.tube('Curved bellows',[(s*.381,-.64,1.05),(s*.382,-.61,.88),(s*.382,-.508,.62),(s*.34,-.48,.545),(s*.2,-.459,.51),(0,-.453,.495)],.009,gold,6)
   g.rod('Back stay',(s*.394,-.56,.68),(s*.349,-.347,.45),.018,pale)
  g.box('Headrest spine',(0,-.656,.983),(.358,.022,.044),gold,.009,(.21,0,0))
  g.box('Upholstered back',(0,-.405,.879),(.851,.14,.486),leather,.075,(.39,0,0))
  g.box('Slim head cushion',(0,-.526,1.085),(.774,.178,.132),cushion,.064,(.22,0,0))
  for s in (-1,1):
   x=s*.458
   g.tube('Armrest welt',[(x,-.5,.76),(x,-.22,.745),(x,.278,.741),(x,.351,.706),(x,.31,.656),(x,-.21,.53)],.026,gold)
   g.box('Armrest pad',(x,-.094,.764),(.145,.818,.116),cushion,.056)
   g.rod('End pin',(x,-.45,.72),(x,-.26,.489),.02,pale,8)
  g.pop()
 g.group('10 / Palm screen')
 palm(g,(-7.98,-6.35,.36),4.51,plants,24,42)
 palm(g,(-7.98,-6.35,.36),3.45,plants,49,31)
 palm(g,(-6.28,-7.16,.05),1.94,plants,88,31)
 palm(g,(-12.4,-1.35,.65),5.52,plants,97,34)
 lathe(g,'Ceramic tub',[(.25,.01),(.36,.51),(.47,.52),(.48,.47),(.33,.01)],pale,52,origin=(-7.98,-6.35,0))



 for i in range(5):palm(g,(-10.7+i*4.9,14.24,2.56),3.91+(i%3)*.73,plants,114+i,31)
 for r in (.56,.63,1.91,2.57):arc(g,'Inner display trim',r,.079,.012,flux if r<2 else pale,n=120)
 for i in range(84):
  g.push((0,0,.08),i*tau/84)
  g.box('Dial indexing',(2.48,0,0),(.16 if i%7 else .34,.016,.006),pale if i%7 else flux)
  g.pop()
