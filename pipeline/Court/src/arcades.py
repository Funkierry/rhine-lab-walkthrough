"""Four-metre galleries, intimate courts and changes of direction. Units in metres.
The caller positions the assembly and selects its destination collection.
Each length has a continuous walking surface. The glass face stands in front
of a modelled shallow light garden or a closed equipment chase.
"""
from math import cos, sin, pi, tau, ceil, atan2
from random import Random
from types import SimpleNamespace
import bpy
from mathutils import Vector, Matrix
from forms import mat
from bridges import _finish


def _kit(style):
    p = _finish(style)
    p.style = style
    def coat(label, *a, **kw):
        return mat('Court / '+label, *a, **kw)
    p.joint = coat('Mineral grout','655f54',.46,.05,.04)
    p.ink = coat('Fir enamel','20443d',.25,.24,.07)
    p.sage = coat('Celadon','90a99c',.29,.11,.08,kind=1)
    p.haze = coat('Veined limestone','d5cfba',.50,.02,.09,kind=3)
    p.shoe = coat('Burnished copper','966240',.29,.69,.06,kind=4)
    p.opal = coat('Indirect cove','fff2cd',.28,0,1.85)
    p.ice = coat('Canopy glass','e9f6ed',.045,.02,.03,glass=.95)
    # Keep a clear double-sided pane even at the grazing angles of a walk-through.
    tree=bpy.data.materials[p.ice].node_tree
    if not tree.nodes.get('Arcade low iron'):
        mix=tree.nodes.new('ShaderNodeMixShader')
        mix.name='Arcade low iron'
        mix.location=(410,165)
        mix.inputs[0].default_value=.835
        trans=tree.nodes.new('ShaderNodeBsdfTransparent')
        trans.location=(110,510)
        trans.inputs[0].default_value=(.976,.994,.987,1.)
        target=tree.nodes.get('Material Output')
        target.location=(675,150)
        tree.links.new(tree.nodes.get('Principled BSDF').outputs[0],mix.inputs[1])
        tree.links.new(trans.outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],target.inputs['Surface'])
    p.velvet = coat('Cinnamon leather','905239',.54,0,.10,kind=6)
    p.noon = coat('Filtered daylight','f6f6e4',.51,0,.83)
    p.olive = coat('Lichen','687655',.72,0,.20,kind=5)
    p.sprig = coat('New leaf','97a664',.57,0,.17,kind=5)
    p.shade = coat('Frond shadow','3e573c',.59,0,.16,kind=5)
    p.bark = coat('Young bark','605238',.71,0,.11,kind=2)
    p.floor = (p.floor, p.stone, p.floor, p.stone)[style]
    p.wall = (p.haze, p.oak, p.grey, p.sage)[style]
    p.trim = (p.brass, p.shoe, p.nickel, p.ink)[style]
    p.head = (p.pale, p.wood, p.steel, p.pale)[style]
    p.filament = (p.band, p.opal, p.jade, p.glow)[style]
    return p


def _area(g,p,loc,x,y,power,side=0):
    light=bpy.data.lights.new('Arcade / side wash' if side else 'Arcade / overhead','AREA')
    light.energy=power
    light.shape='RECTANGLE'
    light.size=x
    light.size_y=y
    light.color=((1,.936,.813),(1,.832,.659),(.856,.964,1),(.958,1,.862))[p.style]
    if side:light.color=(.938,1,.966)
    ob=bpy.data.objects.new(light.name,light)
    g.col.objects.link(ob)
    ob.matrix_world=g.transforms[-1] @ Matrix.Translation(loc) @ Matrix.Rotation(side*pi*.5,4,'Y')
    return ob


def _garden(g,p,s,y,length,seed):
    """An evergreen thicket. Three separate meshes carry the light, mid and shaded foliage."""
    rng=Random(seed)
    mats=(p.shade,p.olive,p.sprig)
    canopy=[([],[]) for leaf in mats]
    B=g.box
    B('Court soil',(s*2.65,y,.314),(1.17,length-.08,.244),p.joint)
    B('Travertine planter',(s*2.111,y,.308),(.136,length-.03,.422),p.stone,.015)
    for n in range(max(2,round(length/.71))):
        dx,dy=rng.uniform(2.54,2.90),y+rng.uniform(-.27,.27)*length
        top=rng.uniform(1.67,2.58)
        stem=Vector((s*dx,dy,.396))
        crown=Vector((s*(dx-.083),dy+rng.uniform(-.17,.17),top))
        g.rod('Garden cane',stem,crown,.018,p.bark,8)
        for j in range(8):
            a=(j+n*.53)*2.4; t=j/8
            axis=Vector((s*cos(a),sin(a),0))
            base=stem.lerp(crown,.18+.79*t)
            end=base+axis*(.23-.12*t)+Vector((0,0,.25))
            g.rod('Garden branch',base,end,.007,p.bark,6)
            for h in range(13):
                b=a+2.4*h
                tang=Vector((cos(b),sin(b),0))
                w=Vector((-sin(b),cos(b),0))*rng.uniform(.036,.065)
                anchor=base.lerp(end,.09+.91*h/12)
                tip=anchor+rng.uniform(.13,.250)*tang+Vector((0,0,rng.uniform(-.035,.22)))
                mid=(anchor+tip)*.5+Vector((0,0,.047))
                v,f=canopy[rng.choices((0,1,2),weights=(1.-t*.66,1,.23+t*.66))[0]]
                off=len(v)
                v.extend((anchor,mid+w,mid+Vector((0,0,.022)),mid-w,tip))
                f.extend((off+k,off+m,off+n1) for k,m,n1 in ((0,2,1),(2,4,1),(0,3,2),(2,3,4)))
    for (v,f),m in zip(canopy,mats):
        if v:
            ob=g.mesh('Foliage / folded leaves',[(s*min(3.289,max(2.03,x*s)),y+min(.492*length,max(-.492*length,cy-y)),min(z,3.118)) for x,cy,z in v],f,m)
            for face in ob.data.polygons:face.use_smooth=True


def _lightwell(g,p,s,L):
    """The outer cheek is entirely on the chosen side, from 2.00 to 3.40."""
    B=g.box; y=.5*L
    B('Lightwell bed',(s*2.696,y,.050),(1.384,L,.154),p.steel)
    B('Lightwell roof',(s*2.697,y,3.284),(1.396,L,.156),p.pale)
    B('Court back',(s*3.355,y,1.65),(.09,L,3.272),p.ink if p.style==2 else p.noon)
    for v in (.069,L-.069):
        B('End cheek',(s*2.65,v,1.65),(1.35,.135,3.28),p.wall)
    if p.style==2:
        n=max(2,round(L/.86))
        for j in range(n):
            v=.21+(j+.5)*(L-.42)/n
            g.cyl('Heat store',(s*2.749,v,1.48),.207,2.32,p.rib,28)
            for z,m in [(.412,p.nickel),(.786,p.ink),(2.221,p.nickel),(2.346,p.jade)]:
                g.cyl('Service collar',(s*2.749,v,z),.226,.047,m,26)
            g.cyl('Riser pipe',(s*2.749,v,2.82),.064,.454,p.steel)
            B('Slip indicator',(s*2.53,v,1.54),(.023,.047,1.04),p.filament,.003)
        for x,m in [(2.405,p.nickel),(2.747,p.steel)]:
            g.rod('Collector main',(s*x,.08,2.999),(s*x,L-.08,2.999),.090,m,14)
        B('Inspection diffuser',(s*2.36,y,3.078),(.415,L-.27,.041),p.glow)
    else:
        n=max(2,round(L/1.44))
        for j in range(n):
            v=.31+(j+.5)*(L-.62)/n
            B('Rear shade',(s*3.197,v,1.69),(.184,.096,3.033),p.pale,.012,(.145,0,0))
        _garden(g,p,s,y,L-.288,571+int(10*L)+p.style*51+s)
    for z in (.206,3.138):
        B('Cavity reveal',(s*2.028,y,z),(.215,L,.107),p.trim,.005)
    B('Dwarf wall',(s*1.96,y,.104),(.08,L,.208),p.wall)
    B('Spandrel',(s*1.96,y,3.237),(.08,L,.194),p.wall)


def _seat(g,p,s,y,w):
    """Metal runners, shadow gap and two saddle cushions."""
    B=g.box
    for v in (y-w*.38,y+w*.38):
        B('Seat bracket',(s*1.677,v,.19),(.384,.054,.38),p.trim,.008)
    B('Seat pan',(s*1.65,y,.358),(.526,w,.071),p.oak,.018)
    B('Seam light',(s*1.49,y,.314),(.016,w-.10,.008),p.filament)
    for v in (y-.25*w,y+.25*w):
        B('Saddle cushion',(s*1.65,v,.419),(.51,w*.5-.018,.079),p.velvet if p.style==1 else p.ink,.025)
    B('Backrest',(s*1.877,y,.664),(.090,w,.282),p.wood,.02,(0,s*.084,0))


def _bookcase(g,p,s,y,w):
    B=g.box; rng=Random(int(y*1700+w*500))
    B('Revealed backing',(s*1.894,y,1.445),(.026,w,1.334),p.oak)
    for v in (y-.49*w,y+.49*w):
        B('Divider',(s*1.80,v,1.441),(.247,.026,1.348),p.wood,.004)
    for k in range(4):
        z=.79+.433*k
        B('Library shelf',(s*1.804,y,z),(.25,w,.036),p.wood,.004)
        if k:
            B('Library strip',(s*1.726,y,z-.022),(.018,w-.082,.011),p.filament)
        if k<3:
            mid=y+(-1 if k%2 else 1)*w*.19
            n=max(4,round(.45*w/.073)); step=.45*w/n
            for i in range(n):
                h=rng.uniform(.235,.36)
                v=mid+(i+.5-n*.5)*step
                B('Bound folio',(s*1.798,v,z+.018+h*.5),(.202,step*.941,h),rng.choice((p.ink,p.stone,p.wood,p.pale,p.steel)),.004)


def _relief(g,p,s,y,w):
    """A relief in folded oxidised metal, with three continuous ridges."""
    B=g.box
    B('Relief shadow',(s*1.899,y,1.694),(.036,w,1.27),p.dark,.007)
    B('Celadon slip',(s*1.875,y,1.694),(.02,w-.043,1.222),p.ink,.003)
    for j,m in enumerate((p.sage,p.trim,p.stone)):
        verts=[];faces=[]
        for k in range(45):
            t=k/44
            z=1.374+j*.268+.112*sin(t*7+j*.95)+.15*t
            v=y+(w-.18)*(t-.5)
            a=.08+.063*sin(pi*t)
            verts.extend(((s*1.852,v,z-.044),(s*(1.851-a),v,z+.027),(s*1.856,v,z+.127)))
            i=k*3
            if i:faces.extend(((i-3,i,i+1,i-2),(i-2,i+1,i+2,i-1)))
        g.mesh('Folded brass' if j==1 else 'Folded porcelain',verts,faces,m)
    B('Exhibit light',(s*1.826,y,2.338),(.154,w,.034),p.trim,.007)
    B('Exhibit filament',(s*1.787,y,2.315),(.046,w-.066,.014),p.filament)


def _service(g,p,s,y,w):
    B=g.box
    B('Service chase',(s*1.904,y,1.647),(.036,w,2.575),p.ink,.012)
    for z in (.458,.536,2.726,2.821):
        B('Brushed service line',(s*1.875,y,z),(.023,w,.024),p.nickel,.003)
    n=max(1,round(w/.79));a=(w-.132)/n
    for j in range(n):
        v=y+(j+.5-n*.5)*a
        B('Flush chassis',(s*1.858,v,1.535),(.086,a-.022,1.655),p.steel,.008)
        B('Service cover',(s*1.808,v,1.696),(.015,a-.094,1.15),p.grey,.006)
        B('Recessed pull',(s*1.795,v-.5*a+.111,1.318),(.020,.043,.173),p.dark,.004)
        for k in range(5):
            B('Louvre',(s*1.799,v, .792+.043*k),(.043,a-.169,.017),p.rib,.002)
        for k in range(3):
            B('Instrument dot',(s*1.801,v-.5*a+.075+k*.049,2.303),(.016,.028,.021),p.jade if k==j%3 else p.dark)
    B('Reveal light',(s*1.874,y,2.564),(.024,w-.106,.022),p.jade)


def _wall(g,p,s,y,step,feature):
    """Local X wall, with a shadow joint at the change of bay."""
    B=g.box;w=step-.008
    B('Wall core',(s*1.98,y,1.665),(.04,step,3.33),p.dark)
    B('Dado',(s*1.939,y,.502),(.058,w,.979),p.case,.002)
    B('Gallery lining',(s*1.939,y,2.158),(.058,w,2.312),p.wall,.003)
    B('Reveal rail',(s*1.903,y,.998),(.016,w,.022),p.trim,.003)
    if feature=='seat':_seat(g,p,s,y,min(w*.84,2.86))
    if feature=='shelves':_bookcase(g,p,s,y,min(w*.86,3.02))
    if feature=='service':_service(g,p,s,y,w*.83)
    if feature=='art':_relief(g,p,s,y,w*.79)
    if feature=='screen':
        n=max(3,round(w/.136));sp=(w-.262)/n
        for i in range(n):
            v=y+(i+.5-n*.5)*sp
            B('Acoustic fin',(s*1.864,v,1.685),(.105,.041,2.9),p.wood if p.style==1 else p.trim,.004,(0,0,.21*s))
    if feature in ('seat','blank'):
        if p.style==1:
            for i in range(6):
                B('Bookmatched batten',(s*1.882,y+(.14*i-.35)*w,2.077),(.061,.035,2.137),p.wood,.005)
        for j in (-1,1):
            v=y+j*.364*w
            B('Sconce mounting',(s*1.866,v,1.966),(.115,.142,.842),p.trim,.009)
            g.cyl('Sconce opal',(s*1.79,v,1.966),.049,.785,p.filament,18)
            for z in (1.553,2.379):g.cyl('Sconce collar',(s*1.79,v,z),.057,.078,p.trim,18)
    B('Galley kick',(s*1.885,y,.061),(.058,w,.122),p.trim,.003)
    B('Shadow line',(s*1.893,y,.132),(.035,w,.012),p.filament)


def _canopy(g,p,y,w,j):
    B=g.box
    if p.style in (0,3):
        B('Rooflight rim',(0,y,3.247),(2.875,w-.086,.103),p.trim,.012)
        B('Veiled daylight',(0,y,3.191),(2.795,w-.146,.019),p.noon,.004)
        if p.style==3:
            B('Cross member',(0,y,3.143),(2.861,.047,.084),p.ink,.004)
            for x in [-.917,0,.917]:
                B('Greenhouse glazing bar',(x,y,3.142),(.043,w-.036,.081),p.grey,.003)
        else:
            for h in range(3):
                B('Sloped sun blade',(0,y+(h-1)*w*.281,3.122),(2.845,.035,.145),p.pale,.004,(-.32,0,0))
    elif p.style==1:
        B('Coffer reveal',(0,y,3.229),(2.897,w-.062,.097),p.oak,.012)
        for s in (-1,1):
            B('Ceiling batten',(s*1.236,y,3.122),(.069,w-.095,.156),p.wood,.006)
            B('Indirect strip',(s*1.147,y,3.155),(.048,w-.168,.034),p.opal,.003)
        g.cyl('Pendant anchor',(0,y,3.113),.065,.202,p.brass,16)
        g.cyl('Pendant crown',(0,y,2.982),.405,.11,p.ink,48)
        g.cyl('Pendant glass',(0,y,2.913),.384,.038,p.glow,48)
        g.ring('Pendant bezel',.394,2.924,.018,p.brass,n=48,pos=(0,y))
    else:
        B('Laminar cassette',(0,y,3.214),(1.538,w-.061,.131),p.rib,.009)
        for x in (-.56,.56):
            B('Linear diffuser',(x,y,3.13),(.239,w-.216,.049),p.glow,.006)
        for i in (-2,-1,0,1,2):
            B('Intake slot',(i*.13,y,3.135),(.059,w-.251,.036),p.dark)
        for s in (-1,1):
            B('Ladder hanger',(s*1.136,y,3.021),(.635,.06,.057),p.nickel,.004)
    for s in (-1,1):
        B('Ceiling return',(s*1.677,y,3.22),(.451,w-.009,.182),p.head,.007)
        B('Return diffuser',(s*1.755,y,3.122),(.063,w-.101,.023),p.filament,.002)


def span(g,L,style,open_side=1):
    """Full straight run, +Y from 0 to L, centreline x=0, optional side light garden."""
    if L<1.0 or open_side not in (-1,0,1):raise ValueError((L,open_side))
    B=g.box;p=_kit(style);y=L*.5
    B('Deck structure',(0,y,-.092),(4,L,.136),p.joint)
    B('Roof cassette',(0,y,3.394),(4,L,.172),p.head)
    if open_side:
        _lightwell(g,p,open_side,L)
    # Seats, coves, and all mechanical details begin after the door pockets.
    for s in (-1,1):
        for b in (.125,L-.125):
            B('Terminal casing',(1.928*s,b,1.656),(.144,.25,3.312),p.wall,.003)
        if style==2:
            for i in range(3):
                x=s*(.921+i*.223)
                g.rod('Supply conduit',(x,.249,3.113),(x,L-.249,3.113),.060 if i==0 else .046,
                      p.ink if i==1 else p.nickel,12)
    count=max(1,round((L-.5)/2.89))
    step=(L-.5)/count
    for j in range(count):
        q=.25+(j+.5)*step
        _canopy(g,p,q,step,j)
        for s in (-1,1):
            if s==open_side:
                B('Low iron glass',(s*1.963,q,1.667),(.014,step-.046,2.923),p.ice)
                B('Window saddle',(s*1.883,q,.222),(.212,step,.075),p.trim,.007)
                for z in (1.021,1.043):
                    B('Frit line',(s*1.954,q,z),(.003,step-.083,.011),p.pale)
                B('View rail',(s*1.813,q,1.027),(.064,step,.055),p.trim,.009)
                if style==0:
                    g.rod('Facade brace',(s*2.147,q-step*.411,.246),(s*2.147,q+step*.411,3.118),.046,p.pale,12)
            else:
                kinds=(('seat','art','blank'),('shelves','seat','screen'),
                       ('service','blank','service'),('art','screen','seat'))[style]
                idx=(j+(0 if open_side or s<0 else 1))%3
                _wall(g,p,s,q,step,kinds[idx] if step>1.26 else 'blank')
    for j in range(count+1):
        q=.25+j*step
        B('Transom',(0,q,3.214),(3.8,.080,.192),p.head,.004)
        for s in (-1,1):
            x=s*(1.925 if j in (0,count) else 1.885)
            B('Vertical mullion',(x,q,1.606),(.146,.082,3.212),p.trim,.006)
            if s==open_side:
                B('Handrail stay',(s*1.882,max(.285,min(L-.285,q)),1.027),(.17,.067,.048),p.trim,.006)
    m=max(1,ceil(L/4.2))
    for j in range(m):
        q=(j+.5)*L/m
        _area(g,p,(0,q,2.837 if style==1 else 2.983),2.33,min(L/m*.83,3.43),L/m*(102 if style==1 else 112))
        if open_side and style!=2:
            _area(g,p,(open_side*1.824,q,1.914),1.76,L/m*.8,L/m*42,open_side)
    k=max(1,round(L/1.48));unit=L/k
    for j in range(k):
        q=unit*(j+.5)
        B('Full bed stone',(0,q,-.012),(2.148,unit-.004,.024),p.floor,.001)
        for s in (-1,1):
            B('Verge stone',(s*1.543,q,-.012),(.914,unit-.004,.024),p.wall if style==1 else p.floor,.001)
    for s in (-1,1):
        B('Bronze path',(s*1.08,y,-.01),(.012,L,.020),p.trim)
        B('Guidelight',(s*1.132,y,.0008),(.019,L,.0016),p.filament)


_NORMAL={'N':(0,1),'E':(1,0),'S':(0,-1),'W':(-1,0)}


def _curve_inlay(g,x,y,a,b,r,w,m,label):
    verts=[];faces=[]
    n=64
    for i in range(n+1):
        t=a+(b-a)*i/n
        for rad in [r-w*.5,r+w*.5]:
            verts.append((x+rad*cos(t),y+rad*sin(t),.0023))
        j=i*2
        if i:faces.append((j-2,j-1,j+1,j) if b>a else (j-2,j,j+1,j-1))
    g.mesh(label,verts,faces,m)


def _guide(g,p,sides):
    # Match the two inset strips to both adjacent modules, even through a 90° turn.
    B=g.box
    if len(sides)==2:
        (sx,sy),(tx,ty)=(_NORMAL[s] for s in sorted(sides))
        if sx*tx+sy*ty==0:
            a=atan2(-ty,-tx)
            b=a+pi*.5*(tx*sy-ty*sx)
            for s in (-1,1):
                for d,w,m in [(1.08,.016,p.trim),(1.132,.019,p.filament)]:
                    _curve_inlay(g,2*(sx+tx),2*(sy+ty),a,b,2.+s*d,w,m,'Turning line')
            return
        for s in (-1,1):
            for d,w,m in [(1.08,.016,p.trim),(1.132,.019,p.filament)]:
                B('Through runner',(s*d*sy,s*d*sx,.001),(w if sy else 4,4 if sy else w,.002),m)
        return
    for r,w,m in [(1.456,.011,p.trim),(1.506,.016,p.filament)]:
        _curve_inlay(g,0,0,0,tau,r,w,m,'Junction line')
    for side in sorted(sides):
        sx,sy=_NORMAL[side]
        for s in (-1,1):
            for d,w,m in [(1.08,.016,p.trim),(1.132,.019,p.filament)]:
                length=2.-(1.506**2-d*d)**.5
                z=2.-length*.5
                B('Entry runner',(z*sx+s*d*sy,z*sy+s*d*sx,.001),(w if sy else length,length if sy else w,.002),m)


def node(g,sides,style):
    """A four-metre-square circulation node. All open sides are four metres wide."""
    opened=set(sides)
    if not opened or not opened.issubset(_NORMAL):raise ValueError(sides)
    B=g.box;C=g.cyl;p=_kit(style)
    B('Landing',(0,0,-.092),(4,4,.136),p.joint)
    for a in (-1,1):
        for b in (-1,1):B('Corner slab',(a,b,-.012),(1.998,1.998,.024),p.floor,.001)
    _guide(g,p,opened)
    B('Corner cassette',(0,0,3.394),(4,4,.172),p.head)
    C('Lantern oculus',(0,0,3.255),1.443,.115,p.trim,80)
    C('Lantern reflector',(0,0,3.188),1.36,.045,p.pale,80)
    C('Lantern diffuser',(0,0,3.156),1.251,.031,p.noon,80)
    if style in (1,2):
        C('Acoustic island',(0,0,3.076),.93,.134,p.wall,72)
        C('Recessed light',(0,0,3.003),.523,.021,p.opal if style==1 else p.glow,64)
    else:
        for i in range(19):
            a=tau*i/19
            g.rod('Sun dial fin',(.691*cos(a+.11),.691*sin(a+.11),3.107),
                  (1.373*cos(a),1.373*sin(a),3.107),.017,p.trim,8)
        C('Canopy lens',(0,0,3.098),.736,.083,p.glow,64)
    for r,z,m in [(1.412,3.185,p.filament),(1.265,3.104,p.trim)]:
        g.ring('Lantern trim',r,z,.017,m,n=78)
    closed=[k for k in _NORMAL if k not in opened]
    for j,k in enumerate(closed):
        sx,sy=_NORMAL[k]
        g.push((0,0,0),atan2(sy,sx))
        features=(('art','seat','blank'),('seat','shelves','blank'),
                  ('service','blank','screen'),('art','screen','blank'))[style]
        _wall(g,p,1,0,4,features[j%3])
        B('Wash cove',(1.728,0,3.222),(.369,3.606,.19),p.head,.009)
        B('Wash filament',(1.638,0,3.115),(.081,3.519,.033),p.filament,.003)
        g.pop()
    _area(g,p,(0,0,2.925),2.456,2.456,462 if style==1 else 515)
