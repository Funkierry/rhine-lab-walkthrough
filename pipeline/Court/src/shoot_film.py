"""Double Courtyard / native 3840x2160p120 production. One continuous world clock."""
from engine import *
from encode import base,codecs,mux,stream,check,sha,write_meta
import shutil,uuid
from contextlib import contextmanager

@contextmanager
def lock(name):
 # The OS releases the lock even if the render process is interrupted.
 with (T/(name+'.lock')).open('a+b') as f:
  f.seek(0)
  if os.name=='nt':
   import msvcrt
   msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
  else:
   import fcntl
   fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
  yield

def part(i):return W/'parts'/f'Court_{i+1:02d}.mp4'
def signature():
 import hashlib
 paths=[W/'Promenade.blend',W/'motion.npz',D/'model.json',P/'src/grade.json',P/'src/encode.py',*[S/f for f in ('engine.py','refit_tool.py','gallery.glsl','hall.vert','film.glsl','finish.glsl','plan.py','capture_court.py','shoot_film.py')]]
 return hashlib.sha256(''.join(sha(p) for p in paths).encode()).hexdigest()
def verified(i,sig):
 p=part(i)
 if not all(p.with_suffix(ext).is_file() for ext in ('.mp4','.json','.csv')):return False
 v=json.loads(p.with_suffix('.json').read_text('utf8'))
 return sig==v['source'] and sha(p)==v['sha256'] and sha(p.with_suffix('.csv'))==v['csv']
def shoot():
 with lock('double-court'):
  sig=signature()
  assert sha(W/'Promenade.blend')==catalog['source'] and sha(W/'motion.npz')==catalog['trajectory']
  part(0).parent.mkdir(exist_ok=True)
  assert shutil.disk_usage(W).free>6*10**9
  cam=Walk(3840,4)
  print('START',time.strftime('%Y-%m-%d %H:%M:%S'),sig,flush=True)
  for i in [int(a)-1 for a in sys.argv[1:]] or list(range(12)):
   assert 0<=i<12
   if verified(i,sig):print('already checked',i+1,flush=True);continue
   dst=part(i);tmp=D/f'{dst.stem}_{uuid.uuid4().hex[:8]}.mp4'
   rec=tmp.with_suffix('.csv')
   a=i*2400;b=a+2400
   print('CHUNK',i+1,'from',a+1,'to',b,'at',time.strftime('%H:%M:%S'),flush=True)
   assert shutil.disk_usage(W).free>2*10**9
   st=time.perf_counter()
   stream(cam,range(a,b),base(3840,2160,120)+codecs()+mux()+[str(tmp)],rec)
   dt=time.perf_counter()-st;v=check(tmp,b-a,decode=False)
   assert signature()==sig and sum(1 for _ in rec.open())==b-a
   tmp.replace(dst);rec.replace(dst.with_suffix('.csv'))
   row=dict(part=i+1,first=a+1,last=b,elapsed=round(dt,3),source=sig,sha256=sha(dst),csv=sha(dst.with_suffix('.csv')),size=dst.stat().st_size,video=v)
   write_meta(dst.with_suffix('.json'),row)
   print('SAVED',b,round(dt,1),time.strftime('%H:%M:%S'),dst.stat().st_size,flush=True)
  print('FINISHED',time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':shoot()
