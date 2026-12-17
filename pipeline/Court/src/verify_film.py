"""Frame, timing, and stereo waveform QC for the Court master.

Run python -B src/verify_film.py "output/Court/Refit/Rhine_Court_4K120.mp4" [--play] [--cpu].
Ordinary operation reads the movie once through a full-speed decoder. --play
throttles it to wall-clock time. The 4K decode precedes reduction to NV12.
Measurements use luma at 288x162. Thumbnail equality is not a native hash.
"""
from __future__ import annotations
import argparse
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess as sp
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
from PIL import Image, ImageDraw

FF = os.environ.get('RHINE_FFMPEG','ffmpeg')
FP = os.environ.get('RHINE_FFPROBE','ffprobe')
SAMPLE_RATE, FPS, SECONDS = 48000, 120, 240
W, H, FOOT = 288, 162, 21
FFBASE = [FF, '-hide_banner', '-v', 'error', '-nostdin', '-xerror']

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def ranges(mask):
    # [first, last] inclusive, one-based.
    ends = np.flatnonzero(np.diff(np.r_[False, mask, False].astype(np.int8)))
    return [[int(i)+1, int(j)] for i,j in ends.reshape((-1,2))]

def contiguous(packets):
    return all(int(a['pts']) + int(a['duration']) == int(b['pts'])
               for a,b in zip(packets,packets[1:]))

def indexed(path, seconds, check, warn, route):
    entries = ('stream=index,codec_type,codec_name,profile,codec_tag_string,width,height,'
               'pix_fmt,color_range,color_space,color_primaries,color_transfer,r_frame_rate,'
               'avg_frame_rate,time_base,start_time,nb_frames,duration,sample_rate,channels,'
               'bit_rate:format=duration:chapter=start_time,end_time:chapter_tags=title:'
               'packet=stream_index,pts,dts,duration')
    data = json.loads(sp.check_output([FP,'-v','error','-of','json','-show_entries',
                                      entries, str(path)]))
    vs, au = ([v for v in data['streams'] if v['codec_type']==kind] for kind in ('video','audio'))
    check(len(vs)==len(au)==1, 'expected one video stream and one stereo soundtrack')
    if not vs or not au:
        raise ValueError('missing video or audio stream')
    v, a = vs[0], au[0]
    n = int(FPS*seconds)
    check((v.get('width'),v.get('height')) == (3840,2160),'expected UHD 3840x2160')
    check(v.get('codec_name')=='hevc' and v.get('profile')=='Main 10' and
          v.get('pix_fmt')=='yuv420p10le','expected HEVC Main 10, 4:2:0 10 bit')
    check(all(Fraction(v[k])==FPS for k in ('avg_frame_rate','r_frame_rate')), 'expected 120 fps')
    check(int(v['nb_frames'])==n,'video stream frame count')
    check(a.get('codec_name')=='aac' and int(a.get('sample_rate',0))==SAMPLE_RATE and
          a.get('channels')==2,'expected stereo AAC at 48 kHz')
    check(all(v.get(k)=='bt709' for k in ('color_space','color_transfer','color_primaries'))
          and v.get('color_range')=='tv','expected limited-range BT.709')
    for s in (v,a):
        check(abs(float(s['start_time']))<1e-6 and abs(float(s['duration'])-seconds)<.000025,
              s['codec_type']+' stream start or duration')
    check(abs(float(data['format']['duration'])-seconds)<.000025,'container duration')
    pv, pa = ([p for p in data['packets'] if p['stream_index']==s['index']] for s in (v,a))
    scale = Fraction(v['time_base'])
    tick = Fraction(1,FPS) / scale
    order = sorted(int(p['pts']) for p in pv)
    pts = (tick.denominator==1 and len(order)==n and order==[j*int(tick) for j in range(n)])
    dts = all(int(p['dts']) < int(q['dts']) for p,q in zip(pv,pv[1:]))
    vd = all('duration' not in p or int(p['duration'])==tick for p in pv)
    check(pts,'CFR presentation timestamps')
    check(dts,'non-monotonic video decode order')
    check(vd,'video packet duration')
    at = Fraction(a['time_base'])
    astart = int(pa[0]['pts'])*at
    aend = (int(pa[-1]['pts'])+int(pa[-1]['duration']))*at
    # Count AAC priming packets, but compare the presented waveform from t=0.
    ap = contiguous(pa) and -Fraction(4096,SAMPLE_RATE)<=astart<=0 and aend==seconds
    check(ap, 'AAC packet timeline discontinuity or end mismatch')
    out = dict(video=v, audio_stream=a, container_s=float(data['format']['duration']),
               video_packets=len(pv), audio_packets=len(pa), raw_audio_first_s=float(astart),
               audio_end_s=float(aend), cfr_pts=pts, monotonic_video_dts=dts, constant_packet_duration=vd,
               pts_tick=str(tick), aac_contiguous=ap, video_first_pts=order[0],
               video_last_pts=order[-1], last_picture_s=float(order[-1]*scale))
    chapters=data.get('chapters',[])
    out['chapters']=chapters
    if chapters:
        starts=[float(ch['start_time']) for ch in chapters]
        check(starts[0]==0 and all(a<b for a,b in zip(starts,starts[1:]))
              and abs(float(chapters[-1]['end_time'])-seconds)<.0011,'chapter ordering or end')
        planned = [(fr-1)/FPS for _,fr in route['sections'] if fr<=n]
        if len(chapters)==len(planned):
            warn(max(abs(a-b) for a,b in zip(starts,planned))<.0011, 'chapter times differ from walk.json')
    return out

def pcm(path):
    return np.frombuffer(sp.check_output([*FFBASE, '-i',str(path), '-map','0:a:0',
        '-ar',str(SAMPLE_RATE), '-ac','2','-f','f32le','pipe:1']), dtype='<f4').reshape((-1,2))

def db(norm):
    return round(20*math.log10(max(1.e-9,float(norm))),4)

def wave(path, reference, seconds, check):
    raw = pcm(path)
    length=seconds*SAMPLE_RATE
    check(length<=len(raw)<length+1024,'decoded sample count including AAC end padding')
    if len(raw)<length:
        raise ValueError('truncated soundtrack')
    y=raw[:length].reshape((seconds,SAMPLE_RATE,2))
    peak=float(np.max(np.abs(y)))
    check(np.isfinite(y).all() and 0 < peak < 1,'invalid/empty/clipped PCM output')
    # Two short reductions avoid retaining a complete up-converted float64 waveform.
    def dot(x,y):
        return np.einsum('nsk,nsk->n',x,y,dtype=np.float64,optimize=False)
    yy=dot(y,y)
    rms=np.sqrt(yy/(2*SAMPLE_RATE))
    check(bool(np.all(rms>1e-6)), 'one or more silent seconds')
    audio=dict(decoded_samples_per_channel=len(raw),presented_samples_per_channel=length,
        padding_samples=len(raw)-length,peak_dbfs=db(peak),
        first_second_rms_dbfs=db(rms[0]),last_second_rms_dbfs=db(rms[-1]),
        quietest_second=int(np.argmin(rms)),quietest_rms_dbfs=db(min(rms)),
        first_20ms_peak_dbfs=db(np.abs(raw[:960]).max()),
        last_20ms_peak_dbfs=db(np.abs(raw[length-960:length]).max()),
        rms_dbfs_per_second=[db(x) for x in rms])
    if not reference.is_file():
        check(False,'missing mix reference '+str(reference))
        return audio
    original=pcm(reference)
    # AAC references may contain up to one trailing frame of encoder padding.
    if reference.suffix.lower()=='.mp4' and length<=len(original)<length+1024:
        original=original[:length]
    check(len(original)==length, 'PCM reference length')
    if len(original)!=length:
        return audio
    x=original.reshape(y.shape)
    xx=dot(x,x)
    xy=dot(x,y)
    corr=xy/np.sqrt(np.maximum(1e-20,xx*yy))
    overall=float(xy.sum()/np.sqrt(max(1e-20,xx.sum()*yy.sum())))
    check(overall>.985, 'low zero-lag correlation with reference')
    check(bool(np.min(corr)>.975),'localized audio mismatch with reference')
    audio.update(reference=str(reference),reference_sha256=sha(reference),
         correlation=overall,lowest_second=int(np.argmin(corr)),min_correlation=float(corr.min()),
         first_second_correlation=float(corr[0]),last_second_correlation=float(corr[-1]),
         correlation_by_second=corr.round(7).tolist())
    return audio

def still(buf):
    # Convert just the selected NV12 thumbnails, using studio range BT.709.
    yuv=np.frombuffer(buf,dtype=np.uint8)
    y=(yuv[:W*H].reshape(H,W).astype('f4')-16)*(255/219)
    uv=yuv[W*H:].reshape(H//2,W//2,2).astype('f4')
    u,v=((uv.repeat(2,0).repeat(2,1)-128)*(255/224)).transpose(2,0,1)
    rgb=np.stack((y+1.5748*v, y-.187324*u-.468124*v, y+1.8556*u),-1)
    return Image.fromarray(np.uint8(np.clip(rgb+.5,0,255)))

def board(out, name, samples, columns, rows, images):
    sheet=Image.new('RGB',(columns*W,rows*(H+FOOT)),(15,49,47))
    draw=ImageDraw.Draw(sheet)
    for x,y,t,f in samples:
        if f not in images:continue
        sx,sy=x*W,y*(H+FOOT)
        sheet.paste(images[f],(sx,sy))
        draw.text((sx+7,sy+H+3),t+'   /   F%05d'%f,fill=(241,241,224))
    sheet.save(out/(name+'.jpg'),quality=94,subsampling=0)

def targets(seconds, route):
    # All frame numbers in the route and boards refer to Blender's one-based timeline.
    n=seconds*FPS
    requests={}
    for minute in range((seconds+59)//60):
        j=minute*60
        frames=[(k%6,k//6,'%02d:%02d.5'%(minute,k),(j+k)*FPS+FPS//2+1)
                for k in range(min(seconds-j,60))]
        requests['film_minute%d'%(minute+1)]=(frames,6,(len(frames)+5)//6)
    frames=[]
    for i,(gate,a,b,c,d,e) in enumerate(route['events']):
        for col,(moment,k) in enumerate(zip(('CLOSED','OPENING','OPEN','CROSS'),(a,(a+b)//2,b,c))):
            frames.append((col+4*(i//12),i%12,'D'+gate+'   '+moment,k))
    requests['film_doors']=(frames,8,12)
    a,b=route['lift']
    left,right=route['events'][-2:]
    steps=[left[1],left[2],left[3],left[5],
           a,round((a*3+b)/4),(a+b)//2,round((a+3*b)/4),
           b,right[1],(right[1]+right[2])//2,right[2],
           right[3],right[4],right[5],min(n,right[5]+140)]
    tags=['BOARDING']*4+['LIFT']*5+['ALIGHTING']*7
    requests['film_lift']=([(i%4,i//4,tags[i],f) for i,f in enumerate(steps)],4,4)
    edges=[1,2,16,31,61,91,FPS+1,FPS*2+1,n-FPS*2,n-FPS,n-89,n-59,n-29,n-14,n-1,n]
    requests['film_ends']=([(i%4,i//4,('HEAD' if i<8 else 'TAIL'),f) for i,f in enumerate(edges)],4,4)
    return requests
def decode(movie, seconds, wanted, use_gpu, play):
    if use_gpu:
        vf=(f'scale_cuda={W}:{H}:format=nv12:interp_algo=bilinear,hwdownload,format=nv12')
        hw=['-hwaccel','cuda','-hwaccel_output_format','cuda']
    else:
        vf=f'scale={W}:{H}:flags=area,format=nv12'
        hw=[]
    cmd=[*FFBASE,*(['-readrate','1'] if play else []),*hw,'-i',str(movie),'-map','0:v:0',
         '-vf',vf,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','nv12','pipe:1']
    frame_size=W*H*3//2
    n=0
    previous=None
    previous_raw=None
    images={}
    rows=[]
    strongest=[]
    jumps=[]
    start=time.monotonic()
    with sp.Popen(cmd,stdout=sp.PIPE,bufsize=frame_size*4) as child:
        try:
            while True:
                buf=child.stdout.read(frame_size)
                if not buf:break
                if len(buf)!=frame_size:raise ValueError('incomplete raw frame')
                n+=1
                luma=np.frombuffer(buf, dtype=np.uint8, count=W*H).astype(np.int16)
                diff=np.abs(luma-previous) if n>1 else np.zeros_like(luma)
                mad=float(diff.mean())*(255/219)
                avg=(float(luma.mean())-16.)*(255/219)
                hi=int(luma.max())
                unchanged=(n>1 and buf==previous_raw)
                rows.append([n,avg,mad,int(diff.max()),int(np.count_nonzero(diff>17)),int(unchanged),hi])
                if n in wanted:images[n]=still(buf)
                if n>1:
                    # Keep both sides of the highest local changes, even on smooth pans.
                    if not strongest or mad>=strongest[-1][0] or len(strongest)<8:
                        strongest=sorted([*strongest,(mad,n,previous_raw,buf)],key=lambda x:-x[0])[:8]
                    if n>12 and mad>4.5:
                        score=mad/max(.15,sum(r[2] for r in rows[-12:-1])/11)
                        if score>=2.6:
                            jumps=sorted([*jumps,(score,n,previous_raw,buf)],key=lambda x:-x[0])[:8]
                previous=luma
                previous_raw=buf
                if n%(FPS*30)==0:
                    print('QC decoded %05d / %05d   wall %.1f s'%(n,FPS*seconds,time.monotonic()-start),
                          flush=True)
        finally:
            child.stdout.close()
            code=child.wait()
    if code or n==0:raise RuntimeError('video decoder returned %s after %d frames'%(code,n))
    peak_list=[]
    for score,k,a,b in jumps+strongest:
        if k in peak_list: continue
        images[k-1]=still(a)
        images[k]=still(b)
        peak_list.append(k)
    return np.array(rows),images,peak_list,time.monotonic()-start

def pictures(path, seconds, route, out, play, cpu, check, warn):
    n=FPS*seconds
    boards=targets(seconds,route)
    wanted={k for samples,_,_ in boards.values() for _,_,_,k in samples if 1<=k<=n}
    backend='CPU' if cpu else 'NVDEC + scale_cuda'
    try:
        rows,frames,largest,elapsed=decode(path,seconds,wanted,not cpu,play)
    except (OSError,RuntimeError,ValueError) as error:
        if cpu: raise
        print('GPU decoder unavailable, checking with software decoder:',error,flush=True)
        backend='CPU fallback'
        rows,frames,largest,elapsed=decode(path,seconds,wanted,False,play)
    count=len(rows)
    check(count==n,'actual decoded frame count %d != %d'%(count,n))
    check(not wanted.difference(frames),'missing frame targets after decode')
    if play:check(elapsed>=seconds-1.,'readrate did not play at requested speed')
    np.savetxt(out/'film_motion.csv',rows,
      header='frame,mean_y_full,mean_abs_y_change_full,max_y_change_tv,pixels_dy_tv_above_17,identical_nv12_thumbnail,max_y_tv',
      delimiter=',',comments='',fmt=['%d','%.5f','%.5f','%d','%d','%d','%d'])
    if count!=n:
        return dict(decoded_frames=count,backend=backend,decode_wall_s=elapsed)
    y=rows[:,1]
    change=rows[:,2]
    interior=(rows[:,0]>FPS)&(rows[:,0]<=count-2*FPS) if seconds>3 else np.ones(n,dtype=bool)
    near_black=(y<4)&(rows[:,6]<42)
    dark_bad=(y<6)&interior
    white_bad=(y>249)&interior
    same=(rows[:,5]!=0)&interior
    flat=change<.003
    flat[0]=False
    stalled=[r for r in ranges(flat&interior) if r[1]-r[0]>=FPS//4-1]
    repeats=ranges(same)
    check(not np.any(dark_bad),'interior black or very dark frames')
    check(not np.any(white_bad),'interior whiteout frames')
    warn(not repeats,'interior identical thumbnail pairs, review film_motion.csv')
    warn(not stalled,'interior motion below 0.003 luma for at least 0.25 s')
    # Short localized jumps can indicate bad joins or obstructed views. These are
    # review flags only. A light switch or a close doorway can also trigger them.
    med=np.median(np.lib.stride_tricks.sliding_window_view(np.pad(change,7,mode='edge'),15),axis=1)
    ratios=change/np.maximum(med,.15)
    abrupt=interior&((change>28)|((change>5)&(ratios>3.2)))
    warn(not abrupt.any(),'rapid local change, inspect film_changes.jpg and film_motion.csv')
    def sample(k):
        j=k-1
        return dict(frame=int(k),y=round(float(y[j]),4),delta=round(float(change[j]),4),
                    vs_median=round(float(ratios[j]),3))
    def window(start,end):
        x=slice(start-1,end)
        return dict(first_frame=start,last_frame=end,
                    min_y=round(float(y[x].min()),4),max_y=round(float(y[x].max()),4),
                    largest_step=sample(start+int(change[x].argmax())),
                    identical_thumbnails=int(same[x].sum()),spikes=int(abrupt[x].sum()))
    events=[]
    for gate,a,b,c,d,e in route['events']:
        events.append(dict(gate=gate,open_start=a,fully_open=b,cross=sample(c),closing=d,
                           shut=e,window=window(a,e)))
    lift=window(*route['lift'])
    lift['midpoint']=sample(sum(route['lift'])//2)
    section_stats=[]
    sections=route['sections']
    for i,(name,a) in enumerate(sections):
        b=sections[i+1][1]-1 if i+1<len(sections) else n
        if a<=n:section_stats.append(dict(name=name,**window(a,min(n,b))))
    peaks=[]
    for i,k in enumerate(largest):
        for j in (0,1):
            peaks.append(((i%2)*2+j,i//2,'BEFORE' if j==0 else 'AFTER',k-1+j))
    if peaks:boards['film_changes']=(peaks,4,(len(largest)+1)//2)
    for name,(samples,col,row) in boards.items():
        board(out,name,samples,col,row,frames)
    return dict(decoded_frames=count,backend=backend,decode_wall_s=round(elapsed,3),readrate_1x=play,
           analysis='Full-resolution decode, NV12 thumbnails at 288x162. Luma normalized from TV range to 0..255. Frame numbers start at 1.',
           measurement_window='Exclude the first 1 s and last 2 s for fades' if seconds>3 else 'all frames',
           head=sample(1),tail=sample(n),min_luma=sample(1+int(np.where(interior,y,np.inf).argmin())),
           max_luma=sample(1+int(np.where(interior,y,-np.inf).argmax())),
           near_black_runs=ranges(near_black),interior_dark=ranges(dark_bad),interior_white=ranges(white_bad),
           repeated_nv12_thumbnail_runs=ranges(rows[:,5]!=0),interior_exact_thumbnail_repeats=repeats,
           slow_intervals=stalled,step_percentiles_50_95_99=np.percentile(change,[50,95,99]).round(5).tolist(),
           jump_candidates=[sample(j+1) for j in np.flatnonzero(abrupt)[:100]],jump_count=int(abrupt.sum()),
           largest_changes=[sample(int(j)+1) for j in np.argsort(-change)[:12]],
           sections=section_stats,door_events=events,lift=lift,proofs=[name+'.jpg' for name in boards])

def audit(movie, out, reference, route, *, seconds=SECONDS, play=False, cpu=False):
    errors=[]
    notes=[]
    def check(ok,why):
        if not ok:errors.append(why)
    def warn(ok,why):
        if not ok:notes.append(why)
    out.mkdir(exist_ok=True,parents=True)
    started=time.monotonic()
    initial=movie.stat()
    report=dict(file=str(movie),bytes=initial.st_size,expected_seconds=seconds,
                expected_frames=seconds*FPS,errors=errors,review=notes)
    try:
        check(route['frames']==seconds*FPS,'walk and movie lengths differ')
        streams=indexed(movie,seconds,check,warn,route)
        report['streams']=streams
        print('QC',streams['video_packets'],'video packets, PTS',streams['cfr_pts'],
              'AAC end',streams['audio_end_s'],'s',flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            digest=pool.submit(sha,movie)
            audio=pool.submit(wave,movie,reference,seconds,check)
            report['picture']=pictures(movie,seconds,route,out,play,cpu,check,warn)
            report['sha256']=digest.result()
            report['audio']=audio.result()
        final=movie.stat()
        check((initial.st_size,initial.st_mtime_ns)==(final.st_size,final.st_mtime_ns),
              'input changed during audit')
    except Exception as exc:
        errors.append(type(exc).__name__+': '+str(exc))
    report.update(passed=not errors,elapsed_s=round(time.monotonic()-started,3))
    dest=out/'film_audit.json'
    dest.write_text(json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False),'utf-8')
    pic=report.get('picture',{})
    sound=report.get('audio',{})
    print('QC', 'PASS' if not errors else 'FAIL', 'frames',pic.get('decoded_frames'),
          'door events',len(pic.get('door_events',[])), 'jump flags',pic.get('jump_count'),
          'audio correlation',sound.get('correlation'),'peak dBFS',sound.get('peak_dbfs'),
          'seconds',report['elapsed_s'],flush=True)
    for why in errors:print('FAIL',why,flush=True)
    for why in notes:print('REVIEW',why,flush=True)
    print('Report',dest,flush=True)
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Check the four-minute Court delivery.')
    parser.add_argument('movie',type=Path)
    parser.add_argument('--play',action='store_true',help='Decode with -readrate 1')
    parser.add_argument('--cpu',action='store_true',help='Use software decoding only')
    arg=parser.parse_args()
    report=audit(arg.movie.resolve(strict=True),ROOT/'Refit/check',ROOT/'audio'/'Final.wav',
                 json.loads((ROOT/'Refit/walk.json').read_text('utf8')),play=arg.play,cpu=arg.cpu)
    sys.exit(0 if report['passed'] else 1)
