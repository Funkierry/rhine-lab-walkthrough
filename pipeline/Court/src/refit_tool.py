"""Use the shared Court pipeline with refit-specific input, lighting and output paths."""
import sys,os,runpy,json
from pathlib import Path
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
import plan
parent=plan.W
R=plan.W=parent/'Refit'
tmp=plan.T=plan.T/'Refit'
plan.O=plan.O/'Refit'
for path in [R,tmp,tmp/'camera',R/'check',plan.O]:path.mkdir(exist_ok=True,parents=True)
os.environ['TEMP']=os.environ['TMP']=str(tmp)
if '--' in sys.argv:args=sys.argv[sys.argv.index('--')+1:]
else:args=sys.argv[1:]
opt=args[0] if args else ''
if opt=='audit':
 for name in ['audit_scene','verify_walk','sweep']:
  if name=='sweep':
   import bpy
   bpy.context.scene.frame_set(1)
  runpy.run_path(str(src/(name+'.py')),run_name='__main__')
 for report in ('assembly.json','walk_check.json'):
  if not json.loads((R/report).read_text('utf8'))['passed']:
   raise ValueError('Audit failed: '+report)
 sweep=json.loads((R/'sweep.json').read_text('utf8'))
 if sweep['doorways'] or sweep['shortcut']:raise ValueError('Obstructions reported in sweep.json')
elif opt=='capture':
 runpy.run_path(str(src/'capture_court.py'),run_name='__main__')
elif opt=='produce':
 sys.argv=['shoot',*args[1:]]
 runpy.run_path(str(src/'shoot_film.py'),run_name='__main__')
elif opt=='preview':
 import engine
 if len(args)<3:raise SystemExit("preview WIDTH FRAME [FRAME ...]")
 w=int(args[1]);cam=engine.Walk(w);b=tmp/'tests';b.mkdir(exist_ok=True)
 for f in map(int,args[2:]):
  if not 1<=f<=plan.N:raise ValueError(f)
  dst=b/f'frame{f}.jpg';cam.render(f-1,lit=True).save(dst,quality=97,subsampling=0)
  print('frame',f,flush=True)
else:raise SystemExit("Use audit, capture, preview or produce")
