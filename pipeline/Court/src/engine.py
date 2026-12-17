"""Native camera-space rasterizer, scene-linear lighting, Rec.709 output.
Everything originates from the editable .blend file. No plate inputs."""
import sys,math,numpy as np,time,os
from pathlib import Path
import json,math
from plan import *
import moderngl as gl
from PIL import Image
A=Path(__file__).parent
def norm(x):return x/np.linalg.norm(x)
def look(eye,target,mm=26,ratio=16/9,up=(0.,0.,1.),near=.035,far=90):
 eye=np.array(eye);f=norm(np.array(target)-eye);s=norm(np.cross(f,up));u=np.cross(s,f)
 a=mm/18
 R=np.array([s,u,-f]);V=np.eye(4);V[:3,:3]=R;V[:3,3]=-R@eye
 return np.array([[a,0,0,0],[0,a*ratio,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1,0]])@V
def put(pr,key,m):
 pr[key].write(np.asarray(m.T,dtype='f').tobytes())
vert=(A/'hall.vert').read_text('utf-8-sig')
sv="""#version 450
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}
"""
pack="""#version 450
layout(local_size_x=16,local_size_y=16) in;
layout(binding=0) uniform sampler2D tex;
layout(std430,binding=0) buffer Native {uint px[];};
const vec3 co=vec3(.2126,.7152,.0722);
uint two(vec2 code){
 uvec2 t=uvec2(clamp(code+.5,0.,1023.));return (t.x<<6)|(t.y<<22);
}
void main(){
 ivec2 q=ivec2(gl_GlobalInvocationID.xy);
 ivec2 dims=textureSize(tex,0);
 if(any(greaterThanEqual(q*2,dims)))return;
 int idx=q.y*dims.x+q.x;
 ivec2 p=ivec2(2*q.x,dims.y-2*q.y-1);
 vec3 a=texelFetch(tex,p,0).rgb,b=texelFetch(tex,p+ivec2(1,0),0).rgb;
 vec3 c=texelFetch(tex,p+ivec2(0,-1),0).rgb,d=texelFetch(tex,p+ivec2(1,-1),0).rgb;
 vec2 y1=vec2(dot(a,co),dot(b,co)),y2=vec2(dot(c,co),dot(d,co));
 px[idx]=two(y1*876.+64.);px[idx+dims.x/2]=two(y2*876.+64.);
 vec3 mid=(a+b+c+d)*.25;
 vec2 uv=(mid.br-dot(mid,co))/vec2(1.8556,1.5748);
 px[dims.x*dims.y/2+q.y*dims.x/2+q.x]=two(uv*896.+512.);
}
"""
def rgb(h):
 return np.array([((int(h[j:j+2],16)/255+.055)/1.055)**2.4 for j in [0,2,4]])
def settings(k):
 light={3:(.044,'c7daff',.016),13:(.137,'c7e3e6',.011),2:(.34,'ffeeda',.014),5:(.56,'fff5df',.018),10:(.31,'ffeacf',.018),4:(.53,'fffdf4',.020),11:(.48,'f6ffec',.016),9:(.32,'fff9e7',.014),6:(.33,'fff1c9',.014),1:(.57,'fff6d5',.017),7:(.30,'ffe7d2',.017),8:(.44,'fff2ea',.014)}
 return light[k]
def shadowShader():
 return """#version 450
 in vec3 xyz;
 uniform mat4 vp;
 void main(){gl_Position=vp*vec4(xyz,1);}
 """
class Studio:
 def __init__(self,w=960,h=540,samples=4):
  ctx=self.ctx=gl.create_standalone_context(require=450)
  print('OpenGL',ctx.info['GL_RENDERER'],w,h,samples,flush=True)
  self.w=w;self.h=h;self.k=None;self.nodes=[]
  self.sh=ctx.program(vertex_shader=shadowShader(),fragment_shader='#version 450\nvoid main(){}')
  pr=self.pr=ctx.program(vertex_shader=vert,fragment_shader=(A/'film.glsl').read_text('utf8').replace('  // REFIT_GALLERY',(A/'gallery.glsl').read_text('utf8')))
  self.post=ctx.program(vertex_shader=sv.replace('uv','raster'),fragment_shader=(A/'finish.glsl').read_text('utf8'))
  self.pquad=ctx.vertex_array(self.post,[])
  self.cs=ctx.compute_shader(pack)
  self.buff=ctx.buffer(reserve=w*h*3)
  for key,n in [('shade',1),('probe',2),('mirror',3)]:pr[key]=n
  pr['res']=(w,h)
  self.volprog=ctx.program(vertex_shader="""#version 450
 in vec3 xyz;
 uniform vec3 origin,span;
 void main(){gl_Position=vec4((xyz-origin)/span,1);}
 """,geometry_shader="""#version 450
 layout(triangles) in;layout(triangle_strip,max_vertices=3) out;
 out vec3 cell;
 void main(){
 vec3 v=gl_in[0].gl_Position.xyz;
 vec3 n=abs(cross(gl_in[1].gl_Position.xyz-v,gl_in[2].gl_Position.xyz-v));
 for(int i=0;i<3;i++){
 cell=gl_in[i].gl_Position.xyz;
 vec2 p=n.x>max(n.y,n.z)?cell.yz:(n.y>n.z?cell.xz:cell.xy);
 gl_Position=vec4(p*2.-1.,0,1);EmitVertex();
 } }
 """,fragment_shader="""#version 450
 layout(binding=0,r8) writeonly uniform image3D grid;in vec3 cell;
 void main(){if(all(greaterThanEqual(cell,vec3(0.)))&&all(lessThan(cell,vec3(1.))))imageStore(grid,ivec3(cell*vec3(imageSize(grid))),vec4(1.));}
 """)
  self.vf=ctx.simple_framebuffer((1024,1024),components=1)

  self.tmp=ctx.simple_framebuffer((512,512),components=4,dtype='f2')
  def surface(size,ms=0):
   d=ctx.depth_texture(size,samples=ms);tex=ctx.texture(size,4,samples=ms,dtype='f2')
   if not ms:
    d.compare_func='';tex.repeat_x=tex.repeat_y=False;d.repeat_x=d.repeat_y=False;d.filter=(gl.NEAREST,gl.NEAREST)
   return ctx.framebuffer([tex],d),tex,d
  self.mf,self.mir,self.dm=surface((w//2,h//2))
  self.fb,self.rgb,self.depth=surface((w,h))
  self.ms=surface((w,h),samples)[0] if samples else self.fb
  self.out=ctx.texture((w,h),4,dtype='f2')
  self.final=ctx.framebuffer([self.out])
  self.lut=ctx.texture((256,1),4,dtype='f4');self.lut.repeat_x=False;self.lut.repeat_y=False
  self.identity=np.zeros((256,4),'f');self.identity[:,0]=np.arange(256)/255.
  self.prevcurve=None
  self.post['response']=10;self.lut.use(10)
  self.post['plate']=4;self.post['depth']=5;self.post['res']=(w,h)
  self.buff.bind_to_storage_buffer(0)
  ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
  self.zones={}
 def finish(self,frame,mm,focus,ap,fade,raw,transition=(.0,.0),nograde=False):
  ctx=self.ctx
  if self.ms!=self.fb:ctx.copy_framebuffer(self.fb,self.ms)
  self.rgb.build_mipmaps(0,7);self.rgb.use(4);self.depth.use(5)
  self.final.use();ctx.enable_only(0)
  post=self.post;g=self.grade
  post['room']=self.room;post['neutral']=float(self.neutral);post['lens']=(mm,focus,ap,self.far);post['params']=(g.get('exp',1.),g.get('sat',1.10),g.get('bloom',.16),fade)
  curve=None if nograde else g.get('curve',None)
  if curve is not self.prevcurve or not hasattr(self,'initial'):
   self.lut.write((np.array(curve,dtype='f') if curve is not None else self.identity).tobytes())
   self.prevcurve=curve;self.initial=True
  self.lut.use(10)
  post['mult']=tuple(g.get('mult',(1.,1.,1.))) if not nograde else (1,1,1)
  post['offset']=tuple(g.get('offset',(0.,0.,0.))) if not nograde else (0,0,0)
  post['tx']=(*transition,0.,0.);post['frame']=float(frame)
  post['ambient']=(.055,.064,.066)
  self.pquad.render(vertices=3)
  if raw:
   self.out.use(0);self.cs.run((self.w+31)//32,(self.h+31)//32)
   ctx.memory_barrier();return self.buff.read()
  return Image.frombytes('RGB',(self.w,self.h),self.final.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
D=T/'camera'
catalog=json.loads((D/'model.json').read_text('utf8'))
motion=dict(np.load(W/'motion.npz'))
grades=json.loads((P/'src/grade.json').read_text('utf8'))
# The camera is always in world space. Stock-room lights and analytic materials use local metres.
# The ranges below are conservative visibility bounds behind opaque portals.
zones={3:[(0,1480)],4:[(0,5020),(24720,28800)],1:[(3490,6310),(21300,26650)],8:[(5200,7330)],
       7:[(7190,9310)],10:[(9150,11600)],2:[(10310,12360)],6:[(11510,13510)],5:[(12600,15980)],
       9:[(15550,17680)],13:[(16860,18930)],11:[(20360,23180)]}
looks=[(3,-600,950),(4,1350,4020),(1,4500,5390),(8,5825,7000),(7,7810,8835),(10,9790,10755),
       (2,11150,11830),(6,12160,13020),(5,13360,15450),(9,16100,16930),(13,17620,18390),
       (11,21060,22600),(4,27790,29600)]
def ease(x):
 t=min(1.,max(0.,float(x)));return t*t*(3-2*t)
def viewroom(f):
 for k,first,last in looks:
  if first<=f<last:
   t=200 if k in (3,4,8,5) else 151
   return k,1.-ease((f-first)/t)*ease((last-f)/t)
 return 0,1.
def basis(k):
 x,y,z,yaw=roots.get(k,(0,0,0,0));q=np.eye(4);q[:3,:3]=mat3(yaw);q[:3,3]=[x,y,z]
 return q
def unpack_eye(k,xyz):
 m=basis(k);return m[:3,:3].T@(xyz-m[:3,3])
def params():
 M=np.zeros((64,4,4),'f');L=np.zeros((64,4),'f');indices=np.zeros(64,'i')
 for name,(i,x,y,z,a,length,style,index) in catalog['sections'].items():
  M[i,:3,:3]=mat3(a);M[i,:3,3]=[x,y,z];M[i,3,3]=length
  if style==3 and name[:1] in ('J','H'):style=6
  L[i,3]=style;indices[i]=index
  if name[:1]=='J':L[i,1]=3
  if name[:1]=='H' and int(name[1:])<=len(spans):L[i,1]=spans[int(name[1:])-1][-1]
  if name[:1]=='L' or name=='H21':L[i,1]=5
 return M.transpose(0,2,1).copy(),L,indices
def volume(s,z,lo,high):
 from scipy.ndimage import gaussian_filter
 ctx=s.ctx;k=z.k;pr=s.pr
 if k==0:lo=np.array([-28,-34,-2.]);high=np.array([94,91,13.])
 z.origin=lo-.5;z.span=high-lo+1.
 for pg in [pr,s.volprog]:pg['origin']=tuple(z.origin);pg['span']=tuple(z.span)
 dim=(768,768,128) if k==0 else (512,512,192)
 tex=ctx.texture3d(dim,1,data=bytes(math.prod(dim)),dtype='f1')
 tex.repeat_x=tex.repeat_y=tex.repeat_z=False
 tex.bind_to_image(0,read=False,write=True)
 s.vf.use();ctx.enable_only(0)
 for v in z.batches[:2]:
  if v:
   va=ctx.vertex_array(s.volprog,[(v.buf,'3f 44x','xyz')]);va.render();va.release()
 ctx.memory_barrier();ctx.finish()
 ar=np.frombuffer(tex.read(),dtype='u1').reshape(dim[::-1])
 tex.release()
 z.vox=[]
 for i in range(4):
  nz,ny,nx=ar.shape
  ar=ar.reshape(nz//2,2,ny//2,2,nx//2,2).mean(axis=(1,3,5),dtype='f').astype('u1')
  blurred=gaussian_filter(ar.astype('f'),.93 if k in (4,9,11) else .64,mode='nearest',truncate=2.45)
  mip=z.add(ctx.texture3d(ar.shape[::-1],1,np.rint(blurred).astype('u1').tobytes(),dtype='f1'))
  mip.repeat_x=mip.repeat_y=mip.repeat_z=False
  mip.use(6+i);pr['vol'+str(i)]=6+i;z.vox.append(mip)
class Batch:
 def __init__(self,z,l,info):
  ctx=z.s.ctx;self.k=z.k;self.l=l
  self.buf=z.add(ctx.buffer(np.load(D/f'{z.k:02}_{l}.npy',mmap_mode='r')))
  self.va=z.add(ctx.vertex_array(z.s.pr,[(self.buf,'3f 3f 3f 4f 1f','xyz','normal','rgb','params','glass')]))
  b=self.b=np.array(info['bounds']);self.center=b.mean(axis=1)
  self.ext=(b[:,1]-b[:,0])*.5+.016
  if z.k==0:
   self.ext+=np.array([1.152,1.152,.0])
   self.ext[(abs(self.center[:,0]-21)<4)&(abs(self.center[:,1]-18.85)<3.2),2]+=RISE
  self.order=np.array(info['cmd'],'u4')
  self.cmd=z.add(ctx.buffer(self.order,dynamic=True))
 def draw(self,eq,eye,direction):
  if len(self.order)==1:return self.va.render()
  ix=np.flatnonzero(np.all(self.center@eq[:,:3].T+eq[:,3]+self.ext@abs(eq[:,:3]).T>0.,axis=1))
  if not len(ix):return
  if self.l==2:idx=ix[np.argsort(self.center[ix]@(-direction),kind='stable')]
  else:
   delta=self.center[ix]-eye;idx=ix[np.argsort(np.sum(delta*delta,axis=1),kind='stable')]
  self.cmd.write(self.order[idx]);self.va.render_indirect(self.cmd,count=len(ix))
class Zone:
 def add(self,node):
  self.cache.append(node);return node
 def release(self):
  for t in self.cache[::-1]:t.release()
  self.cache.clear();self.batches.clear()
 def bind(self,plane):
  pr=self.s.pr;pr['origin']=tuple(self.origin);pr['span']=tuple(self.span)
  pr['lamp'].write(self.lamps);pr['power'].write(self.powers);pr['countL']=self.lights
  pr['env']=self.env;pr['tint']=self.hue;pr['room']=self.k
  pr['floorLevel']=float(plane if self.k==0 else 0.)
  self.shadow.use(1);self.cube.use(2)
  for i,m in enumerate(self.vox):m.use(6+i)
 def __init__(self,k,s):
  t0=time.time();self.cache=[];self.s=s;self.k=k
  self.R=basis(k);ctx=s.ctx;pr=s.pr
  info=catalog['zones'][str(k)]
  self.batches=[Batch(self,l,row) if row['objects'] else None for l,row in enumerate(info['groups'])]
  low=np.min([b.b[:,0].min(0) for b in self.batches if b],0);high=np.max([b.b[:,1].max(0) for b in self.batches if b],0)
  volume(s,self,low,high)
  self.lamps=lamps=np.zeros((16,4),'f');self.powers=powers=lamps.copy()
  self.env,hue,rate=settings(k or 4);self.hue=tuple(rgb(hue))
  self.lights=min(16,len(info['areas'])) if k else 0
  for j,(pos,col,e,size) in enumerate(info['areas'][:self.lights]):
   lamps[j]=[*pos,size];powers[j]=[*col,e*rate]
  dim=6144 if k else 128
  self.shadow=self.add(ctx.depth_texture((dim,dim)));self.shadow.compare_func='<=';self.shadow.repeat_x=self.shadow.repeat_y=False
  self.cube=self.add(ctx.texture_cube((512,512),4,dtype='f2'))
  sf=self.add(ctx.framebuffer(depth_attachment=self.shadow))
  sf.use();sf.clear();ctx.enable_only(gl.DEPTH_TEST)
  if k:
   depths=self.add(ctx.vertex_array(s.sh,[(self.batches[0].buf,'3f 44x','xyz')]))
   for i,(src,_,_,_) in enumerate(info['areas'][:self.lights]):
    x,y,z=src;ctx.viewport=((i%4)*1536,(i//4)*1536,1536,1536)
    put(s.sh,'vp',look(src,(x,y,z-1),18/2.7,1,(0,1,0),.06,120));depths.render()
  self.bind(0.)
  if k:
   cur=json.loads((P/'scenes'/f'room{k:02}.json').read_text('utf8'));eye=np.array(cur['cams'][0][1],dtype=float)
   eye[1]-=1.65;eye[2]=max(eye[2],1.56)
   if k==6:eye=np.array([-.94,-1.67,1.71])
   for j,face in enumerate([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]):
    up=(0,-1,0) if j not in (2,3) else (0,0,1 if j==2 else -1)
    vp=look(eye,np.array(eye)+face,18,1,up,far=310.)
    s.tmp.use();s.tmp.clear(*((.043,.060,.091,1.) if k==3 else (.32,.33,.34,1.)))
    put(pr,'vp',vp);pr['eye']=tuple(eye);pr['mode']=2
    for va in self.batches[:2]:
     if va:va.va.render()
    self.cube.write(j,s.tmp.read(components=4,dtype='f2'))
   self.cube.build_mipmaps()
  ctx.finish();print('lighting',k,round(time.time()-t0,2),flush=True)
 def prepare(self,vp,eye,forward):
  mat=vp@self.R
  eq=np.concatenate([mat[3:]+mat[:3],mat[3:]-mat[:3]])
  return (mat,eq,self.R[:3,:3].T@(eye-self.R[:3,3]),self.R[:3,:3].T@forward)
 def paint(self,view,mode,plane):
  mat,eq,eye,d=view;pr=self.s.pr
  if mode==3 and not self.batches[2]:return
  self.bind(plane)
  put(pr,'vp',mat);pr['eye']=tuple(eye);pr['mode']=mode if mode!=3 else 0
  for j in ((0,) if mode==1 else (2,) if mode==3 else (0,1)):
   batch=self.batches[j]
   if batch:batch.draw(eq,eye,d)
class Walk:
 def __init__(self,w=3840,aa=4):
  self.w=w;self.h=w*9//16;self.g=g=Studio(w,self.h,aa);self.zones={}
  matrices,self.gate,self.ix=params()
  g.pr['bridges'].write(matrices);g.pr['gates'].write(self.gate)
  self.floor=motion['eye'][:,2]-1.622;self.stops=np.column_stack([np.zeros(N),motion['gate']])
  self.g.far=310.;self.m=motion
  self.zones[0]=Zone(0,g)
 def render(self,f,raw=False,lit=False):
  want=[k for k,intervals in zones.items() if any(a<=f<b for a,b in intervals)]
  g=self.g;ctx=g.ctx;cam=self.m;pr=g.pr
  for k in list(self.zones):
   if k and k not in want:self.zones.pop(k).release()
  for k in want:
   if k not in self.zones:self.zones[k]=Zone(k,g)
  g.room,g.neutral=viewroom(f)
  g.grade=grades.get(str(g.room),{})
  self.gate[:,0]=self.stops[f,self.ix];self.gate[:,2]=float(cam['dz'][f]);pr['gates'].write(self.gate)
  p=cam['eye'][f];q=cam['aim'][f];d=q-p
  plane=.0 if f<11550 else .4+float(cam['dz'][f])
  if f<880:plane=-.83
  if f>27000:plane=4.985
  vp=look(p,q,MM,far=g.far)
  bg=(.043,.060,.091,1.) if f<1280 else (.29,.32,.35,1.)
  ctx.enable_only(gl.DEPTH_TEST)
  ref=np.array([[1,0,0,0],[0,1,0,0],[0,0,-1,2*plane],[0,0,0,1.]])
  g.mf.use();g.mf.clear(*bg)
  draw=[self.zones[z] for z in sorted([*want,0],key=lambda v:0 if v==g.room else 1)]
  for z in draw:
   z.paint(z.prepare(vp@ref,(ref@np.r_[p,1.])[:3],ref[:3,:3]@d),1,plane)
  g.mir.build_mipmaps(0,5);g.mir.use(3)
  g.ms.use();g.ms.clear(*bg)
  pairs=[(z,z.prepare(vp,p,d)) for z in draw]
  for z,view in pairs:z.paint(view,0,plane)
  ctx.enable(gl.BLEND);g.ms.depth_mask=False
  for z,view in pairs[::-1]:z.paint(view,3,plane)
  g.ms.depth_mask=True;ctx.disable(gl.BLEND)
  return g.finish(f,MM,float(cam['focus'][f]),6.3,1. if lit else ease(f/110)*ease((N-1-f)/207),raw)
if __name__=='__main__':
 w=int(sys.argv[1]);cam=Walk(w)
 for f in map(int,sys.argv[2:]):cam.render(f-1,lit=True).save(T/'camera'/f't{f}.png')
