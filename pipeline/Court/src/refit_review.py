"""Screen the rebuilt sections, check the final movie or link it into a new edit."""
import sys,os,runpy,json,subprocess
from pathlib import Path
S=Path(__file__).resolve().parent;sys.path.insert(0,str(S))
import plan
base=plan.W;R=plan.W/'Refit';t=plan.T/'Refit';o=plan.O/'Refit';check=R/'check'
movie=o/'Rhine_Court_4K120.mp4'
os.environ['TEMP']=os.environ['TMP']=str(t)
t.mkdir(exist_ok=True, parents=True)
if '--' in sys.argv:
 import edit_film as edit
 edit.DST=R/'Edit.blend';edit.AUDIT=check/'edit_audit.json';edit.T=t
 assert (R/'motion.npz').read_bytes()==(base/'motion.npz').read_bytes()
 ch=edit.channels();mk=edit.chapters()
 if not edit.DST.exists():edit.build(movie,ch,mk)
 edit.verify(movie,ch,mk)
elif len(sys.argv) < 2:
 raise SystemExit('Choose rushes, audit or page')
elif sys.argv[1]=='rushes':
 plan.W=R;plan.T=t;runpy.run_path(str(S/'rushes.py'),run_name='__main__')
elif sys.argv[1]=='audit':
 from verify_film import audit
 reference=base/'audio/Final.wav'
 feature=check/'feature.json'
 info=json.loads(feature.read_text('utf8')) if feature.exists() else {}
 if info.get('reuse_aac') or (not reference.is_file() and info):
  # The corresponding AAC-only branch does not need an external PCM source.
  reference=Path(info['reference'])
 report=audit(movie,check,reference,json.loads((R/'walk.json').read_text('utf8')),cpu='--cpu' in sys.argv)
 sys.exit(0 if report['passed'] else 1)
elif sys.argv[1]=='page':
 from cinema import compile_player
 from encode import FF
 if not (plan.O/'总平面.svg').is_file():
  import map_plan
  map_plan.main()
 subprocess.run([FF,'-nostdin','-v','error','-y','-ss','23','-i',str(o/'Rhine_Court_1080p60.mp4'),
                 '-frames:v','1','-q:v','2',str(o/'步行封面.jpg')],check=True)
 compile_player(o)
else:
 raise SystemExit('Choose rushes, audit or page')
