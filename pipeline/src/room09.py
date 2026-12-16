"""Pressure transfer gallery, 39 m. Access is through the right-hand races.
Chamber lights reflected in the inner glazing become progressively warmer."""
from forms import *

CAMS=[
 ((-.482,-10.225,1.26),(1.23,0,1.185),18.95,(-.419,-9.061,1.268),(1.42,1.86,1.19),19.53,'环舱 · 红色尽头'),
 ((-1.24,-7.08,1.26),(1.87,-5.65,1.56),25.5,(-1.10,-5.61,1.55),(1.89,-5.45,1.48),27,'双圈密封 · 观察窗'),
 ((1.13,-2.63,1.56),(-2.07,-.08,1.63),34,(.86,-.86,1.51),(-2.05,1.33,1.64),37,'叠层玻璃与回流管'),
 ((-.50,-6.76,.48),(.55,-4.08,.14),33,(-.42,-5.71,.68),(.64,-3.55,.13),36,'检修孔 · 舱索和导轨'),
 ((.214,4.37,1.45),(.06,18,1.57),38,(.05,7.74,1.45),(0,18,1.53),42,'末端阀 · 琥珀红'),
]
LIGHTS=[((0,y,3.13),c,w,1.87) for y,c,w in [(-12.6,'fff9da',710),(-9,'fff9e5',800),(-5.5,'fffde6',880),(-2.1,'fffdea',760),(1.36,'fffbe3',770),(4.8,'fffce1',610),(8.2,'ffead4',650),(11.54,'ffe3d2',520),(15.1,'ffad85',690),(18.5,'ff4324',480),(21.8,'ff3913',640)]]+[((2.31,-5.5,1.86),'fffcde',450,.95)]
# Continuous right-hand curvature from the second airlock, in metres.
RADIUS=89.
def bend(q):
 x,y,z=q
 if y< -6:return Vector(q)
 t=(y+6.)/RADIUS
 return Vector((x+(RADIUS-x)*(1.-cos(t)),-6.+(RADIUS-x)*sin(t),z))
LIGHTS=[(tuple(bend(p)),h,e,s) for p,h,e,s in LIGHTS]
CAMS=[(tuple(bend(a)),tuple(bend(b)),m,tuple(bend(c)),tuple(bend(d)),n,label) if i>0 else (a,b,m,c,d,n,label) for i,(a,b,m,c,d,n,label) in enumerate(CAMS)]
def build(g):
 def m(label,*args,**kw):return mat('09 / '+label,*args,**kw)
 B=g.box; Y=g.cyl; D=g.rod; T=g.tube; F=g.mesh; V=g.oval
 shell=m('米绿陶瓷','d1ceb8',.62,.045,.127)
 pale=m('壁板内胆','eeebd8',.283,.12)
 graphite=m('酚醛件','2b2a24',.29,.47)
 iron=m('电泳底涂','48473a',.30,.51,kind=4)
 black=m('嵌缝胶','171810',.453)
 silver=m('喷砂不锈钢','9d9e8e',.30,.72,kind=4)
 alloy=m('氧化铝','bcb9a1',.30,.63,kind=4)
 brass=m('阀环','967954',.27,.68,kind=4)
 mirror=m('珩磨滚边','d1cfbe',.134,.90,kind=8)
 glow=m('真空线光','ffffed',.28,0,2.92)
 marker=m('状态灯','ffe793',.25,.02,2.27)
 seal=m('端盖红封','a9422a',.34,.35,.245)
 darkred=m('管后积色','761d11',.45,.11,.072)
 red=m('试验红灯','e64019',.31,.09,1.09)
 glass=m('侧窗层压','a3a190',.12,.12,0,.685)
 thick=m('观察孔玻璃','758278',.157,.21,0,.77)
 sole=m('地板','c0bfa8',.197,.34,kind=1)
 skid=m('耐压盖板','504e44',.238,.49,kind=4)
 thin=m('加厚检修孔','66705e',.176,.28,0,.632)
 g.group('09 / 01 · 连续弧壳与榫圈')
 cz=1.573; radius=2.115
 # Angles are measured from the x axis. Each bay is its own replaceable skin.
 def p(a,y,r=radius):return (r*cos(a),y,cz+r*sin(a))
 def patch(name,r,aa,ab,ya,yb,color,n=12):
  # inward pointing smooth normals
  verts=[p(aa+(ab-aa)*j/n,y,r) for j in range(n+1) for y in (ya,yb)]
  faces=[(j,j+2,j+3,j+1) for j in range(0,n*2,2)]
  obj=F(name,verts,faces,color)
  for f in obj.data.polygons:f.use_smooth=True
  return obj
 def arc(name,y,r,aa,ab,d,color,n=28,sec=8):
  T(name,[p(aa+(ab-aa)*j/n,y,r)for j in range(n+1)],d,color,sec)
 ya=-16.24; span=3.52; yb=ya+span*11
 patch('外压壳',radius+.13,-.92,pi+.92,ya,yb,iron,80)
 for j in range(11):
  y=ya+span*j; yy=y+.5*span
  for aa,ab in [(-.92,.238),(.242,.885),(.889,pi-.242),(pi+.175,pi+.92)]:
   patch('搪瓷壁板',radius,aa,ab,y+.009,y+span-.009,shell,max(48,int((ab-aa)*120)))
  for a in (.239,.887,pi-.239,pi+.172): D('止缝',p(a,y),p(a,y+span),.01,alloy,8)
  arc('止推箍',y,radius,-.92,pi+.92,.023,silver,66)
  arc('碟形密封',y-.032,radius,-.92,pi+.92,.009,black,66)
  if j not in (3,6,9):
   arc('下缘环槽',y,2.076,pi+.168,pi+.894,.031,iron)
   arc('外翻边',y,2.081,pi+.168,pi+.894,.023,mirror)
   arc('上翻边',y+.044,2.065,pi+.168,pi+.894,.016,mirror)
  # left-side rounded laminated window as a cylindrical ribbon with a curved hem
  def outline(half,low,high,cr,rad):
   pts=[]
   for s,sgn,a0 in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)]:
    for k in range(9):
     a=a0+k*pi/16;dx=s*(half-cr)+cr*cos(a)
     dz=(high-cr if sgn==1 else low+cr)+cr*sin(a)
     pts.append(p(pi-dz/radius,yy+dx,rad))
   return pts+[pts[0]]
  for delta,c,d,level in [(0,silver,.046,2.099),(.04,black,.024,2.073),(.063,mirror,.013,2.063)]:
   T('窗缘压圈',outline(1.287-delta,-.369+delta,.514-delta,.248-delta*.5,level),d,c,7)
  patch('通风窗背光',2.21,pi-.237,pi+.175,y+.003,y+span-.003,pale,16)
  patch('红色回流腔',2.165,pi+.018,pi+.166,y+.028,y+span-.028,seal if j>=4 else darkred)
  patch('一体视窗',2.089,pi-.232,pi+.169,y+.504,y+span-.504,glass,14)
  for side in (-1,1):
   ay,by=sorted((yy+side*1.253,yy+side*1.753))
   patch('厚弧窗垛',2.077,pi-.246,pi+.187,ay,by,shell,48)
   arc('卷边过渡',yy+side*1.284,2.067,pi+.186,pi+.804,.032,mirror)
   arc('隐形密封',yy+side*1.335,2.069,pi+.186,pi+.804,.018,graphite)
   arc('风道垫条',yy+side*1.258,2.084,pi-.236,pi-.129,.028,shell)
  for zz in (1.289,1.953):
   for q in (-1,1):
    tt=yy+q*1.097
    Y('视窗铆钉',(-2.039,tt,zz),.012,.033,mirror,12,(0,pi/2,0))
  for zc,rc,cc in [(1.298,.019,mirror),(1.353,.012,seal if j<6 else red),(1.704,.031,alloy),(1.932,.014,silver)]:
   D('回流管',(-2.141,y,zc),(-2.141,y+span,zc),rc,cc,9)
  for xx in (-.72,.515,.69):B('隔窗框',(-2.146,yy+xx,1.647),(.05,.034,.8),alloy,.004)
  # Triple longitudinal rib at the juncture of ceiling and curved return
  for a,d,c in ((2.175,.043,iron),(2.213,.029,silver),(2.247,.021,mirror)):
   D('纵向接地干线',p(a,y,2.048),p(a,y+span,2.048),d,c)
  for k in range(3):
   yc=y+k*1.17
   B('夹线座',p(2.195,yc,2.036),(.243,.067,.12),iron,.008,(0,pi/2-2.195,0))
  for s in (-1,1):
   for x,d,c in ((1.364,.029,alloy),(1.423,.018,mirror),(1.471,.061,iron)):
    D('曲脚引轨',(s*x,y,.079),(s*x,y+span,.079),d,c)
   for xi in (-1,1):B('埋件',(1.45*s,yy+xi*.207,.072),(.34,.082,.109),silver,.01)
  if j%2==0:
   a=pi+.671
   B('束轨罩',p(a,yy,2.009),(.55,.625,.227),graphite,.037,(0,pi/2-a,0))
   B('罩面压条',p(a,yy,1.892),(.51,.56,.026),iron,.005,(0,pi/2-a,0))
   for k in range(4):
    B('检修口',p(a,yy-.16+k*.088,1.874),(.245,.029,.013),black,.002,(0,pi/2-a,0))
 g.group('09 / 02 · 回流风阀与照明')
 for j in range(11):
  yy=ya+(j+.5)*span+.19
  # shrouded rectangular vent with thin fins and twin grab bars
  for dy in (-.955,.789):
   B('条灯暗边',(0,yy+dy,3.553),(1.27,.24,.06),graphite,.009)
   B('灯槽',(0,yy+dy,3.525),(1.24,.22,.026),mirror,.008)
   B('灯芯',(0,yy+dy,3.506),(1.169,.185,.017),glow if j<10 else marker,.004)
  B('铝罩密封',(0,yy,3.529),(1.616,1.084,.087),silver,.025)
  B('格栅底',(0,yy,3.456),(1.551,.993,.084),graphite,.019)
  for k in range(31):B('回风叶片',(-.705+k*.047,yy,3.383),(.009,.897,.077),alloy,0,(0,.29,0))
  for s in (-1,1):
   B('折边',(s*.782,yy,3.396),(.037,1.023,.051),mirror,.005)
   T('格栅提把',[(s*.87,yy-.513,3.423),(s*.87,yy-.463,3.285),(s*.87,yy-.431,3.266),(s*.87,yy+.426,3.266),(s*.87,yy+.474,3.286),(s*.87,yy+.512,3.423)],.028,iron,8)
   for d in (-1,1):Y('提把紧固件',(s*.87,yy+.48*d,3.395),.041,.078,mirror,12)
 g.group('09 / 03 · 艉舱双唇门')
 # Every hatch is an ovoid double lip with an inset aperture.
 def race(x,y,z,w,h,q=.73,n=60):
  def sp(v):return math.copysign(abs(v)**q,v)
  return [(x,y+w*sp(cos(tau*k/n)),z+h*sp(sin(tau*k/n))) for k in range(n+1)]
 def cap(name,x,y,z,w,h,c,q):
  pts=race(x,y,z,w,h,q,64)[:-1]
  return F(name,pts,[tuple(reversed(range(64)))],c)
 for yy in (-13.55,-5.48,2.14,9.73,17.554):
  # The first hatch hinges into a tapering recess facing the approaching camera.
  g.push((1.706,yy,0),.237 if yy==-5.48 else 0)
  g.push((-1.706,-yy,0),0)
  z=1.571
  for s in (-1,1):
   B('门侧连接耳',(1.926,yy+s*.941,z),(.292,.124,1.57),iron,.039)
   for dz in (-.41,.192,.502):
    Y('螺母套',(1.753,yy+s*.941,z+dz),.049,.115,mirror,16,(0,pi/2,0))
    Y('端塞',(1.685,yy+s*.941,z+dz),.034,.038,iron,6,(0,pi/2,0))
  profiles=[(2.137,1.027,1.453,.53),(1.929,1.025,1.466,.54),(1.739,.995,1.462,.57),(1.622,.849,1.422,.64),(1.59,.782,1.368,.72),(1.584,.738,1.314,.81),(1.682,.685,1.258,.82),(1.837,.638,1.203,.84)]
  for k in range(len(profiles)-1):
   a,b=profiles[k],profiles[k+1]
   pts=race(a[0],yy,z,*a[1:])[:-1]+race(b[0],yy,z,*b[1:])[:-1]
   o=F('整体压制裙边',pts,[(n,n+60,(n+1)%60+60,(n+1)%60) for n in range(60)],(iron,graphite,alloy,pale,silver,graphite,black)[k])
   for f in o.data.polygons:f.use_smooth=True
  for x,w,h,t,c in [(1.60,.752,1.35,.019,mirror),(1.631,.697,1.306,.035,iron),(1.634,.638,1.194,.013,mirror),(1.731,.60,1.145,.041,mirror),(1.746,.553,1.082,.027,graphite),(1.786,.514,1.019,.031,silver),(1.81,.468,.968,.024,iron),(1.834,.441,.917,.031,black)]:
   T('双唇密封',race(x,yy,z,w,h,.78),t,c,10)
  cap('门内衬',2.033,yy,z,.733,1.333,alloy,.74)
  cap('散射内板',1.996,yy,z,.37,.852,pale,.78)
  cap('观察窗',1.816,yy,z,.465,.984,thick,.78)
  for k in (-1,1):
   D('门锁横档',(1.921,yy-.464,z+k*.43),(1.921,yy+.464,z+k*.43),.017,iron,12)
   for t in (-1,1):
    Y('门铰',(1.677,yy+.66*k,z+.46*t),.101,.21,graphite,22,(0,pi/2,0))
    Y('镀铬铰轴',(1.558,yy+.66*k,z+.46*t),.075,.06,mirror,22,(0,pi/2,0))
    Y('铆键',(1.521,yy+.66*k,z+.46*t),.038,.016,iron,6,(0,pi/2,0))
  D('竖边',(1.917,yy+.072,z-.946),(1.917,yy+.072,z+.946),.015,mirror)
  for k in range(22):
   ax=math.sin(2*pi*k/22); ay=math.cos(2*pi*k/22)
   Y('锁紧螺栓',(1.569,yy+math.copysign(abs(ay)**.79,ay)*.716,z+math.copysign(abs(ax)**.79,ax)*1.306),.017,.028,alloy,9,(0,pi/2,0))
  for i in range(5):
   D('侧发光管',(1.949,yy+.156+.024*i,z-.479),(1.949,yy+.156+.024*i,z+.484),.009,glow,8)
  for s in (-1,1): D('短把',(1.735,yy+.04,z+.211*s),(1.611,yy-.093,z+.214*s),.022,mirror)
  D('抽拉手柄',(1.611,yy-.093,z-.216),(1.611,yy-.093,z+.216),.025,mirror)
  for s in (-1,1):
   B('侧翼板',(1.871,yy+s*.957,z),(.242,.196,1.721),shell,.065)
   for d in (-1,1):
    D('护管接头',(1.709,yy+s*1.067,z+d*.356),(1.914,yy+s*1.023,z+d*.356),.033,iron,9)
    T('传感器护管',[(1.709,yy+s*1.067,z+d*.356),(1.755,yy+s*1.098,z+d*.394),(1.755,yy+s*1.098,z+d*.899),(1.674,yy+s*.831,z+d*1.152),(1.63,yy+s*.431,z+d*1.346)],.018,iron,9)
    for x,w,dep,cl in [(1.547,.075,.065,graphite),(1.501,.058,.034,silver),(1.479,.033,.018,brass),(1.466,.023,.009,iron)]:
     Y('辅助锁环',(x,yy+s*.635,z+d*.722),w,dep,cl,16,(0,pi/2,0))
  for n in range(11):Y('防滑滚花',(1.611,yy-.093,z-.132+n*.0264),.031,.011,iron,16)
  for n in range(3):
   B('弧舱踏步',(1.567-.105*n,yy,.097-.025*n),(.112,1.806-.104*n,.169-.051*n),alloy,.017)
   for d in (-1,1):B('止滑条',(1.567-.105*n+.021*d,yy,.182-.05*n),(.014,1.596-.104*n,.006),iron)
  for k in range(9):
   a=(k-4)*.069
   Y('发光管护罩',(1.539,yy+sin(a)*1.01,z+cos(a)*1.358),.012,.06,marker,8,(0,pi/2,0))
  g.pop();g.pop()
 g.group('09 / 04 · 检修柜与限位器')
 for yy in (-15.04,-11.42,-10.09,-8.77,-7.441,-3.55,-2.225,-.905,4.07,5.39,6.71,11.7,13.02,14.34,19.54,20.86):
  B('接口箱',(1.898,yy,1.154),(.525,1.275,1.475),graphite,.029)
  B('搪钛盖板',(1.612,yy,1.142),(.063,1.211,1.431),iron,.018)
  for z in (.435,1.878,2.061):
   B('滑盖轨',(1.686,yy,z),(.218,1.282,.044),silver,.005)
   D('导杆',(1.567,yy-.644,z),(1.567,yy+.643,z),.016,mirror)
  for s in (-1,1):
   B('外框',(1.586,yy+.575*s,1.165),(.035,.024,1.375),silver,.004)
   B('控制器底座',(1.655,yy+.472*s,2.01),(.221,.08,.163),graphite,.01)
   Y('信号柱',(1.538,yy+.47*s,2.01),.027,.032,mirror,12,(0,pi/2,0))
  B('红外控制器',(1.647,yy,1.997),(.135,.78,.12),black,.006)
  for k in range(12):B('控制器散热片',(1.568,yy-.195+k*.031,1.99),(.024,.016,.069),silver)
  B('翻盖开关',(1.549,yy-.279,1.483),(.092,.235,.313),silver,.008)
  B('扣手',(1.49,yy-.31,1.544),(.03,.062,.133),iron,.007)
  for k in range(3):Y('灯眼',(1.495,yy-.258+k*.032,1.412),.007,.027,marker if k==2 else brass,10,(0,pi/2,0))
  if yy in (-7.441,-3.55,5.39,11.7):
   g.logo('箱面标识',(1.563,yy+.187,1.484),.395,alloy,-pi/2)
  if yy in (-3.55,5.39,11.7):
   B('接口模块',(1.416,yy+.004,1.131),(.279,.813,.456),skid,.044)
   B('接口内框',(1.266,yy+.004,1.131),(.038,.768,.342),alloy,.016)
   B('接口内衬',(1.243,yy+.004,1.131),(.019,.707,.288),black,.009)
   for k in range(7):Y('接插件',(1.223,yy-.288+.093*k,1.131),.031,.042,brass,12,(0,pi/2,0))
 g.group('09 / 05 · 地板通孔与链柱')
 B('舱底',(0,(ya+yb)/2,-.455),(3.716,yb-ya,.129),graphite)
 # Dual rail service hatch every two bays. Floor is physically split at the aperture.
 ends=[ya, -12.683, -6.003, .677, 7.357,14.037,20.717,yb]
 for a,b in zip(ends,ends[1:]):
  yy=(a+b)*.5
  for s in (-1,1):
   B('主板',(s*1.082,yy,-.061),(1.33,b-a-.015,.122),sole,.011)
   B('边轨',(s*.393,yy,-.039),(.057,b-a-.014,.082),iron,.006)
   D('翻边',(s*.399,a,.004),(s*.399,b,.004),.011,mirror,10)
  if b-a<3.65:
   B('过渡板',(0,yy,-.051),(.727,b-a-.016,.102),skid,.014)
   continue
  if a>-11:cen=a+1.55
  else:cen=b-1.163
  for y0,y1 in [(a,cen-.796),(cen+.796,b)]:
   B('中央加劲板',(0,(y0+y1)*.5,-.051),(.714,y1-y0-.012,.102),skid,.011)
  for k in range(6):
   x=-.27+k*.107
   D('下穿管',(x,cen-.849,-.161),(x,cen+.849,-.161),.035,mirror if k%3 else brass,14)
  B('检修孔盖',(0,cen,-.024),(.714,1.565,.048),thin,.012)
  for s in (-1,1):
   B('横筋',(0,cen+s*.73,-.051),(.84,.076,.105),silver,.009)
   D('断面',(0,cen+s*.79,.004),(1.4*s,cen+s*.79,.004),.01,iron)
  ring=1.42
  T('孔盖曲线',[(1.158*cos(tau*k/80),cen+.84*sin(tau*k/80),.026)for k in range(81)],.025,iron,8)
  for k in (0,):
   x=.946; y0=cen+.727*k
   B('支脚',(x,y0,.032),(.198,.184,.064),iron,.01)
   B('立柄',(x,y0,.356),(.125,.135,.566),silver,.022)
   B('耐磨衬面',(x,y0-.064,.344),(.084,.019,.42),graphite,.005)
   for j in range(3):
    Y('锁芯',(x,y0-.082,.229+.109*j),.026,.021,mirror,12,(pi/2,0,0))
   for z,r,hh,cc in [(.071,.109,.033,alloy),(.103,.104,.03,iron),(.588,.079,.04,graphite),(.627,.091,.029,mirror),(.68,.057,.092,alloy)]:
    Y('限位套',(x,y0,z),r,hh,cc,16)
   V('操纵球',(x,y0,.758),(.071,.071,.071),mirror,18)
   T('软索',[(x-.027*t,y0+.061*t,.604-.274*sin(.5*pi*t/12)) for t in range(13)],.009,iron)
   D('卡线',(x-.324,y0+.732,.34),(x-.324,y0+.732,.049),.011,iron,8)
  for s in (-1,1):
   T('柔性回路',[(-1.405,cen+s*.72,.071),(-1.111,cen+s*.79,.083),(.37,cen+s*.898,.048),(.937,cen+s*.727,.063),(.941,cen+s*.118,.068),(.946,cen,.074)],.026,black)
 g.group('09 / 06 · 红色回流室')
 for y,c in [(ya,silver),(yb,seal)]:
  shift=1 if y<0 else -1
  Y('端盖',(0,y,cz),2.15,.19,c,72,(pi/2,0,0))
  for k in range(7):
   r=2.03-k*.221
   T('阀缘',[(r*cos(tau*i/64),y+.127*shift,cz+r*sin(tau*i/64)) for i in range(65)],.029,red if k==5 and y>0 else iron,10)
  Y('中央门阀',(0,y+.15*shift,cz),.822,.26,seal if y>0 else iron,48,(pi/2,0,0))
  for k in range(12):
   a=tau*k/12
   Y('阀盖铆栓',(.748*cos(a),y+.29*shift,cz+.748*sin(a)),.032,.039,mirror,8,(pi/2,0,0))
  for s in (-1,1):
   B('竖灯',(s*.332,y+.29*shift,cz),(.039,.03,1.14),red if y>0 else pale,.01)
   for j in range(4):
    B('闸门扣件',(s*1.097,y+.189*shift,cz-.527+.36*j),(.24,.136,.08),silver,.014)
    Y('门闩铆钉',(s*1.147,y+.26*shift,cz-.527+.36*j),.029,.052,brass,12,(pi/2,0,0))

 # Bake the bend into real mesh positions. Rigid hardware keeps its linked data.
 bpy.context.view_layer.update()
 for o in [x for coll in g.collections.values() for x in coll.objects if x.type=='MESH']:
  matx=o.matrix_world.copy()
  points=[matx@Vector(v) for v in o.bound_box]
  a=min(t.y for t in points);b=max(t.y for t in points)
  if b<=-6:continue
  centre=sum(points,Vector())/8.
  if b-a<1.4:
   o.matrix_world=Matrix.Translation(bend(centre))@Matrix.Rotation(-max(0.,centre.y+6.)/RADIUS,4,'Z')@Matrix.Translation(-centre)@matx
   continue
  if o.data.users>1:o.data=o.data.copy()
  bm=bmesh.new();bm.from_mesh(o.data);bm.transform(matx)
  if b-a>2.05:
   for m in range(math.ceil(max(-6.,a)*1.25),int(b*1.25)+1):
    ycut=m*.8
    if ycut<=a+.015 or ycut>=b-.015:continue
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,plane_co=(0,ycut,0),plane_no=(0,1,0))
  for v in bm.verts:v.co=bend(v.co)
  bm.transform(matx.inverted());bm.normal_update();bm.to_mesh(o.data);bm.free()
