"""Court audio conform. Keep the delivered music PCM unchanged, using the original
Tour synthesis library for Foley, room tone and reverb at the new camera times.
Run after the refit audit. With --ambient or no Tour/Music.wav, omit the score.
"""
from pathlib import Path
from importlib.util import spec_from_file_location, module_from_spec
import os, json, sys, wave, math, hashlib
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.signal import resample_poly
from contextlib import ExitStack

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from plan import W, T, FPS, N, RISE
from motion import route

OUT=W/'audio'
OLD=W.parent/'Tour'
AMBIENT='--ambient' in sys.argv or not (OLD/'Music.wav').exists()
MUSIC=(OUT if AMBIENT else OLD)/'Music.wav'
ORIGINAL=OLD/'src'/'sound.py'
spec=spec_from_file_location('promenade_synthesis', ORIGINAL)
fx=module_from_spec(spec)
spec.loader.exec_module(fx)
fx.T=T
for var in ('TEMP','TMP','TMPDIR'):os.environ[var]=str(T)
SR=fx.SR
SPF=fx.SPF
assert N*SPF==fx.N and FPS*SPF==SR==48000
def load(p):
    return json.loads(p.read_text('utf-8-sig'))
def hashs():
    return {str(p.relative_to(W.parent)).replace('\\','/'):fx.sha(p) for p in
            (MUSIC,ORIGINAL,W/'motion.npz',W/'walk.json',W/'Refit/walk_check.json',W/'src'/'motion.py',Path(__file__).resolve())}

def original():
    if AMBIENT:
        return dict(name=MUSIC.name,sha256=fx.sha(MUSIC)),dict(source=None,mode='ambient',placement=[])
    if not (OLD/'audio.json').exists():
        # A custom, premixed 240-second music bed is also valid.
        return dict(name=MUSIC.name,sha256=fx.sha(MUSIC)),dict(source='../../Tour/Music.wav')
    a=load(OLD/'audio.json')
    previous=next(file for file in a['files'] if file['name']=='Music.wav')
    assert previous['sha256']==fx.sha(MUSIC)
    assert a['program']==fx.sha(ORIGINAL)
    return previous,a['score']

def contacts(m,walk):
    # Recreate precisely the pre-bob path; differentiating the final eye instead
    # accumulates enough drift to switch the foot we hear on long corridors.
    knots,wait,_,(_,end)=route()
    knots[:,3]=np.unwrap(knots[:,3],period=360)
    dist=np.linalg.norm(np.diff(knots[:,:2],axis=0),axis=1)
    turn=np.linalg.norm(np.diff(knots[:,3:5],axis=0),axis=1)
    dt=np.maximum.reduce([dist/walk['cruise'],turn/51.,np.asarray(wait[1:]),np.full_like(dist,.055)])
    clock=np.r_[0,np.cumsum(dt)]
    clock*=(N-1)/FPS/clock[-1]
    knots[end:,2]-=RISE
    path=PchipInterpolator(clock,knots)(np.arange(N)/FPS)
    for j,sec in enumerate([.24,.24,.157,.35,.315,.22]):
        path[:,j]=gaussian_filter1d(path[:,j],sec*FPS,mode='nearest')
    ds=np.linalg.norm(np.diff(path[:,:2],axis=0,prepend=path[:1,:2]),axis=1)
    speed=gaussian_filter1d(ds*FPS,15)
    weight=np.minimum(speed/1.8,1)
    cycles=np.cumsum(ds/np.clip(.46+.18*speed,.47,.84))
    phase=np.pi*cycles
    yaw=np.deg2rad(path[:,3])
    check=path[:,:3].copy()
    check[:,0]+=.014*weight*np.cos(yaw)*np.sin(phase)
    check[:,1]-=.014*weight*np.sin(yaw)*np.sin(phase)
    check[:,2]+=m['dz']
    check[:,2]+=1.622-.009*weight*np.cos(2*phase)
    err=float(np.max(np.abs(check-m['eye'])))
    assert err<1e-6,('Camera no longer matches gait',err)
    assert abs(float(ds.sum())-walk['distance'])<1e-6
    # Each integer phase is the low point of a step. Interpolate its exact
    # sample between 120 Hz shutter times, keeping left/right polarity.
    indices=np.flatnonzero(np.diff(np.floor(cycles))>0)+1
    indices=indices[speed[indices]>.21]
    feet=[]
    for f in indices:
        c=int(np.floor(cycles[f]))
        t=f-1+(c-cycles[f-1])/(cycles[f]-cycles[f-1])
        feet.append((round(t*SPF),1 if c%2 else -1,float(weight[f])))
    samples=np.array([p[0] for p in feet])
    assert not np.any((samples>(walk['lift'][0]-1)*SPF)&(samples<(walk['lift'][1]-1)*SPF))
    assert np.diff(samples).min()>SR*.25
    return feet,err

def acoustic_zones(report,walk,m):
    # Zone changes at actual threshold crossings, including A/B/C which
    # have no slider. The east office and containment spur are both visited twice.
    entries={'01':15,'02':4,'A':15,'03':1,'B':15,'04':8,'05':15,'06':7,
             '07':10,'C':15,'08':2,'09':15,'10':6,'11':15,'12':5,'13':5,
             '14':15,'15':9,'16':15,'17':13,'18':11,'19':15,'20':16,'21':15}
    z=np.full(N,3,dtype='i2')
    crossings=sorted(report['thresholds'],key=lambda e:e['centre'])
    for e in crossings:
        key=e['gate']
        j=e['centre']-1
        newzone=entries[key]
        if key in ('06','17') and z[j-1]==newzone:newzone=15
        z[j:]=newzone
    j=next(i for name,i in walk['sections'] if name=='回望日光树庭')-1
    out=np.where((np.arange(N)<j)&(m['eye'][:,2]>6)&(m['eye'][:,0]>9.25))[0][-1]+1
    z[out:]=14
    live=[(q['gate'],q['centre']) for q in crossings if q['moving']]
    assert live==[(e[0],e[3]) for e in walk['events']]
    starts=np.r_[0,np.flatnonzero(np.diff(z))+1]
    assert z[starts].tolist()==[3,15,4,15,1,15,8,15,7,15,10,15,2,15,6,15,5,15,9,15,13,15,11,15,16,15,14]
    spans=[(int(a*SPF),int(b*SPF),int(z[a])) for a,b in zip(starts,np.r_[starts[1:],N])]
    return z,spans,[q['centre']-1 for q in crossings if q['moving']]

def mix_space(m,walk,qa):
    rng=np.random.default_rng(fx.SEED)
    z,spans,rails=acoustic_zones(qa,walk,m)
    feet,err=contacts(m,walk)
    dry=np.zeros((fx.N,2),np.float32)
    rails=np.array(rails)*SPF
    for sample,sign,weight in feet:
        rail=bool(np.min(np.abs(rails-sample))<.19*SR)
        fx.step(dry,sample,sign,weight,int(z[sample//SPF]),rail,rng)
    foot_db=fx.db(dry)
    cues=[]
    for key,*fr in walk['events']:
        # Blender is one-based. Sample zero is the first displayed frame.
        a,b,threshold,c,d=[f-1 for f in fr]
        anim=m['gate'][:,int(key)-1]
        assert a<b<threshold<c<d
        assert np.allclose(anim[[a,b,threshold,c,d]],[0,1,1,1,0])
        assert np.all(np.diff(anim[a:b+1])>=0) and np.all(np.diff(anim[c:d+1])<=0)
        lift=key in ('20','21')
        zone=next((k for k in (5,9,13) if k==z[a] or k==z[d]),int(z[a]))
        fx.sliding(dry,a*SPF,b*SPF,False,zone,lift,rng)
        fx.sliding(dry,c*SPF,d*SPF,True,zone,lift,rng)
        cues.append({'gate':key,'open_samples':[a*SPF,b*SPF],'pass_sample':threshold*SPF,
                     'close_samples':[c*SPF,d*SPF]})
    assert len(cues)==23 and np.all(m['gate'][:,21]==1)
    lift=np.asarray(walk['lift'],dtype=int)-1
    assert np.allclose(m['dz'][lift],[0.,RISE],atol=1e-6)
    assert cues[-2]['close_samples'][1]<lift[0]*SPF and cues[-1]['open_samples'][0]>lift[1]*SPF
    fx.vertical(dry,*lift*SPF,rng)
    print('Walk',len(feet),'door cycles',len(cues),'lift',lift/FPS,'gait error',err,flush=True)
    # Reuse Tour's actual diffuse room profiles, air, machines, and connector
    # spaces. Crossfades remain at a fixed time at the current speed.
    wet=np.zeros_like(dry)
    for a,b,zone in spans:
        fx.returns(wet,a,b,zone,rng,dry)
        fx.room_air(wet,a,b,zone,rng)
    dry+=wet
    del wet
    # Keep the air beds exposed during the three unchanged gaps in the score.
    for t0,t1,w,g in ((0.,6.55,1.25,.16),(94.4,107.4,2.7,.16),(180,193.4,2.,.20),
                       (lift[0]/FPS-.40,lift[1]/FPS+.52,.75,.148)):
        j=max(0,fx.tick(t0-w));k=min(fx.N,fx.tick(t1+w));x=np.arange(j,k)/SR
        env=1+g*fx.sm((x-t0+w)/(2*w))*fx.sm((t1+w-x)/(2*w))
        dry[j:k]*=env[:,None]
    fade=fx.tick(.39);dry[:fade]*=fx.sm(fx.timebase(fade)/.39)[:,None]
    fade=fx.tick(1.58);dry[-fade:]*=fx.sm(fx.timebase(fade)[::-1]/1.58)[:,None]
    gain=10**((-36.25-fx.db(dry))/20)
    dry*=gain
    return dry,dict(contacts=len(feet),left=sum(lr<0 for _,lr,w in feet),door_pairs=len(cues),
        foot_rms_dBFS=round(foot_db+20*math.log10(gain),3),lift_seconds=(lift/FPS).tolist(),
        lift_samples=(lift*SPF).tolist(),door_cues=cues,always_open=['22'],
        gait_events_sample_side=[[pos,side] for pos,side,_ in feet],camera_gait_error_m=err,
        acoustic_intervals=[dict(room=k,t0=fx.secs(a),t1=fx.secs(b)) for a,b,k in spans],
        zones={'15':'passage','16':'lift','14':'upper atrium'})

def read_pcm(file):
    with wave.open(str(file),'rb') as fp:
        assert (fp.getnframes(),fp.getsampwidth(),fp.getnchannels(),fp.getframerate())==(fx.N,3,2,SR)
        result=np.empty((fx.N,2),dtype=np.int32)
        for k in range(0,fx.N,SR):
            result[k:k+SR]=fx.from24(fp.readframes(SR)).reshape(-1,2)
        return result

def verify():
    # Peak intersample estimate uses a 4x polyphase filter without boundary
    # truncation at one-second blocks.
    files=[MUSIC,OUT/'Space.wav',OUT/'Final.wav']
    peak=0.;dev=0;quiet=float('inf')
    with ExitStack() as stack:
        readers=[stack.enter_context(wave.open(str(f),'rb')) for f in files]
        for j in range(fx.SECS):
            a,b,c=[fx.from24(fp.readframes(SR)) for fp in readers]
            assert c.shape==(SR*2,) and np.array_equal(a+b,c)
            dev=max(dev,int(np.max(np.abs(np.diff(c.reshape(-1,2),axis=0)))))
            quiet=min(quiet,fx.db(c.astype(np.float64)/(1<<23)))
        assert all(fp.tell()==fx.N for fp in readers)
        fp=readers[-1]
        for s in range(0,fx.N,SR*4):
            start=max(0,s-64);end=min(fx.N,s+SR*4+64)
            fp.setpos(start)
            a=fx.from24(fp.readframes(end-start)).astype('f').reshape(-1,2)/float(1<<23)
            b=resample_poly(a,4,1,axis=0)
            peak=max(peak,float(np.max(np.abs(b[(s-start)*4:(s-start+4*SR)*4]))))
    assert peak<.8913 and quiet>-80
    return dict(oversampled_peak_dBFS=round(20*math.log10(peak),3),
                oversampling=4,quietest_second_dBFS=quiet,max_consecutive_step=dev/(1<<23),
                exact_sum_stereo_samples=fx.N)

def main():
    OUT.mkdir(exist_ok=True);T.mkdir(exist_ok=True,parents=True)
    previous=load(OUT/'mix.json') if (OUT/'mix.json').is_file() else {}
    generated={f['name']:f['sha256'] for f in previous.get('files',[])}
    for name in ('Final.wav','Space.wav'):
        if (OUT/name).exists() and generated.get(name)!=fx.sha(OUT/name):
            raise FileExistsError(f'Move your custom Court/audio/{name} before generating a mix')
    if AMBIENT:
        print('Synthesizing footsteps, doors, lift and room tone without music.',flush=True)
        if MUSIC.exists():
            with wave.open(str(MUSIC),'rb') as fp:
                if any(any(fp.readframes(SR)) for _ in range(fx.SECS)):
                    raise FileExistsError('Move your custom Court/audio/Music.wav before ambient synthesis')
        else:
            fx.write_pcm24(MUSIC,np.zeros((fx.N,2),dtype=np.int32))
    before=hashs()
    old,score=original()
    qa=load(W/'Refit/walk_check.json')
    walk=load(W/'walk.json')
    assert qa['passed'] and qa['motion_sha256']==before['Court/motion.npz']
    with np.load(W/'motion.npz',allow_pickle=False) as m:
        bed,events=mix_space(m,walk,qa)
    assert np.all(np.isfinite(bed))
    space=np.rint(bed*float(1<<23)).astype(np.int32);del bed
    total=read_pcm(MUSIC)
    total+=space
    assert np.max(np.abs(total))<.876*(1<<23)
    assert before==hashs(), 'Inputs changed during mix'
    files=[dict(old,path='Music.wav' if AMBIENT else '../../Tour/Music.wav')]
    for name,pcm in [('Space.wav',space),('Final.wav',total)]:
        info=fx.write_pcm24(OUT/name,pcm)
        print(info,flush=True)
        files.append(dict(info,path=name))
    del space,total,pcm
    checks=verify()
    print('Verified 24-bit PCM sum, gains 1.0 + 1.0',checks,flush=True)
    report=dict(seconds=fx.SECS,frames=N,rate=SR,channels=2,bits=24,samples=fx.N,
                samples_per_frame=SPF,seed=fx.SEED,inputs=before,files=files,master_gain=1.,
                track_gain={'music':1.,'space':1.},sample_accurate_sum=True,quality=checks,
                music_unchanged=not AMBIENT,score=score,effects=events,
                method=('Ambient only. ' if AMBIENT else 'Tour/Music.wav unchanged. ')+
                'Tour/src/sound.py effects and acoustic profiles. Re-timed to this camera and every crossing, including two return trips. Stair and floor contacts from exact pre-bob step phase, no steps in motion during the lift. All event times zero-based at 48 kHz.')
    if report['score'].get('source')=='../mix/Calm_48k.wav':
        report['score']['source']='../../../mix/Calm_48k.wav'
    assert before==hashs(), 'Inputs changed during confirmation'
    (OUT/'mix.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

if __name__=='__main__':
    main()
