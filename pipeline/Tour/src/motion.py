"""One sampled trajectory through an unrolled set of linked rooms. Coordinates in metres."""
from layout import *
def make():
 from scipy.interpolate import PchipInterpolator
 from scipy.ndimage import gaussian_filter1d as smooth
 nodes=[];cuts=[];gates=[];zones=[];wait=[];ride=[]
 def node(pos,angle,el,focus,pause=0.):
  nodes.append([*pos,angle,el,focus]);wait.append(pause);return len(nodes)-1
 for i,k in enumerate(ORDER):
  r=ROOTS[i];az=r['yaw'];rot=matrix(az);org=np.array(r['org'])
  zones.append(len(nodes))
  for j,(x,y,z,yaw,el,focus) in enumerate(R[k]):
   pos=org+rot@np.array([x,y,z])
   if i and j==0:gates.append((len(nodes),i-1,1))
   if k==5 and abs(y+8.875)<.01:gates.append((len(nodes),12,0))
   node(pos,az+yaw,el,focus)
   if k==5 and j==10:node(pos,az+yaw-1.5,el-2,focus,1.03)
   if k==5 and j==17:node(pos,az+yaw+4,el+1,focus,.91)
   if k==14 and j==len(R[k])-1:node(pos,az+yaw-.65,el+.2,focus,2.35)
  if i==12:break
  if i in PAIRS:gates.append((len(nodes)-1,i,0))
  a=az+yaw;d=xy(a);L=LENS[i]
  if i!=11:
   look=[3,-5,-3,6,-6,3,4,-4,2,-2,4][i]
   node(pos+.235*L*d,a+.55*look,-1,4.)
   cuts.append(node(pos+L*.5*d,a+look,-1.8,3.6))
   node(pos+.765*L*d,a+.48*look,-1.,4.9)
  else:
   node(pos+.92*d,a+4,-2,3.)
   car=pos+d*L*.5
   ride.append(node(car,a+15,-3,2.3))
   node(car,a+45,-9,2.18,1.24)
   begin=node(car,a+50,-8,2.15,.42)
   cuts.append(node(car,a+24,5,2.25,1.99))
   end=node(car,a+1,0,2.19,1.99)
   node(car,a,0,2.21,.54)
   ride.extend([begin,end])
   node(pos+d*(L-.97),a,0,5.)
 a=np.array(nodes,float);a[:,3]=np.unwrap(a[:,3],period=360.)
 d=np.linalg.norm(np.diff(a[:,:3],axis=0),axis=1)
 turn=np.linalg.norm(np.diff(a[:,3:5],axis=0),axis=1)
 rate=np.ones(len(d));zones.append(len(a))
 for i,k in enumerate(ORDER):
  sl=slice(zones[i],zones[i+1]-1)
  rate[sl]={3:.97,4:1.07,1:.95,8:1.04,7:.94,10:1.04,2:1.,6:1.,5:.98,9:1.,13:.77,11:1.,14:.85}.get(k,1)
  if i!=12:rate[zones[i+1]-4:zones[i+1]]=1.06
 for n in [i for i,x in enumerate(wait) if x>0]:
  if n>=2:rate[n-2]=min(rate[n-2],.78)
 rate[:1]=.74
 def clock(speed):
  dt=np.maximum.reduce([d/(speed*rate),turn/32.,np.asarray(wait[1:]),np.full(len(d),.045)])
  return np.r_[0,dt.cumsum()]
 lo,hi=.5,4.
 for _ in range(64):
  speed=(lo+hi)/2;t=clock(speed)
  if t[-1]>239.99167:lo=speed
  else:hi=speed
 print('base',speed,'duration',t[-1],flush=True)
 t*=(N-1)/FPS/t[-1];f=np.arange(N)/FPS
 xyz=PchipInterpolator(t,a)(f)
 for col,sec in enumerate([.226,.226,.197,.315,.30,.31]):
  xyz[:,col]=smooth(xyz[:,col],sec*FPS,mode='nearest')
 lift=np.rint(t[ride[1:]]*FPS).astype(int)
 z=np.clip((np.arange(N)-lift[0])/(lift[1]-lift[0]),0.,1.)
 dz=(z*z*z*(10.-15.*z+6.*z*z))*RISE
 # Level change was deliberately omitted in the car key positions.
 ix=ride[2]+1
 raw=a[:,2].copy();raw[zones[-2]:]-=RISE
 xyz[:,2]=smooth(PchipInterpolator(t,raw)(f),.20*FPS,mode='nearest')+dz
 cuts=[0]+[int(round(t[q]*30)*4) for q in cuts]+[N]
 seg=np.searchsorted(cuts[1:],np.arange(N),side='right')
 room=np.array(ORDER)[seg]
 ds=np.linalg.norm(np.diff(xyz[:,:2],axis=0,prepend=xyz[0:1,:2]),axis=1)
 speed=smooth(ds*FPS,12.)
 stride=np.clip(.395+.207*speed,.39,.789)
 for k in (3,2,5,11):
  slope=smooth(np.abs(np.gradient(xyz[:,2]-dz))*120,22.)
  mask=(room==k)
  stride[mask]*=(1-.25*np.clip(slope[mask]/.28,0,1))
 phase=np.cumsum(ds/stride)+.16
 idx=np.flatnonzero(np.diff(np.floor(phase))>0)+1;idx=idx[speed[idx]>.21]
 amp=np.clip(speed/1.39,0.,1.)
 foot=np.column_stack([idx,np.rint(phase[idx])%2,amp[idx]])
 phase*=math.pi
 b=xyz[:,3].copy()
 ofs=.017*amp*np.sin(phase-.41)+.0031*np.sin(2.51*f)
 xyz[:,0]+=ofs*np.cos(np.deg2rad(b));xyz[:,1]-=ofs*np.sin(np.deg2rad(b))
 xyz[:,2]+=1.622-.011*amp*np.cos(2*phase-.44)+.0019*np.sin(1.56*f)
 xyz[:,3]+=.112*amp*np.sin(phase+.18)+.059*np.sin(f*1.54)
 xyz[:,4]+=.066*amp*np.cos(2*phase-.12)+.049*np.cos(f*2.13)
 yaw,pitch=np.deg2rad(xyz[:,3:5]).T
 eye=xyz[:,:3];aim=eye+xyz[:,5:6]*np.column_stack([np.cos(pitch)*np.sin(yaw),np.cos(pitch)*np.cos(yaw),np.sin(pitch)])
 local=np.zeros_like(eye);target=local.copy()
 for i,r in enumerate(ROOTS):
  sl=slice(cuts[i],cuts[i+1]);m=matrix(r['yaw'])
  local[sl]=(eye[sl]-r['org'])@m;target[sl]=(aim[sl]-r['org'])@m
 gates.sort()
 state=np.zeros((N,13,2));events=[];plate=np.zeros(N)
 clock=np.arange(N)
 for node_id,edge,leaf in gates:
  center=int(round(t[node_id]*FPS))
  lead=174 if edge!=12 else 193
  if leaf:lead=min(lead,center-cuts[edge+1]-10)
  if edge==11 and leaf:lead=center-(lift[1]+17)
  op=center-lead;wide=min(center-30,op+(108 if edge!=12 else 136))
  close=center+71;end=close+117
  if edge==11 and not leaf:end=lift[0]-9;close=end-106
  events.append([op,wide,close,end])
  sm=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0.,1.))
  state[:,edge,leaf]=sm((clock-op)/(wide-op))*sm((end-clock)/(end-close))
  assert wide<center-25 and close>center+28
 for i,c in enumerate(cuts[1:-1]):
  plate=np.maximum(plate,sm((1.95-np.abs(f-c/120))/1.59) if i!=11 else sm((5.09-np.abs(f-c/120))/1.87))
 # Room and view information for recomputing an individual delivery part.
 events=np.array(events);t0=t[np.array(zones[:-1])]
 np.savez(W/'motion.npz',room=room,eye=eye,aim=aim,angles=xyz[:,3:5],focus=xyz[:,5],local=local,target=target,foot=foot,doors=events,lift=lift,dz=dz,state=state,plate=plate,seg=seg,cuts=cuts)
 stats=[]
 for i,k in enumerate(ORDER):
  sl=slice(cuts[i],cuts[i+1]);stats.append(dict(k=k,name=TITLES[i],a=cuts[i]+1,b=cuts[i+1],room_start=round(t0[i],3),metres=round(float(ds[sl].sum()),3)))
 report=dict(rooms=stats,seconds=240,frames=N,metres=round(float(ds.sum()),3),maxspeed=round(float(ds.max()*120),3),maxturn=round(float(np.linalg.norm(np.diff(xyz[:,3:5],axis=0),axis=1).max()*120),3),gates=len(events),lift=lift.tolist(),steps=len(foot),roots=ROOTS,cuts=cuts)
 jdump(W/'schedule.json',report)
 print(report['maxspeed'],report['maxturn'],report['metres'],len(foot),len(events),cuts,events[-2:],lift)
if __name__=='__main__':make()
