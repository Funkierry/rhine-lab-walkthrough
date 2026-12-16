"""Trimount at night. End-on boulevard, staggered fins, pale plaza and low stone seats."""
from forms import *
from random import Random

CAMS=[
 ((.36,-6.63,1.54),(-.09,29,7.31),20.2,(.52,-5.55,1.48),(-.41,29,7.14),20.41,'特里蒙 · 夜幕中的入口'),
 ((-3.71,-.62,.88),(.675,9.12,1.83),29,(-2.42,.071,.772),(.65,9.67,1.93),29,'暖色台阶 · 石凳'),
 ((-.726,8.036,1.55),(4.27,14.47,1.701),36,(.694,8.391,1.48),(5.341,14.61,1.751),37,'镜前灌木 · 临街灯带'),
 ((2.746,7.112,2.442),(9.018,38,11.846),26,(3.032,7.137,3.441),(8.595,38,17.916),26,'挑檐与铝翼 · 仰望'),
 ((-1.425,2.02,2.019),(-22.956,48.512,10.827),36,(-.42,3.081,2.221),(-23.626,49.312,10.118),37,'幕墙深处的特里蒙'),
 ((.815,-11.857,13.26),(1.38,16.92,1.241),20.5,(-.39,-16.296,18.376),(.053,18.367,.612),19.6,'高处的回望 · 无人的街'),
]
LIGHTS=[((-4.02,1.74,4.054),'ffefcf',4150,5.11),((-7.59,6.17,3.84),'ffd699',2110,3.14),((-.77,15.741,4.37),'ffeaca',1060,2.81),((8.619,8.95,4.313),'ffe1bb',1256,1.85),((11.61,18.928,5.19),'fff9da',1482,4.07),((-21.09,20.115,6.3),'ffb97a',3566,5.614),((-2.589,27.031,9.12),'ffddae',6340,5.928),((6.05,29.09,7.03),'ffedd2',5120,6.241),((19.343,28.51,7.638),'e4ebff',3789,6.91),((25.413,19.881,6.829),'ffddb1',4154,5.552),((-11.615,32.426,12.554),'ffe1bc',2741,7.78),((-6.115,14.41,3.412),'ffeecc',1072,2.065)]
def build(g):
 def m(label,*args,**kw):return mat('03 / '+label,*args,**kw)
 B=g.box;Y=g.cyl; T=g.tube;V=g.oval; F=g.mesh;D=g.rod
 rng=Random(438909)
 silver=m('立面铝','9ba3a6',.35,.57,kind=4)
 chrome=m('镀铬','99928d',.17,.82,kind=8)
 coal=m('碳黑','181919',.41,.52,kind=4)
 pave=m('铺石','827d78',.456,.131,kind=1)
 asphalt=m('沥青','302f33',.61,.03,kind=3)
 stone=m('浅灰花岗岩','bbb7ac',.546,.08,kind=3)
 ivory=m('入口板','ccc5b4',.46,.1,kind=3)
 dark=m('深灰立面','494548',.429,.117,kind=3)
 slate=m('基座','5d5b5d',.431,.23,kind=3)
 frame=m('炭灰筋','323032',.435,.42,kind=4)
 ivoryLight=m('隐藏灯','ffdfaa',.32,.02,2.137)
 whiteLight=m('厅灯','fff2db',.22,.09,1.47)
 copper=m('随形铜条','af8d60',.29,.713,kind=4)
 lobby=m('入口玻璃','bcab93',.184,.51,.344,kind=9)
 night=m('夜玻璃','2c323c',.135,.643,.006,kind=9)
 paleBlue=m('幕墙磨砂','81858e',.276,.376,.085,kind=9)
 pearl=m('玉白内衬','cfcebf',.397,.38,.234,kind=4)
 soft=m('广场基座','968472',.411,.215,.113,kind=4)
 soil=m('种植土','322821',.89)
 lamps=[m('远窗·'+str(i),h,.316,.21,e,kind=9) for i,(h,e) in enumerate([('989487',.094),('fff5d5',.419),('adc1cf',.211),('e5f1fc',.34),('e8bc7e',.243),('666b77',.071)])]
 greens=[m('月下矮叶·'+str(i),h,.54,0,.014,kind=5) for i,h in enumerate(['2c3323','535f38','757648','8f9461','50452b'])]
 # Joining only repetition far from the camera keeps every major architectural joint separate.
 def stack(name,blocks,c):
  if not blocks:return
  vs=[];fs=[]
  for (x,y,z),(w,d,h) in blocks:
   o=len(vs);vs.extend((x+i*w/2,y+j*d/2,z+k*h/2)for k in (-1,1)for j in (-1,1) for i in (-1,1))
   fs.extend(tuple(o+i for i in face)for face in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(1,3,7,5),(3,2,6,7),(2,0,4,6)])
  return F(name,vs,fs,c)
 g.group('03 / 01 · 接待广场')
 vert=m('铝鳍漫反射','b9c3c9',.281,.64,.097,kind=4)
 chromeLight=m('条纹浅银','dadbe1',.232,.48,.314,kind=4)
 charcoal=m('窗后灯','c4a57a',.361,.45,.104,kind=9)
 sheet=m('金色侧翼','887565',.407,.52,.095,kind=4)
 frameLight=m('鳍尖','d7deec',.255,.74,.153,kind=4)
 yellow=m('黄铜暗线','b39b81',.27,.53,.108,kind=4)
 B('基岩',(0,20,-.773),(212,131,1.313),slate)
 B('人行铺石',(0,3.901,-.066),(99,33.413,.132),pave)
 B('主路',(0,23.817,-.045),(125,7.701,.062),asphalt)
 B('人行道外沿',(0,19.847,.019),(97,.235,.054),stone,.013)
 B('北面人行道',(0,36.79,-.038),(131,18.409,.076),pave)
 for y in (7.475,9.674,11.902,14.124,16.318,18.553,19.365,27.749,29.332):
  B('横向分格',(0,y,.001),(62,.013,.0013),slate)
 for x in range(-22,23,2): B('纵向分格',(x,12.283,.0011),(.011,14.951,.0016),slate)
 # Magnetic joints and lane markers seen from above
 for x in range(-47,48,3):
  B('行车线',(x,23.874,-.013),(1.41,.029,.001),slate)
  B('引道灯',(x,27.611,.014),(.648,.068,.03),charcoal,.011)
  B('窄路沿',(x,20.220,-.01),(2.757,.071,.005),slate)
  B('反光道钉',(x,24.012,-.008),(.108,.042,.012),lobby)
 for y in (20.6,26.998):B('路侧压线',(0,y,-.013),(105,.05,.0012),slate)
 # Rounded stone island at street level; layered trim follows its contour.
 def slab(name,x,y,z,sx,sy,r,hh,clr):
  ring=[]
  for i,(cx,cy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
   for j in range(13):
    a=pi*.5*(i+j/12)
    ring.append((x+(sx/2-r)*cx+r*cos(a),y+(sy/2-r)*cy+r*sin(a)))
  n=len(ring);v=[(a,b,h)for h in (z,z+hh)for a,b in ring]
  obj=F(name,v,[(j,(j+1)%n,n+(j+1)%n,n+j)for j in range(n)]+[tuple(range(n,n*2)),tuple(reversed(range(n)))],clr)
  for f in list(obj.data.polygons)[:n]:f.use_smooth=True
 g.push((-4.05,.126,0),.114)
 slab('阴影底座',0,0,0,10.581,5.241,1.271,.077,coal)
 slab('不锈钢裙边',0,0,.071,10.792,5.416,1.445,.039,chrome)
 slab('白色花岗岩',0,0,.11,10.772,5.397,1.417,.041,ivory)
 for j in range(11):
  B('石材分板',(-3.917+j*.754,0,.1514),(.012,5.104,.002),stone)
 for j in range(3):
  B('大理石拼缝',(-3.877,-2.297+j*2.25,.1514),(2.041,.014,.002),soft)
 g.pop()
 for x,y,a,s in [(-1.303,1.121,.17,1.),(-4.163,-.871,-.17,1.067)]:
  V('单体石凳',(x,y,.413*s),(.969*s,.476*s,.321*s),stone,56,(0,0,a))
  Y('暗垫脚',(x,y,.196),.328*s,.092,frame,32)
 for j in range(4):
  B('引导铜条',(-4.339+j*.035,.44,.154),(.028,4.81,.006),copper,.003,(0,0,.011))
 for j in range(5):
  B('主入口踏面',(-9.451,4.7+.313*j,.083*(j+1)),(10.09-1.089*j,12.64-.579*j,.166*(j+1)),ivory,.012)
  B('暖色檐灯',(-4.404-.546*j,4.68+j*.313,.104+j*.166),(.023,11.517-.581*j,.021),lobby)
 # Monolithic dark plinth to the left, steps at the shorter end.
 B('侧门基座',(-13.46,12.67,.371),(18.02,5.81,.742),dark,.021)
 for j in range(5):
  B('短台阶',(-6.016,8.165+j*.355,.069*(j+1)),(3.091,.356,.138*(j+1)),slate,.012)
  B('防滑条',(-6.016,7.993+j*.355,.134*(j+1)),(3.084,.022,.007),silver)
 g.group('03 / 02 · 黄昏金属叶与花池')
 def planter(x,y,length,w,seed):
  g.push((x,y,0),-.047)
  B('花池基座',(0,0,.065),(length-.184,w-.172,.121),coal,.021)
  B('石材花池',(0,0,.235),(length,w,.395),stone,.031)
  B('装饰缝',(0,0,.101),(length+.005,w+.004,.016),silver,.003)
  B('压顶',(0,0,.427),(length+.026,w+.024,.054),ivory,.011)
  B('覆土',(0,0,.448),(length-.115,w-.123,.042),soil,.013)
  rg=Random(seed)
  branches=[]
  leaves=[[[],[]] for _ in greens]
  # Each petiole carries alternating pointed, creased leaflets.
  for i in range(int(length*39)):
   xx=rg.uniform(-.46,.46)*length;yy=rg.uniform(-.33,.33)*w
   root=Vector((xx,yy,.465)); stem=Vector((rg.uniform(-.19,.19),rg.uniform(-.16,.16),rg.uniform(.317,.699)))
   h=rg.random()*tau
   branches.append(((xx,yy,.465+stem.z*.35),(.012,.012,stem.z*.71)))
   for j in range(15):
    t=.03+.067*j; a=h+j*2.4
    point=root+stem*t
    main=Vector((cos(a),sin(a),rg.uniform(.134,1.237))).normalized()*rg.uniform(.096,.253)
    side=Vector((-sin(a),cos(a),0))*rg.uniform(.017,.043)
    apex=point+main; middle=point+main*.428+Vector((0,0,.018))
    v,f=leaves[rg.randrange(5)];o=len(v)
    v.extend((point,middle+side,middle+Vector((0,0,.018)),middle-side,apex))
    f.extend([(o,o+2,o+1),(o,o+3,o+2),(o+1,o+2,o+4),(o+2,o+3,o+4)])
  stack('枝梗',branches,greens[0])
  for n,((v,f),cl) in enumerate(zip(leaves,greens)):F('叶层 '+str(n),v,f,cl)
  g.pop()
 planter(1.572,13.18,2.09,.906,72)
 planter(4.941,11.79,2.684,.926,421)
 planter(13.12,11.811,5.042,.946,87)
 planter(19.812,12.171,5.32,.903,27)
 planter(-9.901,18.201,4.067,.929,198)
 planter(8.138,29.439,4.51,.913,41)
 for i,x in enumerate((-16.305,-9.68,-4.635,2.657,14.335,19.528)):
  planter(x,28.682,2.758,.752,68+i)
 for x in (-17.94,-15.512,-13.011,-10.511,-7.995,-5.454,5.142,7.61,10.112,12.619,15.112,17.636):
  B('车行止步墩',(x,19.112,.332),(.286,.242,.664),frame,.047)
  B('止步墩高光',(x+.122,19.102,.354),(.022,.187,.613),silver,.006)
  B('藏光缝',(x,19.109,.563),(.295,.247,.03),lobby,.009)
 for x in (-.91,2.945,6.8,10.656,14.511):
  B('嵌地反光砖',(x,16.479,.003),(2.061,.077,.005),stone,.001)
 for k in range(4):
  B('花坛透水盖',(4.986+(k-1.5)*.538,11.234,.011),(.534,.153,.022),frame,.003)
  for j in range(13):B('篦槽',(4.756+(k-1.5)*.538+j*.038,11.233,.0225),(.017,.134,.002),coal)
 g.group('03 / 03 · 街灯与无字标牌')
 def lamp(x,y,angle):
  g.push((x,y,0),angle)
  B('梯形灯杆',(0,0,2.428),(.077,.088,4.856),coal,.007)
  for j in range(4):
   Y('灯柱基环',(0,0,.021+j*.036),.104-.009*j,.034,frame,10)
  for j in range(3):
   z=3.392+j*.59
   for side in (-1,1):
    D('扬臂',(0,0,z),(side*.413,0,z+.307),.024,coal,7)
    B('灯罩',(side*.343,0,z+.264),(.314,.097,.06),coal,.018,(0,-side*.624,0))
    B('灯条',(side*.351,0,z+.236),(.256,.072,.011),whiteLight,.004,(0,-side*.624,0))
  g.pop()
 for x,y in [(-.972,15.65),(8.639,8.994),(11.801,19.019),(-15.78,17.503),(-25.446,18.34),(27.181,17.63),(32.572,17.51)]:lamp(x,y,.401)
 for x,y in [(8.93,8.68),(-7.09,5.574)]:
  g.push((x,y,0),.34)
  for k in (-1,1):B('柱脚',(k*.275,0,.17),(.049,.09,.34),coal,.005)
  B('无字告示架',(0,0,1.135),(.724,.211,2.096),copper,.104)
  B('拉丝面层',(0,-.114,1.124),(.638,.031,1.976),soft,.011)
  B('弧顶灯带',(0,-.14,2.048),(.482,.041,.028),ivoryLight,.007)
  g.pop()
 g.group('03 / 04 · 裙房与双层挑檐')
 B('入口侧塔',(-14.529,-.992,26.5),(11.1,14.958,52.84),dark,.018)
 B('转角钢梁',(-9.27,6.551,16.793),(.71,.296,33.541),sheet,.026)
 for k in range(4):
  y=-3.115+k*2.78
  B('深门廊',(-8.761,y,9.51),(.559,2.701,18.02),soft,.018)
  B('压制铝翼',(-8.346,y-1.28,16.961),(.911,.33,31.92),ivory,.013)
  B('暗缝',(-8.401,y+1.129,9.57),(.138,.127,18.324),frame)
  B('落地光窗',(-8.451,y,2.614),(.118,2.09,4.17),charcoal,.023)
  for i in range(5):
   B('斜影格',(-8.382,y-.852+i*.422,2.61),(.062,.027,4.196),copper,.004)
  for z in (1.342,2.175,3.087):
   B('横向格槽',(-8.381,y,z),(.058,2.142,.031),silver,.009)
  B('内藏灯槽',(-7.976,y,3.01),(.196,2.241,.051),whiteLight)
 for j in range(3):
  B('入口门框',(-6.471-j*.591,2.134,4.94),(.264,.503,9.182),ivory,.014)
 B('大堂檐口',(-7.192,1.849,4.02),(4.12,9.724,.321),ivory,.046)
 B('挑檐灯',(-5.231,1.846,3.846),(.169,9.013,.068),whiteLight,.012)
 B('入口次塔',(-21.921,17.706,9.331),(9.26,7.65,18.332),slate,.041)
 for j in range(8):B('暗铝竖翼',(-17.266,14.257+j*.94,10.11),(.342,.185,20.24),frame)
 for j in range(8):
  B('夹墙',(-19.357+j*.726,10.726,2.064),(.539,3.467,2.628),dark,.028)
  B('内灯槽',(-19.367+j*.726,8.981,2.199),(.514,.04,.042),lobby,.006)
 # Staggered white ribs over the low eastern wing.
 g.push((30.121,32.851,0),-.358)
 B('阶梯翼楼',(0,0,2.839),(13.721,13.102,5.678),dark,.051)
 for j in range(8):
  B('条形飘带',(0,-.431*j,.388+j*.468),(16.881,12.003,.211),stone,.033)
  B('背光线',(0,-6.479-.431*j,.339+j*.468),(16.784,.024,.069),pearl)
 for j in range(5):
  k=j*1.032
  B('天窗槛',(3.54,-k,6.5),(8.36-.91*j,.15,.088),silver)
  for s in (-1,1):B('山形铝翼',(3.54+s*(3.837-.491*j),-k,8.322),(.19,.311,5.197),silver,.024,(0,s*.658,0))
 g.pop()
 g.group('03 / 05 · 广场北塔与铝格栅')
 # The grey service tower and its fine illuminated ribs
 g.push((15.979,42.197,0),-.131)
 B('北塔筒体',(0,0,26.2),(15.26,16.047,52.4),night,.066)
 B('架空入口',(0,-8.115,1.641),(14.66,.58,3.282),charcoal,.042)
 blocks=[[],[],[],[],[],[]]
 ribs=[]
 for i in range(15):
  for j in range(25):
   x=-7.46+(i+.5)*.98
   z=4.374+j*1.987
   ribs.append(((x,-8.099,z+.84),(.639,.086,.053)))
   ribs.append(((x,-8.126,z),(.033,.097,1.726)))
   if rng.random()<.32:
    blocks[rng.choice([0,0,0,2,3,5,5,5])].append(((x-.145,-8.08,z),(.235,.096,1.382)))
 stack('双层窗',ribs,frame)
 for i,slots in enumerate(blocks):stack('透光格',slots,lamps[i])
 for j in range(16):
  x=-7.46+j*.98
  B('门厅框',(x,-8.52,1.705),(.148,.57,3.422),coal,.01)
  B('门厅透光条',(x+.103,-8.713,2.197),(.045,.255,1.903),charcoal)
  B('间灯',(x+.456,-8.589,3.251),(.896,.245,.158),lobby)
  B('鳍片',(x,-8.43,27.386),(.341,.911,48.063),vert,.016)
  B('迎光条',(x-.168,-8.769,27.384),(.047,.263,48.082),frameLight)
  B('暗面压边',(x+.153,-8.892,27.386),(.046,.036,48.063),frame)
  B('灯片',(x-.117,-8.927,5.418),(.085,.064,4.096),chromeLight)
  for k in range(8):
   B('铝翼灯槽',(x-.017,-8.895,3.59+k*.489),(.259,.016,.484),m('洗墙渐光'+str(k),'cfd5dd',.3,.52,.125+.681*(1-k/7)**2.1,kind=4))
  B('磨边压条',(x-.116,-8.905,23.292),(.041,.025,39.854),frameLight)
  for dz in (.613,1.952,2.729):
   B('大堂玻璃线',(x+.472,-8.431,dz),(.84,.044,.058),frame,.008)
  if j%2==0:
   Y('柱基上射灯',(x,-9.281,.149),.191,.298,silver,16)
   Y('透镜',(x,-9.281,.306),.155,.031,whiteLight,16)
 for x in (-7.53,7.53):
  for j in range(13):
   B('西壁肋',(x,-7.925+j*1.293,26.271),(.516,.218,52.542),silver,.028)
 for j in range(15):
  B('窗楣',(0,-8.155,4.011+j*3.167),(15.356,.349,.101),frame)
 g.pop()
 # cantilevered facade of the west research building
 g.push((-1.082,37.315,0),.493)
 B('西塔大堂',(0,0,1.58),(12.153,11.032,3.16),lobby,.022)
 B('西塔退台',(0,.227,6.762),(13.556,10.084,7.942),slate,.035)
 for j in range(6):
  x=-5.74+2.286*j
  for k in range(3):
   yy=-5.28-.249*k
   z=3.351+k*2.79+.323*j
   B('立面框',(x,yy,z),(2.265,.456,2.74),silver,.033)
   B('半透陶板',(x,yy-.26,z),(2.121,.101,2.67),pearl if (j+k)%3 else paleBlue,.017)
   B('反光条',(x,yy-.33,z+1.219),(2.112,.041,.051),pearl)
  B('大堂细柱',(x,-5.877,1.062),(.112,.215,2.124),copper)
  for dx in (-.744,.027,.729):
   B('大堂窗格',(x+dx,-5.57,1.476),(.042,.193,2.854),copper)
   B('基座进深',(x+dx,-5.681,.425),(.612,.06,.498),charcoal)
  B('大堂玻璃压线',(x,-5.625,1.998),(2.276,.077,.043),silver)
  B('窗灯',(x,-5.891,1.853),(.182,.051,.206),whiteLight)
 g.pop()
 # Folded diagonal blades on the approach to the corner building
 g.push((-11.646,31.353,0),.221)
 B('斜鳍塔芯',(0,0,6.017),(5.001,3.941,12.034),dark)
 for j in range(7):
  B('斜向折片',(-2.388+j*.736,-2.051,6.072),(.396,1.762,12.42),silver,.021,(0,.207,-.231))
  B('折片暗侧',(-2.155+j*.736,-2.109,6.051),(.086,1.618,12.403),coal,.009,(0,.207,-.231))
 B('塔座',(0,-.478,.654),(7.358,5.714,1.307),frame,.015)
 B('塔座灯',(0,-3.35,.897),(7.271,.048,.093),ivoryLight)
 g.pop()
 g.group('03 / 06 · 远处楼群')
 # Each distant building has a separate envelope and slightly different occupancy.
 def tower(x,y,w,d,h,angle,cl,nx=12,nz=17):
  g.push((x,y,0),angle)
  B('远楼体',(0,0,h*.5),(w,d,h),cl,.131)
  B('檐帽',(0,0,h-.339),(w+.177,d+.235,.418),frame,.05)
  B('机房',(w*.174,.741,h+.656),(w*.462,d*.617,1.79),frame,.059)
  for k in (-1,1):
   B('竖向边筋',(k*w*.487,-d*.5-.15,h*.504),(.315,.49,h*.993),slate)
  bays=([[] for _ in lamps]); ribs=[]
  nx=max(10,round(nx*1.92));nz=max(12,round(nz*1.63))
  for side in (0,1,2):
   width=w if side==0 else d; pitch=(width-.66)/nx; rise=(h-1.376)/nz
   def panel(cx,z,ww,hh,offset):
    if side==0:return ((cx,-d*.5-offset,z),(ww,.097,hh))
    return (((w*.5+offset)*(1 if side==1 else -1),cx,z),(.097,ww,hh))
   for i in range(nx):
    center=pitch*(i-(nx-1)*.5)
    ribs.append(panel(center-pitch/2,h*.5,.048,h-.431,.085))
    light_bias=rng.uniform(.164,.548)
    for j in range(nz):
     if rng.random()>light_bias:continue
     c=rng.choices(range(6),weights=[22,2,13,8,6,37])[0]
     bays[c].append(panel(center,1.087+rise*j,.622*pitch,.29*rise,.069))
   for k in range(nz):ribs.append(panel(0,.64+k*rise,width-.18,.061,.151))
  stack('暗窗框',ribs,frame)
  for k,slots in enumerate(bays):stack('窗灯',slots,lamps[k])
  def cap(hq,yq,dq):
   B('建筑上封边',(0,yq,hq),(w+.11,dq,.147),frame,.024)
  cap(h+.044,0,d+.25)
  for j in range(3):
   x=w*(-.41+.333*j)
   Y('天线支架',(x,.54,h+.924),.059,1.892,frame,8)
   Y('分频天线',(x,.54,h+1.432),.022,2.834,silver,6)
   Y('航标暗红',(x,.54,h+2.891),.047,.099,m('航标','b87054',.44,.01,.338),8)
  if h>19:
   blinds=[]
   for j in range(3):
    z=max(1,int(nz*(.447+j*.165)))
    for i in range(nx):
     step=(w-.66)/nx
     blinds.append(((step*(i-(nx-1)*.5),-d*.5-.171,1.077+rise*z),(step*.81,.043,.024)))
   stack('通风槽',blinds,slate)
  g.pop()
 tower(-22.226,61.042,12.613,14.067,32.681,-.194,night,16,22)
 tower(-34.256,71.119,14.115,15.247,29.791,.413,dark,15,20)
 tower(-17.536,59.93,8.944,16.081,28.036,-.326,frame,7,14)
 tower(-5.729,52.89,13.841,14.513,18.521,.217,slate,7,9)
 tower(-3.411,73.676,11.758,10.338,24.617,-.41,dark,10,12)
 tower(-44.511,54.231,8.183,11.269,21.545,.273,slate,9,13)
 tower(34.741,50.168,15.653,14.754,49.374,-.26,frame,12,26)
 tower(38.628,41.861,8.741,10.64,32.832,-.154,night,11,20)
 for k in range(29):
  x=-111.83+k*8.047; y=rng.uniform(76,143); z=rng.uniform(15,43.2)
  B('天际剪影',(x,y,z*.5),(rng.uniform(6.61,16.032),rng.uniform(5.05,17.11),z),rng.choice((dark,slate,night,frame)),.061)
 for k in range(6):
  tower(-41.54-k*11.11,28.61+k*1.54,7.421,10.554,rng.uniform(10.031,28.094),.09,rng.choice((dark,slate,night,frame)),6,10)
 # Banded secondary ledges, staggered roof lanterns and rear service wings close the view to the east.
 for k in range(4):
  tower(42.06+k*11.51,35.62+k*2.459,8.712,11.847,rng.uniform(12.864,27.292),.097,rng.choice((dark,slate,frame)),6,10)
 for x,y,d,w,z in [(-29.11,35.137,7.89,15.87,4.313),(-6.86,44.724,5.319,7.686,6.173),(22.884,37.65,4.727,6.512,10.244)]:
  B('连接体',(x,y,z*.5),(w,d,z),slate,.041)
  for j in range(6):
   B('连接体灯层',(x,y-d*.5-.018,.525+j*z/6),(w-.37,.104,.154),charcoal if j%2 else paleBlue,.013)
  for j in range(13):
   B('连接肋',(x+w*(j-6)/13,y-d*.5-.161,z*.495),(.113,.215,z*.989),frame,.015)


 # Contrasting mid-distance rooflines. Openings are punched in optical bays,
 # with setback mullions and little pools of warm light beneath the metal brise-soleil.
 g.group('03 / 07 · 中景光廊及退台')
 gallery=m('画廊立面','b8b3ac',.48,.08,.163,kind=3)
 warmStone=m('洗墙板','bab6a6',.5,.16,.082,kind=3)
 wash=m('陶板透光','ece3d3',.43,.27,.47)
 def level(x,y,w,h,z,k):
  B('退台画廊',(x,y,z+h*.5),(w,4.17,h),gallery if k%3 else warmStone,.046)
  B('出挑雨棚',(x,y-2.19,z+h-.111),(w+.271,.824,.26),slate,.041)
  B('檐边金属条',(x,y-2.612,z+h-.136),(w+.292,.051,.041),silver,.01)
  B('背光带',(x,y-2.26,z+h-.28),(w-.093,.355,.064),lobby,.013)
  for i in range(round(w/1.31)):
   q=x-w/2+i*1.31+.722
   B('退台竖挺',(q-.633,y-2.133,z+h*.486),(.062,.127,h*.961),frame)
   if i%4!=2:B('退台细窗',(q,y-2.097,z+h*.483),(1.121,.041,h*.519),lamps[(i*k+2)%6])
 for i in range(3):level(-4.61-i*1.993,45.222+2.561*i,19.718-2.106*i,2.044,10.65+2.044*i,1+i)
 for i in range(3):level(-18.49-i*1.473,41.405+2.789*i,10.55-1.507*i,2.111,4.76+2.111*i,i+3)
 # Light wells on the eastern stepped facade
 g.push((30.121,32.851,0),-.358)
 for k in range(4):
  x=-4.8+k*3.26
  B('细框玻璃',(x,-6.577,4.667),(3.22,.175,3.691),warmStone,.062)
  for j in range(3):
   z=4.04+j*.85
   B('夹层发光片',(x,-6.697,z),(2.915,.126,.661),wash if (j+k)%5==0 else pearl)
   B('灯罩下沿',(x,-6.778,z-.348),(2.961,.148,.097),silver)
  for s in (-1,1):B('立面挑臂',(x+s*1.49,-6.857,5.053),(.107,.511,3.01),silver,.028)
 g.pop()
 # Walkway on the left, folded lights against the façade
 g.push((-20.4,29.84,0),.183)
 for i in range(18):
  x=-6.4+i*.75
  z=.658+1.271*max(0.,math.sin(pi*i/17))**.83
  B('拱棚',(x,0,z+.47),(.746,4.48,.136),silver,.021,(0,-.067*cos(pi*i/17),0))
  B('檐灯',(x,-2.185,z+.375),(.739,.131,.054),lobby)
  if i%4==0:
   B('拱棚立柱',(x,-1.68,z*.5+.222),(.126,.16,z+.45),frame)
   B('步道灯',(x,-1.772,z*.5+.143),(.03,.058,z-.046),whiteLight)
 g.pop()
 g.group('03 / 08 · 沿街拼缝及照明')
 for j in range(15):
  x=-24.+3.15*j
  B('矩形步道槽',(x,10.423,.009),(2.672,.175,.016),silver)
  B('压盖',(x,10.423,.026),(2.492,.127,.017),slate)
  for i in range(12):
   B('深色防滑分隔',(x-1.12+.204*i,10.421,.04),(.047,.126,.016),frame)
 for j in range(8):
  x=-24+j*6.42
  B('嵌地照明转接',(x,18.329,.021),(2.98,.126,.04),frame,.012)
  B('嵌地照明',(x,18.329,.043),(2.947,.039,.018),lobby)
 for a in (-1,1):
  y=-1.06+a*.93
  B('条形引导点',(-2.481,y,.164),(.541,.044,.026),copper,.009)
  B('低亮引导点',(-2.481,y,.181),(.429,.021,.013),charcoal)
