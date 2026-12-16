"""A dry, sync-locked walking perspective and a music bus for the four-minute tour.
Music is cut from the user-provided master at its original pitch and speed.
All of the other sound is synthesized here, at 48 kHz, from the actual motion.
"""
from pathlib import Path
import os,sys,hashlib,math,json,wave
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,oaconvolve
from functools import lru_cache

W=Path(__file__).resolve().parents[1]
T=W.parent/'.cache'
for var in ('TEMP','TMP','TMPDIR'):os.environ[var]=str(T)
SOURCE=W.parent/'mix'/'Calm_48k.wav'
MOTION=W/'motion.npz'
SR=48000
FPS=120
SPF=400
SECS=240
N=SECS*SR
SEED=861304
PI=np.pi
ORDER=[3,4,1,8,7,10,2,6,5,9,13,11,14]
# resonant centre Hz, scuff brightness, contact level, room decay s,
# early delay s, tail send, air band Hz, fan fundamental Hz, fan strength dBFS
ARCH={
 3:(94,.83, .94,.59,.076,.16,1600,0,-49),
 4:(107,.88,.97,1.52,.036,.43,1120,0,-53),
 1:(115,.84,.96,.92,.023,.35,970,0,-51),
 8:(93,.62,.84,.65,.030,.25,820,0,-52),
 7:(84,.34,.70,.39,.013,.17,630,0,-55),
 10:(88,.55,.84,1.22,.038,.38,690,0,-54),
 2:(132,1.04,.98,.62,.014,.28,1660,73,-50),
 6:(102,.74,.95,.48,.018,.24,940,98,-47),
 5:(110,1.01,1.,1.64,.027,.42,1100,82,-46),
 9:(122,1.13,1.,.67,.013,.33,1210,67,-48),
 13:(104,.73,.9,.24,.008,.15,530,71,-53),
 11:(105,.79,.93,1.15,.031,.38,1750,91,-50),
 14:(103,.85,.95,1.55,.039,.41,1220,0,-53),
 15:(113,.94,.96,.56,.011,.26,1190,96,-52), # connector
 16:(96,.52,.84,.35,.009,.17,830,65,-52),  # lift
}
def sha(file):
 with open(file,'rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def secs(n):return round(n/SR,6)
def tick(s):return int(round(s*SR))
def db(x):return round(float(10*np.log10(max(1.e-24,np.mean(np.square(x),dtype='f8')))),3)
def norm(x):return x/(max(float(np.std(x)),1.e-12))
def sm(x):
 z=np.clip(x,0.,1.)
 return z*z*(3.-2.*z)
def timebase(n):return np.arange(n,dtype=np.float64)/SR
@lru_cache(None)
def filt(lo,hi):return butter(3,(lo,hi),btype='bandpass',fs=SR,output='sos')
def noise(n,lo,hi,rng):
 return norm(sosfilt(filt(lo,hi),rng.standard_normal(n))).astype(np.float32)
def phase(hz):
 return 2*PI/SR*np.cumsum(hz,dtype=np.float64)
def mono(dst,pos,x,pan=0.,delay=0):
 # Small level and time offsets, without making the listener's head sway with every footfall.
 for ch in range(2):
  j=pos+(delay if ((ch==0)==(pan>0)) else 0)
  a=max(0,j);b=min(len(dst),j+len(x))
  if b>a:dst[a:b,ch]+=x[a-j:b-j]*(1.+pan*(ch*2-1))
def pulse(t,on,rise,fall):
 u=t-on
 return sm(u/rise)*np.exp(-np.maximum(0.,u)/fall)
def strike(n,rng,hz,decay=.038):
 t=timebase(n)
 return (noise(n,78,320,rng)*.41+np.sin(t*(2*PI*hz))*.68)*pulse(t,0,.003,decay)+noise(n,740,2900,rng)*.099*pulse(t,.001,.0019,.014)
def step(dst,start,lr,strength,zone,rail,rng):
 hz,brite,level,*_=ARCH[zone]
 pitch=hz*rng.uniform(.87,1.10)
 soft=rng.uniform(.83,1.08)
 pan=lr*.095+rng.uniform(-.026,.026)
 n=tick(.48);t=timebase(n)
 heel=pulse(t,0,.0044,rng.uniform(.022,.042))
 roll=rng.uniform(.056,.092)
 w=phase(pitch*(1+.32*np.exp(-t*40)))
 # Heel contact and the much quieter shift of weight to the ball of the foot.
 y=heel*(.35*np.sin(w)+.42*noise(n,78,272,rng)+.093*noise(n,330,930,rng))
 y+=pulse(t,roll,.014,.034)*(.225*noise(n,102,285,rng)+.083*brite*noise(n,620,2350,rng))
 y+=pulse(t,.002,.0018,.016)*(.082*brite*noise(n,550,2600,rng)+.027*noise(n,2750,7280,rng))
 # Release and faint friction at the toe vary separately on each step.
 y+=pulse(t,roll+.017,.028,.056)*rng.uniform(.009,.052)*brite*noise(n,900,5100,rng)
 if zone in (7,10,16):
  y+=pulse(t,0,.006,.053)*.116*np.sin(2*PI*t*pitch*1.76)
 if zone in (2,9) or rail:
  y+=pulse(t,.004,.004,.044)*.078*np.sin(2*PI*t*rng.uniform(408,519))
  y+=pulse(t,.014,.001,.022)*.045*noise(n,1270,3100,rng)
 # Distinct, stereo-compatible left/right contacts.
 y*=.112*level*soft*(.34+.66*min(1,max(0,strength)))
 mono(dst,start,y,pan,3)
def sliding(dst,a,b,close,zone,lift,rng):
 if b<=a:return
 n=b-a;t=timebase(n);u=np.arange(n)/n
 rate=sm(u/.24)*sm((1.-u)/.29)
 env=sm(u/.11)*sm((1.-u)/.15)
 worker=phase((47+rate*rng.uniform(56,79))*(.882 if lift else 1.))
 motor=(.55*np.sin(worker)+.175*np.sin(2.006*worker)+.065*np.sin(4*worker))*rate
 sound=.0134*motor
 sound+=.0044*rate*noise(n,124,477,rng)+.00138*rate*noise(n,562,1720,rng)
 sound+=.00112*rate*noise(n,1390,3880,rng)
 if zone in (5,9,13):sound+=.0013*noise(n,1225,5430,rng)*np.exp(-u*5.6)
 # An occluded return behind the viewer. The opening gets distinct bearings
 # to either side, and there is no electronic beep on the laboratory doors.
 scale=(.51 if close else 1.)*rng.uniform(.90,1.08)*(1.11 if lift else 1.)
 mono(dst,a,sound*scale*env)
 for side in (-1,1):
  p=phase((137+rate*rng.uniform(84,141))*.52)
  whirr=.00126*np.sin(p)*rate+.0009*noise(n,605,2460,rng)
  whirr+=.00097*np.sin(2.43*p)*rate+.00059*noise(n,1050,6100,rng)
  mono(dst,a,scale*whirr*env,side*.31,8)
 # Latch release and rubber limit stops for two nested carriages.
 mono(dst,a,strike(tick(.25),rng,rng.uniform(140,260),.022)*.036*scale)
 mono(dst,b-tick(.056),strike(tick(.33),rng,109,.038)*.049*scale,-.098)
 mono(dst,b-tick(.008),strike(tick(.24),rng,171,.027)*.034*scale,.098)
def vertical(dst,a,b,rng):
 n=b-a;t=timebase(n);u=np.arange(n)/n
 v=sm(u/.32)*sm((1.-u)/.35)
 osc=phase(34+v*33)
 # Solid-borne acceleration, cable friction and a slow, fading motor brake.
 sound=.010*np.sin(osc)+.004*np.sin(2.04*osc)+.0015*np.sin(3*osc)
 sound+=.005*noise(n,60,114,rng)+.0028*noise(n,122,419,rng)+.0016*noise(n,555,1250,rng)
 mono(dst,a,sound*sm(u/.18)*sm((1.-u)/.2)*(.8+.2*v))
 for j,f in [(a,97),(b-tick(.085),83),(b+tick(.026),142)]:
  mono(dst,j,strike(tick(.55),rng,f,.072)*.044)
 # Soft brass arrival chime, with two quiet partials and no announcement.
 n=tick(1.89);t=timebase(n)
 for f,pk,dt in ((659.255,.0088,.54),(1317.92,.0028,.26),(2033.62,.0011,.143)):
  y=pk*np.sin(2*PI*f*t)*pulse(t,.001,.006,dt)*sm((1.88-t)/.28)
  mono(dst,b+tick(.141),y,-.17,9)
def room_air(dry,a,b,zone,rng):
 # Adjacent territories crossfade in equal power. Turbulence has a common
 # centre and two decorrelated sides, low machines use their own fundamentals.
 _,_,_,_,_,_,hi,hz,power=ARCH[zone]
 extra=tick(.425)
 left=max(0,a-extra);right=min(N,b+extra)
 n=right-left;t=timebase(n)
 g=np.sin(PI*.5*sm((t+(left-a+extra)/SR)/.85))*np.sin(PI*.5*sm(((b+extra-left)/SR-t)/.85))
 g*=10**(power/20)
 base=.43*noise(n,62,172,rng)+.49*noise(n,190,hi,rng)
 if hz:
  ph=2*PI*hz*t+.23*np.sin(2.8*t)+.099*np.cos(3.7*t)
  base+=.8*np.sin(ph)+.28*np.sin(2.004*ph)+.1*np.cos(4.015*ph)
 if zone==3:
  # A wash of distant air outside. It narrows at the lobby.
  base+=noise(n,78,310,rng)*(.6+.2*np.sin(1.072*t))
 if zone==11:
  base+=.45*noise(n,1030,3500,rng)*(.64+.31*np.cos(t))
 g*=1.+.073*np.sin(1.9*t)+.095*np.cos(.93*t)
 for ch in (0,1):
  y=base+.41*noise(n,90,hi,rng)+.21*noise(n,1300,4400,rng)
  dry[left:right,ch]+=g*y
def returns(dst,a,b,zone,rng,src):
 _,_,_,tail,dly,send,*_=ARCH[zone]
 m=tick(tail);t=timebase(m)
 wind=min(tick(.10),(b-a)//4)
 left=max(0,a-wind);right=min(N,b+wind)
 n=right-left
 env=sm((np.arange(n)+(left-a+wind))/(wind*2+1))*sm((b+wind-left-np.arange(n))/(wind*2+1))
 impulse=src[left:right].mean(1)*env
 out_end=min(N,right+m-1)
 for ch in (0,1):
  low=noise(m,92,1170,rng)*np.exp(-6.91*t/tail)
  high=noise(m,940,4700,rng)*np.exp(-13.3*t/tail)
  ir=(low+.53*high)*sm((t-dly)/.016)
  ir*=send/np.linalg.norm(ir)
  for d,weight in ((1,.12),(1.38,.087),(2.11,.046)):
   ir[tick(d*dly+rng.uniform(0,.004))]+=weight
  dst[left:out_end,ch]+=oaconvolve(impulse.astype('f'),ir.astype('f'))[:out_end-left]

def make_space(m):
 rng=np.random.default_rng(SEED)
 room=m['room'].astype(int)
 doors=m['doors'].astype(int);lift=m['lift'].astype(int)
 assert room.shape==(N//SPF,) and doors.shape[1]==4
 starts=np.r_[0,np.flatnonzero(np.diff(room))+1]
 assert room[starts].tolist()==ORDER
 assert len(doors)>=2 and np.all(np.diff(doors,axis=1)>0)
 z=room.copy()
 # The camera crosses modules halfway down each connector. Use its own
 # short room tone between the full-sized spaces, including at paired doors.
 for f in starts[1:-1]:
  z[f-round(FPS*1.87):f+round(FPS*1.82)]=15
 cabin=(int(doors[-2,1]+.61*FPS),int(doors[-1,2]-.58*FPS))
 z[slice(*cabin)]=16
 a=np.r_[0,np.flatnonzero(np.diff(z))+1]*SPF
 b=np.r_[a[1:],N]
 regions=[(int(i),int(j),int(z[i//SPF])) for i,j in zip(a,b)]
 dry=np.zeros((N,2),np.float32)
 for f,lr,w in m['foot']:
  j=int(round(f));assert 0<=j<len(z)
  rail=np.abs(doors[:,1]-j-FPS*.56).min()<FPS*.21
  step(dry,j*SPF,1 if int(lr) else -1,w,int(z[j]),bool(rail),rng)
 foot_db=db(dry)
 for k,(a,b,c,d) in enumerate(doors):
  zone=int(room[a])
  if k<len(doors)-2 and 5 in (int(room[a]),int(room[d])):zone=5
  sliding(dry,a*SPF,b*SPF,False,zone,k>=len(doors)-2,rng)
  sliding(dry,c*SPF,d*SPF,True,zone,k>=len(doors)-2,rng)
 vertical(dry,*lift*SPF,rng)
 print('contacts, doors, lift',len(m['foot']),len(doors),lift/FPS,flush=True)
 vol=np.zeros_like(dry)
 for a,b,zone in regions:
  returns(vol,a,b,zone,rng,dry)
  room_air(vol,a,b,zone,rng)
 print('room responses',len(regions),flush=True)
 dry+=vol
 # Fill the brief rests in the score with the acoustic perspective, not silence.
 # Approach on stone, departure of the first cue, isolation room, lift brake.
 for t0,t1,w,g in ((0.,6.55,1.25,.16),(94.4,107.4,2.7,.16),(180,193.4,2.,.20),
                   (lift[0]/FPS-.40,lift[1]/FPS+.52,.75,.148)):
  j=max(0,tick(t0-w));k=min(N,tick(t1+w));x=np.arange(j,k)/SR
  env=1+g*sm((x-t0+w)/(2*w))*sm((t1+w-x)/(2*w))
  dry[j:k]*=env[:,None]
 fade=tick(.39);dry[:fade]*=sm(timebase(fade)/.39)[:,None]
 fade=tick(1.58);dry[-fade:]*=sm(timebase(fade)[::-1]/1.58)[:,None]
 gain=10**((-36.25-db(dry))/20)
 dry*=gain
 return dry,dict(contacts=len(m['foot']),left=int(np.count_nonzero(m['foot'][:,1]==0)),door_pairs=len(doors),
    foot_rms_dBFS=round(foot_db+20*math.log10(gain),3),lift_seconds=(lift/FPS).tolist(),
    doors_seconds=(doors/FPS).round(5).tolist(),gait_events_0based_120fps=m['foot'][:,:2].astype(int).tolist(),
    acoustic_intervals=[dict(room=k,t0=secs(a),t1=secs(b)) for a,b,k in regions],
    zones={'15':'passage','16':'lift','14':'upper atrium'})
def make_music(m):
 if not SOURCE.is_file() or '--ambient' in sys.argv:
  return np.zeros((N,2),dtype='f'),dict(source=None,placement=[],mode='ambient')
 sr,raw=wavfile.read(SOURCE)
 if sr!=SR or raw.shape!=(4235200,2) or raw.dtype!=np.int32:
  raise ValueError('The timed cue requires 4235200 stereo frames of 48 kHz PCM24/32. Use --ambient to omit music.')
 x=raw.astype(np.float32)/2.**31;del raw
 src=np.asarray(x,dtype='f')
 beat=len(src)//100
 track=np.zeros((N,2),np.float32)
 events=[]
 def clip(start,k,l,level,fadein,fadeout,label,air=False):
  section=src[k*beat:l*beat].copy()
  n=len(section)
  if air:
   # More diffuse, recessed reprise before the chamber. Restore the close
   # original perspective as the visitor approaches the glass.
   age=timebase(n)
   amount=(1.-sm((age-12.)/19.))*.61
   low=sosfilt(butter(2,2450,btype='lowpass',fs=SR,output='sos'),section,axis=0).astype('f')
   far=low.copy()
   for off,weight in ((.052,.13),(.089,.094),(.145,.047)):
    j=tick(off);far[j:]+=low[:-j,::-1]*weight
   section+=(far*.82-section)*amount[:,None]
  if fadein:
   a=tick(fadein);section[:a]*=np.sin(np.linspace(0.,PI/2,a))[:,None]
  if fadeout:
   a=tick(fadeout);section[-a:]*=np.cos(np.linspace(0.,PI/2,a))[:,None]
  assert 0<=start<start+n<=N
  track[start:start+n]+=level*section
  events.append(dict(description=label,start=secs(start),end=secs(start+n),source_from=secs(k*beat),source_to=secs(l*beat),
   gain=level,fade_in_s=fadein,fade_out_s=fadeout))
 # The first opening into the court and the central glass door each have a musical anchor.
 doors=m['doors'].astype(int)
 first=doors[1,1]*SPF-13*beat
 core=doors[12,1]*SPF-42*beat
 clip(first,0,100,.735,3.05,1.52,'Opening court · complete master')
 clip(core,0,84,.690,3.03,4.10,'Glass and laboratory · softer reprise',True)
 # Reconnect the opening harmony and the closing cadence on the common A.
 # Adjacent stems have complementary sine/cosine gains for four beats.
 coda=tick(239.57)-53*beat
 overlap=4*beat/SR
 clip(coda,0,23,.682,2.62,overlap,'Ecology · opening motif')
 clip(coda+19*beat,66,100,.72,overlap,1.53,'Upper gallery · cadence')
 a,b=m['lift']/FPS
 j=tick(a-4.);k=tick(b+3.);u=np.arange(j,k)/SR
 g=1.-.62*sm((u-a+3.8)/3.2)*sm((b+2.54-u)/2.31)
 track[j:k]*=g[:,None]
 return track,dict(source='../mix/Calm_48k.wav',sha256=sha(SOURCE),rate_hz=SR,source_samples=len(src),pulse_seconds=beat/SR,
   placement=events,overlay='Equal power over four pulses at the ecology-to-gallery reprise. Gentle music dip inside the lift.',
   original_pitch_speed=True)
def write_pcm24(file,data):
 # Encode the two source buses as exact signed 24-bit integers. Summing
 # those integers yields every sample of the delivered master without drift.
 tmp=T/('rail_'+file.stem+'_'+str(os.getpid())+'.wav')
 peak=0.;ener=0.
 with wave.open(str(tmp),'wb') as fp:
  fp.setnchannels(2);fp.setsampwidth(3);fp.setframerate(SR)
  for i in range(0,N,SR):
   chunk=data[i:i+SR].astype('<i4',copy=False)
   peak=max(peak,float(abs(chunk).max()))
   q=chunk.astype(np.float64)/8388608
   ener+=np.square(q).sum()
   assert peak<8388607
   fp.writeframesraw(chunk.view('u1').reshape(-1,4)[:,:3].tobytes())
 with wave.open(str(tmp),'rb') as fp:
  assert (fp.getnframes(),fp.getsampwidth(),fp.getnchannels(),fp.getframerate())==(N,3,2,SR)
 tmp.replace(file)
 return dict(name=file.name,peak=peak/8388608,peak_dBFS=round(20*math.log10(peak/8388608),3) if peak else None,
   rms_dBFS=round(10*math.log10(ener/N/2),3) if ener else None,sha256=sha(file),bytes=file.stat().st_size)
def inputs():
 with np.load(MOTION) as x:
  sound={k:x[k].copy() for k in ('room','doors','foot','lift')}
  hashes={k:hashlib.sha256(v.tobytes()).hexdigest() for k,v in sound.items()}
 return sound,hashes
def master():
 T.mkdir(parents=True,exist_ok=True)
 m,hashes=inputs()
 score,edit=make_music(m)
 bed,events=make_space(m)
 peak=float(np.max(np.abs(score+bed)))
 gain=min(1.,.875/peak)
 music=np.rint(score*(gain*8388608)).astype(np.int32)
 space=np.rint(bed*(gain*8388608)).astype(np.int32)
 del score,bed
 assert inputs()[1]==hashes,'Motion changed. Rebuild the score.'
 files=[]
 for stem,pcm in [('Music',music),('Space',space),('Final',music+space)]:
  files.append(write_pcm24(W/(stem+'.wav'),pcm));print(files[-1],flush=True)
 # Read all three buses back, verifying every 24-bit L/R sum.
 readers=[wave.open(str(W/f['name']),'rb') for f in files]
 for _ in range(SECS):
  left,right,master=[from24(r.readframes(SR)) for r in readers]
  assert len(master)==SR*2 and np.array_equal(left+right,master)
 for r in readers:r.close()
 report=dict(seconds=SECS,frames=N//SPF,rate=SR,channels=2,bits=24,samples=N,seed=SEED,
  program=sha(Path(__file__)),motion_inputs=hashes,master_gain=gain,sample_accurate_sum=True,files=files,
  score=edit,effects=events)
 (W/'audio.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf-8')
 print('Verified stereo sum',N,flush=True)
def from24(b):
 a=np.frombuffer(b,'u1').reshape(-1,3).astype(np.int32)
 return ((a[:,0]<<8)|(a[:,1]<<16)|(a[:,2]<<24))>>8
if __name__=='__main__':master()
