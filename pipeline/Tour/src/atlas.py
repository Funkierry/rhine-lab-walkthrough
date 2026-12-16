"""Architectural cut sections and first-person tracks using the same meshes and pose stream."""
from layout import *
from release import chapters
def segment_mesh(tri,h):
 # For a horizontal cut every non-tangent triangle has exactly one vertex on one side.
 above=tri[:,:,2]>h;valid=(above.any(axis=1))&~above.all(axis=1)
 xyz=tri[valid];above=above[valid]
 if not len(xyz):return np.zeros((0,2,2))
 one=np.where((above.sum(axis=1)==1)[:,None],above,~above)
 a=xyz[one].reshape(-1,1,3);d=xyz[~one].reshape(-1,2,3)-a
 return (a[:,:,:2]+d[:,:,:2]*((h-a[:,:,2:3])/d[:,:,2:3]))
from PIL import Image,ImageDraw
C=W/'check'
m=dict(np.load(W/'motion.npz'))
levels={3:[.235,1.23,2.63],4:[.435,1.4,4.3],1:[-.18,.29,1.13],8:[.56,.93,2.25],7:[.42,1.1,1.37],10:[.48,1.17,2.38],2:[.52,1.51,2.299],6:[.44,1.23,2.3],5:[.39,1.34,2.37],9:[.38,1.11,2.04],13:[.36,1.17,2.1],11:[.49,1.2,2.29],14:[.43,5.73,6.42]}
centers=[(-2.8,2.,26.),(0,-4.2,47.),(-2.75,-2,25.8),(5.9,-10.2,33.),(-2,-.13,21.9),(9,-7,29.5),(-.4,.92,23.),(-.2,1.5,27.8),(0,-1.3,39.),(0,-2,26.),(.1,1.54,13.85),(0,-10.6,31.),(7.30,-18.15,8.8),(0,6,27.)]
dist=np.cumsum(np.linalg.norm(np.diff(m['eye'][:,:2],axis=0,prepend=m['eye'][:1,:2]),axis=1))
def make(i):
 j=min(11,i) if i==12 else (i-1 if i==13 else i)
 k=ORDER[j]
 a=chapters[i][0];b=chapters[i+1][0] if i<13 else 28800
 rec=ROOTS[j]
 e=((m['eye'][a:b]-rec['org'])@matrix(rec['yaw']))[:,:2]
 az=m['angles'][a:b,0]-rec['yaw']
 center=np.array(centers[i][0:2]);span=centers[i][-1]
 def project(x):return (x-center)*np.array([1440./span,-1440./span])+720.
 pos=project(e)
 assert pos.min()>0 and pos.max()<1440,(i,pos.min(),pos.max())
 im=Image.new('RGB',(1440,1440),'#15302e');g=ImageDraw.Draw(im)
 step=2 if span>15 else 1
 for t in np.arange(-52,52,step):
  x,y=project((t,t));g.line((x,0,x,1440),'#1d3935',2);g.line((0,y,1440,y),'#1d3935',2)
 with np.load(W/'data'/f'{name(j)}.npz') as cache:
  tri=np.concatenate([cache['arr_'+str(q)][:,:3].copy() for q in range(3)]).reshape(-1,3,3)
 for h,c,w in zip(levels[k],['#47675f','#91a49b','#55756a'],[4,5,3]):
  seg=project(segment_mesh(tri,h));mask=(seg.max(axis=1)>=0).all(axis=1)&(seg.min(axis=1)<1440).all(axis=1)
  for line in seg[mask].reshape(-1,4):g.line(tuple(line),c,w)
 g.line([tuple(v) for v in pos[::3]],fill='#f3c277',width=9)
 for pt,fill in ((pos[0],'#15302e'),(pos[-1],'#f3c277')):
  x,y=pt;g.ellipse((x-17,y-17,x+17,y+17),fill=fill,outline='#f3c277',width=6)
 im.resize((640,640),Image.Resampling.LANCZOS).save(C/f'plan{i+1}.png')
 vals=np.column_stack((pos/14.4,az,dist[a:b],m['angles'][a:b,1]))
 return dict(name=chapters[i][1],a=int(a),b=int(b),ref=(0 if i==12 else 4 if k==14 else k),span=span,steps=np.round(vals[::6],3).tolist())
if __name__=='__main__':
 info=[make(i) for i in range(14)]
 jdump(W/'plans.json',info)
 print('14 station plans',sum(len(q['steps']) for q in info))
