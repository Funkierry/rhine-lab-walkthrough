import bpy,bmesh,numpy as np,bridges
from forms import mat,Vector
def cavity(objs,F,low,high):
 # Six planar splits retain exterior faces, materials and instancing elsewhere.
 bounds=np.array([low,high]);lo,hi=bounds;ch=0
 org=F[:3,3];rot=F[:3,:3]
 for ob in objs:
  if ob.type!='MESH' or ob.hide_render:continue
  m=np.array(ob.matrix_world);rot0=rot.T@m[:3,:3];pos=rot.T@(m[:3,3]-org)
  box=np.array(ob.bound_box)@rot0.T+pos
  small=box.min(0);big=box.max(0)
  if np.any(small>=hi) or np.any(big<=lo):continue
  ch+=1
  if np.all(small>lo) and np.all(big<hi):
   ob.hide_render=True;ob.hide_set(True);continue
  me=ob.data
  bm=bmesh.new();bm.from_mesh(me)
  for i in range(3):
   for j in range(2):
    where=bounds[j,i]
    if where<small[i] or where>big[i]:continue
    normal=rot0[i]
    co=normal*((where-pos[i])/np.dot(normal,normal))
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=Vector(co),plane_no=Vector(normal).normalized(),dist=1e-6)
  drop=[]
  for face in bm.faces:
   a=rot0@np.array(face.calc_center_median())+pos
   if np.all(a>lo) and np.all(a<hi):drop.append(face)
  if drop:
   bmesh.ops.delete(bm,geom=drop,context='FACES')
   if bm.faces:
    out=me.copy();bm.normal_update();bm.to_mesh(out);out.update();ob.data=out
   else:ob.hide_render=True;ob.hide_set(True)
  bm.free()
 return ch
def shield(g):
 p=bridges._finish(1)
 sheet=mat('Tour | Optical glass','b6c8c3',.14,.12,0.,.91)
 B=g.box
 B('Lintel / negative seam',(0,0,2.92),(3.94,.174,.276),p.steel,.02)
 B('Opal underside',(0,-.091,2.81),(3.58,.018,.03),p.glow,.005)
 B('Rail',(0,0,.008),(3.95,.218,.016),p.steel,.005)
 for s in [-1,1]:
  B('Reveal',(s*1.865,0,1.395),(.108,.18,2.79),p.edge,.011)
  B('Fixed lite',(s*1.5,.062,1.39),(.67,.028,2.78),sheet)
  for m,z,h in [(p.dark,2.678,.084),(p.brass,.156,.028),(p.edge,.087,.103)]:
   B('Hanger',(s*.56,-.034,z),(1.116,.081,h),m,.004)['slide']=s
  B('Moving shield',(s*.56,-.032,1.376),(1.12,.033,2.74),sheet)['slide']=s
  B('Edge cap',(s*1.104,-.038,1.374),(.032,.056,2.701),p.edge,.006)['slide']=s
  B('Glass edge',(s*.008,-.032,1.36),(.016,.038,2.72),p.steel,.002)['slide']=s
