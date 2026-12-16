"""11 / Subcanopy ecology deck. Toric light vault, conservation wall and tending arm."""
from forms import *
from arb_geometry import *
CAMS=[
 ((-.42,-22.1,1.52),(-.68,2.34,2.18),19.7,(.39,-21.35,1.59),(-.35,2.3,2.24),20.12,'穹灯下的温控区'),
 ((-4.93,-17.42,1.28),(-2.24,-15.55,1.36),21.7,(-4.13,-17.89,1.71),(-2.40,-15.49,1.52),24.3,'机械臂的转接与锁环'),
 ((-2.73,-7.92,1.85),(-.6,2.83,2.5),30,(-1.29,-7.04,1.89),(-.29,2.36,2.86),33,'锥叶林与环形培养架'),
 ((6.9,7.66,2.55),(7.84,13.34,3.36),30,(5.32,8.51,2.72),(6.54,13.12,3.09),32,'样本仓的弧面密封'),
 ((-8.61,-2.79,1.1),(.29,0,4.9),19,(-8.25,-4.61,1.4),(.1,0,5.11),19,'下沉天幕的经纬'),
 ((9.76,-5.77,1.73),(13.7,.17,1.75),31,(8.36,-5.41,1.39),(13.79,.38,1.92),31,'隔离罩下的样本台')]
LIGHTS=[((0,0,3.93),'ffffd4',1150,4.8),((-6,-4,5.7),'faffe2',2680,4.61),((7,-6,5.8),'ffffed',2760,6.1),((1,-10.26,5.5),'fffde4',2250,4.6),((-6,7,5.1),'faffcb',1740,4.23),((7,7,5.4),'fffed8',1650,4.0),((-2,-14.71,5.9),'edffc6',1230,3.65),((13.65,-.1,2.6),'e2fffb',756,2.15),((-13.65,-.1,2.6),'e6fbff',770,2.3),((0,11,5.6),'d8ff81',990,5),((-4.92,-17.11,2.7),'fffcde',430,1.72),((.64,-3.27,3.97),'eeffe7',710,2.38)]
def conifer(g,h,org,seed,mats,trunk):
 rng=Random(seed)
 blades=[Batch() for i in range(len(mats))];stems=Batch()
 o=Vector(org);z=Vector((0,0,1))
 stems.line(o,o+z*h,.026*h,9,.006)
 for i in range(78):
  t=.083+.904*i/77
  a=2.4*i+rng.uniform(-.19,.19)
  d=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0))
  r=h*((1-t)**.85)*rng.uniform(.181,.284)
  p=o+z*t*h;tip=p+d*r-z*r*.25
  stems.line(p,tip,.011*h*(1-t),4,.003)
  shade=rng.randrange(3);b=blades[shade]
  for j in range(6):
   q=p.lerp(tip,(j+.4)/6)
   for s in (-1,1):
    w=(u*s+d*(.54+j*.24))*r*(1-j*.142)*rng.uniform(.17,.45)
    v=z*r*rng.uniform(-.25,.11)
    b.leaf(q,w+v,d*r*.096,.44)
    blades[shade+1].leaf(q+z*.01,w*.88+z*r*rng.uniform(.13,.34),u*r*.069,.46)
  b.leaf(tip,d*r*.12+z*r*.096,u*r*.058)
 stems.show(g,'Specimen / central stem',trunk,True)
 for b,m in zip(blades,mats):b.show(g,'Specimen / needles',m)

def build(g):
 grey=mat('M11 | Pearl','d1d6c3',.282,.138)
 slab=mat('M11 | Etched terrazzo','bbc1a7',.271,.125,kind=1)
 shade=mat('M11 | Moss backdrop','828675',.55,kind=3)
 tray=mat('M11 | Ceramic','f2f2de',.33,.12)
 shadow=mat('M11 | Gasket','223337',.48,.15)
 lead=mat('M11 | Graphite','364042',.38,.5,kind=4)
 steel=mat('M11 | Chromed span','aaaead',.19,.83,kind=8)
 wire=mat('M11 | Service couplings','858782',.28,.61,kind=4)
 gun=mat('M11 | Pivot','465052',.36,.32,kind=4)
 frost=mat('M11 | Etched partitions','dae7df',.172,.12,glass=.82)
 film=mat('M11 | Glazing','aababc',.16,.16,glass=.69)
 clear=mat('M11 | Cylindrical hoods','dde9c8',.164,.16,glass=.86)
 pool=mat('M11 | Condensate','689086',.16,.23,glass=.25,kind=7)
 pad=mat('M11 | Emerald panelling','3c6d68',.33,.11)
 neon=mat('M11 | Phosphor','f4ffcf',.24,emit=2.12)
 back=mat('M11 | Opal diffuser','f6ffe3',.32,emit=1.023)
 pale=mat('M11 | Sterile light','e6fdff',.27,emit=1.57)
 mint=mat('M11 | Sightglass','c7eb78',.33,emit=1.09)
 jade=mat('M11 | Culture','8cac30',.24,.08,emit=.35)
 gold=mat('M11 | Threshold','dfbe52',.36,.36,kind=4)
 leaves=[mat('M11 | Needle '+s,s,.65,kind=5) for s in ('172b1f','243f28','2c4836','3c6143','586e43')]
 moss=mat('M11 | Moss','41552f',.63,kind=5)
 g.group('11 / Containment ring')
 g.cyl('Floor',(0,0,-.12),25,.24,shade,160)
 g.cyl('Inner working deck',(0,0,.088),16.58,.176,slab,168)
 lathe(g,'Perimeter apron',[(16.47,.021),(16.5,.177),(17.43,.166),(17.61,.023)],grey,176)
 for r,z,w,m in [(16.46,.173,.023,steel),(16.62,.164,.029,lead),(17.42,.166,.026,wire),(15.54,.171,.014,wire),(9.83,.17,.012,gun),(8.21,.174,.017,wire),(5.28,.172,.035,lead),(5.41,.168,.017,neon)]:
  arc(g,'Deck radius',r,z,w,m,n=176)
 for i in range(23):
  a=tau*i/23
  g.rod('Deck segment',(5.3*cos(a),5.3*sin(a),.17),(16.47*cos(a),16.47*sin(a),.17),.008,wire,4)
 lathe(g,'Back shell',[(24.69,.0),(24.69,9.56),(24.96,9.56),(24.96,.0)],shade,144)
 lathe(g,'Ceiling service cowl',[(12.43,6.76),(13.35,6.76),(16.03,6.75),(24.72,6.3),(24.74,8.94),(12.43,8.94)],shade,160)
 for i in range(34):
  a=tau*i/34
  g.push((0,0,0),a)
  g.box('Bridging panel',(24.31,.0,3.13),(.43,4.44,6.26),grey,.09)
  g.box('Skirting',(24.05,.0,.37),(.15,4.48,.72),wire,.044)
  for z in (2.18,4.91):g.box('Utility strip',(24,.0,z),(.261,4.377,.095),wire,.025)
  g.box('Long recessed light',(17.78,0,6.53),(.09,2.66,.043),neon,.014)
  if i%3==0:
   g.box('Entry case',(23.77,.0,1.59),(.37,3.76,3.18),wire,.13)
   for s in (-1,1):
    g.box('Doorleaf',(23.57,s*.852,1.509),(.17,1.683,3.01),lead,.042)
    g.box('Translucent inset',(23.46,s*.858,1.733),(.087,1.5,1.402),film,.033)
    g.box('Lock',(23.38,s*.227,1.15),(.066,.288,.098),steel,.024)
  g.pop()
 g.group('11 / Toric light vault')
 def h(r):return 4.11+2.61*(1-math.exp(-((r/4.04)**1.67)))
 def pos(t,r,dz=.0):return (r*cos(t),r*sin(t),h(r)+dz)
 profile=[(.28+i*.153,h(.28+i*.153)) for i in range(82)]
 lathe(g,'Translucent light envelope',profile,back,144,smooth=True,closed=False)
 for i in range(49):
  a=tau*i/49
  g.tube('Radial glazing mullion',[pos(a,.39+12.15*j/48,-.031) for j in range(49)],.023 if i%7 else .048,gun,7)
 for i,r in enumerate((.46,1.14,1.84,2.57,3.38,4.17,5.19,6.34,7.61,8.94,10.38,11.69,12.48)):
  arc(g,'Latitude band',r,h(r)-.035,.024 if i not in (5,7,12) else .047,lead,n=124)
 lathe(g,'Perimeter cove',[(12.46,6.61),(12.49,6.89),(12.92,6.89),(12.92,6.736),(12.73,6.61)],tray,144)
 arc(g,'Cove reveal',12.67,6.61,.025,pale,n=148)
 g.cyl('Central oculus',(0,0,4.06),.53,.16,steel,64)
 g.cyl('Central aperture',(0,0,3.995),.449,.071,neon,60)
 for i,a in enumerate((-2.29,-.49,1.47)):
  r=7.84
  g.push((r*cos(a),r*sin(a),5.944),a)
  g.cyl('Round diffuser bezel',(0,0,.22),2.566,.31,steel,92)
  g.cyl('Round diffuser face',(0,0,.053),2.49,.059,neon,92)
  arc(g,'Diffuser beading',2.49,.022,.026,tray,n=88)
  g.pop()
 for r,z,w,m in [(3.14,4.43,.03,lead),(3.19,4.37,.03,steel),(3.18,4.345,.017,neon),(3.09,4.364,.018,pad),(2.69,4.58,.021,wire),(3.24,4.67,.031,wire)]:
  arc(g,'Graduated prism rim',r,z,w,m,n=136)
 for i in range(32):
  a=i*tau/32
  g.rod('Light baffle stretcher',(3.17*cos(a),3.17*sin(a),4.34),(3.17*cos(a),3.17*sin(a),h(3.17)),.018,steel,8)
 g.group('11 / Specimen ring · climate-controlled canisters')
 for i in range(-5,6):
  a=pi/2+.169*i
  g.push((15.37*cos(a),15.37*sin(a),0),a+pi/2)
  g.box('Raised spine',(0,-.447,3.335),(2.544,1.16,6.67),gun,.116)
  for x in (-1.14,1.14):
   g.box('Chassis side',(x,.143,3.319),(.196,.409,6.625),grey,.059)
   g.rod('Circulation rail',(x,.349,.344),(x,.349,6.53),.055,steel,8)
  for j in range(3):
   z=1.367+j*2.086
   g.push((0,0,z),0)
   for r,y,l,m,n in [(1.002,.229,1.27,wire,44),(.96,.821,.26,grey,48),(.879,.924,.257,lead,48),(.828,1.051,.079,mint,48),(.729,1.083,.119,jade,48),(.669,1.161,.091,mint,48),(.46,1.235,.166,tray,36),(.374,1.336,.113,jade,32)]:
    g.cyl('Culture chamber',(0,y,0),r,l,m,n,(pi/2,0,0))
   g.oval('Viewing lens',(0,1.381,0),(.421,.261,.421),clear,24)
   g.oval('Culture fluid',(0,1.396,0),(.365,.22,.365),jade if (i+j)%4 else mint,20)
   for q in (-1,1):
    g.box('Braced flexure',(q*.934,.747,.704),(.312,.412,.384),wire,.04)
    g.box('Caliper',(q*.934,.983,.723),(.266,.083,.293),grey,.025)
    for z0 in (.632,.8):
     g.cyl('Trim screws',(q*.934,1.037,z0),.038,.038,lead,6,(pi/2,0,0))
    g.tube('Twin feed pipes',[(q*1.122,.399,-.94),(q*1.122,.453,-.133),(q*1.122,.481,.631),(q*1.04,.675,.712)],.045,steel,8)
   for k in range(9):
    a=.733+k*.182
    g.cyl('Chromatic depth tick',(.804*cos(a),1.101,.804*sin(a)),.021,.037,lead,8,(pi/2,0,0))
   g.tube('Lens shadow bead',[(.671*cos(k*tau/36),1.197,.671*sin(k*tau/36))for k in range(37)],.017,wire,7)
   g.box('Inspection flange',(-.235,1.555,0),(.149,.122,.203),wire,.029)
   g.cyl('Capture screw',(-.235,1.631,0),.042,.038,lead,6,(pi/2,0,0))
   g.tube('Lens flexure',[(-.236,1.609,.024),(-.338,1.551,.129),(-.383,1.452,.169),(-.43,1.143,.201)],.021,wire,7)
   for k in range(7):
    th=k*tau/7
    g.cyl('Bayonet lug',(.916*cos(th),.97,.916*sin(th)),.043,.077,steel,7,(pi/2,0,0))
   g.box('Service block',(.77,1.1,-.61),(.35,.25,.26),lead,.034)
   g.box('Ready light',(.77,1.245,-.61),(.206,.04,.055),neon)
   g.tube('Drain hose',[(.77,1.199,-.74),(.863,1.071,-.94),(1.03,.77,-.95),(1.104,.33,-.65)],.032,wire,6)
   g.pop()
  g.pop()
 g.group('11 / Island greenhouse')
 for r,hgt,z,m in [(4.99,.291,.285,steel),(4.87,.24,.463,tray),(4.59,.152,.532,pool),(3.76,.135,.599,wire),(3.61,.19,.704,moss)]:
  g.cyl('Raised horticulture bed',(0,0,z),r,hgt,m,108)
 for r,z,w,m in [(4.89,.54,.021,pale),(4.73,.596,.023,steel),(4.15,.615,.022,mint),(3.77,.739,.049,steel)]:
  arc(g,'Planter trim',r,z,w,m,n=120)
 lathe(g,'Protective screen',[(4.819,.531),(4.819,1.32)],frost,128,closed=False)
 arc(g,'Upper drip edge',4.82,1.321,.038,steel,n=128)
 for i in range(12):
  a=tau*i/12;g.rod('Fence post',(4.819*cos(a),4.819*sin(a),.55),(4.819*cos(a),4.819*sin(a),1.32),.023,wire,7)
 for j,(x,y,hgt) in enumerate(((-1.82,.75,2.85),(-.54,-1.25,2.37),(.0,1.2,3.04),(1.12,-.57,3.24),(2.56,.6,2.18),(-2.76,-.51,2.29),(-1.52,-.86,1.79),(2,1.52,2.5),(.89,-1.86,2.02))):
  conifer(g,hgt*1.101,(x,y,.78),j+70,leaves,shadow)
 rng=Random(427)
 for i in range(61):
  a=i*2.399;r=rng.uniform(.6,3.26)
  g.oval('Moss clump',(r*cos(a),r*sin(a),.796),(rng.uniform(.22,.59),rng.uniform(.29,.61),rng.uniform(.17,.42)),leaves[i%5],9)
 # Distinct broadleaf understorey around the needle specimens
 clusters=[Batch() for j in range(5)]
 for j in range(380):
  a=j*2.399;r=rng.uniform(.93,3.314);base=Vector((r*cos(a),r*sin(a),.832))
  axis=Vector((.055*cos(a),.055*sin(a),rng.uniform(.18,.59)))
  for t in range(16):
   b=a+2.379*t
   d=Vector((cos(b),sin(b),0));u=Vector((-sin(b),cos(b),0))
   clusters[(j+t)%5].leaf(base+axis*(t/17),d*rng.uniform(.102,.293)+axis*rng.uniform(-.07,.28),u*rng.uniform(.035,.077),.5)
 for j,c in enumerate(clusters):c.show(g,'Rosette leaves',leaves[j])
 g.group('11 / Side aisles · instrumentation')
 for s in (-1,1):
  g.push((s*13.29,-3.35,.176),s*.55)
  for z,r,hgt,m in ((.08,3.19,.136,lead),(.185,3.07,.078,steel),(.361,2.21,.284,wire),(.74,1.87,.69,grey),(.994,2.83,.152,wire),(1.099,2.91,.09,tray),(2.83,3.44,.068,pale),(3.083,3.45,.493,grey),(3.383,3.22,.132,wire)):
   g.cyl('Instrument plinth',(0,0,z),r,hgt,m,80)
  g.cyl('Observation chamber',(0,0,1.98),2.91,1.69,clear,90)
  arc(g,'Enamel trim',3.443,2.96,.026,steel,n=88)
  for j in range(16):
   a=tau*j/16;g.push((0,0,0),a)
   g.rod('Stanchion',(2.91,0,.156),(2.91,0,2.84),.037,steel,8)
   g.box('Cabinet ring',(1.76,0,1.84),(.57,.66,1.51),pad,.064)
   for u in range(6):
    g.box('Drawer',(2.09,0,1.36+.171*u),(.39,.622,.131),grey,.021)
    g.box('Readout',(2.3,.139,1.36+.171*u),(.031,.161,.025),mint if u%2 else shadow)
   for z0 in (1.356,1.868,2.209):
    g.box('Locking strip',(2.291,-.129,z0),(.023,.231,.037),wire,.007)
    g.cyl('Drawer lock',(2.32,-.245,z0),.024,.037,steel,6,(0,pi/2,0))
   g.box('Touch panel',(2.062,0,2.514),(.047,.51,.237),lead,.016)
   g.pop()
  g.pop()
 # Straight guard strips with a twin cable sweep
 for s in (-1,1):
  for r in (10.54,10.84,11.03):arc(g,'Track',r,.196,.019,wire,3.31 if s==1 else 5.11,4.28 if s==1 else 6.13,48)
  g.push((s*8.59,5.44,.176),s*.7)
  for i in (-1,1):
   g.box('Rack end',(i*1.88,0,1.33),(.151,.68,2.66),wire,.043)
  for j in range(5):
   z=.321+j*.486
   g.box('Slotted tray',(0,0,z),(3.69,.79,.078),grey,.031)
   for i in range(12):g.box('Vent',(i*.29-1.58,-.36,z+.21),(.218,.061,.342),lead,.016)
  g.pop()
 g.group('11 / Culture transfer station')
 for px,py,ang in [(-4.32,-18.43,-.22),(-8.19,-9.28,.366),(8.81,1.56,-.5)]:
  g.push((px,py,0),ang)
  g.box('Culture bench',(.0,.0,.53),(1.74,.795,1.051),wire,.048)
  g.box('Stone lip',(.0,.0,1.094),(1.88,.918,.092),tray,.022)
  for d in (-1,1):
   g.box('Inset front',(d*.413,-.403,.575),(.797,.039,.879),grey,.018)
   g.box('Flush pull',(d*.413,-.437,.908),(.508,.062,.046),lead,.013)
   for s in (-1,1):g.rod('Hood pole',(.851*d,s*.395,1.106),(.851*d,s*.395,2.096),.027,steel,12)
  for j in range(4):
   z=1.162+.23*j
   g.box('Carrier strip',(0,-.371,z),(1.723,.045,.053),lead,.005)
   g.box('Glass slide tray',(0,0,z),(1.711,.775,.045),frost,.004)
   for k in range(7):
    x=-.672+.218*k
    g.cyl('Seedling vial',(x,-.189,z+.095),.071,.14,clear,16)
    g.cyl('Liquid culture',(x,-.189,z+.053),.067,.058,pad if (k+j)%2 else jade,16)
    g.cyl('Sample lid',(x,-.189,z+.167),.074,.025,wire,16)
  g.box('Hood cap',(0,0,2.113),(1.79,.847,.097),grey,.018)
  g.box('UV lip',(0,-.393,2.058),(1.532,.052,.022),pale,.005)
  g.pop()
 g.group('11 / Six-axis tending arm')
 g.push((-2.83,-15.49,.176),-.3)
 g.box('Base block',(0,0,.063),(1.16,1.03,.126),lead,.045)
 for x in (-.493,.493):
  for y in (-.425,.425):g.cyl('Hex',(x,y,.131),.057,.05,steel,6)
 for z,r,hgt,m in ((.204,.426,.164,wire),(.292,.392,.041,shadow),(.343,.394,.071,gun),(.39,.378,.026,steel),(.453,.364,.122,lead)):
  g.cyl('Azimuth drive',(0,0,z),r,hgt,m,48)
 points=[(0,0,.699),(.553,.028,1.94),(1.16,.053,2.071),(1.44,.041,2.003)]
 for j,(p,r) in enumerate(zip(points,(.359,.267,.174,.137))):
  for y,s,m in ((.0,1,gun),(-.81,.91,wire),(-.90,.84,lead),(-.98,.59,gun),(-1,.48,wire),(.89,.92,shadow)):
   g.cyl('Reduction gear',(p[0],p[1]+r*y,p[2]),r*s,(1.68 if y==0 else .114)*r,m,38,(pi/2,0,0))
  for k in range(7):
   a=tau*k/7
   g.cyl('Cap screw',(p[0]+.689*r*cos(a),p[1]-.97*r,p[2]+.69*r*sin(a)),r*.076,r*.065,steel,6,(pi/2,0,0))
  for dy,rad,deep,ma in [(1.057,.411,.075,lead),(1.111,.307,.052,wire),(1.164,.187,.061,steel),(1.198,.111,.011,pad)]:
   g.cyl('Concentric torque collar',(p[0],p[1]-r*dy,p[2]),r*rad,r*deep,ma,40,(pi/2,0,0))
  for k in range(15):
   a=k*.162-1.35
   g.cyl('Torque index',(p[0]+r*.793*cos(a),p[1]-r*.971,p[2]+r*.793*sin(a)),.006,.017,steel if k%5 else pale,6,(pi/2,0,0))
  if j>=3:continue
  d=(Vector(points[j+1])-Vector(p));l=d.length;rot=d.to_track_quat('Z','Y')
  g.box('Link shroud',Vector(p)+d*.48,(r*1.31,r*1.33,l*.97),gun,.108*r/ .28,rot)
  g.box('Back rail',Vector(p)+d*.49+Vector((.0,-r*.681,0)),(r*.665,.037,l*.77),wire,.017,rot)
  g.rod('Stainless clevis',Vector(p)+Vector((.19,.12,0)),Vector(points[j+1])+Vector((.16,.11,0)),.052,steel)
  if j<2:
   norm=Vector((d.z,0,-d.x)).normalized()
   for side in (-1,1):
    off=norm*r*.674*side+Vector((0,-r*.485,0))
    A=Vector(p)+d*.103+off;B=Vector(p)+d*.923+off
    g.rod('Servo push rod',A,B,.026,steel,16)
    g.rod('Independent actuator',A,A.lerp(B,.47),.047,gun,16)
    for t in (.073,.186,.322,.419,.79):
     g.rod('Limiting seal',A.lerp(B,t),A.lerp(B,t+.036),.052 if t<.47 else .036,wire,16)
    for c in (A,B):
     g.rod('Trunnion',c,c-norm*side*.18,.032,lead,12)
   for k in range(5):
    c=Vector(p)+d*(.348+.071*k)+Vector((0,-r*.756,0))
    g.rod('Cooling slit',c-norm*r*.236,c+norm*r*.236,.01,shadow,7)
 for i in range(3):
  g.tube('Electrical loom',[(-.161,-.121+i*.033,.516),(-.327,-.096+i*.033,.892),(-.248,-.047+i*.033,1.312),(-.019,.01+i*.033,1.78),(.353,.04+i*.033,2.176),(.672,.011+i*.033,2.267),(.874,.041+i*.033,2.155)],.014,wire if i==1 else shadow,8)
 g.tube('Protected control loop',[(-.13,.117,.451),(-.263,.142,.87),(-.013,.21,1.63),(.447,.186,2.11),(.834,.199,2.16),(1.22,.17,2.12)],.036,shadow)
 for s in (-1,1):
  g.rod('Service jaws',(1.429,s*.069,2.05),(1.526,s*.043,1.871),.024,steel)
  g.rod('Soft tip',(1.526,s*.043,1.871),(1.473,s*.043,1.802),.027,gun)
 g.pop()
