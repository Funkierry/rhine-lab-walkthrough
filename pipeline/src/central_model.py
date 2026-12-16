"""Local manufacturing helpers for the 359 test hall and control annex."""
from forms import *
import random

# Small repeated parts share a single editable object per finish and assembly.
class Batch:
 def __init__(self,g,name):
  self.g=g;self.name=name;self.parts={}
 def add(self,m,v,f):
  vs,fs=self.parts.setdefault(m,([],[]));n=len(vs)
  vs.extend(v)
  fs.extend(tuple(n+j for j in p) for p in f)
 def box(self,m,x,y,z,w,d,h,rot=(0,0,0)):
  v=[(i*w*.5,j*d*.5,k*h*.5) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
  if rot!=(0,0,0):
   R=Euler(rot,'XYZ').to_matrix()
   v=[R@Vector(u) for u in v]
  self.add(m,[(x+i,y+j,z+k) for i,j,k in v],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
 def pin(self,m,x,y,z,r,h,n=8,axis='Y'):
  v=[]
  for a in (-h*.5,h*.5):
   for k in range(n):
    b,c=r*cos(k*tau/n),r*sin(k*tau/n)
    i,j,l=(b,c,a) if axis=='Z' else ((b,-a,c) if axis=='Y' else (a,b,c))
    v.append((x+i,y+j,z+l))
  f=[(k,(k+1)%n,n+(k+1)%n,k+n) for k in range(n)]
  f.extend([tuple(reversed(range(n))),tuple(range(n,2*n))])
  self.add(m,v,f)
 def flush(self):
  for m,(v,f) in self.parts.items():
   self.g.mesh(self.name+' / '+m,v,f,m)
  self.parts.clear()

def roundrect(w,d,r,n=12):
 return [(i*(w*.5-r)+r*cos((k+j/n)*pi*.5),l*(d*.5-r)+r*sin((k+j/n)*pi*.5)) for k,(i,l) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(n+1)]

def stack(g,name,rings,m,closed=True,caps=False,smooth=False):
 n=len(rings[0])
 fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
      for j in range(len(rings)-1) for i in range(n if closed else n-1)]
 if caps:
  fs.extend([tuple(reversed(range(n))),tuple(range(n*(len(rings)-1),len(rings)*n))])
 o=g.mesh(name,[v for row in rings for v in row],fs,m)
 if smooth:
  for f in o.data.polygons:
   f.use_smooth=len(f.vertices)==4
 return o

def slab(g,name,pos,w,d,h,r,m,rot=(0,0,0),n=10):
 rect=roundrect(w,d,r,n)
 R=Euler(rot,'XYZ').to_matrix();p=Vector(pos)
 return stack(g,name,[[p+R@Vector((x,y,t*h*.5)) for x,y in rect] for t in (-1,1)],m,caps=True,smooth=True)

def revolve(g,name,x,y,profile,m,n=80,smooth=True,caps=False):
 return stack(g,name,[[(x+r*cos(i*tau/n),y+r*sin(i*tau/n),z) for i in range(n)] for z,r in profile],m,smooth=smooth,caps=caps)

def gridfloor(g,width,depth,w,d,m,mortar,y0=0,opening=None):
 g.box('Grout bed',(0,y0,-.063),(width,depth,.114),mortar)
 b=Batch(g,'Honedge / grid')
 for i in range(-int(width/w/2),int(width/w/2)):
  for j in range(-int(depth/d/2),int(depth/d/2)):
   x,y=w*(i+.5),d*(j+.5)+y0
   if opening and abs(x)<opening[0]/2 and abs(y)<opening[1]/2:continue
   b.box(m,x,y,-.021,w-.009,d-.009,.042)
 b.flush()

def rack(g,p,a,pal,num=4,scale=1):
 # Radio drawer stack. Main hardware is proud of the face by 35-70 mm.
 shell,dark,steel,cream,brass,lime,red,rubber=pal
 g.push(p,a)
 b=Batch(g,'Galvanometer bank')
 for side in [-1,1]:
  q=side*.528
  g.box('Enclosure rail',(q,0,.18+num*.22),(.045,.7,.24+num*.44),dark,.008)
  for y in [-.28,.28]:
   b.pin(dark,q,y,.088,.06,.16,10,'Z')
   b.pin(steel,q,y,.018,.071,.03,10,'Z')
 g.box('Rack chassis',(0,.022,.17+num*.22),(1.05,.56,.08+num*.44),rubber,.01)
 for k in range(num):
  z=.365+k*.44
  g.box('Instrument drawer',(0,-.27,z),(1.006,.142,.405),cream if k%3 else shell,.014)
  for i in range(3):
   x=-.33+i*.331
   if (k+i)%4!=0:
    b.box(dark,x,-.347,z+.069,.244,.015,.15)
    b.box(shell,x,-.357,z+.069,.203,.012,.119)
    b.box(rubber,x,-.366,z+.06,.009,.005,.10,(0,(i+1)*.24-.39,.0))
    for j in range(6):
     b.box(dark,x+(j-2.5)*.033,-.364,z+.105,.007,.004,.014)
   else:
    for j in range(6):
     b.box(dark,x,-.344,z+.01+j*.024,.25,.009,.011)
   for j in range(4):
    b.pin([steel,dark,rubber,lime if (k+i)%4==2 else red][j],x+(j-1.5)*.069,-.36,z-.09,.027 if j!=3 else .016,.046,8)
  for side in [-1,1]:
   b.box(steel,.463*side,-.392,z,.018,.018,.237)
   for t in [-1,1]:
    b.box(steel,.463*side,-.366,z+t*.115,.018,.057,.018)
 g.box('Perforated rack cover',(0,0,.166+num*.44),(1.121,.712,.07),dark,.01)
 b.flush();g.pop()
