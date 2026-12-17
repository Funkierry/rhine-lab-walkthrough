"""Refit the 20 galleries and eight junctions of the animated master."""
from pathlib import Path
import bpy,sys,os,hashlib,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
from math import pi,sin,cos,tau,atan2,hypot
from mathutils import Vector,Matrix
import forms,arcades,finish,identity,overhead,gallery_walls
from forms import mat,Geometry
R=W/'Refit';R.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
s=bpy.context.scene
assert Path(bpy.data.filepath)==W/'Promenade.blend' and s.camera['motion_sha256']==sha(W/'motion.npz')
s.frame_set(1)
forms.M=bpy.data.materials;forms.sc=s
identity.install()
assets=['motion.npz','walk.json']
if s.get('brand_mode')=='packed' or s.get('brand_reference'):
 if sha(W/'refs'/'rhine.png')!=identity.SOURCE_SHA:
  raise ValueError('Reference PNG changed after assembly')
 assets.append('refs/rhine.png')
for f in assets:
 (R/f).parent.mkdir(exist_ok=True)
 if not (R/f).exists() or sha(W/f)!=sha(R/f):shutil.copyfile(W/f,R/f)
bpy.context.preferences.filepaths.save_version=0
g=Geometry()
cols={c.name.split()[0]:c for c in bpy.data.collections if c.name.startswith(('H','J')) and c.name[1:3].isdigit() and '接缝' not in c.name}
runs=['H%02d'%i for i in range(1,21)]+['J%02d'%i for i in range(1,9)]
old=[ob for name in runs for ob in cols[name].objects]
print('Replacing earlier gallery fittings',len(old),flush=True)
bpy.data.batch_remove(old)
for i in runs:g.collections[cols[i].name]=cols[i]
def code():return g.col.name.split()[0]
def bay(y,step):return max(0,int((y-.25)/step))
oldwall=arcades._wall
def wall(g,p,s,y,step,feature):
 if feature=='art':
  arcades._relief=lambda g,p,s,y,w:gallery_walls.relief(g,p,s,y,w,bay(y,step),code())
 oldwall(g,p,s,y,step,feature)
 gallery_walls.decorate(g,p,s,y,step,feature,bay(y,step),code())
arcades._wall=wall
def spot(g,p,loc,aim,watts,angle,soft=.075):
 lamp=bpy.data.lights.new('Wall grazer / adjustable','SPOT')
 lamp.energy=watts;lamp.shadow_soft_size=soft;lamp.spot_size=angle;lamp.spot_blend=.77
 lamp.color=[(1,.874,.665),(1.,.76,.536),(.749,.933,1.),(1,.943,.757)][p.style]
 ob=bpy.data.objects.new('Recessed light / '+code(),lamp);g.col.objects.link(ob)
 ob.matrix_world=g.transforms[-1]@Matrix.Translation(loc)@(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_matrix().to_4x4()
def paving(g,p,L):
 # Brushed border rails and joints at every second paver. Inlays are flush to 2 mm.
 dark=mat('Entry / charcoal bronze','453f34',.36,.48,.07,kind=4)
 bone=mat('Entry / oyster shell','f1e9c9',.3,.15,.11,kind=1)
 m=mat('Entry / aged gold','bf9154',.27,.64,.131,kind=4) if p.style!=2 else p.nickel
 num=max(1,round(L/1.48))
 B=g.box
 for a in (-1,1):
  B('Perimeter inlay',(a*1.132,L/2,.00026),(.078,L,.0005),dark)
  B('Brushed edging',(a*1.174,L/2,.00053),(.009,L,.001),m)
  B('Inner margin',(a*1.040,L/2,.00047),(.007,L,.00092),m)
  for j in range(1,num):
   y=L*j/num
   B('Metal tie',(a*1.135,y,.0019),(.191,.026,.001),m)
   B('Inset ceramic runner',(a*1.029,y,.0018),(.014,.115,.001),bone)
   for b in (-1,1):
    B('Rule',(a*1.23,y+.057*b,.0012),(.114,.008,.001),m)
  for y in (.314,L-.314):
   B('Escutcheon',(a*1.353,y,.0014),(.22,.096,.0024),dark,.001)
   for k in range(-2,3):
    B('Brass slat',(a*(1.353+.033*k),y,.0032),(.018,.074,.001),m)
def galleries():
 for j,(x,y,X,Y,z,style,side) in enumerate(spans,1):
  g.col=cols['H%02d'%j];L=hypot(X-x,Y-y)
  g.push((x,y,z),-atan2(X-x,Y-y));p=arcades._kit(style)
  arcades.span(g,L,style,side);count=max(1,round((L-.5)/2.89));step=(L-.5)/count
  overhead.span_detail(g,p,L,side,step,code());paving(g,p,L)
  for i in range(count):
   q=.25+(i+.5)*step
   for a in (-1,1):
    if a!=side:spot(g,p,(1.555*a,q,3.015),(a*1.91,q,1.53),62 if style!=2 else 41,1.34)
  if side and style!=2:
   for i in range(count):
    q=.25+(i+.5)*step
    spot(g,p,(side*2.29,q,2.865),(-side*.466,q+.91,.1),241,1.18,.205)
  g.pop()
  print(code(),len(g.col.objects),flush=True)
 for j,(x,y,z,sides,style) in enumerate(nodes,1):
  g.col=cols['J%02d'%j];g.push((x,y,z),0);p=arcades._kit(style)
  arcades.node(g,set(sides),style);overhead.node_detail(g,p,set(sides),code())
  for a,b in [(-1,-1),(-1,1),(1,1),(1,-1)]:
   spot(g,p,(a*1.237,b*1.237,3.01),(a*1.7,b*1.72,.57),48,1.25)
  g.pop()
galleries()

def signs():
 # Real lettering, converted to independent meshes so the project needs no font file.
 labels=[('ENTRY','ATRIUM'),('SOUTH EXIT','ATRIUM'),('ATRIUM','LOBBY'),('LOBBY','GARDEN'),('GARDEN','LIBRARY'),('LIBRARY','OFFICE'),('LIBRARY','COUNCIL'),('COUNCIL','SKYWALK'),('SKYWALK','CONTROL'),('SKYWALK','CONTROL'),('CONTROL','RESEARCH'),('CONTROL','RESEARCH'),('LAB','CORE'),('RESEARCH','AIRLOCK'),('AIRLOCK','ANNEX'),('ANNEX','TRANSIT'),('TRANSIT','ISOLATION'),('GALLERY','BIOSPHERE'),('BIOSPHERE','GALLERY'),('LOBBY','LIFT'),('LIFT','ATRIUM'),('LOBBY','PASSAGE')]
 frame=mat('Directory / champagne PVD','be9c63',.29,.56,.151,kind=4)
 ink=mat('Directory / spruce','122928',.31,.21,.052)
 face=mat('Directory / ivory','fffbdf',.34,.12,.96)
 gold=mat('Directory / amber','ffce86',.29,.12,.77)
 # Keep Blender's built-in font when Arial Bold isn't installed.
 font_path=os.environ.get('RHINE_FONT')
 if not font_path and os.environ.get('WINDIR'):
  default=Path(os.environ['WINDIR'])/'Fonts'/'arialbd.ttf'
  if default.is_file():font_path=str(default)
 font=bpy.data.fonts.load(font_path) if font_path else None
 meshes={}
 for word in sorted(set(t for pair in labels for t in pair)|set(doors)):
  d=bpy.data.curves.new('Legend','FONT');d.body=word;d.align_x='CENTER';d.align_y='CENTER'
  if font is not None:d.font=font
  d.space_character=1.11;d.resolution_u=5;d.extrude=.009
  ob=bpy.data.objects.new('Proof',d);s.collection.objects.link(ob)
  if word.isdigit():d.materials.append(bpy.data.materials[gold])
  else:d.materials.append(bpy.data.materials[face])
  meshes[word]=ob
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 made={}
 for word,ob in meshes.items():
  me=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),depsgraph=dg);me.name='Inlaid type / '+word
  assert me.polygons and me.materials
  xyz=np.array([v.co[:] for v in me.vertices]);scl=min((.177 if word.isdigit() else .823)/np.ptp(xyz[:,0]),(.095 if word.isdigit() else .075)/np.ptp(xyz[:,1]))
  me.transform(Matrix.Scale(scl,4)@Matrix.Translation(Vector(-.5*(xyz.max(0)+xyz.min(0)))))
  made[word]=me
 bpy.data.batch_remove(list(meshes.values()))
 if font is not None:bpy.data.fonts.remove(font,do_unlink=True)
 for key,(x,y,z,angle,style) in doors.items():
  if key in ('13','20','21'):continue
  g.col=next(c for c in bpy.data.collections if c.name.startswith('D'+key+' '))
  g.push((x,y,z),-math.radians(angle))
  for idx in [0,1]:
   g.push((0,0,0),idx*pi)
   text=labels[int(key)-1][1-idx]
   m=arcades._kit(2 if style==2 else 0);line=m.jade if style==2 else frame
   g.box('Brushed register',(-.913,-.201,2.814),(1.249,.016,.184),m.nickel if style==2 else frame,.005)
   g.box('Inlaid enamel',(-.913,-.212,2.814),(1.227,.012,.164),ink,.004)
   g.box('Rule',(-1.249,-.219,2.814),(.007,.002,.111),line)
   g.place('Directory / '+text,made[text],(-.783,-.220,2.814),(pi/2,0,0))
   g.place('Directory / '+key,made[key],(-1.38,-.220,2.814),(pi/2,0,0))
   for i in range(3):g.box('Air slot',(.912,-.197,2.768+i*.042),(1.084,.009,.013),ink,.002)
   g.pop()
  g.pop()
signs();finish.texture()
s.frame_set(19548);bpy.context.view_layer.update()
s.name='RHINE LAB   /   双庭环线 · 长廊精修'
s['refit']='Gallery refurbishment / 20 passages + 8 junctions'
s['refit_from']=sha(W/'Promenade.blend')
s.render.filepath='//renders/Court_'

cnt=sum(o.type=='MESH' and not o.hide_render for o in s.objects)
print('STATS',len(s.objects),cnt,len(bpy.data.materials),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(R/'Promenade.blend'),compress=True,relative_remap=False)
dump(R/'construction.json',dict(source=s['refit_from'],project=sha(R/'Promenade.blend'),meshes=cnt,removed=len(old),lights=sum(o.type=='LIGHT' for o in s.objects),motion=sha(R/'motion.npz'),passages=runs))
