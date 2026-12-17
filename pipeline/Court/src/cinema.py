"""Create a network-free viewing page and a synchronized plan, without touching the picture."""
from plan import *
from identity import outlines
from html import escape
import os
def compile_player(destination,primary='Rhine_Court_4K120.mp4',portable='Rhine_Court_1080p60.mp4'):
    doc=(S/'cinema.html').read_text('utf-8-sig');table=json.loads((W/'walk.json').read_text('utf8'))
    m=np.load(W/'motion.npz');a=m['eye'];v=m['aim']-a
    radians=np.unwrap(np.arctan2(v[:,0],v[:,1]))
    # Time resolution of the floor plan only. The feature is 120 fps.
    # Restore only the travel height, leaving the eye bob out of the datum readout.
    from motion import route,PchipInterpolator,smooth
    keys,wait,_,(_,up)=route();keys[:,3]=np.unwrap(keys[:,3],period=360)
    ds=np.linalg.norm(np.diff(keys[:,:2],axis=0),axis=1);turn=np.linalg.norm(np.diff(keys[:,3:5],axis=0),axis=1)
    dt=np.maximum.reduce([ds/table['cruise'],turn/51.,np.asarray(wait[1:]),np.full_like(ds,.055)])
    clock=np.r_[0,np.cumsum(dt)];clock*=(N-1)/FPS/clock[-1]
    keys[up:,2]-=RISE
    z=smooth(PchipInterpolator(clock,keys[:,2])(np.arange(N)/FPS),.157*FPS,mode='nearest')+m['dz']
    assert np.max(abs(a[:,2]-1.622-z))<.0091
    trace=np.column_stack([1100+a[:,0]*9.6,1190-a[:,1]*9.6,np.degrees(radians),z])[::8].round(3).tolist()
    trace.append(trace[-1])
    logo=''
    for name,rings in outlines():
        data=' '.join('M'+' '.join('%.2f,%.2f'%(x,y)for x,y in ring)+'Z'for ring in rings)
        logo+='<path d="'+data+'" fill="currentColor" fill-rule="evenodd"/>'
    x=(O/'总平面.svg').read_text('utf8')
    plan=x[x.index('<g font-family'):x.index('<rect x="0.00" y="0.00" width="529.00"')]+'</g>'
    chapters=[(title,(frame-1)/120) for title,frame in table['sections']]
    buttons=''
    for i,(title,t) in enumerate(chapters):
        stamp='%02d:%02d'%(int(t)//60,int(t)%60)
        buttons+=f'<button class="stop" data-n="{i}"><span>{i+1:02}</span><b>{escape(title)}</b><time>{stamp}</time></button>'
    doc=doc.replace('@CLOCK@',json.dumps(chapters,ensure_ascii=False)).replace('@TRACK@',json.dumps(trace,separators=(',',':')))
    doc=doc.replace('@BRAND@',logo).replace('@MAP@',plan).replace('@STOPS@',buttons)
    doc=doc.replace('@FULL@',primary).replace('@SMALL@',portable)
    destination.mkdir(exist_ok=True,parents=True)
    if destination!=O:
        import shutil
        shutil.copy2(O/'总平面.svg',destination/'总平面.svg')
    (destination/'双庭环线放映页.html').write_text(doc,'utf8')
if __name__=='__main__':
    compile_player(Path(sys.argv[1]) if len(sys.argv)>1 else O)
