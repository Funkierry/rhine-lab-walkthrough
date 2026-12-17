"""Review the saved native sections at normal speed as they leave the encoder."""
from plan import *
from verify_film import decode,board,sha
import time,collections
dest=T/'screening'
dest.mkdir(exist_ok=True,parents=True)
for i in range(12):
 p=W/'parts'/f'Court_{i+1:02d}.mp4'
 deadline=time.monotonic()+300
 while not p.with_suffix('.json').exists():
  if time.monotonic()>=deadline:raise TimeoutError(str(p))
  time.sleep(3)
 info=json.load(p.with_suffix('.json').open('r',encoding='utf8'))
 if info['sha256']!=sha(p):raise ValueError(str(p))
 tab=dest/(p.stem+'.json')
 if tab.exists() and json.loads(tab.read_text('utf8'))['sha256']==info['sha256']:continue
 samples=[(j%4,j//4,'%.2f s'%((i*2400+c-1)/120),c) for j,c in enumerate([2,193,392,590,792,993,1191,1390,1590,1789,1999,2399])]
 rows,imgs,peaks,dt=decode(p,20,{s[-1] for s in samples},True,True)
 assert len(rows)==2400
 trim=rows[120 if i==0 else 0:2160 if i==11 else 2400]
 board(dest,p.stem,samples,4,3,imgs)
 num=trim[:,1].min()
 result=dict(first=i*2400+1,last=(i+1)*2400,sha256=info['sha256'],elapsed_s=round(dt,3),decoded=len(rows),min_y=float(num),max_y=float(trim[:,1].max()),max_change=float(rows[:,2].max()),repeats=int(trim[:,5].sum()),movement_peaks=[j+i*2400 for j in peaks])
 dump(tab,result);print(time.strftime('%H:%M:%S'),result,flush=True)
