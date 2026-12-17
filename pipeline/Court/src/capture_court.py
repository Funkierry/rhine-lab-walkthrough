"""Build render-only GPU buffers from the finished, single-campus .blend."""
import sys,bpy,hashlib,time,collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from plan import *
model=Path(bpy.data.filepath);dest=T/'camera';dest.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
walk=np.load(W/'motion.npz')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
construction=json.loads((W/'construction.json').read_text('utf8'))
sig=sha(model)
assert sig==construction['project']
assert s.camera['motion_sha256']==sha(W/'motion.npz')
def arr(c,n,t='f'):
 v=np.empty((len(c),3),t);c.foreach_get(n,v.ravel());return v
def base(mesh):
 mesh.calc_loop_triangles();tris=arr(mesh.loop_triangles,'vertices','i').ravel()
 loops=arr(mesh.loop_triangles,'loops','i').ravel()
 p=arr(mesh.vertices,'co')[tris];n=arr(mesh.corner_normals,'vector')[loops]
 assert len(mesh.materials)==1,(mesh.name,len(mesh.materials))
 m=mesh.materials[0];b=next(e for e in m.node_tree.nodes if e.type=='BSDF_PRINCIPLED')
 light=b.inputs['Emission Strength'].default_value if max(b.inputs['Emission Color'].default_value[:3])>.001 else 0
 return p,n,[*b.inputs['Base Color'].default_value[:3],b.inputs['Roughness'].default_value,b.inputs['Metallic'].default_value,light,m.get('kind',0),m.get('glass',0)]
def portal(code):
 if code.startswith('D'):
  i=int(code[1:3]);x,y,z,yaw,style=doors[code[1:3]]
  if i==21:z=.4
  return [x,y,z,yaw,0,style,i]
 if code.startswith('P'):
  x,y,z,yaw,style=frames[code[1:]]
  return [x,y,z,yaw,0,style,0]
 if code=='H21':return [15.94,41.201,0,90,3.06,0,0]
 if code.startswith('H'):
  x,y,X,Y,z,style,_=spans[int(code[1:])-1]
  return [x,y,z,math.degrees(math.atan2(X-x,Y-y)),math.hypot(X-x,Y-y),style,0]
 if code.startswith('J'):
  x,y,z,_,style=nodes[int(code[1:])-1];return [x,y-2,z,0,4,style,0]
 if code.startswith('L'):return [21,21.05,.4,180,4.4,3,0]
 return [0.,0.,0.,0.,0.,5,0]
zones={k:[] for k in [*ORDER,0]}
for o in s.objects:
 if o.hide_render or o.type not in ('MESH','LIGHT'):continue
 if o.parent and o.parent.name.startswith('R') and o.parent.name[1:3].isnumeric():k=int(o.parent.name[1:3])
 else:k=0
 zones[k].append(o)
report={};secs={};tot=0;logos=0
for k,objs in zones.items():
 start=time.time()
 ox,oy,oz,ya=roots.get(k,(0,0,0,0));R=mat3(ya).T;ctr=np.array([ox,oy,oz]);colors=[]
 groups=[collections.defaultdict(list) for _ in range(3)]
 static={};cnt=0;nmark=0
 for o in objs:
  tx=np.array(o.matrix_world);a=R@tx[:3,:3];b=R@(tx[:3,3]-ctr)
  if o.type=='LIGHT':
   if o.data.type=='AREA':colors.append([b.tolist(),list(o.data.color),float(o.data.energy),float(o.data.size)])
   continue
  cnt+=1;nmark+=('identity' in o)
  key=o.data.as_pointer()
  if key not in static:static[key]=base(o.data)
  x,n,pr=static[key]
  if len(x)==0:continue
  ar=np.empty((len(x),14),'f')
  ar[:,:3]=x@a.T+b;ar[:,3:6]=n@np.linalg.inv(a);ar[:,6:]=pr
  lo=ar[:,:3].min(0);hi=ar[:,:3].max(0);mid=(lo+hi)*.5
  cat=2 if pr[-1]>0 else 1 if k and -.15<hi[2]<.045 else 0
  guid=0
  if k==0:
   code=o.users_collection[0].name.split()[0]
   if code not in secs:secs[code]=[len(secs),*portal(code)]
   guid=secs[code][0]
   gate=int(o.get('gate_index',0));v=float(o.get('travel_m',0.))
   if gate:
    assert gate==secs[code][-1] and abs(v-round(v/.57)*.57)<.00001
    ar[:,:3]-=mat3(doors['%02d'%gate][3])[:,0]*v*float(walk['gate'][0,gate-1])
   token=1+32*guid+round(v/.57)+2+8*int(o.get('cab',False))+16*(cat==2)
   ar[:,13]=-token
  chunk=(guid,*(mid//4).astype(int)) if cat!=2 else (cnt,)
  groups[cat][chunk].append(ar)
 info=dict(areas=colors,room=k,count=cnt,logos=nmark,groups=[])
 for l,buckets in enumerate(groups):
  pieces=[];off=0;commands=[];bounds=[]
  for uid,bucket in buckets.items():
   ar=np.concatenate(bucket)
   low=ar[:,:3].min(0);high=ar[:,:3].max(0)
   bounds.append([low,high]);commands.append([len(ar),1,off,0,0]);off+=len(ar);pieces.append(ar)
  ar=np.concatenate(pieces) if pieces else np.empty((0,14),'f')
  assert np.all(np.isfinite(ar))
  np.save(dest/f'{k:02}_{l}.npy',ar)
  info['groups'].append(dict(objects=len(buckets),tris=off//3,bounds=np.asarray(bounds,dtype='f').tolist(),cmd=commands))
 report[k]=info;tot+=cnt;logos+=nmark
 print('ROOM',k,cnt,nmark,[p['tris'] for p in info['groups']],len(colors),round(time.time()-start,2),flush=True)
assert tot==construction['meshes'] and logos==101 and len(secs)<80,(tot,logos,len(secs))
dump(dest/'model.json',dict(source=sig,trajectory=sha(W/'motion.npz'),zones=report,sections=secs,objects=tot,logos=logos))
print('READY',tot,logos,len(secs),flush=True)
