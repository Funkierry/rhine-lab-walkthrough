"""The landscape is separate from all interior finishes. Site coordinates in metres.
The departmental plan is bounded by a southern urban frontage, a sheltered courtyard,
a grove, two reflecting basins and a service loop behind the technical wing.
"""
from math import sin, cos, pi, tau, sqrt
from random import Random
from mathutils import Vector
from forms import mat
from arb_geometry import Batch, lathe

def build(g):
    level=-1.04
    B,Y=g.box,g.cyl
    def m(name,*a,**kw):return mat('Grounds / '+name,*a,**kw)
    pier=m('Fluted aluminium','b2b6a9',.33,.39,.012,kind=4)
    white=m('Ivory porcelain','ddd9c6',.54,.04,.014,kind=3)
    wall=m('Mica concrete','a69f90',.72,.035,.012,kind=3)
    soil=m('Loam','343830',.95)
    cedar=m('Oiled ash','986948',.51,.01,.012,kind=2)
    rail=m('Patinated brass','bf9456',.28,.65,.025,kind=4)
    dark=m('Olive powdercoat','394742',.33,.14,.016,kind=4)
    stone=m('Split basalt','5e625a',.66,.03,.01,kind=3)
    turf=m('Moss','586043',.85,.01,.018,kind=5)
    light=m('Strip diffuser','fff4cb',.44,.0,1.28)
    walk=m('Calcite paving','c2bcb0',.68,.02,.022,kind=3)
    wet=m('Shallow water','477774',.089,.31,.024,kind=7)
    glass=m('Solar frit','496264',.18,.37,.015,kind=9)
    trunk=m('Hornbeam / stems','665744',.7,0,.017,kind=2)
    leaves=[m('Hornbeam / '+co,co,.7,.01,.035,kind=5) for co in ('243e31','345841','456a42','62794c','88985a')]
    # A narrow break in the grade permits a real well underneath the glass link.
    g.group('SITE   01 · 石材基座与光井')
    def zone(name,x0,x1,y0,y1,z0,z1,ma,b=0):
        return B(name,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0),ma,b)
    for x0,x1,y0,y1 in [(-54,101,-28.95,72.5),(-54,101,88.5,115),(-54,4.5,72.5,88.5),(19.8,101,72.5,88.5)]:
        zone('Site slab',x0,x1,y0,y1,-6.4,level,stone)
    zone('Service pit',4.5,19.8,72.5,88.5,-6.4,-5.63,dark)
    for x,y,w,d,z in [(-25.85,41.201,38.7,32.3,-.19),(-16.15,87.08,32.42,36.3,-.17),
                      (-28.17,65.42,9.8,13.43,-.12),(33.33,79.95,17.56,13.31,.24),
                      (62.96,80.41,29.17,21.42,.19),(88,54,4.8,3.1,.28)]:
        B('Ventilated foundation',(x,y,(z+level)/2),(w,d,z-level),wall)
        B('Drip flashing',(x,y,z-.15),(w+.088,d+.088,.067),dark)
    for s in [-1,1]:
        B('Lower lobby / perimeter girder',(7.6+8.93*s,41.58,-.58),(.44,23.9,.93),wall)
        B('Lower lobby / crossbeam',(7.6,41.58+11.8*s,-.58),(17.5,.52,.93),wall)
    # Support the exposed gallery spans on piers with a bronze cap.
    for x,y,z in [(0,-27,-.16),(7.6,27,-.16),(-4.2,41.2,-.16),
                  (-14.3,59.5,-.16),(-14.3,63.5,-.16),(-14.3,67.8,-.16),
                  (2,80.45,-.16),(23,80.45,.24),(43,80.41,.24),
                  (77.9,79,.24),(77.9,75,.24),(77.9,69,.24),(77.9,63,.24),
                  (77.9,57,.24),(77.9,54,.24),(83.2,54,.24),
                  *((x,54,.24) for x in (50,55,61,67,73)),(50,49,.24),
                  *((x,49.5,.24) for x in (26,32,38,43)),
                  *((21,y,.24) for y in (49.5,44,38,32,26,21))]:
        B('Pier',(x,y,(level+z)/2),(2.98,2.98,z-level),wall,.068)
        B('Pier cap',(x,y,z-.067),(3.32,3.32,.134),stone,.028)
    # Facade fins attach outside each cylindrical shell. All door sectors are clear.
    g.group('SITE   02 · 双馆竖向遮阳肋')
    for n,(x,y,deck,z,N) in enumerate([(0,0,0,13.41,72),(50.4,21.1,.4,9.94,72)]):
        g.push((x,y,0),0)
        Y('Radial pile cap',(0,0,(level+deck-.205)*.5),24.99,deck-.205-level,wall,160)
        # Continuous rain collar clears the high crossover.
        for h,depth,skin in [(deck-.504,.12,stone),(z-.216,.255,white),(z-.49,.066,dark),(z-.364,.035,light)]:
            lathe(g,'Rain collar',[(24.94,h),(24.94,h+depth),(25.39,h+depth),(25.39,h)],skin,192)
        for j in range(N):
            a=tau*j/N
            X,Y0=25.2*cos(a),25.2*sin(a)
            if n==0 and ((Y0<0 and abs(X)<3.0) or (Y0>0 and 4.6<X<11.1) or (X>0 and 11.2<Y0<19.5)):continue
            if n==1 and Y0>0 and -10.4<X<4.0:continue
            g.push((X,Y0,0),a)
            h=z-deck-.34
            B('Profiled solar fin',(0,0,deck+h/2-.08),(.53,.168,h),white if j%3 else pier,.026)
            if j%3==0:
                B('Bronze fold',(.252,0,deck+h/2-.05),(.074,.198,h-.15),rail,.01)
                B('Pier shoe',(.07,0,deck+.317),(.572,.331,1.19),dark,.028)
                B('Toe light',(.36,0,deck+.72),(.016,.201,.059),light,.004)
            g.pop()
        g.pop()

    g.group('SITE   03 · 合院步道与外墙')
    # Jointed pavers on a separate datum; each run has its own slotted drain.
    def path(x,y,w,d):
        B('Pedestrian loop',(x,y,level+.04),(w,d,.08),walk,.015)
        along=w>d
        for s in (-1,1):
            B('Inset channel',(x if along else x+s*(w/2-.16),y+s*(d/2-.16) if along else y,level+.081),
              (w if along else .031,.031 if along else d,.003),dark)
        seams=Batch();number=round(max(w,d)/1.8)
        for j in range(1,number):
            u=j/number-.5
            a,b=([(x+w*u,y+r*d/2,level+.08) for r in (-1,1)] if along else [(x+r*w/2,y+u*d,level+.08) for r in (-1,1)])
            seams.line(a,b,.008,4)
        seams.show(g,'Stone expansion joints',stone)
    for q in [(-49,42.5,3.,139.),(95,42.5,3.,139.),(23,110.5,141.,3.),
              (-30, -25.5,35.,2.9),(54,-25.5,79.,2.9),(-34.5,21.,26.,2.45),
              (40.,60.56,68.,2.44),(85.4,1.,2.8,50.),
              (84.5,34,18.,2.45)]:
        path(*q)
    for x,y,w,d in [(-53,42.5,.41,142),(100,42.5,.41,142),(23.5,113.5,153.41,.41)]:
        B('Precast court wall',(x,y,.271),(w,d,2.622),wall)
        B('Bullnose coping',(x,y,1.634),(w+.131,d+.131,.117),white,.022)
        B('Horizontal recess',(x,y,1.383),(w+.019,d+.019,.102),stone)
        for i in range(22):
            t=(i+.5)/22-.5
            xx=x+t*w if w>d else x; yy=y if w>d else y+t*d
            B('Wall return',(xx,yy,.30),(.65,.65,2.68),white,.035)
            B('Wall return cap',(xx,yy,1.651),(.695,.695,.13),pier,.012)
    for x,y,dx,dy,count in [(-46.35,-22,0,8.1,16),(98.,-23,0,8.15,17),(94.,107.5,-8.1,0,17),
                             (10,59.11,7.4,0,9),(28.,-23.27,7.43,0,8)]:
        for i in range(count):
            xx=x+i*dx; yy=y+i*dy
            B('Bollard',(xx,yy,-.584),(.17,.21,.91),dark,.016)
            B('Way light',(xx,yy,-.069),(.159,.199,.124),light,.01)
            B('Cap',(xx,yy,.018),(.216,.261,.059),rail,.008)

    g.group('SITE   04 · 镜池与架空步廊')
    def pool(x,y,w,d,step=False):
        B('Water basin',(x,y,level+.165),(w+.42,d+.42,.329),stone,.065)
        B('Reflecting pool',(x,y,level+.369),(w,d,.08),wet,.024)
        for s in (-1,1):
            B('Perimeter stone',(x,y+s*(d+.212)/2,level+.381),(w+.42,.212,.14),white,.014)
            B('Perimeter stone',(x+s*(w+.212)/2,y,level+.381),(.212,d,.14),white,.014)
            B('Waterline lamp',(x,y+s*(d-.033)/2,level+.418),(w-.16,.029,.019),light)
        if step:
            for i in range(8):
                B('Stone causeway',(x+w*.157+(i%2)*.36,y+d*((i+.5)/8-.5),level+.407),(1.82,d/8-.069,.283),walk,.042)
    pool(44.6,64.62,47.6,4.15)
    pool(-35.39,3.6,14.14,26.21,True)
    pool(57.6,-14.43,43.66,6.02,True)
    # Pergola with a floating louvred roof seen across the formal north basin.
    def shelter(x,y,L):
        B('Promenade riser',(x,y,level+.129),(L,2.61,.253),wall,.066)
        B('Garden seat',(x,y+.61,level+.677),(L-.89,.62,.134),cedar,.019)
        for i in range(5):
            xx=x+(i-2)*(L-1.42)/4
            B('Bench support',(xx,y+.61,level+.423),(.26,.49,.411),dark,.021)
            B('Slender blade',(xx,y-.941,level+1.914),(.134,.268,3.46),dark,.016)
            B('Slender blade',(xx,y+.966,level+1.914),(.134,.268,3.46),dark,.016)
        for s in (-1,1):
            B('Canopy rail',(x,y+s*.947,level+3.64),(L,.13,.28),rail,.017)
            B('Canopy strip',(x,y+s*.947,level+3.49),(L-.15,.079,.019),light)
        count=round(L/.37)
        for j in range(count):
            B('Cedar brise soleil',(x+L*((j+.5)/count-.5),y,level+3.875),(.126,2.75,.23),cedar,.012,(0,-.4,0))
    shelter(31.,57.58,12.6)
    shelter(-35.3,18,12.)
    shelter(63.,-20.5,15.)

    g.group('SITE   05 · 北翼后勤与冷凝机房')
    def plant(x,y,L,D):
        B('Basalt socle',(x,y,level+.28),(L+.56,D+.56,.56),stone,.059)
        B('Heat exchanger building',(x,y,1.132),(L,D,3.24),wall,.037)
        B('Folded coping',(x,y,2.876),(L+.384,D+.384,.263),white,.042)
        B('Aluminium inset',(x,y,3.02),(L-.32,D-.32,.067),pier,.022)
        B('Condensate line',(x,y-D*.5-.04,.106),(L-.534,.098,.054),rail)
        for s in (-1,1):
            B('Glazed clerestory',(x,y+s*(D*.5+.026),2.085),(L-.613,.071,.85),glass,.009)
            for k in range(4):
                B('Inlet louvre',(x,y+s*(D*.5+.127),1.791+.178*k),(L-.49,.182,.037),dark,.004,(s*.45,0,0))
            B('Inspection door',(x+s*(L*.5+.018),y,1.082),(.099,2.14,2.79),dark,.037)
            for u in (-1,1):
                B('Door panel',(x+s*(L*.5+.07),y+.48*u,1.07),(.067,.924,2.61),pier,.016)
            B('Equipment threshold',(x+s*(L*.5+.38),y,-.691),(.757,2.25,.72),wall,.034)
        for j in range(3):
            xx=x+(j-1)*L*.294
            B('Cooling pod',(xx,y,3.383),(L*.236,D*.63,.683),dark,.036)
            B('Service lid',(xx,y,3.741),(L*.24,D*.64,.066),pier,.019)
            r=min(L*.083,D*.23)
            Y('Axial fan',(xx,y,3.805),r,.083,soil,40)
            for a in (.44,.72,.92,1.04):
                g.ring('Fan grille',a*r,3.883,.026,pier,32,(xx,y))
            for k in range(6):
                a=tau*k/6
                g.rod('Fan guard',(xx, y, 3.893),(xx+r*cos(a),y+r*sin(a),3.893),.022,pier,6)
            Y('Fan hub',(xx,y,3.935),r*.24,.096,wall,24)
    plant(44.6,100.48,19.86,6.25)
    plant(76.89,100.48,18.42,6.25)
    plant(84.86,42.15,12.53,5.82)
    # Shadows are geometric reveal gaps. No baked darkness, image planes or text.
    for y,z,m in [(100.05,2.55,pier),(100.05,2.,dark),(100.71,2.55,pier)]:
        g.rod('Insulated main',(54.2,y,z),(68.3,y,z),.183,m,12)
        for x in (55.53,60.87,66.18):
            g.rod('Coupling',(x-.088,y,z),(x+.088,y,z),.213,rail,12)
    for x in (55.53,60.87,66.18):
        for y in (99.59,101.22):B('Service frame',(x,y,.926),(.194,.168,3.96),dark,.021)
        B('Pipe sleeper',(x,100.41,1.722),(.213,1.77,.21),dark)

    # Grove batches keep the leaf count independent of object count.
    g.group('SITE   06 · 榉树林与林下坐凳')
    rng=Random(32207)
    def grove(name,points,rad,high):
        stems=Batch()
        greenery=[Batch() for _ in leaves]
        for x,y in points:
            z=level+.35
            h=high*rng.uniform(.82,1.065)
            base=Vector((x,y,z));r=rad*rng.uniform(.82,1.)
            foot=base+Vector((rng.uniform(-.13,.13),rng.uniform(-.15,.15),h*.41))
            mid=foot+Vector((rng.uniform(-.3,.3),rng.uniform(-.35,.35),h*.26))
            stems.line(base,foot,h*.025,8,h*.017)
            stems.line(foot,mid,h*.017,7,h*.008)
            for j in range(12):
                a=2.4*j+rng.uniform(-.15,.15)
                u=Vector((cos(a),sin(a),0));v=Vector((-sin(a),cos(a),0));up=Vector((0,0,1))
                t=j/12
                start=foot.lerp(mid,t)
                crown=base+u*r*(.67-t*.46)+up*h*(.56+.345*t+rng.uniform(-.05,.036))
                split=start.lerp(crown,.631)-up*.095
                stems.line(start,split,h*.009,5,h*.005)
                stems.line(split,crown,h*.005,5,.014)
                # Uneven crowns have three successively smaller whorls plus loose tips.
                for idx in (-1,0,1):
                    centre=crown+r*(v*idx*.19+u*rng.uniform(-.09,.15)+up*rng.uniform(-.05,.18))
                    stems.line(split,centre,.018,4,.004)
                    scale=r*rng.uniform(.216,.37)
                    shade=max(0,min(3,int(t*2.3)+rng.randrange(-1,2)))
                    seg=7;row=[]
                    for dz,rr in [(-.62,.38),(-.225,1.),(.37,.82),(.662,.305)]:
                        row+=[centre+scale*((u*cos(tau*k/seg)+v*sin(tau*k/seg))*rr*rng.uniform(.81,1.16)+up*(dz+rng.uniform(-.19,.19))) for k in range(seg)]
                    for d in range(3):
                        faces=[]
                        for k in range(seg):
                            m,n=k+d*seg,(k+1)%seg+d*seg
                            faces.extend([(m,n,n+seg),(m,n+seg,m+seg)])
                        greenery[min(4,shade+int(d==2))].insert(row[d*seg:(d+2)*seg],[tuple(q-seg*d for q in f) for f in faces])
                    greenery[shade].insert(row[:seg],[tuple(reversed(range(seg)))])
                    greenery[shade+1].insert(row[-seg:],[tuple(range(seg))])
                    for k in range(7):
                        q=2.4*k
                        anchor=centre+.77*scale*(u*cos(q)+v*sin(q))
                        greenery[min(4,shade+rng.randrange(3))].leaf(anchor,scale*.49*(u*cos(q)+v*sin(q)+up*rng.uniform(-.3,1.)),scale*.12*(-u*sin(q)+v*cos(q)),.5)
        stems.show(g,name+' / stems',trunk,True)
        for b,m in zip(greenery,leaves):b.show(g,name+' / crown',m)
    def bed(name,x,y,L,D,n,rad,high):
        B('Raised planter',(x,y,level+.19),(L,D,.38),wall,.069)
        B('Planting bed',(x,y,level+.386),(L-.292,D-.292,.045),turf,.018)
        line=[((x+(L-1.9)*((j+.5)/n-.5),y+rng.uniform(-.28,.28)) if L>D else
               (x+rng.uniform(-.28,.28),y+(D-1.9)*((j+.5)/n-.5))) for j in range(n)]
        grove(name,line,rad,high)
    bed('West / garden',-44.37,1.47,3.03,31.,6,2.16,6.12)
    bed('Forecourt',-30.37,-19.17,26.3,3.3,5,2.34,6.9)
    bed('Canopy walk',-40.,84.91,4.08,42.,8,2.38,6.95)
    bed('Administration',12.4,65.04,10.69,2.69,3,2.12,5.18)
    bed('North pool / west bank',18.,64.57,2.99,4.34,1,2.15,5.07)
    bed('North pool / east bank',71.86,63.21,3.04,5.06,2,1.92,5.23)
    bed('Landscape court',31.22,43.68,8.35,1.7,2,1.35,4.58)
    bed('Lower basin',40.55,-20.65,21.,3.09,5,2.13,6.33)
    bed('Orbital walk',89.72,3.3,4.6,51.,10,2.06,5.86)
    bed('Service screen',89.72,80.81,5.14,36.,7,2.27,6.33)
    bed('North coppice',18.2,101.45,29.22,6.62,6,2.68,7.42)
    bed('Glass house',81.13,9.26,2.13,37.,7,1.69,5.12)
