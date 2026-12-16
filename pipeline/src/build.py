"""Build a room in metres, and save its editable collection and the triangle stream."""
import bpy, sys, os, importlib, json, math, time
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'src'))
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('room',type=int,choices=(*range(1,12),13))
 args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
 (P/'scenes').mkdir(exist_ok=True)
 bpy.ops.wm.read_factory_settings(use_empty=True)
from forms import *
bpy.context.preferences.filepaths.save_version=0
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
  if k==2:
   cent.append((lo+hi)*.5);cmd.append([len(ar),1,off,0,0]);off+=len(ar)
  groups[k].append(ar)
 data=[np.concatenate(g) if g else np.zeros((0,14),'f') for g in groups]
 assert all(np.isfinite(q).all() for q in data)
 low=np.min(extents,axis=0);high=np.max(extents,axis=0)
 np.savez(path,*data,centers=np.array(cent,'f'),cmd=np.array(cmd,'u4'))
 return dict(tris=[len(q)//3 for q in data],bounds=[low.tolist(),high.tolist()],mesh_count=len(cache))
def build(k):
 rid='room%02d'%k
 mod=importlib.import_module(rid)
 s=bpy.context.scene;s.name=rid;g=Geometry();mod.build(g)
 assert len(g.transforms)==1
 c=bpy.data.collections.new('R%02d'%k);s.collection.children.link(c)
 for col in list(s.collection.children):
  if col==c:continue
  c.children.link(col);s.collection.children.unlink(col)
 lights=bpy.data.collections.new('R%02d | Lighting'%k);c.children.link(lights)
 for i,(pos,rgb,e,size) in enumerate(mod.LIGHTS):
  l=bpy.data.lights.new('L%02d.%02d'%(k,i),'AREA');l.energy=e;l.shape='DISK';l.size=size;l.color=color3(rgb)
  o=bpy.data.objects.new(l.name,l);o.location=pos;lights.objects.link(o)
 s.world=bpy.data.worlds.new('Gallery');s.world.color=(.12,.125,.13)
 s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 bpy.context.view_layer.update()
 file=P/'scenes'/rid
 report=export(s.objects,file.with_suffix('.npz'))
 report.update(room=k,objects=len(s.objects),lights=mod.LIGHTS,cams=mod.CAMS)
 file.with_suffix('.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
 bpy.ops.wm.save_as_mainfile(filepath=str(file.with_suffix('.blend')),compress=True)
 print(rid,report['tris'],report['bounds'],report['objects'],flush=True)
if __name__=='__main__':build(args.room)
