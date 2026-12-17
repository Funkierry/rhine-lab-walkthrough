"""Adapt the existing rooms without modifying earlier edits."""
import sys,bpy,hashlib,importlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from plan import *
import forms,bridges,identity,cut
from forms import Geometry,Vector
from math import pi
def patch(k):
 src=(P/'src'/f'room{k:02}.py').read_text('utf-8-sig')
 if k==1:
  src=src.replace('g.push((-.762,.446,0),0)','g.push((-.762,-2.545,0),0)').replace('(0,-.341,1.883)','(0,-.266,1.883)').replace('for y in [-6.983,-.379,6.016]','for y in [-6.983,6.016]').replace("   g.logo('Ceramic frit',(0,-.292,1.883),1.265,key)","").replace("g.logo('Vestibule insignia',(0,-11.392,1.963),1.26,cold,pi)","g.logo('Vestibule insignia',(-3.15,-11.48,1.98),1.32,brown,pi)")
 if k==4:
  src=src.replace("for a in (1.049,2.135)","for a in (1.277,2.135)")
  src=src.replace("  g.box('Springing block',","  if j not in (6,22):g.box('Springing block',")
  src=src[:src.index(' # A continuous pair of diffusers')]+"""
 g.box('Dark bronze signboard',(0,-4.196,2.82),(3.1,.114,1.99),soffit,.051)
 for u in (-1,1):
  g.box('Sign return',(u*1.50,-3.76,2.82),(.066,.81,1.84),copper,.008)
  g.box('Reveal',(u*1.515,-4.256,2.82),(.021,.018,1.897),copper,.004)
 g.logo('Concierge',(0,-4.257,2.963),2.78,light)
 """+src[src.index("g.cyl('Reception core'"):]
  # Second shaft on the distal side became a return wall with a luminous relief.
  src=src.replace(" g.pop()\n g.push((-.33,14.71,0),0)"," g.logo('Gallery terminal',(14.5,-.438,6.62),1.58,light)\n g.pop()\n g.push((-.33,14.71,0),0)")
 if k==6:
  src=src.replace('for q in [1,3]:g.logo','for q in [1,2,3]:g.logo').replace(" g.tube('Frost mark',pts,.026,frost,10)","")
  src=src[:src.index(" g.push((-1.25,7.341,0),0)")]+src[src.index(" g.group('06.3"):]
 if k==9:
  src=src.replace('(1.563,yy+.187,1.484)','(1.563,yy+.187,1.549)')
 env={'__name__':'room_mod_%02d'%k}
 exec(compile(src,'room%02d.py'%k,'exec'),env)
 g=Geometry();env['build'](g)
 g.group('R%02d · Lighting'%k)
 for i,(pos,rgb,e,size) in enumerate(env['LIGHTS']):
  l=bpy.data.lights.new('L%02d.%02d'%(k,i),'AREA');l.energy=e;l.size=size;l.shape='DISK';l.color=forms.color3(rgb)
  o=bpy.data.objects.new(l.name,l);o.location=pos;g.col.objects.link(o)
def build(k):
 base=P/'scenes'/f'room{k:02}.blend'
 redraw=k in (1,4,6,9)
 if redraw:bpy.ops.wm.read_factory_settings(use_empty=True)
 else:bpy.ops.wm.open_mainfile(filepath=str(base),load_ui=False,use_scripts=False)
 s=bpy.context.scene;forms.sc=s;forms.M=bpy.data.materials;identity.install()
 if redraw:patch(k)
 bpy.context.preferences.filepaths.save_version=0
 bpy.context.view_layer.update()
 objs=list(s.objects)
 if k==8:
  for ob in objs:
   if ob.type=='MESH' and ob.name.startswith(('Broad serrated blade','Rhizome bundle','Leaf veins')):
    x,y,z=ob.matrix_world@(sum((Vector(c) for c in ob.bound_box),Vector())/8)
    if x>13.25 and abs(y+11.55)<2.24:ob.hide_render=True
 for lo,hi in trims.get(k,[])+holes[k]:
  cut.cavity(objs,np.eye(4),lo,hi)
 kill=[x for x in objs if x.hide_render or x.type=='CAMERA' or (x.type=='LIGHT' and ((k==3 and x.location.x<-11) or (k==9 and not -12<x.location.y<4) or (k==2 and not -9<x.location.y<5)))]
 if kill:bpy.data.batch_remove(kill)
 bpy.context.view_layer.update()
 root=bpy.data.collections.new('Wing_%02d'%k);s.collection.children.link(root)
 for c in list(s.collection.children):
  if c!=root:root.children.link(c);s.collection.children.unlink(c)
 for ob in list(s.collection.objects):root.objects.link(ob);s.collection.objects.unlink(ob)
 root['source_scene_sha256']=hashlib.sha256(base.read_bytes()).hexdigest()
 root['space_id']=k
 s.render.filepath='//checks/'
 s.name=names[k]
 dest=W/'data'/f'R{k:02}.blend'
 dest.parent.mkdir(exist_ok=True)
 bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
 print('ADAPTED',k,len(s.objects),[x.name for x in s.objects if 'identity' in x],flush=True)
if __name__=='__main__':
 args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
 for k in [int(i) for i in args] or ORDER:build(k)
