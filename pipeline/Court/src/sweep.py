"""Inspect the usable widths of the portals and the alternative public bypass."""
from pathlib import Path
import sys,bpy,collections
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
s=bpy.context.scene;s.frame_set(1)
for o in s.objects:
    if o.get('slide') or o.get('cab'):o.hide_set(True)
bpy.context.view_layer.update()
dep=bpy.context.evaluated_depsgraph_get()
def first(p,q):
    v=Vector(q-p)
    hit,x,n,k,ob,_=s.ray_cast(dep,Vector(p),v.normalized(),distance=v.length)
    return [ob.name,*[round(float(a),3) for a in x]] if hit else None
def test():
    issues={};extra=[]
    for key,(x,y,z,ang,_) in list(doors.items())+list(frames.items()):
        m=mat3(ang);p=np.array((x,y,z));a={}
        for h in (.24,.52,1.,1.54,2.,2.23):
            for w in [0,-.32,.32,-.71,.71,-.95,.95]:
                j=.72
                ans=first(p+m@[w,-j,h],p+m@[w,j,h])
                if ans:a.setdefault(ans[0],{})[w]=ans[1:]
        if a:issues[key]=a
    for h in [.29,.89,1.63,2.1]:
        for offset in [0,-.28,.28,-.55,.55]:
            for x0,z0,x1,z1 in [(10.34,0,16.4,0),(16.4,0,17.8,.4),(17.8,.4,21,.4)]:
                ans=first(np.array([x0,41.201+offset,z0+h]),np.array([x1,41.201+offset,z1+h]))
                if ans:extra.append(['shortcut',*ans])
    data=dict(doorways=issues,shortcut=extra)
    dump(W/'sweep.json',data)
    for k,v in issues.items():print(k,[(a, list(b.items())[:2]) for a,b in v.items()][:4])
    print('Bypass:',extra[:6])
test()
