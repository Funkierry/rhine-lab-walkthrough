"""Wall reliefs and fittings for the gallery bays. All lengths in metres.

Work is local to an arcade, including when the enclosing node has rotated
the arcade. U reads left to right when facing the wall, V is height and
D is the distance proud of the 1.910 m lining. Group small details by finish.
"""
from math import cos, sin, tau, pi, hypot
from random import Random


class _Fittings:
    def __init__(self, g, s, y, z=0):
        self.g, self.s, self.y, self.z = g, s, y, z
        self.parts = {}

    def xyz(self, u, v, d):
        return (self.s*(1.910-d), self.y-self.s*u, self.z+v)

    def put(self, m, vertices, faces):
        verts, polygons = self.parts.setdefault(m, ([], []))
        n = len(verts)
        verts.extend(self.xyz(*v) for v in vertices)
        polygons.extend(tuple(n+i for i in f) for f in faces)

    def box(self, m, u, v, d, width, height, thickness=.006):
        # d describes the finished face, not the centre of the metal.
        a, b = width*.5, height*.5
        self.put(m, [(u+x, v+y, z) for z in (d-thickness,d)
                     for x,y in ((-a,-b),(a,-b),(a,b),(-a,b))],
                 [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])

    def boss(self, m, u, v, d, r, n=12):
        # Turned, bevelled rim. The head sits on a short cylindrical shank.
        t = min(.005, r*.22)
        ring = [(cos(tau*i/n),sin(tau*i/n)) for i in range(n)]
        pts = [(u+a*x,v+a*y,z) for z,a in [(d-.008,r),(d-t,r),(d,r-t)] for x,y in ring]
        fs = [(n*j+i,n*j+(i+1)%n,n*(j+1)+(i+1)%n,n*(j+1)+i)
              for i in range(n) for j in (0,1)]
        self.put(m,pts,fs+[tuple(range(2*n,3*n))])

    def trace(self, m, coords, d, w):
        pts=[]
        for i,(u,v) in enumerate(coords):
            x,y=coords[max(i-1,0)]
            X,Y=coords[min(i+1,len(coords)-1)]
            dx,dy=X-x,Y-y
            k=.5*w/max(1e-7,hypot(dx,dy))
            pts.extend(((u+k*dy,v-k*dx,d),(u-k*dy,v+k*dx,d)))
        self.put(m,pts,[(j,j+2,j+3,j+1) for j in range(0,len(pts)-2,2)])

    def orbit(self, m, u,v, r,h,d, w=.009, angle=0., start=0., end=tau, n=62):
        cs,sn=cos(angle),sin(angle)
        pts=[(u+r*cs*cos(t)-h*sn*sin(t),v+r*sn*cos(t)+h*cs*sin(t))
             for j in range(n+1) for t in [start+(end-start)*j/n]]
        self.trace(m,pts,d,w)

    def flush(self, title):
        for m,(vs,fs) in self.parts.items():
            self.g.mesh(title+' / '+m.split()[-1],vs,fs,m)


def _orrery(a,p,h,rng):
    """An off-centre brass orrery. Thin circles are enamelled on the back."""
    u=rng.choice((-1,1))*.122*h
    a.boss(p.ink,u,.016,.041,.413,76)
    a.orbit(p.brass,u,.016,.434,.434,.045,.014,n=84)
    for i in range(36):
        t=i*tau/36
        a.trace(p.pale if i%3==0 else p.brass,
                [(u+q*cos(t),.016+q*sin(t)) for q in (.446,.493 if i%3==0 else .466)],.046,.008)
    k=rng.uniform(-.085,.085)
    a.boss(p.brass,u,.016,.049,.271,64)
    a.boss(p.opal,u,.016,.054,.248,64)
    for m,alpha,depth in [(p.shoe,-.36,.058),(p.pale,.27,.060),(p.sage,.08,.062)]:
        r=.738*h
        a.orbit(m,u,.016,r,.166,depth,.012,alpha+k,n=80)
    for j,t in enumerate((.32,2.75,4.72)):
        beta=k+(-.36,.27,.08)[j]
        x=u+.738*h*cos(t)*cos(beta)-.166*sin(t)*sin(beta)
        y=.016+.738*h*cos(t)*sin(beta)+.166*sin(t)*cos(beta)
        a.boss(p.dark,x,y,.068,.069,28)
        a.boss((p.brass,p.sage,p.ink)[j],x,y,.073,.059,28)
        a.boss(p.pale,x-.018,y+.018,.079,.012)
    # Sparse constellation chains occupy the two quiet ends.
    for side in (-1,1):
        pts=[(h*side*(.56+j*.086),side*(.277+rng.uniform(-.108,.121))) for j in range(5)]
        a.trace(p.sage,pts,.043,.006)
        for j,(x,y) in enumerate(pts):
            a.boss(p.pale if j!=2 else p.opal,x,y,.051,.010 if j%2 else .016)


def _herbarium(a,p,h,rng):
    """Folded porcelain fronds mounted in front of a sun disc."""
    sign=rng.choice((-1,1))
    u=.411*h*sign
    a.boss(p.shoe,u,.108,.041,.312,56)
    a.boss(p.brass,u,.108,.046,.296,56)
    a.orbit(p.haze,u,.108,.358,.358,.047,.008)
    for i in (-1,1):
        # Tip and rachis are curved. Both halves of each folded leaf have
        # distinct planes so that the light changes as one walks past.
        pts=[]
        for j in range(31):
            t=j/30
            pts.append((sign*h*(-.235+i*.964*t-.072*i*sin(pi*t)),
                        -.417+t*(.78 if i>0 else .728)+.077*sin(1.42*pi*t)))
        if i<0:
            pts=[(u+.302*sign*h*(j/30),v) for j,(u,v) in enumerate(pts)]
        a.trace(p.brass,pts,.055,.018)
        for j in range(3,29,3):
            x,z=pts[j]
            dx,dz=pts[j+1][0]-pts[j-1][0],pts[j+1][1]-pts[j-1][1]
            ln=hypot(dx,dz)
            for side in (-1,1):
                angle=side*(.83-.22*j/28)
                l=(.155+.099*sin(pi*j/28))*(1 if i==1 else .754)
                du=(dx*cos(angle)-dz*sin(angle))*l/ln
                dv=(dz*cos(angle)+dx*sin(angle))*l/ln
                # Keep the outer silhouette within the slip.
                if abs(x+du)>.945*h or abs(z+dv)>.486:continue
                b=rng.uniform(.126,.218)
                pts2=[(x,z,.056),(x+du*.44+dv*b,z+dv*.44-du*b,.060),
                      (x+du*.51,z+dv*.51,.077),(x+du*.44-dv*b,z+dv*.44+du*b,.059),
                      (x+du,z+dv,.064)]
                mat=(p.pale,p.sage,p.sprig,p.stone,p.haze)[(j//3+side+i)%5]
                a.put(mat,pts2,[(0,1,2),(2,1,4),(0,2,3),(2,4,3)])
                if j%2==0:
                    a.trace(p.brass,[(x,z),(x+du*.77,z+dv*.77)],.078,.005)
    a.boss(p.brass,-.235*sign*h,-.419,.067,.037,18)


def _range(a,p,h,rng):
    """Overlapping cast topographic strata and a sun above the mist."""
    sun=rng.uniform(-.65,.65)*h
    a.boss(p.brass,sun,.205,.042,.195,48)
    a.boss(p.opal,sun,.205,.048,.174,48)
    a.orbit(p.brass,sun,.205,.235,.235,.043,.007,n=52)
    phase=rng.random()*tau
    for j,m in enumerate((p.haze,p.sage,p.ink,p.shoe,p.steel)):
        d=.051+.006*j
        pts=[]
        for i in range(49):
            t=i/48
            z=.11-j*.103+.090*sin(t*7.3+phase-j*.9)+.059*sin(t*13.8+phase*.4+j*.7)+.028*cos(t*29.+j)
            pts.append((h*(2*t-1),z))
        strip=[(u,z,d) for u,v in pts for z in (-.512,v)]
        a.put(m,strip,[(k,k+2,k+3,k+1) for k in range(0,len(strip)-2,2)])
        a.trace(p.brass if j%2==0 else p.stone,pts,d+.002,.012)
    for j in range(5):
        x=(.28+.115*j)*(-1 if sun>0 else 1)*h
        z=.37+.034*sin(j*1.6)
        a.trace(p.brass,[(x-.034,z+.015),(x,z-.012),(x+.043,z+.023)],.048,.009)


def relief(g,p,s,y,w,bay,code):
    """Replace the repeated wave panel with a shadowbox and an individual study."""
    a=_Fittings(g,s,y,1.694)
    seed=37*int(code[1:3])+7*bay+(3 if code[0]=='J' else 0)
    rng=Random(seed)
    index=(int(code[1:3])+bay//3+(1 if s<0 else 0))%3
    tone=(p.steel,p.ink,p.dark)[index]
    g.box('Study / reveal',a.xyz(0,0,.009),( .028,w,1.258),p.dark,.006)
    g.box('Study / slip',a.xyz(0,0,.023),(.023,w-.049,1.212),tone,.006)
    for i in (-1,1):
        a.box(p.brass,0,i*.603,.089,w-.025,.029,.069)
        a.box(p.brass,i*(w*.5-.027),0,.089,.029,1.176,.069)
        a.box(p.stone,0,i*.566,.041,w-.128,.008,.009)
        a.box(p.stone,i*(w*.5-.067),0,.041,.008,1.124,.009)
    # A single optically thin pane avoids doubled reflections at glancing incidence.
    x=w*.5-.042
    a.put(p.ice,[(-x,-.587,.086),(x,-.587,.086),(x,.587,.086),(-x,.587,.086)],[(0,1,2,3)])
    for i in (-1,1):
        for j in (-1,1):
            a.boss(p.nickel,i*(x-.035),j*.53,.092,.018)
    (_orrery,_herbarium,_range)[index](a,p,w*.5-.123,rng)
    g.box('Study / picture rail',a.xyz(0,.657,.087),(.181,w-.058,.047),p.trim,.007)
    g.box('Study / grazing light',a.xyz(0,.627,.145),(.040,w-.127,.014),p.filament,.002)
    a.flush(('Study / orrery','Study / herbarium','Study / strata')[index])

def _chair(a,p,width):
    # Narrow upholstery welt, metal end caps and a reveal below the pad.
    a.box(p.dark,0,.350,.527,width-.037,.023,.009)
    a.box(p.brass,0,.361,.530,width-.041,.006)
    for j in (-1,1):
        a.box(p.stone,j*.25*width,.423,.518,.5*width-.085,.007,.006)
        a.box(p.shoe,j*.38*width,.187,.044+.2,.314,.124,.026)
        a.box(p.brass,j*.38*width,.136,.264,.218,.016,.044)
        a.box(p.brass,j*(width*.5-.034),.662,.103,.024,.242,.027)
        for z in (.588,.732):
            a.boss(p.nickel,j*(width*.5-.034),z,.107,.009,10)
    # Seat returns align to the top and lower tilt of the backrest.
    a.box(p.brass,0,.769,.077,width-.106,.008,.012)
    a.box(p.dark,0,.568,.094,width-.105,.017,.014)


def _library(a,p,width):
    # The shelf is already full on alternating ends. Put the instruments on
    # its open side. A top fillet is set proud of each shelf.
    for j in range(4):
        z=.790+.433*j
        a.box(p.shoe,0,z,.234,width-.067,.020,.009)
        a.box(p.brass,0,z+.005,.238,width-.079,.004)
        if j==3:break
        side=(1 if j%2==0 else -1)*(-a.s)
        n=max(4,round(.45*width/.073))
        pitch=.45*width/n
        for k in range(n):
            u=side*.19*width+(k+.5-n*.5)*pitch
            a.box(p.brass if k%3 else p.stone,u,z+.075,.216,pitch*.773,.011)
            if k%2:
                a.box(p.haze,u,z+.161,.216,pitch*.595,.045)
        # Adjustable bronze book stop.
        a.box(p.brass,-side*.046*width,z+.131,.220,.018,.226,.183)
        u=-side*.249*width
        a.box(p.dark,u,z+.039,.215,.32,.042,.180)
        a.box(p.brass,u,z+.060,.221,.287,.009,.192)
        if j==1:
            # A relief against an ebonised base with a front and a rear hoop.
            a.box(p.shoe,u,z+.123,.159,.035,.117,.05)
            a.g.tube('Library / teaching globe armature',
                     [a.xyz(u+.129*cos(t),z+.208+.129*sin(t),.143+.047*cos(t))
                      for i in range(33) for t in [tau*i/32]],.008,p.brass,8)
            a.g.oval('Library / jasper globe',a.xyz(u,z+.208,.143),(.088,.088,.088),p.sage,16)
        else:
            # Quartz and amber shards. The facet planes are actual geometry.
            for i,(dx,h,r) in enumerate(((-.056,.131,.047),(.009,.225,.056),(.062,.092,.044))):
                v=[(u+dx+r*cos(t)+.10*b*h,z+.064+b*h*.79,
                    .119+r*sin(t)+.018*b) for b in (0,1)
                    for k in range(6) for t in [-tau*k/6+i]]
                v.append((u+dx+.18*h,z+.064+h,.14))
                a.put((p.sage,p.pale if not j else p.brass,p.stone)[i],v,
                      [(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)]+
                      [(6+k,6+(k+1)%6,12) for k in range(6)])


def _cabinet(a,p,w):
    n=max(1,round(w/.79))
    pitch=(w-.132)/n
    for j in range(n):
        u=-a.s*(j+.5-n*.5)*pitch
        # Service access rails, status glass and miniature dials. Status is
        # deliberately shape-coded; there is no unreadable printed text.
        a.box(p.steel,u,1.980,.115,pitch-.172,.314,.011)
        a.box(p.dark,u,1.990,.119,pitch-.201,.237,.007)
        d=u+a.s*(pitch*.5-.188)
        a.boss(p.nickel,d,1.992,.127,.076,22)
        a.boss(p.ink,d,1.992,.130,.063,22)
        a.orbit(p.jade,d,1.992,.045,.045,.133,.007,start=-.39,end=2.14+j*.33,n=16)
        a.boss(p.sage,d,1.992,.135,.014,10)
        a.trace(p.haze,[(d,1.992),(d+.027,2.022)],.138,.006)
        for k in range(3):
            length=(pitch-.423)*(.86 if k!=1 else .62)
            a.box((p.sage,p.jade,p.stone)[k],d-a.s*(.110+.5*length),1.947+.044*k,.123,length,.012)
        # Quarter turn fasteners are cut through by the dark slot.
        for side in (-1,1):
            x=u+side*(pitch*.5-.078)
            for z in (1.157,2.233):
                a.boss(p.steel,x,z,.115,.014,10)
                a.box(p.pale,x,z,.117,.016,.004)
        for z in (1.39,1.682):
            a.box(p.nickel,u-a.s*(pitch*.5-.042),z,.117,.046,.074,.023)
            a.box(p.steel,u-a.s*(pitch*.5-.042),z,.121,.010,.062)
        a.box(p.nickel,u,.698,.105,pitch-.069,.021,.031)
        # Air scoop below the main enclosure.
        a.box(p.dark,u,.305,.028,pitch-.071,.135,.028)
        for z in (.265,.303,.341):
            a.box(p.rib,u,z,.043,pitch-.097,.016,.022)


def decorate(g,p,s,y,step,feature,bay,code):
    """Detail the existing bay without changing its aperture or walking line."""
    a=_Fittings(g,s,y)
    width=step-.008
    edge=.173 if code.startswith('J') else .076
    span=width-2*edge
    # The head profiles return into the posts. Stay behind the light cove.
    if feature!='screen':
        a.box(p.dark,0,2.977,.019,span,.051,.020)
        a.box(p.trim,0,2.965,.035,span,.017,.026)
        a.box(p.trim,0,3.014,.037,span,.028,.039)
    # A proper ledge gives the continuous change of material a shadow return.
    if feature not in ('screen','shelves'):
        a.box(p.dark,0,.958,.016,span,.024,.017)
        a.box(p.trim,0,.984,.029,span,.022,.030)
        a.box(p.stone if p.style!=2 else p.nickel,0,.981,.032,span,.005)
    if feature in ('blank','art'):
        n=max(2,round(span/.98))
        gap=span/n
        for j in range(n):
            u=(j+.5-n*.5)*gap
            # Recesses are bounded by an extruded lip. One low return grille
            # per bank leaves most of the wainscot as a quiet area.
            if (j+bay)%n==0:
                a.box(p.trim,u,.466,.010,gap-.098,.318,.012)
                a.box(p.dark,u,.469,.015,gap-.136,.267,.009)
                for k in range(7):
                    a.box(p.case,u,.364+k*.035,.028,gap-.168,.019,.016)
                for i in (-1,1):
                    a.box(p.trim,u+i*(gap-.146)*.315,.467,.032,.011,.24,.014)
            else:
                for sign in (-1,1):
                    a.box(p.trim,u+sign*(gap*.5-.026),.531,.009,.009,.692,.011)
                    a.box(p.trim,u,.531+sign*.345,.009,gap-.063,.009,.011)
    if feature in ('blank','seat'):
        for sign in (-1,1):
            u=sign*.364*width
            # Cast backplate and return lugs, fluted prism, collar and brass cap.
            a.box(p.dark,u,1.966,.026,.190,.995,.027)
            a.box(p.trim,u,1.966,.034,.167,.943,.024)
            for sign_z in (-1,1):
                a.box(p.trim,u,1.966+sign_z*.416,.161,.054,.052,.148)
                a.box(p.shoe,u,1.966+sign_z*.447,.179,.096,.019,.026)
                a.boss(p.brass,u,1.966+sign_z*.477,.030,.013,10)
            for j in (-1,1):
                a.box(p.trim,u+j*.044,1.966,.147,.009,.767,.012)
            for z in (1.613,2.319):
                g.cyl('Sconce / diffuser cap',a.xyz(u,z,.120),.052,.011,p.brass,16)
        if feature=='seat':_chair(a,p,min(width*.84,2.86))
    elif feature=='service':
        _cabinet(a,p,width*.83)
    elif feature=='shelves':
        _library(a,p,min(width*.86,3.02))
    elif feature=='screen':
        # Small metal shoes close the ends of the timber slats.
        for z in (.232,3.103):
            a.box(p.dark,0,z,.112,span-.055,.063,.090)
            a.box(p.brass,0,z,.121,span-.075,.011,.014)
    a.flush('Joinery / '+feature)
