"""Read-only geometry and motion audit. Run with python -B src/clear_path.py.
Positions refer to the 120 Hz trajectory, frame numbers in reports start at 1.
"""
from layout import *
from clearance import triangle_distances, test_distance, sha
import time

NEAR=.035
RADIUS=NEAR*math.sqrt(1.+(18./MM)**2*(1.+(9./16.)**2))
EPS=1.e-6
CAP=1.48

def bounds_dist(tris,pts,cap):
 """Closest point on any two-sided triangle, truncated conservatively at cap.
 AABB culling then two levels of conservative Euclidean distance bounds.
 """
 lo=tris.min(1);hi=tris.max(1)
 out=np.full(len(pts),cap,dtype='d')
 idx=np.arange(len(tris))
 def crop(xx,ids,maximal):
  a=xx.min(0)-maximal-EPS;b=xx.max(0)+maximal+EPS
  return ids[np.all((hi[ids]>=a)&(lo[ids]<=b),axis=1)]
 idx=crop(pts,idx,cap)
 if not len(idx):return out
 for start in range(0,len(pts),192):
  cand=crop(pts[start:start+192],idx,cap)
  if not len(cand):continue
  for j in range(start,min(start+192,len(pts)),24):
   x=pts[j:j+24]
   m=x.mean(0);r=np.sqrt(((x-m)**2).sum(1).max())
   delta=np.maximum(np.maximum(lo[cand]-m,m-hi[cand]),0)
   ids=cand[np.einsum('ij,ij->i',delta,delta)<=(cap+r+EPS)**2]
   if not len(ids):continue
   d=triangle_distances([m],tris[ids])[0]
   sel=ids[d<=min(cap+r,d.min()+2*r)+EPS]
   for p in range(0,len(sel),2048):
    out[j:j+len(x)]=np.minimum(out[j:j+len(x)],triangle_distances(x,tris[sel[p:p+2048]]).min(axis=1))
 return out

def read(stage,path):
 xyz=[];codes=[]
 for j in range(3):
  with np.load(path,allow_pickle=False) as b:
   raw=b['arr_'+str(j)].reshape(-1,3,14)
   assert np.all(raw[:,:,13]==raw[:,0:1,13])
   c=raw[:,0,13]
   codes.append(np.where(c<0,-c-(c< -400)*400-100,-1).astype('i'))
   xyz.append(raw[:,:,:3].copy())
   del raw
 alltri=np.concatenate(xyz);codes=np.concatenate(codes)
 assert len(alltri)>0 and np.isfinite(alltri).all() and codes.min()>=-1
 return alltri,codes

def ground(tris,pts):
 """Vertical ray around each nominal contact. Signed residuals in metres.
 Return the top visible floor below each local eye with moving meshes frozen
 and the camera displaced inversely. Ignore vertical and zero-area facets.
 """
 delta=np.full(len(pts),-np.inf)
 lo=tris.min(axis=1);hi=tris.max(axis=1)
 p=pts.copy();p[:,2]-=1.622
 def crop(x,j):
  r=np.array([1e-6,1e-6,.40])
  return j[np.all((lo[j]<=x.max(0)+r)&(hi[j]>=x.min(0)-r),axis=1)]
 ids=crop(p,np.arange(len(tris)))
 for j in range(0,len(p),64):
  if not len(ids):break
  q=p[j:j+64];cand=crop(q,ids)
  if not len(cand):continue
  for n in range(0,len(cand),1024):
   a,b,c=tris[cand[n:n+1024]].astype(float).transpose((1,0,2))
   u=b-a;v=c-a
   det=u[:,0]*v[:,1]-v[:,0]*u[:,1]
   keep=np.abs(det)>1.e-12
   det[~keep]=1.
   x=q[:,None,0]-a[:,0];y=q[:,None,1]-a[:,1]
   s=(x*v[:,1]-y*v[:,0])/det;t=(y*u[:,0]-x*u[:,1])/det
   inside=(s>=-1.e-7)&(t>=-1.e-7)&(s+t<=1.+1.e-7)&keep
   z=a[:,2]+u[:,2]*s+v[:,2]*t-q[:,None,2]
   z[(~inside)|(np.abs(z)>.40)]=-np.inf
   delta[j:j+len(q)]=np.maximum(delta[j:j+len(q)],np.max(z,axis=1))
 return delta

def thresholds(i,a,es,m,floor):
 events=[]
 for e in es:
  if i in (1,12) and e['edge'] not in (i-1,i):continue
  r=m['local'][a:a+len(floor)]-e['org']
  r=r@matrix(e['yaw'])
  side=int(e['head']);edge=e['edge']
  u=r[:,1]-side*e['L'];j=int(np.argmin(np.abs(u)))
  win=np.abs(u)<.27
  win&=np.abs(np.arange(len(r))-j)<FPS
  assert np.any(win) and abs(u[j])<.03
  motion=m['state'][a:a+len(floor),edge,side]
  z=floor[win]
  live=e['pair'] or bool(side)
  events.append(dict(link=edge+1,end=side,sliding=live,center_frame=a+j+1,
   lateral_m=round(float(r[j,0]),5),frame_samples=int(win.sum()),
   min_open=round(float(motion[win].min()),5) if live else None,
   missing=int((~np.isfinite(z)).sum()),peak_underfoot_m=round(float(np.max(np.abs(z[np.isfinite(z)]))),5) if np.isfinite(z).any() else None))
 return events

def run_stage(i,m):
 file=W/'data'/f'S{i+1:02}.npz';digest=sha(file)
 es=entries(i)
 a,b=m['cuts'][i:i+2];a,b=int(a),int(b)
 pts=m['local'][a:b];state=m['state'][a:b];dz=m['dz'][a:b]
 assert (m['seg'][a:b]==i).all()
 alltri,codes=read(i,file)
 fixed=(codes==-1);groups=[]
 for c in np.unique(codes):
  if c==-1:continue
  link,res=divmod(int(c),20)
  side,rate=divmod(res,6);rate=(rate-2)*.5
  assert side in (0,1) and abs(rate)<=1
  h=es[link];edge=h['edge']
  if not rate and edge!=11:
   fixed|=(codes==c)
   continue
  shift=matrix(h['yaw'])[:,0]*(1.14*rate*state[:,edge,side,None])
  if edge==11:shift[:,2]+=dz-(RISE if h['head'] else 0.)
  groups.append((f'link{edge+1:02}.{side}x{rate:g}',alltri[codes==c],pts-shift,rate))
 groups.insert(0,('fixed',alltri[fixed],pts,0))
 del codes
 dist=np.full(len(pts),CAP);motion=dist.copy();waist=np.full(len(pts[::8]),.5);knee=waist.copy()
 safe=np.full(len(pts)-1,CAP);floor=np.full(len(pts),-np.inf)
 owner=np.zeros(len(pts),dtype=int);moving=0
 for j,(label,tris,points,rate) in enumerate(groups):
  d=bounds_dist(tris,points,CAP)
  floor=np.maximum(floor,ground(tris,points))
  if rate:
   moving+=1;motion=np.minimum(motion,d)
  owner[d<dist]=j
  dist=np.minimum(dist,d)
  safe=np.minimum(safe,np.minimum(d[:-1],d[1:])-.5*np.linalg.norm(np.diff(points,axis=0),axis=1)-RADIUS)
  for dst,height in [(waist,.962),(knee,.493)]:
   p=points[::8].copy();p[:,2]+=height-1.622
   dst[:]=np.minimum(dst,bounds_dist(tris,p,.5))
 def info(d,stride=1):
  j=int(d.argmin());return dict(min_m=round(float(d[j]),6),frame=a+stride*j+1,eye=np.round(pts[stride*j],3).tolist())
 def runs(d,threshold,stride=1):
  mask=np.r_[False,d<=threshold,False].astype(int)
  return [[int(a+1+x*stride),int(a+1+y*stride)] for x,y in zip(np.where(np.diff(mask)>0)[0],np.where(np.diff(mask)<0)[0]-1)]
 events=thresholds(i,a,es,m,floor)
 center_bad=floor<-.15
 adjusted=floor.copy()
 if np.any(center_bad):
  # The service walkway has longitudinal and transverse expansion joints.
  # Probe the immediate neighbourhood to distinguish joints from missing treads.
  for j,(label,tris,points,rate) in enumerate(groups):
   for direction in ((.04,0.,0.),(-.04,0.,0.),(0.,.04,0.),(0.,-.04,0.)):
    adjusted[center_bad]=np.maximum(adjusted[center_bad],ground(tris,points[center_bad]+direction))
 assert sha(file)==digest
 result=dict(stage=i+1,thresholds=events,center_ray_missing=runs(np.isfinite(floor).astype(int),0),center_ray_deviation_15cm=runs(-np.abs(floor),-.15),unsupported=runs(np.isfinite(adjusted).astype(int),0),ground_deviation_15cm=runs(-np.abs(adjusted),-.15),ground_abs_max_m=round(float(np.max(np.abs(adjusted[np.isfinite(adjusted)]))),6),room=ORDER[i],a=a+1,b=b,frames=len(pts),triangles=len(alltri),sha256=digest,moving_batches=moving,eye=info(dist),nearest=groups[owner[dist.argmin()]][0],moving_leaves=info(motion),near_margin=info(safe),waist=info(waist,8),knee=info(knee,8),contacts=runs(dist,RADIUS+EPS),interval_warnings=runs(safe,EPS),waist_under_25cm=runs(waist,.25,8),knee_under_18cm=runs(knee,.18,8))
 print('Floor',i+1,result['unsupported'][:10],result['ground_deviation_15cm'][:10],result['ground_abs_max_m'],flush=True)
 print(i+1,'eye',result['eye'],'near',result['near_margin']['min_m'],'door',result['moving_leaves']['min_m'],'waist',result['waist']['min_m'],'knee',result['knee']['min_m'],flush=True)
 if result['knee_under_18cm'] or result['waist_under_25cm'] or result['interval_warnings']:print('Review',result,flush=True)
 return result
def main():
 test_distance()
 start=time.monotonic()
 path=W/'motion.npz';digest=sha(path)
 with np.load(path,allow_pickle=False) as d:m={k:d[k] for k in ('state','dz','local','seg','cuts','eye','target')}
 assert len(m['eye'])==N and np.isfinite(m['local']).all()
 assert m['cuts'][0]==0 and m['cuts'][-1]==N
 assert m['state'].min()>=0 and m['state'].max()<=1
 stages=[run_stage(i,m) for i in (11,12,8,7,2,4,5,3,0,1,6,9,10)]
 stages.sort(key=lambda x:x['stage'])
 assert sum(s['frames'] for s in stages)==N
 assert sha(path)==digest
 out=dict(motion_sha256=digest,frames=N,stages=stages,near_m=NEAR,max_corner_radius_m=RADIUS,eye_lower_bound_cap_m=CAP,body_lower_bound_cap_m=.5,body_stride_frames=8,method='Conservative distance bounds to all triangles including glazing, with per-frame door and lift travel in the object rest frame. Above caps the reported distance is only a lower bound. Intervals are linear between each pair of frame samples inside the same stage. Body probes are points at 0.962 and 0.493 m above the nominal step, not a full avatar.',min_margin_m=min(s['near_margin']['min_m'] for s in stages),passed=all(not s['contacts'] and not s['interval_warnings'] for s in stages))
 thresholds_all=[e for q in stages for e in q['thresholds']]
 moving=[e for e in thresholds_all if e['sliding']]
 delta=m['cuts'][1:-1]
 seam_eye=np.linalg.norm(m['eye'][delta]-m['eye'][delta-1],axis=1)
 crosscheck=[]
 for i,root in enumerate(ROOTS):
  loc=m['seg']==i
  x=m['local'][loc]@matrix(root['yaw']).T+root['org']
  crosscheck.append(np.linalg.norm(m['eye'][loc]-x,axis=1).max())
 assert max(crosscheck)<1.e-6
 out.update(max_root_error_m=float(max(crosscheck)),seam_eye_steps_m=seam_eye.tolist(),total_crossings=len(thresholds_all),moving_crossings=len(moving),
            gate_min_open=min(e['min_open'] for e in moving),worst_threshold_deviation_m=max(e['peak_underfoot_m'] or 0 for e in thresholds_all),
            missed_floor_frames_at_threshold=sum(e['missing'] for e in thresholds_all),
            ground_method='Vertical ray at sampled X,Y within +/- 40 cm of nominal floor. Absolute deviations include steps and camera bob. For centre rays that drop over 15 cm into a seam, the highest return from four additional rays at +/-4 cm in X or Y is reported alongside the original warning. Thresholds cover +/- 27 cm about each door centre plane. No inferred foot positions or room connectivity beyond the sampled route.')
 out['passed']=out['passed'] and all(not s['unsupported'] and not s['ground_deviation_15cm'] and not s['waist_under_25cm'] and not s['knee_under_18cm'] for s in stages) and out['missed_floor_frames_at_threshold']==0 and out['gate_min_open']>=.98
 print('Gates',len(thresholds_all),len(moving),out['gate_min_open'],out['worst_threshold_deviation_m'],out['missed_floor_frames_at_threshold'],flush=True)
 jdump(W/'clear.json',out)
 print('Clearance',out['passed'],out['min_margin_m'],time.monotonic()-start,flush=True)
 if not out['passed']:raise SystemExit('Clearance failed. Inspect Tour/clear.json before rendering.')
if __name__=='__main__':main()
