"""Carve sockets into working copies of the editable sets and insert rail modules."""
import bpy,bmesh,numpy as np,sys,math,time,json,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from layout import *
import forms,bridges,trim
from forms import Geometry,mat,Vector
def export(objs,path):
 cache={};groups=[[],[],[]];cent=[];cmd=[];off=0;extents=[]
 for o in objs:
  if o.type!='MESH' or o.hide_render:continue
  me=o.data;key=me.as_pointer()
  if key not in cache:
   m=me.materials[0];b=m.node_tree.nodes.get('Principled BSDF')
   me.calc_loop_triangles()
   def arr(col,name,typ='f'):
    ar=np.empty((len(col),3),typ);col.foreach_get(name,ar.ravel());return ar
   x=arr(me.vertices,'co');n=arr(me.corner_normals,'vector')
   vs=arr(me.loop_triangles,'vertices','i');ns=arr(me.loop_triangles,'loops','i')
   opts=[*b.inputs['Base Color'].default_value[:3],b.inputs['Roughness'].default_value,b.inputs['Metallic'].default_value,b.inputs['Emission Strength'].default_value if max(b.inputs['Emission Color'].default_value[:3])>.001 else 0.,m.get('kind',0),m.get('glass',0)]
   cache[key]=x[vs.ravel()],n[ns.ravel()],opts
  x,n,pr=cache[key]
  if not len(x):continue
  tx=np.array(o.matrix_world,dtype='f')
  ar=np.empty((len(x),14),'f');ar[:,:3]=x@tx[:3,:3].T+tx[:3,3];ar[:,3:6]=n@np.linalg.inv(tx[:3,:3]);ar[:,6:]=pr
  lo,hi=ar[:,:3].min(0),ar[:,:3].max(0)
  extents.extend([lo,hi])
  k=2 if pr[-1]>.0 else 1 if hi[2]<.045 and hi[2]>-.15 else 0
  if "link_id" in o:
   code=100+20*o['link_id']+6*o['end_id']+round(o.get('slide',0)*2)+2
   ar[:,13]=-code-(400 if k==2 else 0)
   if k!=2:k=0
  if k==2:
   cent.append((lo+hi)*.5);cmd.append([len(ar),1,off,0,0]);off+=len(ar)
  groups[k].append(ar)
 data=[np.concatenate(g) if g else np.zeros((0,14),'f') for g in groups]
 assert all(np.isfinite(q).all() for q in data)
 low=np.min(extents,axis=0);high=np.max(extents,axis=0)
 np.savez(path,*data,centers=np.array(cent,'f'),cmd=np.array(cmd,'u4'))
 return dict(tris=[len(q)//3 for q in data],bounds=[low.tolist(),high.tolist()],mesh_count=len(cache))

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
def fabricate(i):
 k=ORDER[i];ref=4 if k==14 else k
 path=P/f'scenes/room{ref:02}'
 bpy.ops.wm.open_mainfile(filepath=str(path.with_suffix('.blend')),load_ui=False,use_scripts=False)
 bpy.context.preferences.filepaths.save_version=0
 s=bpy.context.scene;forms.sc=s;forms.M=bpy.data.materials
 objs=list(s.objects);g=Geometry();es=entries(i);s.name=name(i)
 src=json.loads(path.with_suffix('.json').read_text('utf8'))
 if k==8:
  for ob in objs:
   if ob.type=='MESH' and ob.name.startswith(('Broad serrated blade','Rhizome bundle','Leaf veins')):
    x,y,z=(ob.matrix_world@(sum((Vector(c) for c in ob.bound_box),Vector())/8))
    if x>13.25 and abs(y+11.55)<2.24:ob.hide_render=True;ob.hide_set(True)
 # Same atrium architecture on both visits.
 for j,h in enumerate(es):
  a=h['yaw'];L=h['L'];pt=h['org'];edge=h['edge'];style=h['style'];end=h['head']
  F=np.eye(4);F[:3,:3]=matrix(a);F[:3,3]=pt
  if edge==12:
   cavity(objs,F,(-1.91,-.242,-.002),(1.91,.242,3.013))
  else:
   cavity(objs,F,(-1.879,-.105,-.012),(1.879,L+.105,3.01))
   if edge==11 and end:cavity(objs,F,(-1.902,-.19,-4.73),(1.902,L+.09,.045))
   if k==8 and not end:cavity(objs,F,(-1.936,-1.38,.011),(1.936,.1,3.02))
   depth={(3,False):.94,(6,False):1.16,(6,True):.91,(8,False):1.45,(7,False):.70,(13,True):.48,(13,False):1.11,(10,False):.8,(5,False):.79,(9,False):.45}.get((k,end),.32)
   cavity(objs,F,(-1.152,L-.1 if end else -depth,.012),(1.152,L+depth if end else .1,2.53))
  g.push(pt,-math.radians(a))
  def batch(tag,fn,at=0):
   group='Link %02d.%d / '%(edge+1,at)+tag
   g.group(group);fn()
   for ob in list(g.col.objects):
    if tag=='Open frame' and 'slide' in ob:
     bpy.data.objects.remove(ob,do_unlink=True);continue
    ob['link_id']=j;ob['end_id']=at
  if edge==12:batch('Glass barrier',lambda:shield(g))
  else:
   g.group('Link %02d / Well'% (edge+1));trim.dress(g,h,k)
   batch('Car' if style==3 else 'Concourse',lambda:bridges.hall(g,L,style))
   batch('Automatic door' if h['pair'] else 'Open frame',lambda:(bridges.door(g,style),trim.motif(g,h,0)))
   g.push((0,L,0),0)
   batch('Automatic door',lambda:(bridges.door(g,style),trim.motif(g,h,1)),1)
   g.pop()
   g.group('Link %02d / Downlights'%(edge+1))
   for m in (.26,.74):
    l=bpy.data.lights.new('Bridge diffuser','AREA');l.energy=560;l.size=2.7;l.shape='DISK';l.color=forms.color3('fff4dc' if style in (0,3) else 'f1fcff')
    ob=bpy.data.objects.new(l.name,l);ob.matrix_world=g.transforms[-1].copy();ob.location=Vector(pt)+Vector(matrix(a)@np.array([0.,L*m,2.76]));g.col.objects.link(ob)
    ob['link_id']=j;ob['end_id']=0
  g.pop()
 bpy.context.view_layer.update()
 dst=W/'data'/name(i)
 rep=export(s.objects,dst.with_suffix('.npz'))
 rep.update(dict(room=ref,stage=i,lights=src['lights'],cams=src['cams'],portals=es))
 jdump(dst.with_suffix('.json'),rep)
 s.render.filepath='//frames/'
 bpy.ops.wm.save_as_mainfile(filepath=str(dst.with_suffix('.blend')),compress=True)
 print('BUILT',name(i),k,len(s.objects),rep['tris'],flush=True)
if __name__=='__main__':
 indices=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 if any(not x.isdecimal() or int(x)>=13 for x in indices):raise ValueError('Expected stage numbers from 0 through 12.')
 for i in (list(map(int,indices)) or range(13)):fabricate(i)
