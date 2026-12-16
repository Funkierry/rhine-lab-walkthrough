"""Full, frame-indexed decoder and waveform QC for the tour. Inputs remain read-only."""
from release import *
from PIL import Image,ImageDraw
import csv
def pcm(path):
 return np.frombuffer(sp.check_output([FF,'-v','error','-nostdin','-xerror','-i',str(path),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','pipe:1']),dtype='<f4')
def corr(x,y):
 return float(np.dot(x.astype('f8'),y)/np.sqrt(np.dot(x.astype('f8'),x)*np.dot(y.astype('f8'),y)))
def sound(path):
 track=json.loads(sp.check_output([FP,'-v','error','-select_streams','a:0','-show_streams','-of','json',str(path)]))['streams'][0]
 assert track['codec_name']=='aac' and int(track['sample_rate'])==48000 and track['channels']==2
 assert abs(float(track['duration'])-240)<.000025 and float(track['start_time'])==0.
 x=pcm(mix);y=pcm(path);assert len(x)==N*800 and len(y)>=len(x) and len(y)-len(x)<2048
 y=y[:len(x)]
 q=[corr(x[a*800:b*800],y[a*800:b*800]) for a,b in zip(cuts,cuts[1:])]
 assert min(q)>.985 and np.abs(y).max()<1,q
 return dict(codec='AAC',samples=len(x)//2,duration=track['duration'],channels=2,rate=48000,corr=corr(x[::7],y[::7]),segments=q,peakDBFS=float(20*math.log10(float(np.abs(y).max()))))
def index(p):
 marks=json.loads(sp.check_output([FP,'-v','error','-show_chapters','-of','json',str(p)]))['chapters']
 assert len(marks)==len(chapters)
 for (j,name),item in zip(chapters,marks):
  assert abs(float(item['start_time'])-j/120)<.001 and item['tags']['title']==name
 return marks
def audit(tag,realtime=False):
 p,fps,width={'main':(movie,120,3840),'hd':(hd,60,1920),'preview':(preview,30,960)}[tag]
 stride=120//fps;count=N//stride;v=test_pts(p,count,fps)
 assert v['width']==width and v['height']==width*9//16
 assert v['pix_fmt']==('yuv420p10le' if fps==120 else 'yuv420p') and v['codec_name']==('hevc' if fps==120 else 'h264')
 if fps==120:assert v['profile']=='Main 10'
 assert all(v[k]=='bt709' for k in ('color_primaries','color_transfer','color_space')) and v['color_range']=='tv'
 music=sound(p);marks=index(p)
 print('Audio',tag,music['corr'],len(marks),flush=True)
 w,h=256,144
 gpu=['-hwaccel','cuda','-hwaccel_output_format','cuda']
 def command(gpu):
  vf=f'scale_cuda={w}:{h}:format=nv12,hwdownload,format=nv12,format=rgb24' if gpu else f'scale={w}:{h}:flags=area,format=rgb24'
  return [FF,'-v','error','-nostdin','-xerror',*(['-readrate','1'] if realtime else []),*gpu,'-i',str(p),'-map','0:v:0','-vf',vf,'-fps_mode','passthrough','-f','rawvideo','pipe:1']
 tm=time.perf_counter()
 task=sp.Popen(command(gpu if tag!='preview' else []),stdout=sp.PIPE)
 rows=[];n=0;prior=None
 boards=[Image.new('RGB',(w*6,(h+20)*10),(19,40,37)) for _ in range(4)]
 targetframes={}
 m=dict(np.load(W/'motion.npz'))
 for i,(a,b,c,d) in enumerate(m['doors']):
  for k in (a,(a+b)//2,b):targetframes[round(k/stride)]=i
 sheet=Image.new('RGB',(w*6,h*10))
 try:
  while True:
   buf=task.stdout.read(w*h*3)
   if not buf:break
   assert len(buf)==w*h*3
   ar=np.frombuffer(buf,dtype=np.uint8).reshape(h,w,3)
   a=ar[:,:,1].astype('i2')
   if prior is None:prior=a
   diff=np.abs(a-prior)
   rows.append([n*stride+1,float(a.mean()),float(diff.mean()),int(diff.max()),int((diff>20).sum())])
   prior=a
   if n in targetframes:
    i=targetframes[n];j=[f for f in targetframes if targetframes[f]==i].index(n)
    sheet.paste(Image.fromarray(ar),(w*((i%2)*3+j),h*(i//2)))
   if n%fps==fps//2:
    sec=n//fps;board=boards[sec//60];x=sec%6*w;y=(sec%60//6)*(h+20)
    board.paste(Image.fromarray(ar),(x,y));ImageDraw.Draw(board).text((x+5,y+h+3),f'{sec//60:02d}:{sec%60:02d}   /   {n*stride+1:05d}')
    if sec%30==29:print(tag,sec+1,'seconds',n+1,'elapsed',round(time.perf_counter()-tm,1),flush=True)
   n+=1
 finally:
  task.stdout.close();code=task.wait()
 elapsed=time.perf_counter()-tm
 assert code==0 and n==count,(n,count,code)
 if realtime:assert elapsed>=239.25
 for i,im in enumerate(boards):im.save(C/f'{tag}_minute{i+1}.jpg',quality=93)
 sheet.save(C/f'{tag}_doors.jpg',quality=95)
 ar=np.array(rows);lo=ar[fps:-2*fps,1].min();hi=ar[fps:-2*fps,1].max()
 assert lo>6 and hi<251 and rows[0][1]<4 and rows[-1][1]<4
 np.savetxt(C/f'{tag}_motion.csv',ar,delimiter=',',header='native_frame,green,absolute_change,max_pixel_change,number_over_20',comments='',fmt=['%d','%.5f','%.6f','%d','%d'])
 steps=[]
 for f in cuts[1:-1]:
  j=f//stride;z=ar[j-3:j+4,2]
  steps.append(dict(entrance=f+1,delta=ar[j,2],neighbours=z.tolist(),ratio=float(z[3]/np.median(z))))
 top=np.argsort(-ar[:,2])[:12]
 packet_hash=sp.check_output([FF,'-v','error','-nostdin','-i',str(p),'-map','0:a:0','-c:a','copy','-f','hash','-hash','SHA256','-']).decode().strip()
 report=dict(file=p.name,sha256=sha(p),bytes=p.stat().st_size,frames=n,video=v,pts=True,chapters=len(marks),wall_s=elapsed,realtime=realtime,audio=music,audio_hash=packet_hash,min_green=lo,max_green=hi,first=rows[0][1],last=rows[-1][1],seams=steps,top_movements=ar[top].tolist())
 jdump(W/f'{tag}_audit.json',report)
 print('PASS',tag,n,lo,hi,'seams',np.round([r['ratio'] for r in steps],3),flush=True)
if __name__=='__main__':audit(sys.argv[1],'--play' in sys.argv)
