import bpy, bmesh, sys, os, math, time
from math import sin,cos,tau,pi,sqrt,atan2
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
sc=bpy.context.scene
M=bpy.data.materials
gray=False
def make_mesh(name,bm,mat):
 mesh=bpy.data.meshes.new(name);bm.normal_update();bm.to_mesh(mesh);bm.free()
 mesh.materials.append(M[mat]);mesh.update()
 return mesh
class Geometry:
 def __init__(self):
  self.cache={};self.transforms=[Matrix.Identity(4)];self.collections={}
 def push(self,pos,a):self.transforms.append(self.transforms[-1]@Matrix.Translation(pos)@Matrix.Rotation(a,4,'Z'))
 def pop(self):self.transforms.pop()
 def group(self,key):
  if key not in self.collections:
   self.collections[key]=bpy.data.collections.new(key);sc.collection.children.link(self.collections[key])
  self.col=self.collections[key]
 def place(self,name,mesh,pos,rot=(0,0,0)):
  o=bpy.data.objects.new(name,mesh);self.col.objects.link(o)
  R=rot if isinstance(rot,Quaternion) else Euler(rot,'XYZ')
  o.matrix_world=self.transforms[-1]@Matrix.Translation(pos)@R.to_matrix().to_4x4()
  return o
 def box(self,name,pos,size,mat,b=0,rot=(0,0,0)):
  b=min(b,min(size)*.4) if not gray else 0
  key=('b',*map(lambda x:round(x,6),size),mat,round(b,6))
  if key not in self.cache:
   bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
   bmesh.ops.scale(bm,vec=size,verts=bm.verts[:])
   if b>.00024:
    bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2 if b>.005 else 1,affect='EDGES',profile=.5)
    bm.normal_update()
    for f in bm.faces:f.smooth=max(abs(x) for x in f.normal)<.99999
   self.cache[key]=make_mesh(name,bm,mat)
  return self.place(name,self.cache[key],pos,rot)
 def cyl(self,name,pos,radius,height,mat,n=32,rot=(0,0,0)):
  key=('c',round(radius,6),round(height,6),mat,n)
  if key not in self.cache:
   bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=n,radius1=radius,radius2=radius,depth=height)
   bm.normal_update()
   for f in bm.faces:f.smooth=abs(f.normal.z)<.8 and n>8
   self.cache[key]=make_mesh(name,bm,mat)
  return self.place(name,self.cache[key],pos,rot)
 def sphere(self,name,pos,r,mat):
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=128,v_segments=80,radius=r)
  for f in bm.faces:f.smooth=True
  return self.place(name,make_mesh(name,bm,mat),pos)
 def rod(self,name,a,b,radius,mat,n=12):
  a,b=Vector(a),Vector(b)
  if (b-a).length<.0001:return
  return self.cyl(name,(a+b)*.5,radius,(a-b).length,mat,n,(b-a).to_track_quat('Z','Y'))
 def tube(self,name,points,radius,mat,n=8):
  pts=[Vector(pt) for pt in points];loop=(pts[-1]-pts[0]).length<1e-5
  if loop:pts=pts[:-1]
  mesh=bpy.data.meshes.new(name);vs=[];faces=[];u=None
  for j,pt in enumerate(pts):
   d=(pts[(j+1)%len(pts)]-pts[j-1]).normalized() if loop or 0<j<len(pts)-1 else ((pts[1]-pt) if not j else (pt-pts[-2])).normalized()
   if u is None:u=d.orthogonal().normalized()
   u=(u-d*u.dot(d)).normalized();v=d.cross(u)
   vs.extend([pt+radius*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)])
   if loop or j:
    a=(j-1)%len(pts)*n;b=j*n
    faces.extend([(a+i,a+(i+1)%n,b+(i+1)%n,b+i) for i in range(n)])
  mesh.from_pydata(vs,[],faces);mesh.materials.append(M[mat])
  for f in mesh.polygons:f.use_smooth=True
  return self.place(name,mesh,(0,0,0))
 def ring(self,name,r,z,width,mat,n=128,pos=(0,0)):
  self.tube(name,[(pos[0]+r*cos(tau*j/n),pos[1]+r*sin(tau*j/n),z) for j in range(n+1)],width,mat,10)
 def mesh(self,name,verts,faces,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(M[mat]);me.update()
  return self.place(name,me,(0,0,0))

def color3(h):
 h=h.strip('#')
 return tuple(((float(int(h[i:i+2],16))/255+.055)/1.055)**2.4 for i in [0,2,4])
def mat(name,h,rough=.4,metal=0,emit=0,glass=0,kind=0):
 if M.get(name):return name
 m=M.new(name);m.use_nodes=True
 c=(*color3(h),1);m.diffuse_color=c;m.metallic=float(metal);m.roughness=float(rough)
 m['kind']=kind;m['glass']=glass
 b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=c
 b.inputs['Roughness'].default_value=float(rough);b.inputs['Metallic'].default_value=float(metal)
 if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=float(emit)
 if glass:
  b.inputs['Transmission Weight'].default_value=float(glass);b.inputs['IOR'].default_value=1.46
 return name
def oval(self,name,pos,r,mat,n=20,rot=(0,0,0)):
 key=('oval',mat,n,*[round(v,5) for v in r])
 if key not in self.cache:
  bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=max(5,n//2),radius=1)
  bmesh.ops.scale(bm,vec=r,verts=bm.verts[:])
  for f in bm.faces:f.smooth=True
  self.cache[key]=make_mesh(name,bm,mat)
 return self.place(name,self.cache[key],pos,rot)
def logo(self,name,pos,width,mat,angle=0):
 self.push(pos,angle)
 for d in [-1,1]:
  pts=[]
  for j in range(111):
   a=j*tau/110
   x=d*(.258+.211*cos(a))
   z=.236*sin(a)*(.86+.14*cos(a))
   x+=d*.025*sin(a)**2
   pts.append((x*width,0,z*width))
  self.tube(name,pts,width*.035,mat,10)
  pts=[]
  for j in range(50):
   t=j/49
   pts.append((width*d*(-.272+.544*t),-width*.015,width*d*.178*cos(pi*t)))
  if d==1:self.tube(name,pts,width*.032,mat,10)
 self.pop()
Geometry.oval=oval
Geometry.logo=logo
