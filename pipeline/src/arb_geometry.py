"""Surfaces, aggregate trim and botany shared by the three atria. Local coordinates in metres."""
from forms import *
from random import Random

def skin(g,name,p,ma,smooth=False,profile_closed=True,loop=False):
 # p lists cross sections in travel order
 n,m=len(p),len(p[0]);v=[tuple(t) for row in p for t in row]
 f=[(j*m+k,j*m+(k+1)%m,(j+1)%n*m+(k+1)%m,(j+1)%n*m+k) for j in range(n if loop else n-1) for k in range(m if profile_closed else m-1)]
 if profile_closed and not loop:f.extend([tuple(reversed(range(m))),tuple(range((n-1)*m,n*m))])
 obj=g.mesh(name,v,f,ma)
 if smooth:
  for face in obj.data.polygons:face.use_smooth=True
 return obj

def lathe(g,name,pts,ma,n=96,a0=0,a1=tau,smooth=False,closed=True,origin=(0,0,0)):
 x,y,z=origin
 loop=abs(a1-a0-tau)<1e-6
 pp=[[(x+r*cos(a0+(a1-a0)*j/n),y+r*sin(a0+(a1-a0)*j/n),h+z) for r,h in pts] for j in range(n if loop else n+1)]
 return skin(g,name,pp,ma,smooth,closed,loop)

def arc(g,name,r,z,w,ma,a0=0,a1=tau,n=64,origin=(0,0,0),sides=8):
 x,y,h=origin
 g.tube(name,[(x+r*cos(a0+(a1-a0)*j/n),y+r*sin(a0+(a1-a0)*j/n),z+h) for j in range(n+1)],w,ma,sides)

class Batch:
 def __init__(self):self.v=[];self.f=[]
 def insert(self,vs,fs):
  i=len(self.v)
  self.v.extend(tuple(v) for v in vs);self.f.extend([tuple(i+j for j in f) for f in fs])
 def line(self,a,b,r,n=5,r2=None):
  a,b=Vector(a),Vector(b);d=(b-a).normalized()
  if d.length<.1:return
  u=d.orthogonal().normalized();v=d.cross(u)
  vs=[t+(cos(tau*j/n)*u+sin(tau*j/n)*v)*s for t,s in [(a,r),(b,r if r2==None else r2)] for j in range(n)]
  self.insert(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)])
 def leaf(self,p,a,b,crease=.28):
  p=Vector(p);a=Vector(a);b=Vector(b)
  c=p+a*.5;e=c+Vector((0,0,crease*b.length));f=p+a
  self.insert([p,c-b,e,c+b,f],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)])
 def show(self,g,name,ma,smooth=False):
  if not self.v:return
  ob=g.mesh(name,self.v,self.f,ma)
  if smooth:
   for f in ob.data.polygons:f.use_smooth=True
  return ob

def garden(g,seed):
 return [mat('Leaf '+str(seed)+' - '+c,c,.56,kind=5) for c in ('34472c','212e20','52643c','697845','434d24')]

def palm(g,pos,k,mats,seed=1,count=24):
 rng=Random(seed);veins=Batch();leaves=[Batch() for _ in range(5)]
 for i in range(count):
  a=i*2.4
  d=Vector((cos(a),sin(a),0));u=Vector((-sin(a),cos(a),0));z=Vector((0,0,1))
  ln=k*rng.uniform(.75,1.22);steep=(i+.4)/count
  def f(t):return Vector(pos)+ln*(d*((1.02-.64*steep)*t)+z*((1.14+.58*steep)*t-(.95-.44*steep)*t*t))
  for j in range(8):veins.line(f(j/8),f((j+1)/8),.008*k*(1-j*.1),4)
  for side in [-1,1]:
   for j in range(19):
    t=.16+j*.044+rng.uniform(-.009,.009)
    p=f(t);w=.017*ln*(1-.4*t)
    end=(f(t+.10)-p)+ln*(side*u*(.01+.19*sin(t*pi)) - z*(.02+.135*sin(t*pi)*rng.random()))
    leaves[rng.randrange(5)].leaf(p,end,(d-u*side*.4)*w,.8)
 veins.show(g,'Palm / midribs',mats[2],True)
 for b,m in zip(leaves,mats):b.show(g,'Palm / arching leaflets',m)
