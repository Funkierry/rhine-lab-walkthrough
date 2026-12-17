"""Editable two-sided relief cut from the supplied black-on-white RHINE·LAB mark.

All outlines are in the source's 279 × 159 raster coordinate system (pixel
boundaries, Y down), re-drawn as tangent arcs, straight lines and quadratic
shoulders.  No dependence on fonts, alpha cutouts, texture files or curves.
The physical anchor is the center of the crossed arms, at the back of the sign.
The surface faces -Y. All moving parts can be bound to the same carrier.
"""
from math import cos, sin, pi, tau, hypot, sqrt

SOURCE_SHA = 'd83ef7aae7cfe9df57ab1164bbe785dbd8790671eb2c8dd68cf611dc0a218964'
CX, CY = 133.83, 71.5
RX, RI, HALF = 49.4, 34.19, 59.47
WIDTH = 2*(HALF+RX)
SEAM = sqrt(2)*RX-HALF


def _arc(x,y,r,start,end,n):
    return [(x+r*cos(t),y+r*sin(t)) for t in [start+(end-start)*j/n for j in range(n+1)]]


def _box(x,y,w,h):
    return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]


def _shoulder(x,y,w,h,n=9):
    """Upper and lower quarter curves on the right side of R and B."""
    return [(x+w*cos(t*pi/(2*n)), y+h*(1+sin(t*pi/(2*n)))/2) for t in range(-n,n+1)]


def outlines():
    """A list of (name, [perimeter, counter, ...]) in source coordinates."""
    left,right = CX-HALF,CX+HALF
    d=pi/4
    outer=_arc(left,CY,RX,d,7*d,108)
    outer += [(CX,CY-SEAM),(144.0,50.52),(154.89,61.15),(CX+SEAM,CY)]
    outer += _arc(right,CY,RI,3*d,-3*d,96)
    outer += _arc(right,CY,RX,-3*d,3*d,108)
    outer += [(CX,CY+SEAM)]
    inner=_arc(left,CY,RI,d,7*d,96) + [(left+sqrt(2)*RI,CY)]
    plus=[(69.35,51.49),(79.84,51.49),(79.84,66.11),(94.52,66.11),
          (94.52,76.69),(79.84,76.69),(79.84,91.19),(69.35,91.19),
          (69.35,76.69),(54.55,76.69),(54.55,66.11),(69.35,66.11)]
    minus=_box(173.13,66.22,39.97,10.62)
    # Cap height and bearing are independent of the symbol. The raised dot is
    # centered at the middle of the letterforms, not aligned to the baseline.
    t,b=136.37,147.25
    return [
        ('loop',[outer,inner]),('plus',[plus]),('minus',[minus]),
        ('R',[[(37.88,t)]+_shoulder(42.2,t,3.97,7.33)[:-4]+[(44.05,143.34),
               (46.34,b),(43.56,b),(41.46,143.76),(40.25,143.76),(40.25,b),(37.88,b)],
              [(40.25,138.61)]+_shoulder(42.03,138.61,1.77,3.11,6)+[(40.25,141.72)]]),
        ('H',[[(62.70,t),(65.08,t),(65.08,140.75),(69.68,140.75),(69.68,t),
               (72.08,t),(72.08,b),(69.68,b),(69.68,142.91),(65.08,142.91),
               (65.08,b),(62.70,b)]]),
        ('I',[_box(88.76,t,2.4,b-t)]),
        ('N',[[(107.91,t),(110.09,t),(115.41,143.17),(115.41,t),(117.84,t),
               (117.84,b),(115.67,b),(110.31,140.42),(110.31,b),(107.91,b)]]),
        ('E',[[(134.26,t),(142.0,t),(142.,138.5),(136.66,138.5),(136.66,140.76),
               (141.31,140.76),(141.31,142.82),(136.66,142.82),(136.66,145.15),
               (142.29,145.15),(142.29,b),(134.26,b)]]),
        ('dot',[_arc(159.79,141.80,1.10,0,tau*31/32,31)]),
        ('L',[[(177.31,t),(179.70,t),(179.70,145.13),(185.05,145.13),(185.05,b),(177.31,b)]]),
        ('A',[[(199.49,b),(204.06,t),(206.34,t),(210.88,b),(208.27,b),
               (207.49,145.28),(202.86,145.28),(202.11,b)],
              [(205.18,139.21),(206.73,143.26),(203.63,143.26)]]),
        ('B',[[(226.17,t)]+_shoulder(231.11,t,3.13,5.32)[:-4]+[(232.81,141.55)]+
               _shoulder(231.26,141.22,3.70,6.03)[3:]+[(226.17,b)],
              [(228.58,138.34)]+_shoulder(230.68,138.34,1.28,2.4,6)+[(228.58,140.74)],
              [(228.58,142.60)]+_shoulder(230.99,142.6,1.48,2.66,6)+[(228.58,145.26)]])
    ]


def _area(loop):
    return .5*sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(loop,loop[1:]+loop[:1]))


def _clip(loop,side):
    if not side:return loop
    result=[]
    for a,b in zip(loop[-1:]+loop[:-1],loop):
        if (a[0]-CX)*(b[0]-CX)<0.:
            result.append((CX,a[1]+(b[1]-a[1])*(CX-a[0])/(b[0]-a[0])))
        if (b[0]-CX)*side>=0.:result.append(b)
    return result if len(result)>=3 else []


def _inset(loop,amount):
    # In local x,z, outside outlines wind CCW and holes CW. Shift material
    # toward its left bank on both for an identical front-face chamfer.
    norms=[]
    for (x,y),(u,v) in zip(loop,loop[1:]+loop[:1]):
        d=hypot(u-x,v-y)
        norms.append(((y-v)/d,(u-x)/d))
    result=[]
    for (x,y),(a,b),(c,d) in zip(loop,norms[-1:]+norms[:-1],norms):
        scale=amount/(1.+a*c+b*d)
        result.append((x+scale*(a+c),y+scale*(b+d)))
    return result


def _relief(width,half):
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    factor=width/WIDTH
    thickness=min(.045,.018*width)
    verts=[]; faces=[]; zones={}
    for name,design in outlines():
        start=len(verts)
        loops=[]
        for index,raw in enumerate(design):
            ring=[(x-CX,CY-y) for x,y in _clip(raw,half)]
            if not ring:continue
            if (_area(ring)<0)!=(index>0):ring.reverse()
            loops.append(ring)
        if not loops:continue
        lip=.42 if name in ('loop','plus','minus') else .073
        # Plane, side wall, two edges around the chamfer. Fine internal
        # relief remains legible when viewed obliquely through the glazing.
        profile=[(0.,0.),(0.,thickness-lip*factor),
                 (lip*(1.-2**-.5),thickness-lip*factor*(1.-2**-.5)),(lip,thickness)]
        prior=None
        for inset,depth in profile:
            offset=len(verts)
            layer=[_inset(loop,inset) if inset else loop for loop in loops]
            for poly in layer:
                j0=len(verts)
                verts.extend((x*factor,-depth,z*factor) for x,z in poly)
                if prior is not None:
                    for j in range(len(poly)):
                        a=j0+j;b=j0+(j+1)%len(poly)
                        faces.append((a+prior-offset,b+prior-offset,b,a))
            if inset==lip or depth==0:
                points=[p for loop in layer for p in loop]
                rims=[]; idx=0
                for loop in layer:
                    run=list(range(idx,idx+len(loop)));idx+=len(loop)
                    rims.append(run if _area(loop)>0 else run[::-1])
                result=delaunay_2d_cdt([Vector(p) for p in points],[],rims,1,1e-7)
                assert all(len(indices)==1 for indices in result[3])
                triangles=[tuple(result[3][ix][0] for ix in face)
                           for face,source in zip(result[2],result[5]) if source==[0]]
                accum=0.
                for tri in triangles:
                    area=_area([points[i] for i in tri]);accum+=abs(area)
                    if (area<0.)!=(depth==0.):tri=tri[::-1]
                    faces.append(tuple(offset+i for i in tri))
                if abs(accum-sum(map(_area,layer)))>1e-3:
                    raise ValueError('Incorrect counter tessellation for '+name)
            prior=offset
        zones[name]=range(start,len(verts))
    return verts,faces,zones


def _place(g,name,pos,width,mat,angle,half):
    from forms import M
    import bpy
    if width<=0:raise ValueError('The sign must have positive width')
    key=('RHINE·LAB.v1',mat,round(width,8),half)
    suffix={-1:' / L',0:'',1:' / R'}[half]
    if key not in g.cache:
        verts,faces,zones=_relief(width,half)
        mesh=bpy.data.meshes.new('RL / relief %.3f'%width +suffix)
        mesh.from_pydata(verts,[],faces)
        mesh.materials.append(M[mat]);mesh.update()
        mesh['islands']=' '.join(zones)
        mesh['cap_height_m']=width*10.88/WIDTH
        g.cache[key]=mesh
    mesh=g.cache[key]
    g.push(pos,angle)
    try:
        ob=g.place('RL / '+name+suffix,mesh,(0.,0.,0.))
    finally:
        g.pop()
    ob['identity']='RHINE·LAB'
    ob['identity_source']='rhine.png'
    ob['identity_sha256']=SOURCE_SHA
    ob['identity_width_m']=float(width)
    ob['identity_half']=half
    ob['identity_anchor']='cross · back face'
    return ob


def mark(g,name,pos,width,mat,angle=0):
    """Create one editable relief including separate islands for all letters."""
    return _place(g,name,pos,width,mat,angle,0)


def split_mark(g,name,pos,width,mat,angle=0):
    """Return two independently closed halves for a paired sliding door."""
    return [_place(g,name,pos,width,mat,angle,half) for half in (-1,1)]


def install():
    from forms import Geometry
    Geometry.logo=mark
