"""Real-time scene preview, contact proofs and restartable 3840x2160p120 masters."""
from layout import *
from encode import base,stream,codecs,mux,meta,temporary,check,sha,write_meta,FF,FP,color,audio
import time,hashlib,subprocess as sp,shutil
from PIL import Image,ImageDraw
C=W/'check';M=W/'parts';D=W/'data';S=W/'src'
motion=dict(np.load(W/'motion.npz'));cuts=motion['cuts'].tolist()
def view(f):
 return motion['local'][f],motion['target'][f],MM,float(motion['focus'][f]),6.3
def sm(v):
 u=max(0,min(1,v));return u*u*(3-2*u)
class Camera:
 def __init__(self,w):
  from studio import Studio
  self.w=w;self.h=w*9//16;self.g=Studio(self.w,self.h,4)
 def render(self,f,raw=False,lit=False):
  self.g.use(int(motion['seg'][f]));self.g.tick(f,motion)
  return self.g.render(view(f),f,1. if lit else sm(f/110)*sm((N-1-f)/207),(0.,0.),raw)
def part(i):return M/(name(i)+'.mp4')
def key(i):
 s=hashlib.sha256()
 for fn in [S/n for n in ['layout.py','studio.py','gates.vert','light.glsl','post.glsl','shoot.py']]+[P/'src/encode.py',P/'src/grade.json',D/(name(i)+'.npz'),D/(name(i)+'.json'),W/'motion.npz']:
  s.update(bytes.fromhex(sha(fn)))
 return s.hexdigest()
def verified(i):
 p=part(i);r=p.with_suffix('.json');l=p.with_suffix('.csv')
 if not all(q.exists() for q in [p,r,l]):return False
 v=json.loads(r.read_text('utf8'));return v['source']==key(i) and v['movie']==sha(p) and v['csv']==sha(l)
def native(ids):
 cam=Camera(3840)
 for i in ids:
  if verified(i):print('cached',i+1,flush=True);continue
  if shutil.disk_usage(M).free<6e9:raise RuntimeError('disk headroom')
  p=part(i);a,b=cuts[i:i+2];tmp=temporary(p.stem,'.mp4');csv=tmp.with_suffix('.csv');sig=key(i)
  print('PART',i+1,'frames',a+1,b,flush=True);st=time.perf_counter()
  stream(cam,range(a,b),base(3840,2160,120)+codecs()+mux()+[str(tmp)],csv)
  dur=time.perf_counter()-st;v=check(tmp,b-a)
  assert sig==key(i)
  tmp.replace(p);csv.replace(p.with_suffix('.csv'))
  report=dict(stage=i+1,a=a+1,b=b,spent_s=round(dur,3),source=sig,movie=sha(p),csv=sha(p.with_suffix('.csv')),video=v,bytes=p.stat().st_size)
  write_meta(p.with_suffix('.json'),report);print('VERIFIED',i+1,dur,flush=True)
def preview():
 dst=C/'Route_960p30.mp4';tmp=temporary('pre','.mp4')
 stream(Camera(960),range(0,N,4),base(960,540,30)+codecs(True)+mux()+[str(tmp)])
 check(tmp,N//4,low=True);tmp.replace(dst)
def sample():
 tmp=temporary('test','.mp4');st=time.perf_counter();cam=Camera(3840)
 stream(cam,range(15300,15540),base(3840,2160,120)+codecs()+mux()+[str(tmp)])
 v=check(tmp,240);dt=time.perf_counter()-st;dst=C/'Native.mp4';tmp.replace(dst)
 jdump(W/'trial.json',dict(seconds=dt,extrapolated_sec=dt*120,estimated_bytes=dst.stat().st_size*120,stream=v,free=shutil.disk_usage(W).free))
 print(dt,dst.stat().st_size,flush=True)
def boards(ids):
 g=Camera(768)
 for i in ids:
  a,b=cuts[i:i+2]
  board=Image.new('RGB',(1280,540))
  for j,f in enumerate(np.linspace(a,b-1,12).round().astype(int)):
   im=g.render(f,lit=True);im.save(C/f'{name(i)}_{j:02}.jpg',quality=93,subsampling=0)
   m=im.resize((320,180),Image.Resampling.LANCZOS)
   ImageDraw.Draw(m).text((4,4),f'{i+1:02}  {f/120:.2f}',fill='white',stroke_width=1,stroke_fill='black')
   board.paste(m,(j%4*320,j//4*180))
  board.save(C/f'B{i+1}.jpg',quality=89);print('proof',i+1,flush=True)
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('action',choices=('native','boards','preview','sample'))
 parser.add_argument('stages',nargs='*',type=int,metavar='STAGE')
 args=parser.parse_args()
 if args.stages and args.action not in ('native','boards'):parser.error('Only native and boards accept a range of stages')
 if any(i not in range(1,14) for i in args.stages):parser.error('Expected stage numbers from 1 through 13')
 ids=[i-1 for i in args.stages] or list(range(13))
 if args.action=='boards':boards(ids)
 if args.action=='preview':preview()
 if args.action=='sample':sample()
 if args.action=='native':native(ids)
