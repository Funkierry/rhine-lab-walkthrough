"""One metric chain with local transforms. Entrance from Trimount, exit to gallery."""
from pathlib import Path
import sys,os,math,numpy as np,json
from public_path import ROUTES as A
from research_path import ROUTES as B
W=Path(__file__).resolve().parents[1];P=W.parent
sys.path.insert(0,str(P/'src'))
T=P/'.cache';O=P/'output'
for folder in (T,O,W/'data',W/'parts',W/'check'):
 folder.mkdir(parents=True,exist_ok=True)
for var in ('TEMP','TMP','TMPDIR'):os.environ[var]=str(T)
R={**A,**B}
ORDER=[3,4,1,8,7,10,2,6,5,9,13,11,14]
TITLES=['特里蒙夜景','日光树庭','下沉前厅','休息区','办公室','会议厅','玻璃连廊','控制室','主实验室','环形通道','隔离室','生态实验室','上层环廊']
# projection length, interior, starting closure. All modules have a live terminal door.
LENS=[5.85,5.4,5.2,5.65,6.2,5.0,5.5,5.7,5.4,5.25,5.3,4.4]
STY=[0,0,0,1,0,1,1,2,2,2,1,3]
PAIRS={0,3,6,7,9,10,11}
N=28800;FPS=120;RISE=4.585;MM=20.6
def xy(yaw):
 a=math.radians(yaw);return np.array([math.sin(a),math.cos(a),0.])
def matrix(yaw):
 s,c,z=xy(yaw);return np.array([[c,s,0.],[-s,c,0.],[0.,0.,1.]])
def portal(i,head):
 g=i-int(head);k=ORDER[i];x,y,z,angle,*_=R[k][0 if head else -1]
 org=np.array([x,y,z])-xy(angle)*(LENS[g] if head else 0.)
 return dict(edge=g,head=head,org=org.tolist(),yaw=angle,L=LENS[g],style=STY[g],pair=g in PAIRS)
def entries(i):
 a=[]
 for j in ([1,12] if i in (1,12) else [i]):
  if j:a.append(portal(j,True))
  if j<12:a.append(portal(j,False))
 if i==8:a.append(dict(edge=12,head=False,org=[0.,-8.875,0.],yaw=-2.4,L=0.,style=1,pair=True))
 return a
def origin_data():
 D=[dict(yaw=0,org=[0,0,0])]
 for i,k in enumerate(ORDER[:-1]):
  old=D[-1];n=R[ORDER[i+1]][0];v=R[k][-1]
  angle=old['yaw']+v[3]-n[3]
  pos=old['org']+matrix(old['yaw'])@(np.array(v[:3])+xy(v[3])*LENS[i])-matrix(angle)@np.array(n[:3])
  if i==11:pos[2]+=RISE
  D.append(dict(yaw=angle,org=pos.tolist()))
 return D
ROOTS=origin_data()
def jdump(path,val):path.write_text(json.dumps(val,ensure_ascii=False,indent=1),'utf8')
def name(i):return 'S%02d'%(i+1)
if __name__=='__main__':
 lens=[np.linalg.norm(np.diff(np.asarray(R[k])[:,:2],axis=0),axis=1).sum() for k in ORDER]
 print(np.round(lens,2),sum(lens),sum(LENS),sum(lens)+sum(LENS))
