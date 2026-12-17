"""Independent read-only clearance check for the integrated walk-through.
blender -b Promenade.blend --python-exit-code 5 -P src/verify_walk.py
Positions and nearest points in metres. All reported frame numbers are 1-based.
"""
from pathlib import Path
from collections import defaultdict
import math,sys,time,json,hashlib
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import W,N,FPS,doors,frames,mat3,MM
HEIGHT=1.622
MAX_DIST=1.72
MAX_BODY=.57
FOOT_TOL=.15
STEP=4
BATCH=240000


def sha(file):
    with Path(file).open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def ranges(mask):
    b=np.diff(np.r_[0,np.asarray(mask,'i1'),0])
    return zip(np.flatnonzero(b>0),np.flatnonzero(b<0))


def pack(v):
    return np.asarray(v,dtype=float).round(5).tolist()


def indices(key):
    label=f'{key:02d}'
    return doors[label]


def verify():
    start=time.monotonic()
    path=W/'motion.npz'
    sig=sha(path)
    with np.load(path,allow_pickle=False) as inp:
        eye,dz,gate=[inp[k].astype(float) for k in ('eye','dz','gate')]
    dz=dz.reshape(N)
    assert eye.shape==(N,3) and gate.shape==(N,len(doors))
    assert all(np.isfinite(a).all() for a in (eye,dz,gate))
    assert gate.min()>-1.e-6 and gate.max()<=1.000001
    s=bpy.context.scene
    s.frame_set(1)
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    name_table=['Beyond search radius']
    collections=['']
    static=(0,0.,False)
    groups=defaultdict(list)
    missing=[]
    seen=defaultdict(int)
    objects=0
    for ob in s.objects:
        if ob.type!='MESH' or ob.hide_render:continue
        objects+=1
        index=int(ob.get('gate_index',0))
        cab=bool(ob.get('cab',False))
        if 'slide' in ob and ob['slide'] and ('travel_m' not in ob or not 1<=index<=len(doors)):
            missing.append(ob.name)
        stroke=float(ob.get('travel_m',0.)) if index else 0.
        if stroke:seen[index]+=1
        else:index=0
        groups[index,stroke,cab].append(ob)
    unused=[i for i in range(1,len(doors)+1) if i not in seen]
    near=s.camera.data.clip_start if s.camera else .035
    eye_radius=float(near)*math.sqrt(1+(18./MM)**2*(1+(9/16)**2))
    body_ids=np.unique(np.r_[np.arange(0,N,STEP),N-1]).astype('i4')
    probes=[]
    for name,h,ix,cap,limit in [('eye',HEIGHT,np.arange(N),MAX_DIST,eye_radius),
                                ('waist',.962,body_ids,MAX_BODY,.25),
                                ('knee',.493,body_ids,MAX_BODY,.18)]:
        probes.append(dict(name=name,height=h,ix=ix,cap=cap,limit=limit,
                           dist=np.full(len(ix),cap),owner=np.zeros(len(ix),'i4'),
                           contact=np.zeros((len(ix),3))))
    # The support ray starts above risers and thresholds, never above the knee.
    floor=np.full((N,5),-np.inf)
    floor_src=np.zeros((N,5),'i4')
    offs=((0.,0.),(.04,0.),(-.04,0.),(0.,.04),(0.,-.04))
    counts=dict(objects=objects,meshes_in_search=0,triangles=0,batches=0)
    speed=np.linalg.norm(np.diff(eye,axis=0),axis=1)
    def query(verts,tris,owners,pos,shift):
        verts=np.concatenate(verts)
        tris=np.concatenate(tris)
        owners=np.concatenate(owners)
        lo=verts.min(axis=0);hi=verts.max(axis=0)
        use=np.all((pos>=lo-(MAX_DIST+.06))&(pos<=hi+[MAX_DIST+.06,MAX_DIST+.06,HEIGHT+.5]),axis=1)
        if not use.any():return
        tree=BVHTree.FromPolygons(verts.tolist(),tris.tolist(),all_triangles=True)
        counts['batches']+=1
        counts['triangles']+=len(tris)
        for pr in probes:
            ix=pr['ix']
            z=pr['height']-HEIGHT
            dist,idx,contact=pr['dist'],pr['owner'],pr['contact']
            for j in np.flatnonzero(use[ix]):
                frame=ix[j]
                x,y,h=pos[frame]
                q,_,face,d=tree.find_nearest((x,y,h+z),float(dist[j]))
                if face is not None and d<dist[j]:
                    dist[j]=d
                    idx[j]=owners[face]
                    contact[j]=q
                    contact[j]+=shift[frame]
        down=(0.,0.,-1.)
        ground=use & np.all((pos[:,:2]>=lo[:2]-.05)&(pos[:,:2]<=hi[:2]+.05),axis=1)
        ground&=(pos[:,2]-HEIGHT>=lo[2]-.46)&(pos[:,2]-HEIGHT<=hi[2]+.46)
        for j in np.flatnonzero(ground):
            x,y,z=pos[j]
            h=z-HEIGHT+.46
            for k,(dx,dy) in enumerate(offs):
                if k and floor[j,0]>=-FOOT_TOL:break
                q,_,face,d=tree.ray_cast((x+dx,y+dy,h),down,.92)
                if face is None:continue
                diff=.46-d
                if diff>floor[j,k]:
                    floor[j,k]=diff
                    floor_src[j,k]=owners[face]
        del tree

    def inspect_group(key,objs):
        gi,travel,in_car=key
        rhs=np.zeros((N,3))
        if gi:
            yaw=indices(gi)[3]
            rhs[:]=travel*mat3(yaw)[:,0]*(gate[:,gi-1,None]-gate[0,gi-1])
        if in_car:rhs[:,2]+=dz-dz[0]
        pos=eye-rhs
        np.maximum(speed,np.linalg.norm(np.diff(pos,axis=0),axis=1),out=speed)
        # Every omitted triangle lies outside all one-second boxes expanded
        # by the distance caps, foot rays and lateral sample offsets.
        starts=np.arange(0,N,FPS)
        low=np.minimum.reduceat(pos,starts,axis=0)-[MAX_DIST+.08,MAX_DIST+.08,HEIGHT+.50]
        high=np.maximum.reduceat(pos,starts,axis=0)+MAX_DIST+.08
        verts=[];tris=[];owners=[];n=nv=0
        for ref in objs:
            ob=ref.evaluated_get(dep)
            m=np.asarray(ob.matrix_world,dtype=float)
            box=np.asarray(ob.bound_box) @ m[:3,:3].T + m[:3,3]
            lo=box.min(axis=0);hi=box.max(axis=0)
            if not np.any(np.all((lo<=high)&(hi>=low),axis=1)):continue
            mesh=ob.data
            if not mesh.polygons:continue
            counts['meshes_in_search']+=1
            v=np.empty((len(mesh.vertices),3),'f4')
            mesh.vertices.foreach_get('co',v.ravel())
            v=v @ m[:3,:3].T + m[:3,3]
            mesh.calc_loop_triangles()
            tt=np.empty((len(mesh.loop_triangles),3),'i4')
            mesh.loop_triangles.foreach_get('vertices',tt.ravel())
            if not len(tt):continue
            verts.append(v)
            tris.append(tt+nv)
            owners.append(np.full(len(tt),len(name_table),dtype='i4'))
            name_table.append(ref.name)
            collections.append(', '.join(c.name for c in ref.users_collection))
            n+=len(tt);nv+=len(v)
            if n>=BATCH:
                query(verts,tris,owners,pos,rhs)
                verts=[];tris=[];owners=[];n=nv=0
        if n:query(verts,tris,owners,pos,rhs)

    for key,objs in sorted(groups.items()):
        inspect_group(key,objs)
        if key==static:print('Static clearance',counts,round(time.monotonic()-start,2),flush=True)
    print('All geometry',counts,round(time.monotonic()-start,2),flush=True)
    def source(i):
        return dict(object=name_table[i],collection=collections[i])
    issues=[]
    def details(pr,j):
        f=int(pr['ix'][j]);idx=pr['owner'][j]
        return dict(frame=f+1,eye=pack(eye[f]),at_height_m=pr['height'],
                    distance_m=round(float(pr['dist'][j]),6),
                    closest=pack(pr['contact'][j]) if idx else None,**source(idx))
    def span(start,end,kind,detail):
        issues.append(dict(first=int(start)+1,last=int(end)+1,kind=kind,**detail))
    results={}
    for pr in probes:
        ix=pr['ix'];dist=pr['dist']
        for a,b in ranges(dist<pr['limit']):
            span(ix[a],ix[b-1],pr['name'],details(pr,int(a+np.argmin(dist[a:b]))))
        results[pr['name']]=dict(test_count=len(ix),required_m=round(pr['limit'],6),
                                   search_cap_m=pr['cap'],**details(pr,int(dist.argmin())))
    # Distance to any rigid translating triangle is Lipschitz in relative
    # position. Over a linear step d(t) >= (d0+d1-step)/2.
    eye_d=probes[0]['dist']
    lower=(eye_d[:-1]+eye_d[1:]-speed)*.5-eye_radius
    for a,b in ranges(lower<0):
        j=int(a+np.argmin(lower[a:b]))
        detail=details(probes[0],j+int(eye_d[j+1]<eye_d[j]))
        detail['margin_m']=float(lower[j])
        span(a,b,'eye interval',detail)
    raw=floor[:,0]
    support=raw.copy()
    nearest=np.zeros(N,dtype=int)
    for f in np.flatnonzero(raw < -FOOT_TOL):
        k=int(np.argmin(np.abs(floor[f])))
        support[f]=floor[f,k];nearest[f]=k
    def ground_info(f):
        k=nearest[f];idx=floor_src[f,k]
        val=support[f]
        item=dict(frame=int(f)+1,eye=pack(eye[f]),expected_z=round(eye[f,2]-HEIGHT,5),
                  delta_m=round(float(val),6) if math.isfinite(val) else None,
                  offset=offs[k],**source(idx))
        if not idx:
            # Include nearest obstruction even where there is no floor to name.
            item.update(object=None,collection=None,nearest_to_knee=details(probes[2],int(np.argmin(abs(body_ids-f)))))
        return item
    bad_floor=np.abs(support)>FOOT_TOL
    for a,b in ranges(bad_floor):
        j=int(a+np.argmax(np.abs(support[a:b])))
        span(a,b-1,'foot',ground_info(j))
    results['support']=dict(test_count=N,required_m=FOOT_TOL,unresolved_frames=int(bad_floor.sum()),
                            centre_misses=int((~np.isfinite(raw)).sum()),
                            alternate_support=int(((nearest!=0)&~bad_floor).sum()),
                            worst=ground_info(int(np.abs(support).argmax())))


    thresholds=[]
    for key,(x,y,z,angle,_) in list(doors.items())+list(frames.items()):
        live=key in doors
        ref=(eye-(x,y,z+HEIGHT))@mat3(angle)
        in_frame=(np.abs(ref[:,0])<1.1)&(np.abs(ref[:,1])<.27)&(np.abs(ref[:,2])<.45)
        for a,b in ranges(in_frame):
            if not len(ref[a:b]):continue
            j=a+int(np.abs(ref[a:b,1]).argmin())
            if abs(ref[j,1])>.065:continue
            least=float(gate[a:b,int(key)-1].min()) if live else None
            closest=ground_info(int(a+np.argmax(np.abs(support[a:b]))))
            thresholds.append(dict(gate=key,moving=live,first=int(a)+1,last=int(b),
                                   centre=int(j)+1,eye=pack(eye[j]),lateral_m=round(float(ref[j,0]),6),
                                   min_open=least,foot=closest,missing=int((~np.isfinite(support[a:b])).sum())))
            if live and least<.98:
                span(a,b-1,'partial opening',dict(gate=key,frame=int(j)+1,eye=pack(eye[j]),min_open=least))
    # Door 22 is a permanent shortcut outside the filmed itinerary.
    omitted=sorted(set(doors).difference({'22'},[r['gate'] for r in thresholds]))
    if sig!=sha(path):raise RuntimeError('Motion changed while this check was running')
    min_open=min((r['min_open'] for r in thresholds if r['moving']),default=None)
    issues.sort(key=lambda item:(item['first'],item['kind']))
    result=dict(passed=not (issues or missing or unused or omitted),blend=Path(bpy.data.filepath).name,
                motion_sha256=sig,frames=N,eye_height_m=HEIGHT,body_stride_frames=STEP,
                eye_corner_radius_m=eye_radius,eye_margin_m=round(float(lower.min()),6),
                lift_rise_m=round(float(dz.max()-dz.min()),6),
                bounds=counts,probes=results,group_count=len(groups),gate_mesh_counts=seen,
                untagged_sliders=missing,gates_without_motion_mesh=unused,missed_doors=omitted,
                gate_min_open=min_open,thresholds=thresholds,issues=issues,
                elapsed_s=round(time.monotonic()-start,3),
                method=('Scene meshes as evaluated at frame 1. Geometry in rest space, with the camera '
                        'translated inversely by the lift and door displacements in motion.npz. '
                        'Tests the planned camera, not the interpolation of Blender F-curves. '
                        'Every frame for the eye, ground and thresholds. Eye margin assumes linear '
                        'segments between samples. Body probes are points, not an avatar. '
                        'Downward ray from 46 cm above nominal ground, up to 92 cm travel. '
                        'If the centre return is too low or missing, probe 4 cm each side and keep '
                        'the return closest to the planned elevation. Threshold samples are within '
                        '27 cm each side of the doorway.'))
    out=W/'walk_check.json'
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False),'utf8')
    for e in issues[:25]:print('REVIEW',e,flush=True)
    print('Clearance',result['passed'],'eye margin',result['eye_margin_m'],
          'waist',results['waist']['distance_m'],'knee',results['knee']['distance_m'],
          'foot',results['support']['unresolved_frames'],'crossings',len(thresholds),
          'open',min_open,'untagged',len(missing),'missing',unused,omitted,'seconds',result['elapsed_s'],flush=True)
    return result


if __name__=='__main__':
    verify()
