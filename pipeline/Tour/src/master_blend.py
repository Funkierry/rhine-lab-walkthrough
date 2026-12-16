"""Assemble and verify the 240-second Promenade camera stage in Blender.
Run blender -b --factory-startup --python-exit-code 5 -P master_blend.py
Supply -- --check for verification of an existing Promenade.blend without changing it.
Blender keys count from 1. Motion samples count from 0.
"""
from pathlib import Path
import bpy,sys,math,json,hashlib,numpy as np
from mathutils import Vector,Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import W,T,N,FPS,TITLES,ORDER,MM,ROOTS,entries,RISE,matrix,name,jdump
DST=W/'Promenade.blend'
RPT=W/'assembly.json'
def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as fp:
        for block in iter(lambda:fp.read(1<<20),b''):h.update(block)
    return h.hexdigest()
def stage_file(i):return W/'data'/(name(i)+'.blend')
def sources():
    filenames=[stage_file(i) for i in range(13)]+[W/'motion.npz',W/'src'/'master_blend.py',W/'src'/'layout.py']
    return {p.relative_to(W).as_posix():digest(p) for p in filenames}
manifest=sources()
with np.load(W/'motion.npz') as data:
    eye,aim,focus,seg,gates,lift,dz=[data[k] for k in ('eye','aim','focus','seg','state','lift','dz')]
assert len(eye)==N and gates.shape==(N,13,2)
cuts=np.r_[0,np.flatnonzero(np.diff(seg))+1,N]
assert len(cuts)==14 and list(seg[cuts[:-1]])==list(range(13))
motion_sha=manifest['motion.npz']
stage_rows=[]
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
    samples=np.unique(np.r_[np.arange(0,N,6),cuts[:-1],cuts[1:]-1])
    rot=[];prev=None
    for i in samples:
        q=Vector(aim[i]-eye[i]).to_track_quat('-Z','Y')
        if prev is not None and prev.dot(q)<0:q.negate()
        rot.append(tuple(q));prev=q.copy()
    curve(cam,'location',samples,eye[samples])
    curve(cam,'rotation_quaternion',samples,np.asarray(rot))
    curve(lens,'dof.focus_distance',samples,focus[samples],axis=-1)
    cam['sample_step']=6
    cam['motion_sha256']=motion_sha
    for i,f in enumerate(cuts[:-1]):
        m=s.timeline_markers.new('%02d   %s'%(i+1,TITLES[i]),frame=int(f)+1);m.camera=cam
def append_station(s,i):
    k=ORDER[i];ref=4 if k==14 else k
    rec=ROOTS[i];es=entries(i);label=name(i)
    lo,hi=map(int,cuts[i:i+2])
    co=collection(s.collection,label+'   '+TITLES[i])
    rigs=collection(co,label+' / 控制器')
    root=null(rigs,label+'  ·  场景定位',rec['org'],rec['yaw'])
    root['station']=i;root['from']=lo+1;root['through']=hi
    # A jump on the root keeps all mesh objects directly editable. No per-mesh visibility drivers.
    # Each inactive station is parked at its own elevation outside the camera's clipping range.
    hold=np.array(sorted(set([0,lo,min(N-1,hi),N-1])))
    height=float(rec['org'][2])
    curve(root,'location',hold,np.where(seg[hold]==i,height,height-1150.-i*395.),axis=2,constant=True)
    path=stage_file(i);src='R%02d'%ref
    with bpy.data.libraries.load(str(path),link=False) as (names,target):
        assert src in names.collections
        original_count=len(names.objects)
        target.collections=[src,*sorted(n for n in names.collections if n.startswith('Link '))]
    groups=target.collections
    assert len(groups)>=1+sum(1 if h['edge']==12 else 4 for h in es)
    # All nested room collections come from the top-level Rnn only.
    members=[]
    for sub in groups:
        co.children.link(sub)
        members.extend(list(sub.all_objects))
    assert len({o.as_pointer() for o in members})==len(members)==original_count,(label,len(members),original_count)
    bad=set(o.as_pointer() for o in members if o.hide_render)
    obs=[o for o in members if o.as_pointer() not in bad]
    discarded=[o for o in members if o.as_pointer() in bad]
    for ob in discarded:bpy.data.objects.remove(ob,do_unlink=True)
    links=[];slides={};inverse={};saved=set()
    for j,h in enumerate(es):
        edge=h['edge'];key='%s  ·  L%02d'%(label,edge+1)
        kind='轿厢' if edge==11 else '玻璃隔断' if edge==12 else '连廊'
        link=null(rigs,key+'  '+kind,h['org'],h['yaw'],root)
        link['edge']=edge;link['edge_slot']=j;link['station_id']=i
        if edge==11:
            idx=anim_samples(dz)
            curve(link,'location',idx,h['org'][2]+dz[idx]-(RISE if h['head'] else 0.),axis=2)
        links.append(link)
        inverse[(j,None,None)]=Matrix.Rotation(math.radians(h['yaw']),4,'Z')@Matrix.Translation(-Vector(h['org']))
    for ob in obs:
        assert ob.parent is None
        if 'link_id' not in ob:
            ob.parent=root
            continue
        j=int(ob['link_id']);h=es[j];edge=h['edge'];side=int(ob['end_id'])
        rate=float(ob.get('slide',0))
        key=(j,side,rate) if rate else (j,None,None)
        if rate and key not in slides:
            part=('左' if rate<0 else '右')+('主扇' if abs(rate)>.8 else '从扇')
            title='%s  ·  L%02d.%s  %s'%(label,edge+1,'B' if side else 'A',part)
            leaf=null(rigs,title,(0.,h['L']*side,0.),0.,links[j])
            leaf['edge']=edge;leaf['leaf_rate']=rate;leaf['gate_side']=side;leaf['station_id']=i
            state=gates[:,edge,side];idx=anim_samples(state)
            assert max(state)>.99,(i,j,side)
            curve(leaf,'location',idx,1.14*rate*state[idx],axis=0)
            slides[key]=leaf
            inverse[key]=Matrix.Translation((0.,-h['L']*side,0.))@inverse[(j,None,None)]
        # The original mesh's local transform is untouched. Its inverse bind matrix
        # cancels the rigid socket transform at rest, preserving the station coordinates.
        sample=(key,ob.type)
        if sample not in saved:
            ob['rest_xyz']=list(ob.location);ob['test_station']=i
            saved.add(sample)
        ob.parent=slides[key] if rate else links[j]
        ob.matrix_parent_inverse=inverse[key]
    row=dict(station=i+1,title=TITLES[i],first=lo+1,last=hi,source=name(i),members=len(obs),excluded=len(bad),
             fixtures=sum(ob.type=='LIGHT' for ob in obs),moving_parts=sum('slide' in ob for ob in obs),
             doors=len({(j,t) for j,t,_ in slides}),links=len(links),leaf_controls=len(slides),samples=len(saved))
    stage_rows.append(row)
    root['asset_count']=len(obs);root['excluded']=len(bad);root['source_sha256']=manifest[path.relative_to(W).as_posix()]
    print('Appended',row,flush=True)
def assemble():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene;s.name='光庭  ·  四分钟步行参观'
    s.world=bpy.data.worlds.new('Atrium');s.world.color=(.048,.052,.067)
    s.unit_settings.system='METRIC'
    s.render.fps=FPS;s.render.fps_base=1.;s.frame_start=1;s.frame_end=N;s.frame_step=1
    s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.max_bounces=7;s.cycles.transparent_max_bounces=12
    s.view_settings.view_transform='AgX'
    s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
    s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.image_settings.exr_codec='PIZ'
    s.render.filepath='//checks/visit_'
    s.sync_mode='FRAME_DROP'
    pose_camera(s)
    for i in range(len(ORDER)):append_station(s,i)
    for ar in bpy.context.screen.areas:
        if ar.type=='VIEW_3D':
            sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=0
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
            sp.clip_end=360;sp.clip_start=.025
    note=bpy.data.texts.new('00  ·  打开光庭')
    note.write('''光庭　/　第一人称步行参观
时间线 1 至 28800 帧，120 fps。小键盘 0 进入全程摄影机，时间标记可定位 13 段场景。
树庭首尾分设地面与上层。共 12 处原有空间，新增连接空间属于参观动线设计。各段在共同的通道或轿厢内部换景。非活动布景通过“场景定位”根节点的 Z 轴阶梯关键帧远移。所在场景的楼层高度以活动帧内的变换为准。
编辑方法
先定位到所需时间标记，再展开该组的“控制器”。L 编号是相邻场景配对的连接段。左右主扇和从扇各沿局部 X 轴滑动，两侧均在拍摄范围内时应同步修改相邻两段的同名控制器。L12 的整体升降曲线在“轿厢”节点的局部 Z 轴，按钮、门扇及照明随它一起升降。L13 为主实验室内部玻璃隔断。
相机使用 36 毫米横向感光面、20.6 毫米镜头和 f/6.3 光圈。每 6 帧采样世界位置、四元数和焦点距离，补齐各段首尾。几何与灯光以本地可编辑网格和对象保存，音乐及环境声见剪辑工程。F12 供 Cycles 机位检查，正式输出中的反射、调色及镜头效果由项目配套渲染程序合成。手动编辑后请另存一份，以保留改动。
''')
    s['assembly']=json.dumps(stage_rows,ensure_ascii=False)
    s.frame_set(1);bpy.context.view_layer.update()
    assert sources()==manifest,'Input changed during assembly. Rebuild the stage.'
    bpy.ops.wm.save_as_mainfile(filepath=str(DST),compress=True)
    print('Saved',DST,flush=True)


def check():
    bpy.ops.wm.open_mainfile(filepath=str(DST),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    rows=json.loads(s['assembly'])
    roots={ob['station']:ob for ob in s.objects if 'station' in ob}
    assert len(roots)==13 and len(rows)==13
    assert len(bpy.data.libraries)==0
    assert all(not ob.hide_render for ob in s.objects)
    assert s.frame_start==1 and s.frame_end==N and s.frame_step==1
    assert s.render.fps==FPS and s.render.fps_base==1.
    assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(3840,2160,100)
    cam=s.camera
    assert cam['motion_sha256']==motion_sha and abs(cam.data.lens-MM)<1e-4
    assert len([o for o in s.objects if o.type=='CAMERA'])==1
    assert len(s.timeline_markers)==13 and sorted(m.frame for m in s.timeline_markers)==(cuts[:-1]+1).tolist()
    verify=[[] for i in range(13)]
    for o in s.objects:
        if 'test_station' in o:verify[o['test_station']].append(o)
    for i,root in roots.items():
        assert root['source_sha256']==manifest[stage_file(i).relative_to(W).as_posix()]
        assert len(verify[i])==rows[i]['samples']
        assert len([o for o in root.users_collection[0].all_objects if o.type=='EMPTY'])>=1
    assert sum(o.type in ('MESH','LIGHT') for o in s.objects)==sum(r['members'] for r in rows)
    # Probe both sides of every station handover, starts, middle, ends, every track opening
    # and closure, moving assistant panels, glazing and elevator fixtures.
    checkframes=set(np.r_[cuts[:-1],cuts[1:]-1,(cuts[1:]+cuts[:-1])//2,lift[0],lift[1],(lift[0]+lift[1])//2,N//2].tolist())
    transitions=[]
    for edge in range(13):
        for side in (0,1):
            a=gates[:,edge,side];use=np.flatnonzero(a>.001)
            if not len(use):continue
            top=np.flatnonzero(a>.999)
            transitions.append([edge,side])
            checkframes.update([int((use[0]+top[0])//2),int((top[0]+top[-1])//2),int((use[-1]+top[-1])//2)])
    spread=[];cab=[];linkerr=[];active_seen=set()
    for f in sorted(checkframes):
        s.frame_set(int(f)+1);i=int(seg[f])
        assert s.camera==cam
        for j,r in roots.items():
            z=float(r.matrix_world.translation.z)
            assert abs(z-ROOTS[j]['org'][2])<.0001 if i==j else z< -950.
        u=np.array(cam.matrix_world.translation);v=np.array(cam.matrix_world.to_quaternion()@Vector((0,0,-1)))
        a=aim[f]-eye[f];a/=np.linalg.norm(a);v/=np.linalg.norm(v)
        spread.append([np.linalg.norm(u-eye[f]),math.degrees(math.acos(float(np.clip(a@v,-1.,1.)))),abs(focus[f]-cam.data.dof.focus_distance)])
        r=ROOTS[i];rot=matrix(r['yaw']);links=entries(i)
        for o in verify[i]:
            h=links[o['link_id']];j=h['edge'];side=o['end_id'];rate=float(o.get('slide',0))
            xyz=np.array(o['rest_xyz'],float)
            travel=gates[f,j,side]
            xyz+=matrix(h['yaw'])[:,0]*(1.14*rate*travel)
            if j==11:xyz[2]+=dz[f]-(RISE if h['head'] else 0.)
            exp=rot@xyz+r['org']
            dist=np.linalg.norm(exp-np.array(o.matrix_world.translation))
            linkerr.append(dist)
            if rate and travel>.5:active_seen.add((j,side))
            if j==11 and lift[0]<=f<=lift[1]:cab.append(dist)
    camera=np.max(spread,axis=0)
    print('Verify',len(checkframes),camera,len(linkerr),max(linkerr),max(cab),len(active_seen),flush=True)
    assert len(active_seen)==len(transitions)
    assert all(camera<np.array([.004,.08,.023])),camera
    assert max(linkerr)<.0025 and max(cab)<.0025
    assert sources()==manifest,'Input changed during verification.'
    report=dict(file=DST.name,sha256=digest(DST),bytes=DST.stat().st_size,frames=N,fps=FPS,seconds=N/FPS,render_size=[3840,2160],
                stations=rows,objects=len(s.objects),meshes=sum(o.type=='MESH' for o in s.objects),lights=sum(o.type=='LIGHT' for o in s.objects),
                mesh_data=len(bpy.data.meshes),materials=len(bpy.data.materials),external_libraries=0,
                moving_components=sum(r['moving_parts'] for r in rows),visible_openings=len(active_seen),
                cameras=1,markers=len(s.timeline_markers),checked_frames=len(checkframes),
                max_camera_error_m_deg_focus=camera.tolist(),bridge_position_samples=len(linkerr),max_bridge_error_m=max(linkerr),
                lift_position_samples=len(cab),max_lift_error_m=max(cab),sources=manifest)
    jdump(RPT,report)
    print('Assembly verified',DST,len(s.objects),flush=True)
if __name__=='__main__':
    if '--check' not in sys.argv:assemble()
    check()
