"""Local Y+ passage modules for the continuous tour, in metres.
An opening is carried on two nested, mechanically linked tracks on each side.
All four panels can park inside the 3.8 m frame, without entering adjacent rooms.
Call with a Geometry instance after selecting a collection. The caller owns all transforms.
"""
from math import cos,sin,pi,tau,ceil
from types import SimpleNamespace
from forms import mat

def _finish(style):
    def m(name,*args,**kw):
        return mat("Tour | "+name,*args,**kw)
    pale=m('Ivory ceramic','d4cfc0',.32,.05,.048,kind=1)
    linen=m('Warm limestone','bfb7a4',.56,0,.038,kind=3)
    nickel=m('Satin nickel','aaa99e',.29,.51,.055,kind=4)
    bronze=m('Brushed bronze','bf945a',.32,.58,.075,kind=4)
    rib=m('Casting','5f625b',.37,.35,.050,kind=4)
    steel=m('Blued steel','485356',.29,.43,.045,kind=4)
    graphite=m('Graphite gasket','222823',.39,.19,.05)
    smoke=m('Obsidian enamel','253831',.14,.32,.063)
    timber=m('Library oak','896446',.42,.04,.106,kind=2)
    oak=m('Fluted walnut','624837',.37,.035,.094,kind=2)
    grey=m('Pearl enamel','b8c1bd',.35,.17,.05,kind=1)
    sand=m('Sandstone floor','b0ab99',.22,.18,.078,kind=1)
    green=m('Mineral floor','777c74',.21,.21,.109,kind=1)
    slate=m('Cork composite','454844',.37,.08,.065,kind=1)
    terra=m('Fumed terrazzo','595849',.22,.22,.114,kind=1)
    glow=(m('Opal','fff9df',.35,.0,2.12),m('Milk','edfaf9',.36,.0,1.93),
          m('Gauze','fcffe8',.34,.0,1.74),m('Silk','ffeac1',.36,.0,1.85))[style]
    band=(m('Cove','ffe2ab',.36,.11,1.34),m('Air line','d2f1f5',.3,.08,1.62),
          m('Lip light','ffd794',.37,.06,1.91),m('Filament','ffce83',.36,.09,1.76))[style]
    jade=m('Pilot','78e9c5',.24,.08,1.94)
    return SimpleNamespace(pale=pale,stone=linen,nickel=nickel,brass=bronze,rib=rib,steel=steel,
        dark=graphite,smoke=smoke,wood=timber,oak=oak,grey=grey,glow=glow,band=band,jade=jade,
        floor=(sand,green,slate,terra)[style],tile=(pale,grey,pale,timber)[style],
        edge=(bronze,nickel,rib,bronze)[style],case=(linen,steel,rib,oak)[style])

def _arc(g,label,c,a,b,r,width,m,n=23):
    """An annular inlay in a vertical plane, split at both door seams."""
    x,y,z=c
    verts=[(x+rad*cos(t),y,z+rad*sin(t)) for k in range(n+1)
           for t in [a+(b-a)*k/n] for rad in [r,r+width]]
    return g.mesh(label,verts,[(i,i+1,i+3,i+2) for i in range(0,n*2,2)],m)

def _inlay(g,label,r,w,z,cy,m,ry=None,n=64):
    ry=ry or r
    pts=[((r+v)*cos(k*tau/n),cy+(ry+v)*sin(k*tau/n),z) for k in range(n) for v in [0,w]]
    return g.mesh(label,pts,[(2*i,2*i+1,(2*i+3)%(2*n),(2*i+2)%(2*n)) for i in range(n)],m)

def door(g,style=0):
    """Two-sided sliding closure. Each component has 'slide' times a 1.14 m stroke."""
    p=_finish(style);B=g.box;C=g.cyl
    # The lower rail is flush, with two contrasting guide tracks.
    B('Guide plate',(0,0,.004),(2.24,.432,.012),p.edge,.003)
    for side in (-1,1):
        B('Guide channel',(0,.044*side,.0102),(2.23,.023,.001),p.dark)
        B('Rail landing',(0,.148*side,.0101),(2.23,.003,.001),p.dark)
    B('Operator housing',(0,0,2.76),(3.8,.345,.48),p.case,.004)
    for s in (-1,1):
        # Closed pockets on both sides. Leave Y=-.095..+.095 unobstructed up to 1.73 metres.
        B('Pocket return',(s*1.822,0,1.26),(.156,.336,2.52),p.dark)
        for t in (-1,1):
            B('Pocket shell',(s*1.51,t*.131,1.26),(.78,.07,2.52),p.case,.005)
            B('Jamb rebate',(s*1.18,t*.169,1.26),(.118,.033,2.52),p.dark,.004)
            B('Brushed stop',(s*1.154,t*.192,1.26),(.054,.029,2.516),p.edge,.004)
            B('Jamb edge',(s*1.216,t*.187,1.258),(.012,.011,2.48),p.band)
            B('Side facing',(s*1.548,t*.175,1.30),(.549,.042,2.422),p.tile,.005)
            B('Pocket base',(s*1.548,t*.177,.053),(.549,.033,.071),p.edge,.003)
            B('Outer stile',(s*1.858,t*.165,1.26),(.053,.093,2.516),p.edge,.004)
            # The reader stays on the right when viewed from either side. No lettering.
            if s==-t:
                B('Visitor panel housing',(s*1.46,t*.206,1.189),(.173,.038,.382),p.edge,.005)
                B('Visitor panel ceramic',(s*1.46,t*.229,1.19),(.147,.014,.351),p.smoke,.004)
                C('Inductive pad',(s*1.46,t*.238,1.163),.043,.005,p.rib,18,(pi/2,0,0))
                C('Porcelain insert',(s*1.46,t*.241,1.163),.038,.002,p.dark,18,(pi/2,0,0))
                B('Reader lamp',(s*1.46,t*.238,1.304),(.071,.005,.012),p.jade,.001)
            elif style==3:
                for h in range(3):
                    B('Marquetry',(s*(1.485+h*.056),t*.199,1.306),(.008,.007,2.406-.106*abs(1-h)),p.edge)
            # Broad faces and the narrow side panels ride different tracks.
        def tag(obj,rate):
            obj['slide']=s*rate
        for inner in (True,False):
            x=.286 if inner else .850
            y=-.046 if inner else .046
            v=1.0 if inner else .5
            tag(B('Leading carriage' if inner else 'Follower',(s*x,y,1.265),
                  (.572,.058,2.508),p.dark,.004),v)
            for t in (-1,1):
                face=y+t*.032
                tag(B('Rebated door face',(s*x,face,1.277),(.554,.011,2.452),p.tile,.004),v)
                tag(B('Toe guard',(s*x,y+t*.039,.147),(.549,.004,.151),p.edge),v)
                tag(B('Inset fillet',(s*(.039 if inner else .605),y+t*.0395,1.371),
                    (.013,.003,2.254),p.edge),v)
                if inner:
                    # Two concentric arcs meet on the fast stiles, revealing a real break as they retract.
                    a=-pi/2+.031 if s==1 else pi/2+.031
                    for rad,width,hue,off in [(.321,.022,p.edge,0.),(.285,.005,p.band,.06)]:
                        tag(_arc(g,'Split escutcheon',(0,y+t*.0405,1.458),a+off,a+pi-.062-off,rad,width,hue,25),v)
                    tag(B('Centre gasket lip',(s*.014,y+t*.04,1.268),(.017,.004,2.475),p.dark),v)
                else:
                    if style==3:
                        for j in range(4):
                            tag(B('Lift reed',(s*(.94+.043*j),y+t*.039,1.369),
                                  (.017,.005,2.223),p.oak),v)
                    else:
                        tag(B('Door reveal',(s*.977,y+t*.039,1.451),(.149,.005,1.568),p.case),v)
                        tag(B('Sight line',(s*.982,y+t*.043,1.451),(.021,.004,1.505),p.band),v)
    for t in (-1,1):
        B('Lintel reveal',(0,t*.172,2.592),(2.478,.033,.141),p.dark,.003)
        B('Lintel shoe',(0,t*.191,2.559),(2.414,.036,.079),p.edge,.004)
        B('Downwash',(0,t*.214,2.57),(1.84,.016,.016),p.glow,.002)
        B('Motor shroud',(0,t*.174,2.826),(3.649,.04,.303),p.tile,.005)
        B('Infrared unit',(0,t*.209,2.751),(.397,.053,.114),p.dark,.005)
        B('Ceramic lens',(0,t*.237,2.751),(.342,.008,.069),p.smoke,.002)
        B('Presence lamp',(0,t*.243,2.749),(.118,.002,.015),p.jade)

def _cab(g,L,p):
    """Close-up elevator finishes, a real brass handrail, coved ceiling and inset switchgear."""
    B=g.box;C=g.cyl;R=g.rod
    cy=L*.5
    B('Coffer shadow',(0,cy,3.021),(2.87,L-.693,.033),p.dark,.004)
    for r,z,h,m in [(1.195,3.0,.043,p.brass),(1.172,2.986,.022,p.oak),(1.13,2.977,.02,p.glow)]:
        C('Drum skylight',(0,cy,z),r,h,m,56)
    for r in (.842,.768,.232):
        _inlay(g,'Fluted edge',r,.014,2.963,cy,p.edge)
    C('Ceiling return',(0,cy,2.957),.186,.026,p.smoke,44)
    for j in range(-4,5):
        B('Ceiling fins',(j*.032,cy,2.937),(.014,.326-.067*(abs(j)/4)**2,.018),p.edge)
    for s in (-1,1):
        for j in range(7):
            B('Coffer reed',(s*(1.255+.071*j),cy,2.974),(.046,L-.668,.088),p.wood,.003)
        for x in (1.24,1.361):
            B('Brass floor frame',(s*x,cy,.002),(.017,L-.85,.003),p.brass)
            B('Floor corner',(0,cy+s*(cy-.425),.002),(2.736,.017,.003),p.brass)
        # Three oak fields with fluted edges and vertical light coves.
        size=(L-.53)/3
        for j in range(3):
            y=.265+(j+.5)*size
            B('Cabinet back',(s*1.857,y,1.49),(.034,size-.011,2.801),p.oak,.005)
            B('Oak field',(s*1.817,y,1.49),(.059,size-.15,2.742),p.wood,.005)
            B('Brass head',(s*1.778,y,2.819),(.038,size-.158,.033),p.edge,.004)
            B('Kick plate',(s*1.78,y,.188),(.027,size-.153,.113),p.edge,.003)
            for t in (-1,1):
                B('Light well',(s*1.813,y+t*(.5*size-.045),1.621),(.046,.029,2.422),p.band,.004)
                for k in range(4):
                    B('Walnut reed',(s*1.775,y+t*(.5*size-.104-k*.032),1.521),
                      (.026,.016,2.549),p.edge if k==3 else p.oak,.003)
        for y in (.474,cy,L-.474):
            C('Rail foot',(s*1.763,y,.903),.048,.047,p.brass,16,(0,pi/2,0))
            R('Rail neck',(s*1.75,y,.903),(s*1.666,y,.903),.022,p.dark,10)
        g.tube('Return rail',[(s*1.775,.371,.903),(s*1.697,.371,.903),(s*1.666,.388,.903),
            (s*1.656,.413,.903),(s*1.656,L-.413,.903),(s*1.666,L-.388,.903),
            (s*1.697,L-.371,.903),(s*1.775,L-.371,.903)],.032,p.edge,12)
        y=L-.833 if s==1 else .833
        B('Console',(s*1.759,y,1.491),(.048,.22,.934),p.edge,.005)
        B('Console glass',(s*1.731,y,1.491),(.019,.197,.909),p.smoke,.004)
        for k in range(4):
            z=1.174+k*.143
            C('Tactile ring',(s*1.717,y,z),.041,.028,p.jade if k==2 else p.edge,20,(0,pi/2,0))
            C('Switch cap',(s*1.697,y,z),.032,.015,p.rib,20,(0,pi/2,0))
        for j in range(6):
            B('Speaker slot',(s*1.715,y,1.765+j*.014),(.014,.123,.005),p.rib)
    for r in (.982,1.055):
        _inlay(g,'Brass medallion',r,.018,.002,cy,p.brass)

def hall(g,L,style=0):
    """Full hall, including a rigid opaque outer shell. Same local Y axis as both doors."""
    p=_finish(style);B=g.box;R=g.rod;cy=.5*L
    # The continuous dark shell backs up the reveal gaps without borrowing the original room's finish.
    B('Floor pan',(0,cy,-.056),(3.80,L,.094),p.dark)
    B('Ceiling pan',(0,cy,3.069),(3.8,L,.064),p.oak if style==3 else p.dark)
    for s in (-1,1):
        B('Liner',(s*1.883,cy,1.512),(.034,L,3.075),p.dark)
        B('Cove shoe',(s*1.819,cy,.083),(.117,L-.35,.164),p.case,.003)
        B('Low lamp',(s*1.756,cy,.132),(.009,L-.55,.022),p.band)
        B('Architrave',(s*1.791,cy,2.954),(.213,L-.354,.126),p.case,.004)
        B('Cove emitter',(s*1.682,cy,2.978),(.015,L-.412,.036),p.band)
    if style==3:
        B('Cab floor',(0,cy,-.012),(3.765,L,.024),p.floor)
        _cab(g,L,p)
        return
    bays=max(2,round((L-.42)/(1.86 if style!=2 else 1.465)))
    step=(L-.42)/bays
    for j in range(bays):
        y=.21+(j+.5)*step
        B('Walking bed',(0,y,-.014),(3.738,step-.005,.028),p.floor,.002)
        B('Coffer cast',(0,y,3.026),(3.664,step-.009,.046),p.tile,.003)
        if style==0:
            B('Opal well',(0,y,2.981),(2.38,step-.191,.05),p.case,.004)
            B('Light tile',(0,y,2.951),(2.26,step-.262,.022),p.glow,.003)
        elif style==1:
            B('Exchange panel',(0,y,2.987),(1.13,step-.176,.066),p.steel,.005)
            for r in range(-2,3):
                B('Return slot',(r*.125,y,2.947),(.066,step-.316,.018),p.dark)
        else:
            B('Lid',(0,y,2.958),(1.797,.654,.096),p.case,.005)
            B('Service tile',(0,y,2.902),(1.631,.439,.042),p.glow,.003)
        for s in (-1,1):
            # Three distinct vocabularies — oblique clerestory, instrument chase, pressure frame.
            B('Wall field',(s*1.852,y,1.514),(.047,step-.014,2.857),p.tile,.004)
            if style==0:
                B('Stone dado',(s*1.806,y,.512),(.069,step-.018,.742),p.stone,.005)
                B('Side glow',(s*1.802,y,1.942),(.044,step-.166,1.832),p.glow,.003)
                B('Slanted mullion',(s*1.752,y,1.937),(.093,.108,2.019),p.pale,.004,(-.34,0,0))
                B('Rib cap',(s*1.702,y,1.937),(.009,.017,2.01),p.edge,0,(-.34,0,0))
                B('Sill',(s*1.773,y,.948),(.158,step-.014,.087),p.pale,.004)
                B('Panel lock',(s*1.773,y-.5*step,1.921),(.094,.049,1.851),p.edge,.003)
            elif style==1:
                B('Linear lamp',(s*.895,y,2.968),(.367,step-.125,.095),p.glow,.003)
                B('Recess',(s*1.791,y,1.333),(.082,step-.016,.578),p.steel,.004)
                B('Hatch',(s*1.733,y,1.332),(.063,.582,.494),p.grey,.005)
                for k in range(5):
                    B('Louvre',(s*1.696,y+.062,1.241+k*.044),(.029,.326,.022),p.rib)
                B('Latch',(s*1.692,y-.218,1.337),(.048,.044,.193),p.edge,.005)
                B('Telltale',(s*1.694,y+.058,1.507),(.02,.135,.015),p.jade)
                for z in (.48,2.716):
                    B('Line shoe',(s*1.778,y,z),(.153,.116,.212),p.case,.004)
            else:
                B('Hatch band',(s*1.808,y,1.483),(.083,step-.021,.646),p.case,.003)
                B('Inspection plate',(s*1.752,y,1.483),(.038,step-.175,.505),p.grey,.005)
                B('Caution line',(s*1.721,y,1.303),(.024,step-.24,.038),p.band)
                for z,t in [(.346,1),(2.661,-1)]:
                    B('Cant',(s*1.509,y,z),(.126,step-.011,.866),p.grey,.003,(0,s*t*.785398,0))
                if j:
                    yy=y-step*.5
                    B('Pressure post',(s*1.645,yy,1.50),(.124,.126,1.97),p.edge,.005)
                    for z,t in [(.334,1),(2.656,-1)]:
                        B('Pressure rib',(s*1.415,yy,z),(.117,.127,.658),p.edge,.004,(0,s*t*.785398,0))
                    for z in (.116,2.85):
                        B('Roof rib',(s*1.022,yy,z),(.428,.127,.092),p.edge,.005)
    for s in (-1,1):
        B('Bridge sill',(0,cy+s*(cy-.105),-.013),(3.725,.21,.026),p.floor)
        B('Track inlay',(s*1.039,cy,.001),(.022,L-.42,.002),p.edge)
        B('Line of travel',(s*1.097,cy,.001),(.011,L-.42,.002),p.band)
        if style==1:
            for z in (.435,.523,2.667,2.789):
                R('Supply run',(s*1.687,.224,z),(s*1.687,L-.224,z),.033,p.nickel,10)
        if style==2:
            B('Sole guide',(s*1.3,cy,.04),(.193,L-.417,.078),p.rib,.004)
        B('Head strip',(s*1.404,cy,2.972),(.049,L-.427,.058),p.edge,.002)
