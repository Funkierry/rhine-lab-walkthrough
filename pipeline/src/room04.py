"""04 / Panorama of the tree concourse. Diagonal clerestories and deep radial steps."""
from forms import *
from arb_geometry import *
CAMS=[
 ((-.19,-21.4,1.77),(-.25,1.24,1.27),20.13,(-.43,-19.63,1.71),(-.43,1.6,1.13),20.11,'白色肋拱下的树庭'),
 ((6.91,-6.28,1.73),(1.21,9.72,3.12),30,(8.18,-4.59,2.19),(.12,10.98,3.44),32,'拾阶看向木肋檐廊'),
 ((-2.15,-.29,1.42),(-8.23,-1.9,3.81),26,(-3.07,1.49,1.69),(-8.83,-1.88,4.8),29,'树干分岔与天光'),
 ((7.03,9.66,6.83),(-5.89,-5.79,2.56),24,(4.51,11.35,6.81),(-6.75,-4.69,2.04),23,'从环廊反望草庭'),
 ((-1.51,-9.47,.79),(-6.09,-5.75,.48),31,(-3.11,-10.89,.71),(-7.9,-5.87,.32),30,'灯带掠过草坪边线'),
 ((-3.67,5.51,1.59),(-.4,11.07,2.83),29,(-2.2,4.49,1.92),(-.19,11.43,3.13),32,'悬檐下的双环')]
LIGHTS=[((-7,-3,10.8),'fff8db',4610,5.2),((0,4,8.86),'f3f8ff',3920,5.0),((7.5,-4,9.22),'f9fbff',4740,5.5),((8,9,8.45),'f8fcff',3520,5.4),((-9,10,8.8),'e7f0ff',2650,4.0),((-1,-13,9.35),'f5f6ff',3740,5.7),((.0,8.26,4.49),'fff0d7',1140,3.57),((-7.5,-13,9.6),'fff7ee',3310,4.0)]

def banyan(g,seed,leaves,bark,twig):
 rng=Random(seed);brush=[Batch() for _ in leaves];branches=Batch();fibre=Batch()
 def limb(path,rs):
  # A smooth centripetal-looking centreline with a spiral cambium.
  points=[Vector((*p,r)) for p,r in zip(path,rs)]
  pts=[]
  for i,(q,r) in enumerate(zip(points,points[1:])):
   p=points[max(0,i-1)];s=points[min(i+2,len(points)-1)]
   for t in (0,.25,.5,.75):
    pts.append(.5*(2*q+(r-p)*t+(2*p-5*q+4*r-s)*t*t+(-p+3*q-3*r+s)*t*t*t))
  pts.append(points[-1])
  path=[tuple(p[:3]) for p in pts];rs=[p[3] for p in pts]
  vs=[];qu=Vector((1,0,0));n=22
  for j,(p,r) in enumerate(zip(path,rs)):
   p=Vector(p);d=(Vector(path[min(j+1,len(path)-1)])-Vector(path[max(0,j-1)])).normalized()
   qu=(qu-d*qu.dot(d)).normalized();v=d.cross(qu)
   vs.append([p+(qu*cos(tau*k/n)+v*sin(tau*k/n))*(r*(1+.15*sin(3*tau*k/n+.09*j)+.045*sin(9*tau*k/n-.19*j))) for k in range(n)])
  for k in (1,4,8,11,12,16,21):
   for a,b,r in zip(vs[:-1],vs[1:],rs):fibre.line(a[k],b[k],.031*r,4,.031*r)
  skin(g,'Eucalyptus / fluted trunk',vs,bark,True)
 limb([(0,0,.0),(-.22,.04,.74),(-.25,.14,1.47),(-.18,.05,2.21),(.22,-.04,3.02),(.31,.08,3.75),(.49,.07,4.29),(.46,.1,4.85),(.15,.01,5.36),(-.19,.05,6.11),(-.25,.04,6.72),(-.17,.04,7.19),(.43,.13,7.96),(.58,.25,8.66)],[1.05,.721,.51,.402,.37,.33,.32,.262,.19,.12,.11,.087,.057,.029])
 for i in range(9):
  a=tau*i/9
  limb([(.32*cos(a)-.22,.32*sin(a),1.28),(.74*cos(a+.07)-.12,.74*sin(a+.07),.69),(1.41*cos(a+.12),1.41*sin(a+.12),.39),(2.43*cos(a-.03),2.43*sin(a-.03),.12)],[.18,.22,.14,.036])
 def bundle(p,size,amount):
  p=Vector(p);idx=rng.randrange(3)
  for k in range(amount):
   a=rng.random()*tau;h=rng.uniform(-.84,.98);d=(1-h*h)**.5*rng.random()**.31
   q=p+Vector((cos(a)*d,sin(a)*d,.55*h))*size
   bright=int(1.6+1.45*h+.74*sin(a*2.1)+rng.uniform(-1.23,1.38))
   a+=rng.uniform(-1.75,1.75);s=size*rng.uniform(.106,.265)
   dr=s*Vector((cos(a),sin(a),rng.uniform(-1.3,.91)))
   t=Vector((-sin(a),cos(a),rng.uniform(-.6,.6)))*s*rng.uniform(.19,.41)
   brush[max(0,min(len(leaves)-1,bright))].leaf(q,dr,t,.51)
  # bent clusters of laterals droop from each crown
  for k in range(8):
   a=rng.random()*tau
   q=p+size*Vector((cos(a)*.75,sin(a)*.75,.21))
   tip=q+size*Vector((.29*cos(a),.29*sin(a),-rng.uniform(.38,1.31)))
   branches.line(p,q,.014,4,.006);branches.line(q,tip,.006,3,.002)
   for i in range(8):
    s=q.lerp(tip,i/8)
    brush[rng.randrange(4)].leaf(s,Vector((rng.uniform(-.12,.12),rng.uniform(-.12,.12),-.23))*size,Vector((.043,.038,.021))*size)
 for j in range(10):
  a=j*2.4
  h=3.4+j*.343; l=5.14-abs(5-j)*.23+rng.uniform(-.34,.47)
  p=Vector((.31 if h<5 else -.12,.012,h));z=Vector((0,0,1))
  d=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0))
  lift=1.41+(9-j)*.113;curve=rng.uniform(-.28,.26)
  path=[p+z*(lift*(t*.88+.12*sin(t*pi)))+d*l*(t**1.25)+u*(curve*sin(t*5.6)+rng.uniform(-.096,.096)) for t in (0,.17,.29,.42,.55,.71,.85,.96)]
  limb(path,[.216,.183,.149,.121,.095,.078,.053,.022])
  for i in (0,2,4,5,6):
   s=(-1)**i;root=path[i+1];tip=root+u*(s*rng.uniform(.82,1.71))+d*rng.uniform(-.15,1.51)+z*rng.uniform(.28,1.49)
   tip.z+=1.26 if i<3 else .22
   if tip.y<-1.5:tip.z+=.67
   mid=root.lerp(tip,.46)+Vector((.16,-.19,-.081))
   branches.line(root,mid,.058,6,.033);branches.line(mid,tip,.034,6,.018)
   for k in range(4):
    twig_tip=mid.lerp(tip,(k+1)/5)+u*rng.uniform(-.62,.62)+z*rng.uniform(.18,.81)
    branches.line(mid.lerp(tip,k/5),twig_tip,.021,5,.004)
   bundle(tip,rng.uniform(.73,1.16),377)
 for j in range(7):
  a=2.4*j;p=Vector((cos(a),sin(a),8.55+.84*sin(a+.7)))
  branches.line((.31,.01,7.94),p,.053,6,.016)
  bundle(p,1.15,369)
 # Wind combs. Branch forks support tapered pendulous sprays.
 for j in range(18):
  a=j*2.4;x=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0))
  p=Vector((.47,.07,4.71+1.52*sin(a*.77)**2))
  q=p+x*rng.uniform(2.65,5.45)+u*.42+Vector((0,0,rng.uniform(.89,2.29)))
  m=p.lerp(q,.47)+Vector((0,0,.93))+u*.37
  branches.line(p,m,.071,6,.043);branches.line(m,q,.044,6,.018)
  for step in range(8):
   d=q+x*rng.uniform(-.35,.35)+u*rng.uniform(-.84,.84)+Vector((0,0,rng.uniform(-.33,.62)))
   end=d+x*.35+Vector((.14,-.04,-rng.uniform(.43,1.6)))
   branches.line(q,d,.019,5,.008);branches.line(d,end,.008,4,.002)
   for k in range(27):
    t=k/27;v=d.lerp(end,t)+u*.066*sin(t*8.4)
    brush[rng.randrange(5)].leaf(v,x*rng.uniform(-.18,.17)+u*rng.uniform(-.28,.24)+Vector((0,0,-.219)),u*.057+x*.034,.59)
 branches.show(g,'Eucalyptus / branchlets',twig,True)
 fibre.show(g,'Eucalyptus / longitudinal bark',twig)
 for b,m in zip(brush,leaves):b.show(g,'Eucalyptus / tufted canopy',m)

def build(g):
 cloud=mat('A04 | Pearlescent porcelain','e2e1dc',.285,.1)
 floor=mat('A04 | Satin silver floor','b7b9b1',.193,.198,kind=1)
 grey=mat('A04 | Baffle shadow','9e9f91',.49)
 stone=mat('A04 | Cast panels','bab7a8',.61,kind=3)
 dark=mat('A04 | Slot','272b29',.35,.24)
 steel=mat('A04 | Polished cap','c6c7c4',.148,.83,kind=8)
 nickel=mat('A04 | Silver escutcheon','9d9c91',.31,.65,kind=4)
 copper=mat('A04 | Garnet copper','843316',.33,.42,kind=4)
 orange=mat('A04 | Ember','d25a23',.38,.2)
 wood=mat('A04 | Oiled walnut','683c28',.39,.02,kind=2)
 soffit=mat('A04 | Cocoa','311e19',.41,.08,kind=2)
 bark=mat('A04 | Silver bark','746e61',.68,kind=3)
 twig=mat('A04 | Bough','312e25',.76)
 light=mat('A04 | Linear diffusers','ffffdc',.28,emit=2.24)
 day=mat('A04 | Upper skylight','f7faff',.36,emit=1.13)
 cove=mat('A04 | Reflected wash','f2f1eb',.48,emit=.26)
 glass=mat('A04 | Laminated glass','acbdd2',.17,.21,glass=.69)
 gloss=mat('A04 | Angled lites','abb09e',.2,.32,glass=.26)
 leaves=[mat('A04 | Forest '+s,s,.54,kind=5) for s in ('17271e','243427','324531','40543a','526748')]
 lawn=[mat('A04 | Grass '+s,s,.56,kind=5) for s in ('263a15','36531f','466827','607633','778045')]
 g.group('04 / Concourse · radial shell')
 g.cyl('Lobby subfloor',(0,0,-.16),25,.32,floor,176)
 g.cyl('Skylight reflector',(0,0,13.41),25,.12,day,160)
 lathe(g,'Outer shell',[(24.46,.0),(24.46,13.4),(24.93,13.4),(24.93,.0)],stone,176)
 for j in range(56):
  a=tau*j/56
  g.push((0,0,0),a)
  g.box('Ribbed vertical joint',(24.37,0,6.8),(.12,.037,13.6),grey,.014)
  g.box('Aluminium foot',(24.32,0,.325),(.187,2.735,.65),nickel,.023)
  g.box('Panel incise',(24.26,0,4.61),(.28,2.71,.036),light,.008)
  if j%7==0:
   g.box('Recessed lobby door',(24.18,0,1.81),(.221,3.36,3.62),dark,.08)
   for s in (-1,1):
    g.box('Glass entrance',(23.95,s*.756,1.71),(.26,1.5,3.42),gloss,.083)
    g.box('Jamb light',(23.87,s*1.593,1.72),(.24,.047,3.44),light,.021)
  g.pop()
 # Off-axis vault. Twenty-nine deep, tapering folded daylight fins.
 c=Vector((-9.2,-7.35,14.57))
 def arch(j,t,u,h):
  a=tau*j/29-.083;w=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0))
  q=c*(1-t)+w*(2.7+21.61*t)+v*(u*(.51+t)+2.02*sin(pi*t))
  q.z=14.57-10.21*t**1.53+h
  return q
 for j in range(29):
  prof=[(-.43,.0),(-.39,1.45),(.064,1.87),(.39,.18),(.37,.034),(.34,-.016),(-.384,-.02)]
  skin(g,'Sculpted diaphragm',[[arch(j,t/36,dy,dz) for dy,dz in prof] for t in range(37)],cloud)
  layers=[]
  for i in range(37):
   a=arch(j,i/36,.0,.82);b=arch(j+1,i/36,.0,1.33);layers.append([a,b])
  skin(g,'Oblique light diffuser',layers,day if j<14 or j>25 else cove,True,False)
  g.tube('Fine louver',[arch(j,i/36,.376,.107) for i in range(9,37)],.019,day)
  # White perimeter piers receive each rib
  p=arch(j,1,.0,.0);q=Vector((p.x*.94,p.y*.94,.0))
  g.box('Springing block',(p+q)*.5,(.81,1.56,(p-q).length+.29),cloud,.062,(p-q).to_track_quat('Z','Y'))
 g.cyl('Crown / ring',c,3.24,.43,cloud,102)
 arc(g,'Crown inlay',2.7,14.32,.063,light,n=118,origin=(c.x,c.y,0))
 for j in range(24):
  a=tau*j/24
  g.rod('Radial pavement seam',(cos(a)*12.71,sin(a)*12.71,-.003),(cos(a)*24.31,sin(a)*24.31,-.003),.007,grey,4)
 for r in (12.71,16.55,20.4):arc(g,'Circular pavement seam',r,-.002,.007,grey,n=188,sides=5)
 g.group('04 / Main staircase · step nosings and light inlays')
 a0=-1.19;a1=.938;n=56;da=(a1-a0)/n
 r0=10.44;r1=18.53;h=4.985;rise=h/n
 def stair(a,r,z):return (r*cos(a),r*sin(a),z)
 for j in range(n):
  a=a0+j*da;z=(j+1)*rise
  lathe(g,'Floating step',[(r0,z-.40),(r0,z),(r1,z),(r1,z-.398)],floor,3,a,a+da)
  for r in (11.17,11.61,13.46,14.12,16.98,17.49):
   arc(g,'Recessed luminous runner',r,z+.003,.019,light,a,a+da,4,sides=6)
   g.rod('Luminous riser',stair(a-.0003,r,z-rise),stair(a-.0003,r,z),.02,light,6)
  g.rod('Nosing',stair(a,r0,z-.02),stair(a,r1,z-.02),.018,nickel,6)
 for i,r in enumerate((11.17,11.61,13.46,14.12,16.98,17.49)):
  if i<4:
   p=Vector(stair(a0,r,.002));u=Vector((sin(a0),-cos(a0),0));q=Vector((p.x-(9.86 if i<2 else 3.08),-21.98,.002))
   ctrl=p+u*2.58
   g.tube('Follow line',[p*(1-t/30)**2+ctrl*2*(1-t/30)*(t/30)+q*(t/30)**2 for t in range(31)],.022,light,6)
 for r in (r0-.071,r1+.071):
  def ribbon(name,profile,m):
   skin(g,name,[[stair(a0+(a1-a0)*j/138,r+dr,h*j/138+dz) for dr,dz in profile] for j in range(139)],m)
  ribbon('Carriage',[(.22,-.25),(.17,-.44),(-.18,-.46),(-.22,-.11),(-.12,.07),(.12,.06)],cloud)
  ribbon('Glass newel',[(-.055,.02),(-.055,1.03),(.056,1.03),(.056,.02)],glass)
  for z,d,ma in ((.16,.037,steel),(.13,.021,light),(.94,.018,day),(1.064,.043,steel)):
   g.tube('Balustrade ferrule',[stair(a0+(a1-a0)*j/138,r,h*j/138+z) for j in range(139)],d,ma)
  for j in range(0,n+1,2):
   a=a0+j*da;z=h*j/n
   g.rod('Glazing support',stair(a,r,z),stair(a,r,z+1.03),.018,nickel,6)
   g.rod('Pin shoe',stair(a,r,z+.005),stair(a,r,z+.242),.048,steel,8)
 # Arch termination pier
 g.push(stair(a0,r0-.175,.005),a0+pi/2)
 g.box('Stair beacon / vertical blade',(0,.028,1.53),(.25,.51,3.06),copper,.037)
 g.box('Stair beacon / vermilion cap',(0,-.247,2.485),(.234,.048,1.11),orange,.016)
 for z in (.093,1.76,2.99):g.box('Trim plate',(0,-.268,z),(.245,.068,.025),nickel,.006)
 g.logo('Twinning',(.0,-.275,2.735),.18,light)
 g.pop()
 g.group('04 / Upper gallery and concierge')
 lathe(g,'Elevated gallery',[(10.44,4.76),(10.44,h),(18.62,h),(18.62,4.59),(15.84,4.18),(12.55,4.39)],cloud,90,a1,2.63)
 for r in (10.46,18.5):
  lathe(g,'Curved safety glass',[(r-.03,h),(r-.03,h+1.06),(r+.03,h+1.06),(r+.03,h)],glass,86,a1,2.63)
  for z,d,m in [(1.06,.048,steel),(.93,.023,light),(.11,.066,nickel)]:arc(g,'Arc guard',r,h+z,d,m,a1,2.63,96)
  for j in range(39):
   a=a1+(2.63-a1)*j/38
   g.rod('Panel lock',stair(a,r,h),stair(a,r,h+1.06),.016,steel,6)
 for a in (1.049,2.135):
  g.push((0,0,0),a)
  for s in (-1,1):g.box('Portal foot',(14.2,s*1.14,2.18),(.81,.62,5.18),cloud,.161,(s*.435,0,0))
  g.pop()
 g.push((0,0,0),2.56)
 g.box('Lift head',(14.5,.65,4.12),(5.4,2.04,8.24),cloud,.17)
 for i in (-1,1):
  g.box('Lift vertical panel',(14.5+i*.624,-.381,6.42),(1.235,.07,2.86),steel,.03)
  g.box('Lift inset strip',(14.5+i*1.283,-.395,6.42),(.04,.09,3.0),light,.018)
 g.pop()
 g.push((-.33,14.71,0),0)
 g.cyl('Information desk / bulkhead',(0,0,2.83),3.67,3.32,soffit,120)
 for j in range(92):
  a=tau*j/92
  g.box('Projecting walnut louver',(3.86*cos(a),3.86*sin(a),2.959),(.48,.137,3.04),wood,.028,(0,.099,a))
  if j%2==0:g.box('Louver reveal',(3.743*cos(a+.031),3.743*sin(a+.031),2.82),(.096,.025,2.63),copper,.008,(0,0,a+.031))
 for r,z,w,m in ((3.77,1.27,.06,steel),(3.845,1.42,.033,light),(4.1,4.33,.052,steel),(4.19,4.4,.032,light)):arc(g,'Canopy inlay',r,z,w,m,n=116)
 # A continuous pair of diffusers with a recessed crossing and wall mounts.
 g.push((0,-4.243,2.82),0)
 for d in (-1,1):
  arcpts=[(d*(.690+.551*cos(tau*i/144)),0,.551*sin(tau*i/144)) for i in range(145)]
  g.tube('Loop diffuser',arcpts,.0835,light,24)
  for a in (-.64,.64,pi):
   x=d*(.69+.551*cos(a));z=.551*sin(a)
   g.rod('Socket',(x,.04,z),(x,.73,z),.045,steel,32)
 # The bridge meets both loop centrelines; no open end faces.
 for d in (-1,1):
  pts=[]
  for j in range(85):
   u=j/42.-1
   pts.append((.407*u,-.046*d*(1.-u*u)**2,d*.473*sin(pi*u*.5)))
  g.tube('Cross diffuser',pts,.076,light,24)
 g.pop()
 g.cyl('Reception core',(0,0,.629),2.4,1.229,gloss,86)
 lathe(g,'Reception countertop',[(3.3,.06),(3.81,.84),(3.97,.898),(3.98,.938),(4.88,.925),(4.81,.78),(4.36,.05)],cloud,96)
 arc(g,'Desk light',4.863,.898,.017,light,n=100)
 arc(g,'Toe kick',4.42,.077,.041,steel,n=100)
 g.pop()
 g.group('04 / Gallery cornice and luminous reveals')
 for r,z,m,w in [(10.416,4.76,steel,.042),(10.408,4.855,light,.036),(10.408,4.916,grey,.017),(10.418,4.649,nickel,.044)]:
  arc(g,'Gallery cornice',r,z,w,m,a1,2.63,94)
 for j in range(44):
  a=a1+(2.63-a1)*j/43
  g.push(stair(a,10.479,h),a)
  g.box('Gallery foot',(-.077,0,.054),(.131,.12,.261),steel,.014)
  g.box('Bolt',(-.137,0,.127),(.033,.049,.043),nickel,.008)
  g.pop()
 g.group('04 / Raised lawn and island tree')
 rng=Random(4491);cx=-9.21;cy=-1.54
 g.push((cx,cy,0),0)
 def island(t,r,z):return ((7.63+.096*sin(3*t))*r*cos(t),(10.54+.16*sin(3*t))*r*sin(t),z)
 edge=[(.86,.019),(.905,.28),(.93,.29),(.962,.248),(1.04,.06),(1.042,.021),(1.027,.013)]
 skin(g,'Porcelain seat rim',[[island(tau*j/157,r,z) for r,z in edge] for j in range(157)],cloud,True,True,True)
 for r,z,m,w in [(.953,.261,light,.021),(1.075,.003,steel,.021),(1.169,.004,dark,.029),(1.217,.003,grey,.012)]:
  g.tube('Drainage strip',[island(tau*j/157,r,z) for j in range(158)],w,m)
 # Copper perimeter grate, concentric pressure joints and bolt strips
 for i in range(226):
  a=tau*i/226
  p=island(a,1.082,.007);q=island(a,1.165,.007)
  g.rod('Radial drainage comb',p,q,.011,dark,5)
 for i in range(38):
  a=tau*i/38
  p=island(a,1.02,.083);q=island(a,.97,.219)
  g.rod('Rim expansion joint',p,q,.006,grey,4)
 g.oval('Rising lawn',(0,0,.087),(7.13,9.89,.476),lawn[1],96)
 shrubs=[Batch() for _ in leaves]
 for j in range(25):
  a=tau*j/25
  base=Vector((rng.uniform(1.12,3.11)*cos(a),rng.uniform(1.53,3.26)*sin(a),.585))
  rx,ry,rz=rng.uniform(.67,1.69),rng.uniform(.69,1.21),rng.uniform(.45,1.07)
  g.oval('Understorey',base,(rx*.87,ry*.87,rz*.87),leaves[j%2],13)
  for k in range(437):
   a=rng.random()*tau;u=Vector((sin(a),-cos(a),0));t=rng.uniform(.06,1.41)
   d=Vector((rx*cos(a)*sin(t),ry*sin(a)*sin(t),rz*cos(t)))
   shrubs[rng.randrange(5)].leaf(base+d*.82,d.normalized()*rng.uniform(.12,.34)+u*.08,u*.076)
 for b,m in zip(shrubs,leaves):b.show(g,'Forest floor shrubs',m)
 for j in range(30):
  a=tau*j/30
  g.oval('Slate rocks',(rng.uniform(1.12,5.54)*cos(a),rng.uniform(1.53,6.1)*sin(a),.523),(rng.uniform(.29,.51),rng.uniform(.29,.84),rng.uniform(.17,.4)),grey,9,(.1,.1,a))
 grass=[Batch() for _ in lawn]
 for j in range(38400):
  x=rng.uniform(-1,1);y=rng.uniform(-1,1)
  if x*x+y*y>.921:continue
  p=Vector((7.13*x,9.89*y,.075+.476*sqrt(1-x*x-y*y)))
  a=rng.random()*tau;d=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0))
  b=grass[rng.randrange(len(lawn))]
  s=rng.uniform(.03,.104)
  b.insert([p-d*s*.21,p+d*s*.21,p+u*s*.67+Vector((0,0,s))],[(0,1,2)])
 for b,m in zip(grass,lawn):b.show(g,'Clipped lawn',m)
 banyan(g,5312,leaves,bark,twig)
 for a in (2.97,3.65,4.5,5.18,5.78):
  g.push((2.4*cos(a),2.6*sin(a),.672),a)
  g.box('Ground well',(0,0,.043),(.43,.41,.107),grey,.037)
  g.cyl('Uplight',(0,0,.132),.183,.183,steel,22,(0,-.42,.0))
  g.cyl('Glass',(0,0,.219),.17,.01,light,22,(0,-.42,.0))
  g.pop()
 g.pop()
 g.group('04 / Garden inlays and folded benches')
 for j in range(3):
  a=-.28+j*.188;x=cx+10.67*cos(a);y=cy+11.54*sin(a)
  g.push((x,y,.0),a+.20)
  g.box('Bench foot',(0,0,.14),(.58,1.74,.27),dark,.051)
  for i in range(14):g.box('Rolled walnut lath',(0,(i-6.5)*.132,.417),(.879,.123,.34),soffit,.052)
  g.pop()
 # Low herb beds with inlaid brass skirts cross the lawn obliquely.
 for j in range(3):
  course=[]
  for i in range(85):
   t=i/84;x=-14.19+t*11.18;y=cy-6.83+1.38*j+t*2.81+.31*sin(t*5.81)
   e=((x-cx)/7.13)**2+((y-cy)/9.89)**2
   if e>.872:continue
   z=.224+.476*sqrt(max(0,1-e))
   course.append((x,y,z))
  skin(g,'Folded planter curb',[[(x,y+u,z+h) for u,h in ((-.065,-.32),(-.065,.02),(.059,.02),(.059,-.32))] for x,y,z in course],wood)
  g.tube('Flush light strip',[(x,y-.041,z+.035) for x,y,z in course],.025,light if j!=1 else nickel,7)
  for x,y,z in course[::9]:g.box('Escutcheon',(x,y,z+.013),(.049,.193,.058),steel,.007,(0,0,.52))
