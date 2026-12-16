"""P010 encoding and decoded-frame checks for the walk-through stages."""
from pathlib import Path
import hashlib, json, os, subprocess as sp, time, uuid
from concurrent.futures import ThreadPoolExecutor

P = Path(__file__).resolve().parents[1]
O = P / 'output'
T = P / '.cache'
FF = os.environ.get('RHINE_FFMPEG', 'ffmpeg')
FP = os.environ.get('RHINE_FFPROBE', 'ffprobe')
for directory in (O, T):
 directory.mkdir(parents=True, exist_ok=True)

def sha(path):
 with Path(path).open('rb') as f:
  return hashlib.file_digest(f,'sha256').hexdigest()

def temporary(stem,suffix):
 return T/f'{stem}.{os.getpid()}.{uuid.uuid4().hex[:12]}.partial{suffix}'

def write_meta(dst,data):
 # Only checkpoint metadata is replaced, after validating its matching video.
 tmp=temporary(dst.stem,'.json')
 tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 tmp.replace(dst)

def color():
 return '-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709'.split()
def base(w,h,rate):
 return [FF,'-nostdin','-n','-hide_banner','-loglevel','error','-f','rawvideo','-pixel_format','p010le','-video_size',f'{w}x{h}','-framerate',str(rate),*color(),'-i','pipe:0']
def codecs(low=False):
 vf='setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
 if low:
  return ['-vf','format=yuv420p,'+vf,*'-c:v h264_nvenc -preset p5 -tune hq -rc vbr -cq 15 -b:v 0 -g 120 -bf 3'.split(),*color(),'-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0']
 return ['-vf',vf,*'-c:v hevc_nvenc -preset p5 -tune hq -profile:v main10 -tier high -rc vbr -cq 14 -b:v 0 -maxrate 136M -bufsize 224M -g 240 -bf 3 -spatial-aq 1 -aq-strength 6 -tag:v hvc1'.split(),*color(),'-bsf:v','hevc_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0']
def mux():
 return ['-movflags','+write_colr+faststart','-video_track_timescale','120000','-movie_timescale','120000']
def audio():
 return ['-c:a','aac','-ar','48000','-b:a','320k']
def stream(g,frames,cmd,record=None,save_raw=None):
 # lossless raw image sequence in a bounded RAM queue. No generation loss before encoding.
 t0=time.perf_counter()
 task=sp.Popen(cmd,stdin=sp.PIPE,bufsize=0)
 def send(buf):
  n=0
  while n<len(buf):
   k=task.stdin.write(memoryview(buf)[n:])
   if not k:raise IOError('FFmpeg pipe closed')
   n+=k
 record_file=open(record,'x',encoding='ascii') if record else None
 def push(f,buf,elapsed):
  if len(buf)!=g.w*g.h*3:raise ValueError('Incomplete P010 image')
  if save_raw and f in save_raw:
   with save_raw[f].open('xb') as target:target.write(buf)
  if record_file:
   record_file.write('%05d,%d,%.6f,%s\n'%(f,len(buf),elapsed,hashlib.blake2s(buf[::16384],digest_size=8).hexdigest()))
  send(buf)
 q=[]
 try:
  with ThreadPoolExecutor(max_workers=1) as pool:
   for j,f in enumerate(frames):
    now=time.perf_counter()
    raw=g.render(f,True)
    q.append(pool.submit(push,f,raw,time.perf_counter()-now))
    if len(q)>=5:q.pop(0).result()
    if j%240==239:print('frame',f,'count',j+1,'avg %.2f fps'%((j+1)/(time.perf_counter()-t0)),flush=True)
   for v in q:v.result()
 finally:
  if record_file:record_file.close()
  task.stdin.close();result=task.wait()
 if result:raise RuntimeError('FFmpeg error '+str(result))
 print('encoded',cmd[-1],'in %.2f s'%(time.perf_counter()-t0),flush=True)
def meta(path):
 v=json.loads(sp.check_output([FP,'-v','error','-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams'][0]
 return {k:v.get(k,None) for k in ['width','height','codec_name','profile','pix_fmt','color_space','color_primaries','color_transfer','color_range','r_frame_rate','avg_frame_rate','time_base','nb_frames','duration']}

def check(path,count,decode=True,low=False):
 x=meta(path)
 w,h,rate,codec,pix=(960,540,30,'h264','yuv420p') if low else (3840,2160,120,'hevc','yuv420p10le')
 ok=(x['nb_frames']==str(count) and (x['width'],x['height'])==(w,h)
     and x['avg_frame_rate']==x['r_frame_rate']==f'{rate}/1'
     and x['pix_fmt']==pix and x['codec_name']==codec
     and (low or x['profile']=='Main 10') and x['color_range']=='tv'
     and all(x[k]=='bt709' for k in ('color_space','color_transfer','color_primaries'))
     and abs(float(x['duration'])-count/rate)<0.0001)
 if not ok:raise ValueError(x)
 if decode:
  for gpu in (True,False):
   acc=['-hwaccel','cuda','-hwaccel_output_format','cuda'] if gpu else ['-threads','6']
   cmd=[FF,'-nostdin','-v','error','-xerror','-err_detect','explode',*acc,'-i',str(path),'-map','0:v:0','-fps_mode','passthrough','-progress','pipe:1','-f','null','-']
   task=sp.run(cmd,stdout=sp.PIPE,stderr=sp.PIPE)
   nums=[int(v[6:]) for v in task.stdout.splitlines() if v.startswith(b'frame=')]
   if not task.returncode and nums and nums[-1]==count:break
   if not gpu:raise ValueError(f'Decode incomplete: {path}, {nums[-1:]}, {task.stderr[-800:]}')
 return x
