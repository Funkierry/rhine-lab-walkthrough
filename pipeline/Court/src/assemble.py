"""Build the fixed campus using Blender 5, without external links."""
from pathlib import Path
import bpy,sys,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
from mathutils import Vector,Matrix
from math import atan2,hypot,pi,radians
import forms,bridges,identity,cut,arcades,grounds,crowns,finish
from views import shots
from forms import Geometry,mat
with np.load(W/'motion.npz') as data:
    eye,aim,focus,gates,dz=[data[k] for k in ('eye','aim','focus','gate','dz')]
motion_sha=hashlib.sha256((W/'motion.npz').read_bytes()).hexdigest()
walk=json.loads((W/'walk.json').read_text('utf8'))
def collection(parent,label):
    co=bpy.data.collections.new(label);parent.children.link(co)
    return co
def null(co,label,loc=(0,0,0),angle=0.,parent=None):
    ob=bpy.data.objects.new(label,None)
    co.objects.link(ob);ob.empty_display_type='PLAIN_AXES';ob.empty_display_size=.145
    ob.parent=parent;ob.location=loc;ob.rotation_euler[2]=-math.radians(angle)
    return ob
def curve(owner,path,frames,values,axis=0,constant=False):
    # Bootstrap the correct Blender 5 action slot. Use bulk arrays to fill long curves.
    vals=np.asarray(values)
    assert len(frames)==len(vals) and np.all(np.diff(frames)>0)
    if vals.ndim==1:vals=vals[:,None]
    idx=axis if vals.shape[1]==1 else -1
    owner.keyframe_insert(data_path=path,frame=1,index=idx)
    bag=owner.animation_data.action.layers[0].strips[0].channelbag(owner.animation_data.action_slot)
    channels=sorted([f for f in bag.fcurves if f.data_path==path and (idx<0 or f.array_index==idx)],key=lambda f:f.array_index)
    assert len(channels)==vals.shape[1]
    for col,fc in enumerate(channels):
        pts=fc.keyframe_points
        pts.add(len(frames)-1)
        values=np.column_stack([np.asarray(frames)+1,vals[:,col]]).astype('f')
        pts.foreach_set('co',values.ravel())
        for key in pts:key.interpolation='CONSTANT' if constant else 'LINEAR'
        fc.update()
def anim_samples(values,step=3):
    moving=np.flatnonzero(np.abs(np.diff(values))>1e-11)
    if len(moving)==0:return np.array([0,N-1])
    starts=moving[np.flatnonzero(np.r_[True,np.diff(moving)>1])]
    ends=moving[np.flatnonzero(np.r_[np.diff(moving)>1,True])]+1
    return np.unique(np.r_[0,moving[::step],starts,ends,N-1])
def pose_camera(s):
    co=collection(s.collection,'00  ·  步行摄影机')
    lens=bpy.data.cameras.new('20.6 mm  /  f6.3')
    lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.;lens.lens=MM
    lens.clip_start=.035;lens.clip_end=310.;lens.display_size=.18
    lens.dof.use_dof=True;lens.dof.aperture_fstop=6.3;lens.dof.aperture_blades=9
    cam=bpy.data.objects.new('POV  ·  全程单机位',lens);co.objects.link(cam);cam.rotation_mode='QUATERNION'
    s.camera=cam
    samples=np.unique(np.r_[np.arange(0,N,4),N-1])
    rot=[];prev=None
    for i in samples:
        q=Vector(aim[i]-eye[i]).to_track_quat('-Z','Y')
        if prev is not None and prev.dot(q)<0:q.negate()
        rot.append(tuple(q));prev=q.copy()
    curve(cam,'location',samples,eye[samples])
    curve(cam,'rotation_quaternion',samples,np.asarray(rot))
    curve(lens,'dof.focus_distance',samples,focus[samples],axis=-1)
    cam['sample_step']=4
    cam['motion_sha256']=motion_sha

    for i,(name,f) in enumerate(walk['sections']):
        s.timeline_markers.new('%02d   %s'%(i+1,name),frame=int(f))
    return cam
def tuck(g,parent):
    parent.children.link(g.col);forms.sc.collection.children.unlink(g.col)
def lamp(g,label,xyz,power,size,rgb=(1.,.899,.724),target=None):
    l=bpy.data.lights.new(label,'AREA');l.energy=power;l.size=size;l.shape='DISK';l.color=rgb
    o=bpy.data.objects.new(label,l);g.col.objects.link(o);o.location=xyz
    if target:o.rotation_euler=(Vector(target)-Vector(xyz)).to_track_quat('-Z','Y').to_euler()
    return o
def load_wing(parent,k):
    with bpy.data.libraries.load(str(W/'data'/f'R{k:02}.blend'),link=False) as (db,out):
        out.collections=['Wing_%02d'%k]
    col=out.collections[0]
    parent.children.link(col);col.name=f'R{k:02}  ·  '+names[k]
    items=list(col.all_objects)
    org=null(col,'R%02d  |  %s'%(k,names[k]),roots[k][:3],roots[k][3])
    for ob in items:
        if not ob.parent:ob.parent=org
    print('Wing',k,len(items),flush=True)
def shaft(g,co,cab):
    g.group('L01  ·  胡桃木轿厢');tuck(g,co)
    g.push((21,21.05,.4),pi);bridges.hall(g,4.4,3);g.pop()
    lamp(g,'Cabin lantern',(21,18.85,3.25),155.,2.1)
    for ob in g.col.objects:ob.parent=cab;ob['cab']=True
    g.group('L02  ·  电梯井');tuck(g,co);B=g.box;p=bridges._finish(3)
    for i in [-1,1]:
        B('Shaft returns',(21+i*2.096,18.85,4.33),(.167,4.99,8.58),p.steel,.026)
        B('Track',(21+i*1.965,18.85,4.33),(.064,.22,8.48),p.dark)
    B('Cab buffer',(21,18.85,.123),(4.152,5.19,.22),p.dark)
    B('Shaft coping',(21,18.85,8.703),(4.39,5.24,.2),p.edge,.028)
    B('Head wall',(21,21.395,6.204),(4.08,.17,4.86),p.case)
    B('Riser wall',(21,16.304,2.51),(4.08,.17,4.86),p.steel)
    B('Landing head',(21,16.304,8.489),(4.08,.17,.32),p.case)
def gate(g,parent,cab,key,d,portal=False,landing=False):
    x,y,z,ang,style=d
    car=key in ('20','21') and not landing
    face=-1 if key=='20' else 1
    if landing:y-=face*.52
    g.group(('P' if portal else 'D')+key+'  ·  '+('敞口' if portal else '楼层门' if landing else '轿门' if car else '分流捷径' if key=='22' else '气密玻璃' if style==4 else '感应门'))
    tuck(g,parent)
    if style==4:cut.shield(g)
    else:bridges.door(g,style)
    p=bridges._finish(style if style!=4 else 1);B=g.box
    if style!=4:
        B('Portal cornice',(0,0,3.205),(4.012,.268,.414),p.case,.01)
        for sign in [-1,1]:
            B('Casing',(sign*1.949,0,1.498),(.105,.26,3.012),p.case,.006)
            B('Shadow line',(0,sign*.136,3.043),(3.796,.01,.026),p.dark,.002)
    if portal:
        bpy.data.batch_remove([o for o in g.col.objects if o.get('slide')])
    else:
        ink=mat('RL | Evergreen enamel','17382e',.305,.19,.068)
        ivory=mat('RL | Luminous inlay','fff2ca',.37,.17,.93)
        if style==4:
            for sign in [-1,1]:
                B('Screen-printed backing',(sign*.353,-.032,1.416),(.706,.038,.813),ink,.004)['slide']=sign
        for sign in [-1,1]:
            if landing and sign!=face or car and sign==face:continue
            yy=-.032+sign*.020 if style==4 else -.046+sign*.043
            marks=identity.split_mark(g,'D'+key+(' · 内' if sign>0 else ' · 外'),(0,yy,1.49),1.22 if style==4 else .916,ivory if style in (3,4) else ink,pi if sign==1 else 0.)
            for ob in marks:
                ob.scale.y=.19;ob['slide']=-sign*int(ob['identity_half'])
    items=list(g.col.objects);rates={}
    org=null(g.col,'Portal '+key+(' · landing' if landing else ''),(x,y,.4 if car else z),ang,cab if car else None)
    for ob in items:
        if car:ob['cab']=True
        if landing:ob['landing']=True
        rate=float(ob.get('slide',0.))
        if rate:
            travel=rate*1.14;ob['gate_index']=int(key);ob['travel_m']=travel
            if rate not in rates:
                leaf=null(g.col,'D'+key+' | %+.2f'%rate,parent=org);rates[rate]=leaf
                v=gates[:,int(key)-1];f=anim_samples(v)
                curve(leaf,'location',f,v[f]*travel)
            ob.parent=rates[rate]
        else:ob.parent=org
def shortcut(g,co):
    g.group('H21  ·  前厅四阶');tuck(g,co);p=bridges._finish(0);B=g.box
    g.push((15.94,41.201,0),-pi/2)
    B('Sill',(0,.25,-.09),(4.,.5,.18),p.stone)
    for j in range(4):
        h=.10*(j+1);L=.435 if j<3 else 1.255;y=.5+.435*j
        B('Honed step',(0,y+L/2,h-.232),(4.,L,.464),p.stone,.008)
        B('Inset nosing',(0,y+.044,h),(3.81,.021,.002),p.brass)
        B('Recess line',(0,y-.001,h-.033),(3.56,.003,.011),p.band)
    B('Plenum',(0,1.53,3.493),(4.,3.06,.174),p.pale)
    for u in (-1,1):
        B('Wainscot',(u*1.94,1.53,1.7),(.138,3.06,3.48),p.pale)
        B('Wall light',(u*1.62,1.53,3.401),(.094,3.018,.016),p.glow,.003)
        g.tube('Rail',[(u*1.68,y,z) for y,z in [(.273,.918),(.47,.918),(1.81,1.238),(2.85,1.238)]],.034,p.brass,18)
        for y,z in [(.398,.918),(1.985,1.238),(2.793,1.238)]:g.rod('Standoff',(u*1.69,y,z),(u*1.89,y,z),.018,p.steel)
    g.pop()
    lamp(g,'Shortcut',(17.5,41.201,3.274),90.,1.72)
def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;forms.sc=s;forms.M=bpy.data.materials
    identity.install();g=Geometry()
    s.name='RHINE LAB   /   双庭环线'
    s.unit_settings.system='METRIC';s.frame_start=1;s.frame_end=N;s.render.fps=FPS;s.render.fps_base=1.
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.engine='CYCLES';s.cycles.samples=40;s.cycles.use_denoising=True;s.cycles.max_bounces=8;s.cycles.transparent_max_bounces=12
    s.cycles.sample_clamp_indirect=5.;s.cycles.diffuse_bounces=3
    s.render.image_settings.file_format='PNG';s.render.filepath='//renders/Walk_'
    s.world=bpy.data.worlds.new('Pale sky');s.world.color=(.48,.58,.69)
    s.view_settings.view_transform='AgX';s.view_settings.exposure=-1.48
    s.view_settings.look='AgX - Medium High Contrast'
    cam=pose_camera(s)
    rooms=bpy.data.collections.new('01  ·  主体建筑')
    lines=collection(s.collection,'02  ·  水平交通')
    gateset=collection(s.collection,'03  ·  门厅与感应门')
    tower=collection(s.collection,'04  ·  垂直交通')
    park=collection(s.collection,'05  ·  屋面与庭园')
    for k in sorted(ORDER,key=lambda i:-(W/'data'/f'R{i:02}.blend').stat().st_size):load_wing(rooms,k)
    for j,(x,y,X,Y,z,style,side) in enumerate(spans,1):
        g.group(f'H{j:02}  ·  '+['公共连廊','木饰面廊','实验区气闸','温室回廊'][style]);tuck(g,lines)
        g.push((x,y,z),-atan2(X-x,Y-y));arcades.span(g,hypot(X-x,Y-y),style,side);g.pop()
    for j,(x,y,z,sides,style) in enumerate(nodes,1):
        g.group(f'J{j:02}  ·  '+sides);tuck(g,lines)
        g.push((x,y,z),0);arcades.node(g,set(sides),style);g.pop()
    g.group('H20  ·  连桥接缝');tuck(g,lines)
    p=bridges._finish(0)
    g.box('Expansion joint',(9.195,14.65,4.953),(.156,3.997,.062),p.edge,.005)
    g.box('Threshold flutes',(9.195,14.65,4.985),(.048,3.99,.003),p.steel)
    shortcut(g,lines)
    cab=null(tower,'Elevator travel')
    f=anim_samples(dz);curve(cab,'location',f,dz[f],axis=2)
    shaft(g,tower,cab)
    for key,d in doors.items():gate(g,tower if key in ('20','21') else gateset,cab,key,d)
    for key in ('20','21'):gate(g,tower,cab,key,doors[key],landing=True)
    for key,d in frames.items():gate(g,gateset,cab,key,d,True)
    print('Door systems in place',flush=True)
    grounds.build(g);crowns.build(g);finish.thresholds(g)
    for key,col in g.collections.items():
        if key.startswith('SITE'):park.children.link(col);s.collection.children.unlink(col)
    g.group('SITE   07 · 上午日光');tuck(g,park)
    sun=bpy.data.lights.new('South west daylight','SUN');sun.energy=2.74;sun.color=(1.,.904,.716);sun.angle=.099
    ob=bpy.data.objects.new('South west daylight',sun);g.col.objects.link(ob);ob.rotation_euler=Vector((.47,.53,-.77)).to_track_quat('-Z','Y').to_euler()
    s.collection.children.link(rooms)
    finish.envelope(g);tuck(g,park)
    # Relief geometry lives in identity.py. A matching source image is optional.
    source = W/'refs'/'rhine.png'
    s['brand_mode'] = 'vector-only'
    if source.is_file():
        if hashlib.sha256(source.read_bytes()).hexdigest() != identity.SOURCE_SHA:
            raise ValueError('refs/rhine.png does not match the relief source in identity.py')
        im = bpy.data.images.load(str(source))
        im.use_fake_user = True
        im.pack()
        im.filepath = '//refs/rhine.png'
        s['brand_mode'] = 'packed'
        s['brand_reference'] = identity.SOURCE_SHA
    else:
        print('Using procedural reliefs. No reference PNG supplied or packed.', flush=True)
    txt=bpy.data.texts.new('00 · 导览说明')
    txt.write('双庭环线   /   RHINE·LAB\n\n镜头在实景米制坐标中运动，首尾共用一座树庭。\nD06 与 D17 各有两次开合。D22 为前厅常开捷径。\nR 是房间，H 是连廊，J 是转角或分岔，D 是滑门。\n搜索 RL / 找到可编辑浮雕，门扇的 L 和 R 是从标志正面看的左右。\n\n'+'\n'.join('%5d    %s'%(f,label) for label,f in walk['sections']))
    s['lift_travel_m']=RISE
    finish.texture()
    stills=collection(s.collection,'06  ·  建筑摄影机')
    for name,(xyz,look,mm) in shots.items():
        op=bpy.data.cameras.new('Lens / '+name);op.sensor_fit='HORIZONTAL';op.sensor_width=36.;op.lens=mm
        op.clip_end=700.;op.display_size=.19
        a=bpy.data.objects.new('STILL / '+name,op);stills.objects.link(a)
        a.location=xyz;v=Vector(look)-Vector(xyz);a.rotation_euler=v.to_track_quat('-Z','Y').to_euler()
        op.dof.focus_distance=v.length;op.dof.use_dof=name!='sky';op.dof.aperture_fstop=7.1
    s.camera=cam
    s.frame_set(2112);bpy.context.view_layer.update()
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.clip_end=800.;sp.clip_start=.026;sp.region_3d.view_perspective='CAMERA'
    print('STATS',len(s.objects),len(bpy.data.materials),sum(1 for o in s.objects if 'identity' in o),flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'Promenade.blend'),compress=True)
if __name__=='__main__':assemble()
