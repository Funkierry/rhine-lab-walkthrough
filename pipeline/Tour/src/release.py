"""Conform the thirteen native spans to a continuous time base. No frame synthesis."""
from layout import *
from shoot import verified,part,cuts,M,C
from encode import color,FF,FP,meta,audio,mux,sha,temporary,write_meta
import subprocess as sp,time,shutil,hashlib
movie=O/'Rhine_Promenade_4K120.mp4'
hd=O/'Rhine_Promenade_1080p60.mp4'
preview=C/'Preview_960x540_30.mp4'
mix=W/'Final.wav'
rooms=json.loads((W/'schedule.json').read_text('utf8'))['rooms']
chapters=[(int(round(q['room_start']*120)),q['name']) for q in rooms]
chapters.insert(-1,(25520,'电梯'))
def marks(limit=N):
 selected=[(j,x) for j,x in chapters if j<limit]
 out=T/f'chapters{limit}.txt'
 text=';FFMETADATA1\ntitle=光庭 · 莱茵实验室步行参观\n'
 for (a,x),b in zip(selected,[k for k,_ in selected[1:]]+[limit]):
  text+='[CHAPTER]\nTIMEBASE=1/120\nSTART=%d\nEND=%d\ntitle=%s\n'%(a,b,x)
 out.write_text(text,'utf8')
 return str(out)
def test_pts(p,frames,fps):
 v=meta(p)
 assert v['r_frame_rate']==v['avg_frame_rate']==str(fps)+'/1' and int(v['nb_frames'])==frames and abs(float(v['duration'])-frames/fps)<.00001,v
 pts=json.loads(sp.check_output([FP,'-v','error','-select_streams','v:0','-show_entries','packet=pts,dts','-of','json',str(p)]))['packets']
 ts=int(v['time_base'].split('/')[-1])
 assert sorted(int(r['pts']) for r in pts)==[k*ts//fps for k in range(frames)]
 assert all(int(x['dts'])<int(y['dts']) for x,y in zip(pts,pts[1:]))
 return v
def call(cmd):
 sp.run([FF,'-v','error','-nostdin','-nostats','-xerror','-y',*cmd],check=True)
def conformed(count=13,low=False):
 m=cuts[count]
 if low:
  input=['-i',str(C/'Route_960p30.mp4')];stride=4
 else:
  assert all(verified(i) for i in range(count))
  assert shutil.disk_usage(O).free>sum(part(i).stat().st_size for i in range(count))+4e9
  listing=M/('timeline.ffconcat' if count==13 else 'test.ffconcat')
  if count!=13:listing=T/('test%d.ffconcat'%count)
  text='ffconcat version 1.0\n'
  for i in range(count):
   fn=part(i).name if count==13 else part(i).as_posix()
   text+="file '"+fn+"'\nduration %.12f\n"%((cuts[i+1]-cuts[i])/120)
  listing.write_text(text,'utf8');stride=1
  input=['-f','concat','-safe','0','-i',str(listing)]
 path=temporary('tour','.mp4')
 call([*input,'-i',str(mix),'-f','ffmetadata','-i',marks(m),'-map','0:v:0','-map','1:a:0','-map_chapters','2','-map_metadata','2','-c:v','copy',*(['-tag:v','hvc1'] if not low else []),*color(),*audio(),*mux(),*(['-t','%.10f'%(m/120)] if count!=13 else []),str(path)])
 info=test_pts(path,m//stride,120//stride)
 out=(preview if low else movie) if count==13 else T/'mux_sample.mp4'
 path.replace(out)
 print('MUXED',out,info,flush=True);return out
def smaller(path=movie):
 tmp=temporary('small','.mp4')
 count=int(meta(path)['nb_frames'])
 vf=r'select=not(mod(n\,2)),settb=1/60,setpts=N,scale_cuda=1920:1080:format=nv12:interp_algo=lanczos'
 call(['-hwaccel','cuda','-hwaccel_output_format','cuda','-i',str(path),'-map','0:v:0','-map','0:a:0','-map_chapters','0','-vf',vf,'-r','60','-fps_mode','cfr','-c:v','h264_nvenc','-preset','p5','-profile:v','high','-rc','vbr','-cq','17','-b:v','0','-g','120','-bf','3',*color(),'-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-c:a','copy',*mux(),str(tmp)])
 info=test_pts(tmp,count//2,60)
 dst=hd if count==N else T/'small_sample.mp4'
 tmp.replace(dst);print('HD',dst,info,flush=True)
if __name__=='__main__':
 if len(sys.argv)<2 or sys.argv[1] not in ('preview','master','hd','test'):
  raise SystemExit('Usage: release.py preview|master|hd|test COUNT')
 op=sys.argv[1]
 if op=='test' and (len(sys.argv)!=3 or int(sys.argv[2]) not in range(1,13)):
  raise SystemExit('Use 1 through 12 partial segments for a mux test.')
 if op=='master':conformed()
 if op=='hd':smaller()
 if op=='preview':conformed(low=True)
 if op=='test':smaller(conformed(int(sys.argv[2])))
