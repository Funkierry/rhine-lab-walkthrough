"""World-space movement through an actual continuous architectural loop."""
from plan import *
from public_path import ROUTES as public
from research_path import ROUTES as research
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as smooth
R={**public,**research}
def route():
 knots=[];stops=[];sections=[];boarding=[]
 def q(x,y,yaw=0,el=0,focus=6,z=0,wait=0):
  knots.append([x,y,z,yaw,el,focus]);stops.append(wait)
 def a(x,y,yaw=0,el=0,focus=6,wait=0):q(x,y,yaw,el,focus,.4,wait)
 def h(x,y,yaw=0,el=0,focus=6,wait=0):q(x,y,yaw,el,focus,4.985,wait)
 def ent(name):sections.append((name,len(knots)))
 def visit(k,sl=slice(None),title=None):
  if title!=False:ent(title or names[k])
  for j,v in enumerate(R[k][sl]):
   r=4 if k==14 else k
   x,y,z=world(r,v[:3]); yaw=roots[r][3]+v[3]
   q(x,y,yaw,*v[4:],z)
   if k==5 and j in (10,17):q(x,y,yaw+2,v[4]-1.6,v[5],z,.85)
 visit(3);q(0,-28.2,0,1);q(.16,-25.4,0,0)
 visit(4,slice(0,16));q(6.6,9.6,5,-1);q(7.6,11.6,4,0);q(7.75,14.5,0,1);q(7.6,18.6,0,0);q(7.6,21.8,0,1)
 q(7.6,24.65,-10,1);q(7.6,27.6,0,0)
 visit(1);q(-3.6,41.201,-94,2);q(-5.3,41.201,-90,0)
 visit(8);q(-14.3,59.55,6,2);q(-14.3,62.85,43,0)
 ent("办公支廊");q(-13.33,63.85,80,-1);q(-10.42,64,90,0)
 visit(7,slice(0,6));q(-1.55,64.1,143,-3,3);q(-1.16,64.26,93,4,3)
 q(-1.48,64.46,34,2);q(-2.1,64.45,-36,0);q(-3.66,64.28,-83,-2)
 q(-6.98,64,-90,0);q(-10.65,64,-90,2);q(-13.1,64,-66,-1)
 q(-14.28,65.2,-16,0);q(-14.3,69,0,0);q(-14.3,71.8,0,0)
 visit(10);q(2.2,80.45,90,0);q(4.65,80.45,90,0);visit(2);a(21.1,80.45,94,1);a(22.9,80.45,90,0)
 visit(6);a(41.68,80.41,90,1);a(43.94,80.41,90,0);visit(5)
 a(75.04,80.41,95,0);a(77.34,80.41,125,1);a(78.37,79.32,168,0);a(78.41,76,180,0)
 visit(9);a(77.88,56.1,169,0);a(78.06,54.55,126,0);a(79.36,54,94,0);a(82.29,54,90,0)
 visit(13,slice(0,6));a(88.1,53.56,102,-7,2);a(88.28,53.6,32,0,2)
 a(87.83,53.58,-28,-1,3);a(86.66,53.61,-76,0,3);a(85.85,53.83,-86,0,3);a(85,54,-90,0);a(81.5,54,-90,0)
 ent('南向温室长廊');a(77.88,54,-91,0);a(73.5,54,-98,2);a(68.12,54,-110,1);a(60,54,-84,0);a(54.5,54,-96,0)
 a(51,54,-125,0);a(50,52.96,-170,0);a(50,48,180,1);a(50,43.16,180,0)
 visit(11);a(43.1,40.8,0,0);a(43.1,45,0,1);a(43.1,48.4,-35,1);a(42.22,49.5,-83,-1)
 ent('回廊 · 前厅捷径');a(38,49.5,-90,0);a(31,49.5,-78,-1);a(24.27,49.5,-93,1);a(21.95,49.5,-125,0)
 a(21,48.4,-171,0);a(21,43,-165,0);a(21,41.201,-136,-3);a(21,38,-164,0);a(21,34,180,1);a(21,24,180,0)
 ent('树庭电梯');a(21,21.05,180,0);a(21,19.43,188,0,2.5)
 a(21,18.85,222,-7,2,.95);boarding.append(len(knots));a(21,18.85,226,-8,2,.35)
 a(21,18.85,208,-1,2.25,2.05);boarding.append(len(knots));h(21,18.85,181,0,2.2,2.05)
 h(21,18.85,180,0,3.7,1.3);h(21,17.35,180,-1);h(21,15.47,211,-1)
 ent('上层连桥');h(20.07,14.65,258,1);h(16.55,14.65,265,2);h(12.2,14.65,268,1);h(9.15,14.65,258,0)
 h(7.16,14.07,223,-3);visit(14,slice(2,None),'回望日光树庭')
 h(-1.93,10.92,193,-8,17,2.2)
 return np.array(knots,float),stops,sections,boarding
def make():
 a,wait,marks,(b,c)=route()
 a[:,3]=np.unwrap(a[:,3],period=360)
 dist=np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1)
 turn=np.linalg.norm(np.diff(a[:,3:5],axis=0),axis=1)
 def clock(v):
  times=np.maximum.reduce([dist/v,turn/51.,np.array(wait[1:]),np.full_like(dist,.055)])
  return np.r_[0,np.cumsum(times)]
 lo,hi=.7,4
 for _ in range(50):
  v=(lo+hi)*.5;t=clock(v)
  if t[-1]>(N-1)/FPS:lo=v
  else:hi=v
 print('walk',dist.sum(),v,t[-1])
 t*=(N-1)/FPS/t[-1];fr=np.arange(N)/FPS
 a[c:,2]-=RISE
 path=PchipInterpolator(t,a)(fr)
 for j,sec in enumerate([.24,.24,.157,.35,.315,.22]):
  path[:,j]=smooth(path[:,j],sec*FPS,mode='nearest')
 lift=np.round(t[[b,c]]*FPS).astype(int)
 u=np.clip((fr-t[b])/(t[c]-t[b]),0,1)
 dz=RISE*u**3*(10-15*u+6*u**2)
 path[:,2]+=dz
 length=np.linalg.norm(np.diff(path[:,:2],axis=0,prepend=path[:1,:2]),axis=1)
 speed=smooth(length*FPS,15)
 amp=np.minimum(speed/1.8,1);phase=np.cumsum(length/np.clip(.46+.18*speed,.47,.84))*math.pi
 eye=path[:,:3].copy()
 eye[:,2]+=1.622-.009*amp*np.cos(2*phase)
 yaw,pitch=np.deg2rad(path[:,3:5]).T
 eye[:,0]+=.014*amp*np.cos(yaw)*np.sin(phase)
 eye[:,1]-=.014*amp*np.sin(yaw)*np.sin(phase)
 aim=eye+path[:,5:]*np.column_stack([np.cos(pitch)*np.sin(yaw),np.cos(pitch)*np.cos(yaw),np.sin(pitch)])
 gates=np.zeros((N,len(doors)));ev=[]
 for i,(key,(x,y,z,ang,style)) in enumerate(doors.items()):
  p=(eye-[x,y,z+1.622])@mat3(ang)
  ok=(np.abs(p[:,0])<1)&(np.abs(p[:,2])<.45)&(np.abs(p[:,1])<.4)
  runs=np.where(np.diff(np.r_[False,ok,False].astype(int))!=0)[0].reshape(-1,2)
  for st,en in runs:
   hit=st+np.argmin(np.abs(p[st:en,1]))
   start=hit-158;wide=hit-42;shut=hit+53;end=hit+171
   if key=='20':start-=40;wide-=40;end=lift[0]-6;shut=end-94
   if key=='21':start=lift[1]+7;wide=start+111;shut+=36;end+=36
   def sm(x):
    u=np.clip(x,0,1);return u*u*(3-2*u)
   slopes=sm((np.arange(N)-start)/(wide-start))*sm((end-np.arange(N))/(end-shut))
   gates[:,i]=np.maximum(gates[:,i],slopes)
   ev.append([key,*map(lambda v:int(v)+1,(start,wide,hit,shut,end))])
  print(key,runs.tolist(),float(gates[ok,i].min()) if ok.any() else '-')
  if key!='22':assert len(runs) and gates[ok,i].min()>.998,(key,ev[-1],lift)
 # alternate staff shortcut remains usable in Blender
 gates[:,21]=1
 sec=[[k,int(round(t[j]*FPS))+1] for k,j in marks]
 stats=dict(sections=sec,events=sorted(ev,key=lambda v:v[3]),distance=float(length.sum()),cruise=v,peak=float(speed.max()),peakturn=float(np.linalg.norm(np.diff(path[:,3:5],axis=0),axis=1).max()*FPS),lift=(lift+1).tolist(),frames=N)
 dump(W/'walk.json',stats);print(stats['distance'],stats['peak'],stats['peakturn'],sec)
 np.savez(W/'motion.npz',eye=eye,aim=aim,focus=path[:,5],gate=gates,dz=dz,angles=path[:,3:5])
if __name__=='__main__':make()
