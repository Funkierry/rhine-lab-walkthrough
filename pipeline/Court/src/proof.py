"""Cycles negatives taken from the saved Blender model. Does not save a scene."""
import sys,bpy,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import *
from mathutils import Vector
s=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:];w=int(args.pop(0));sample=int(args.pop(0))
pref=bpy.context.preferences.addons['cycles'].preferences
s.cycles.device='CPU'
for api in ['OPTIX','CUDA','HIP','METAL','ONEAPI']:
    try:
        pref.compute_device_type=api;pref.get_devices()
        for dev in pref.devices:dev.use=dev.type==api
        if any(dev.use for dev in pref.devices):
            s.cycles.device='GPU';break
    except Exception as err:print(err)
print('GPU',s.cycles.device,flush=True)
s.render.resolution_x=w;s.render.resolution_y=round(w*9/16);s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.render.image_settings.color_mode='RGB'
s.cycles.samples=sample;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.07 if sample>10 else .14
s.cycles.max_bounces=6
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.use_denoising=True
master=s.camera
aux=master.copy();aux.data=master.data.copy();aux.animation_data_clear();aux.data.animation_data_clear();s.collection.objects.link(aux)
aux.data.dof.aperture_fstop=7.1
from views import shots
dst=(O/'Stills' if w>=1200 else T/'lab')
dst.mkdir(exist_ok=True,parents=True)
for name in args:
    start=time.time()
    if name.isnumeric():
        s.camera=master;s.frame_set(int(name))
    else:
        s.frame_set(1);s.camera=aux;xyz,target,lens=shots[name]
        v=Vector(target)-Vector(xyz)
        aux.location=xyz;aux.rotation_quaternion=v.to_track_quat('-Z','Y')
        aux.data.lens=lens;aux.data.dof.focus_distance=v.length;aux.data.dof.use_dof=name!='sky'
    s.view_settings.exposure=.32 if name=='sky' else -1.48
    bpy.context.view_layer.update()
    s.render.filepath=str(dst/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('DONE',name,round(time.time()-start,2),flush=True)
