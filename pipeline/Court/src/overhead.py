"""Secondary ceiling profiles, window joinery and planted light courts.
Geometry is grouped by finish within each bay so visibility and edits stay local.
"""
from math import cos, sin, pi, tau
from random import Random
from forms import mat

class _Bay:
    def __init__(self, g, title):
        self.g=g
        self.title=title
        self.groups={}

    def add(self, material, points, faces):
        verts,polys=self.groups.setdefault(material,([],[]))
        n=len(verts)
        verts.extend(points)
        polys.extend(tuple(k+n for k in face) for face in faces)

    def box(self,m,x,y,z,w,d,h):
        a,b,c=w*.5,d*.5,h*.5
        self.add(m,[(x+i*a,y+j*b,z+k*c) for k in (-1,1)
                    for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],
                 [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def lathe(self,m,x,y,a,z,b,h,n=24):
        # The profile is traced down the outside and back up the inner edge.
        pts=[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),v)
             for r,v in [(a,z),(b,h)] for i in range(n)]
        self.add(m,pts,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])

    def arc(self,m,s,q,r,t,d,steps=14):
        # Quarter-circular strut at the transom, section normal to its curve.
        pts=[]
        for i in range(steps+1):
            ang=i*pi/(2*steps)
            for dr,dy in [(-t,-d),(t,-d),(t,d),(-t,d)]:
                pts.append((s*(1.258+(r+dr)*cos(ang)),q+dy,2.56+(r+dr)*sin(ang)))
        faces=[(3,2,1,0)]
        for j in range(steps):
            for u in range(4):
                a=4*j+u;b=4*j+(u+1)%4
                faces.append((a,b,b+4,a+4))
        faces.append(tuple(4*steps+i for i in range(4)))
        self.add(m,pts,faces if s==1 else [f[::-1] for f in faces])

    def finish(self):
        for m,(v,f) in self.groups.items():
            self.g.mesh(self.title+' / '+m.split(' ')[-1],v,f,m)


def _lens(b,p,x,y,z):
    # Rolled outer lip, flared graphite baffle, inset clear reflector and opal.
    for m,a,h,r,k in [(p.trim,.081,.001,.081,-.011),(p.trim,.081,-.011,.074,-.017),
                      (p.dark,.074,-.017,.062,-.017),(p.dark,.062,-.017,.042,-.002),
                      (p.nickel,.042,-.002,.033,-.001)]:
        b.lathe(m,x,y,a,z+h,r,z+k,20)
    n=20
    b.add(p.glow,[(x+.033*cos(i*tau/n),y+.033*sin(i*tau/n),z-.001)
                  for i in range(n)],[tuple(reversed(range(n)))])


def _head(b,p,y,w):
    B=b.box
    for s in (-1,1):
        _lens(b,p,s*1.567,y,3.129)
        # The dark recessed ventilation slot runs alongside the opal diffuser.
        B(p.dark,s*1.480,y,3.122,.047,w-.134,.016)
        B(p.trim,s*1.507,y,3.113,.011,w-.130,.026)
        B(p.trim,s*1.703,y,3.113,.014,w-.134,.035)
        B(p.trim,s*1.804,y,3.113,.015,w-.134,.035)
        for e in (-1,1):
            v=y+e*(w*.25+.048)
            B(p.dark,s*1.601,v,3.124,.134,w*.40,.012)
            for i in range(3):
                B(p.head,s*(1.557+.044*i),v,3.108,.017,w*.40,.022)
        if p.style==2:
            B(p.dark,s*.569,y,3.102,.305,.060,.027)
            for i in range(3):
                # The pipe support is in the middle of the bay.
                x=s*(.921+i*.223)
                B(p.steel,x,y,3.174,.036,.052,.287)
                B(p.rib,x,y,2.987,.096,.074,.023)
        if p.style==1:
            for i in range(4):
                B(p.wood,s*(.648+i*.118),y,3.158,.084,w-.119,.054)
            B(p.brass,s*1.236,y,3.040,.03,w-.133,.012)
        if p.style==0:
            for i in range(3):
                B(p.trim,s*1.345,y+(i-1)*w*.281,3.106,.056,.089,.162)
            B(p.stone,s*1.345,y,3.035,.052,w-.092,.031)
        if p.style==3:
            B(p.ink,s*1.391,y,3.140,.042,w-.072,.103)
            B(p.sage,s*.918,y,3.109,.055,w-.108,.024)
            # A flanged joint beneath the two meeting greenhouse bars.
            B(p.trim,s*.918,y,3.090,.111,.088,.017)
            B(p.nickel,s*.918,y,3.077,.041,.038,.012)
    if p.style==1:
        for r,h,m in [(.414,3.016,p.brass),(.414,2.958,p.brass),(.506,3.175,p.shoe)]:
            b.lathe(m,0,y,r,h+.009,r,h-.011,48)
            b.lathe(m,0,y,r,h-.011,r-.022,h-.011,48)
        b.lathe(p.brass,0,y,.335,2.893,.326,2.893,48)
    if p.style==2:
        # Split broad central intakes into shorter ducts rather than a black plank.
        for s in (-1,1):
            for off in (.148,.289):
                B(p.rib,0,y+s*off*w,3.115,.649,.036,.023)
            B(p.steel,s*.388,y,3.129,.028,w-.116,.052)
            B(p.nickel,s*.730,y,3.131,.023,w-.125,.043)


def _junction(b,p,q,tip):
    B=b.box
    B(p.dark,0,q,3.11,3.629,.068,.019)
    B(p.trim,0,q,3.097,3.62,.036,.011)
    for s in (-1,1):
        if p.style in (0,3):
            b.arc(p.trim,s,q,.528,.018,.031)
            b.arc(p.head,s,q,.511,.011,.019)
            B(p.head,1.276*s,q,3.08,.107,.085,.031)
            x=1.851 if tip else 1.81
            B(p.trim,s*(x+1.757)*.5,q,2.574,x-1.754,.086,.086)
            B(p.head,s*1.752,q,2.574,.011,.058,.050)
        elif p.style==1:
            B(p.wood,s*1.664,q,3.071,.308,.087,.045)
            B(p.shoe,s*1.737,q,3.021,.198,.085,.055)
        else:
            B(p.steel,s*1.147,q,3.024,.674,.115,.063)
            B(p.nickel,s*1.147,q,2.983,.671,.075,.024)
            B(p.rib,s*1.509,q,3.056,.084,.097,.126)


def _facade(b,p,s,y,w,first,last):
    B=b.box
    # Stop & weather seals align with the 14 mm low-iron glass already fitted.
    for e in (-1,1):
        u=y+e*(.5*w-.058)
        B(p.dark,s*1.940,u,1.652,.027,.036,2.789)
        B(p.trim,s*1.908,u,1.654,.039,.034,2.793)
    # A second slim vertical post splits the broad rectangular glazing into lights.
    k=.235 if p.style==1 else 0.
    u=y+k*w
    if p.style!=2:
        B(p.dark,s*1.946,u,1.668,.019,.042,2.83)
        B(p.trim,s*1.922,u,1.668,.038,.027,2.825)
        B(p.nickel,s*1.899,u,1.668,.010,.013,2.810)
    for z,m,th,depth in [(.28,p.dark,.035,.044),(.308,p.trim,.022,.067),
                          (2.593,p.dark,.057,.045),(2.592,p.trim,.026,.074),
                          (3.054,p.dark,.059,.046),(3.023,p.trim,.026,.062)]:
        B(m,s*(1.9565-depth*.5),y,z,depth,w-.093,th)
    if p.style!=2:
        # Folded screens in the fanlight. All blades stay inside the recess.
        for j in range(3):
            z=2.681+j*.128
            B(p.pale,s*2.021,y,z,.096,w-.141,.031)
            B(p.stone,s*1.982,y,z-.019,.017,w-.141,.009)
    B(p.dark,s*1.819,y,.989,.050,w-.107,.024)
    B(p.nickel if p.style==2 else p.wood,s*1.813,y,1.066,.067,w-.036,.024)
    B(p.trim,s*1.817,y,.154,.054,w-.110,.063)
    B(p.dark,s*1.820,y,.106,.047,w-.11,.021)
    B(p.filament,s*1.82,y,.089,.021,w-.16,.014)
    B(p.dark,s*1.807,y,.05,.024,w-.118,.064)
    # Keep a small gap over the handrail stays.
    for e in (-1,1):
        u=y+e*(w*.5-.172)
        B(p.trim,s*1.875,u,1.016,.081,.037,.038)
        B(p.trim,s*1.928,u,1.00,.028,.052,.101)
        B(p.dark,s*1.943,u,1.004,.019,.057,.119)
        if (first and e<0) or (last and e>0):
            B(p.trim,s*1.837,y+e*(w*.5-.015),1.033,.078,.031,.099)


def _screen(g,p,s,L,code):
    # A folded reflector behind the garden, contrasting with the clear upper sky.
    # The source lightwell back is at 3.310. Foliage is clamped to 3.289.
    b=_Bay(g,'Day court / fins')
    B=b.box
    if p.style==2:
        # Maintenance pipe clips and two horizontal return galleries in the chase.
        n=max(2,round(L/.86))
        for j in range(n):
            v=.21+(j+.5)*(L-.42)/n
            for z in (.408,.785,2.225):
                B(p.steel,s*2.838,v+.231,z,.472,.05,.038)
                B(p.rib,s*3.182,v+.231,z,.232,.043,.045)
                B(p.nickel,s*3.287,v+.231,z,.037,.121,.125)
            for z in (.986,2.14):
                B(p.ink,s*2.523,v,z,.033,.088,.049)
            B(p.rib,s*2.496,v,.983,.022,.046,.026)
        for z in (.535,2.508):
            B(p.steel,s*3.125,.5*L,z,.115,L-.289,.099)
        b.finish()
        return
    rng=Random(1021+int(code[1:]))
    # Overlapping terraces of ribbed ceramic soften the otherwise white bounce wall.
    face=mat('Court / Lightwell salt glaze','b2c9c3',.52,.026,.45,kind=1)
    side=mat('Court / Lightwell green shadow','91aead',.6,.02,.39,kind=1)
    milk=mat('Court / Lightwell linen','dfdfcb',.54,.016,.43,kind=1)
    shade=mat('Court / Lightwell folded face','a5bbaa',.6,.01,.29,kind=1)
    n=max(3,round((L-.32)/1.25));pitch=(L-.32)/n
    for j in range(n):
        q=.16+(j+.5)*pitch
        h=1.08+(.22 if p.style==3 else 0.)+.32*sin(j*.719)+rng.uniform(-.14,.14)
        # Glazed upstand steps down towards the neighbouring bay.
        B(face,s*3.304,q,.158+h*.5,.008,pitch-.011,h)
        B(milk,s*3.302,q,.167+h,.012,pitch-.011,.018)
        u=q-.5*pitch+.072
        B(side,s*3.296,u,.16+h*.5,.007,.039,h-.009)
        B(shade,s*3.297,q,.222+h*.35,.005,pitch-.014,.036)
        # Fluted translucent glass lining sits behind the rear sloped ribs.
        for i in range(3):
            v=q+pitch*(i-1)/3
            B(milk,s*3.302,v,1.69+.5*h,.009,.040,2.992-h)
            B(face,s*3.294,v+.018,1.69+.5*h,.005,.011,2.992-h)
    for j in range(2):
        B(milk,s*3.297,L*.5,2.539+j*.109,.011,L-.319,.025)
    # The faceted sill gives a foreground layer in front of the long central grove.
    for x,z,w,h,m in [(2.110,.53,.158,.025,p.stone),(2.038,.382,.016,.058,p.trim),
                      (2.035,.333,.011,.023,p.dark),(2.121,.552,.104,.019,p.joint)]:
        B(m,x*s,.5*L,z,w,L-.363,h)
    b.finish()
    # Low, individually curled rosettes fill the end gaps where the canopy thins.
    # Heads and stems remain behind the glass and in front of the main root line.
    n=max(4,round((L-.68)/.464))
    seg=(L-.68)/n
    for j in range(n):
        if j%6==0:b=_Bay(g,'Day court / understory')
        q=.34+seg*(j+.5+rng.uniform(-.20,.2));x=rng.uniform(2.36,2.43)
        crown=rng.uniform(.28,.64)*(.91 if abs(q-.5*L)<L*.27 else 1.45)
        for k in range(11):
            a=k*2.39996+j;h=crown*rng.uniform(.60,1.03)
            dx=.15*cos(a);dy=.20*sin(a)
            reach=rng.uniform(.061,.114)
            v=[]
            for f in (0.,.37,.76,.98):
                t=f**1.55
                r=reach*(.12+.87*sin(pi*f)**.6)
                z=.424+h*(f+.14*sin(pi*f))
                u=x+dx*t
                for across in (-1,0,1):
                    v.append((s*(u+r*across*sin(a)),q+dy*t-r*across*cos(a),z+(.32*r if across==0 else 0)))
            faces=[(m,m+3,m+4,m+1) for m in (0,1,3,4,6,7)]
            b.add(rng.choice((p.shade,p.olive,p.sage,p.sprig)),v,faces)
        if j%6==5 or j==n-1:b.finish()


def span_detail(g,p,L,open_side,step,code):
    count=round((L-.5)/step)
    assert count>0 and abs(step*count+.5-L)<1e-4, (step,L,code)
    for j in range(count):
        y=.25+(j+.5)*step
        b=_Bay(g,'Header %02d'%(j+1))
        _head(b,p,y,step)
        _junction(b,p,.25+j*step,j==0)
        if j==count-1:_junction(b,p,L-.25,True)
        if open_side:
            _facade(b,p,open_side,y,step,j==0,j==count-1)
        b.finish()
    if open_side:_screen(g,p,open_side,L,code)


def node_detail(g,p,sides,code):
    b=_Bay(g,'Rotunda / return')
    B=b.box
    # The rim of the oculus returns to a concealed circular air slot.
    for m,r0,h,r1,z in [(p.dark,1.531,3.307,1.444,3.307),
                        (p.head,1.483,3.305,1.478,3.257),
                        (p.head,1.478,3.257,1.448,3.257),
                        (p.trim,1.371,3.196,1.364,3.149),
                        (p.trim,1.364,3.149,1.345,3.149)]:
        b.lathe(m,0,0,r0,h,r1,z,76)
    if p.style in (1,2):
        for m,r0,z,r1,h in [(p.trim,.932,3.026,.938,3.005),
                             (p.trim,.938,3.005,.892,3.005),
                             (p.dark,.871,3.008,.816,3.008),
                             (p.trim,.548,3.008,.53,2.992),
                             (p.trim,.53,2.992,.516,2.992)]:
            b.lathe(m,0,0,r0,z,r1,h,72)
        # Stepped bronze or nickel feathers, with dark radial gaps.
        for i in range(36):
            a=i*tau/36
            b.add(p.shoe if p.style==1 else p.steel,
                  [(r*cos(a+t),r*sin(a+t),z) for r,t,z in
                   [(.89,.014,3.007),(.89,.126,2.994),(.793,.124,2.994),(.793,.012,3.007)]],
                  [(3,2,1,0)])
    else:
        b.lathe(p.trim,0,0,.748,3.129,.748,3.061,72)
        b.lathe(p.trim,0,0,.748,3.061,.733,3.047,72)
        b.lathe(p.head,0,0,.733,3.047,.709,3.047,72)
        b.lathe(p.trim,0,0,.324,3.055,.304,3.055,52)
    # Isolated round pinspots on four soffits pick up the gallery bay spacing.
    for x in (-1.237,1.237):
        for y in (-1.237,1.237):
            B(p.dark,x,y,3.29,.42,.42,.043)
            B(p.head,x,y,3.195,.391,.391,.152)
            _lens(b,p,x,y,3.119)
    # On the open edges alone, continue both lines of the transoms towards the shaft.
    for side in sorted(sides):
        x,y={'N':(0,1),'E':(1,0),'S':(0,-1),'W':(-1,0)}[side]
        def profile(m,t,long,short,z,h,v=0):
            B(m,x*t+y*v,y*t+x*v,z,short if x else long,long if x else short,h)
        profile(p.head,1.752,3.033,.411,3.218,.186)
        profile(p.dark,1.747,2.794,.094,3.122,.021)
        for i in (-1,0,1):profile(p.trim,1.747+i*.034,2.764,.015,3.106,.016)
        profile(p.filament,1.901,2.707,.029,3.114,.024)
    b.finish()
