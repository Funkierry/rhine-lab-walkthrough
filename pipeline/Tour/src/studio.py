"""Native camera-space rasterizer, scene-linear lighting, Rec.709 output.
Everything originates from the editable .blend file. No plate inputs."""
import sys,math,numpy as np,time,os
from pathlib import Path
import json,math
from layout import W,P,name,entries,matrix,RISE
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
vert=(A/'gates.vert').read_text('utf-8-sig')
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
def read(k):
 return json.loads((W/'data'/(name(k)+'.json')).read_text('utf8'))
def sample(c,t):
 a,b,m,d,e,n,title=c
 f=t*.43+.57*t*t*(3-2*t)
 eye=np.array(a)*(1-f)+np.array(d)*f
 target=np.array(b)*(1-f)+np.array(e)*f
 mm=m*(1-f)+n*f
 return eye,target,mm,math.dist(eye,target),4.6 if mm>=36 else 7.1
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
  pr=self.pr=ctx.program(vertex_shader=vert,fragment_shader=(A/'light.glsl').read_text('utf8'))
  self.post=ctx.program(vertex_shader=sv.replace('uv','raster'),fragment_shader=(A/'post.glsl').read_text('utf8'))
  self.pquad=ctx.vertex_array(self.post,[])
  self.cs=ctx.compute_shader(pack)
  self.buff=ctx.buffer(reserve=w*h*3)
  for key,n in [('shade',1),('probe',2),('mirror',3)]:pr[key]=n
  pr['res']=(w,h)
  self.shadow=ctx.depth_texture((6144,6144));self.shadow.compare_func='<=';self.shadow.repeat_x=self.shadow.repeat_y=False
  self.sf=ctx.framebuffer(depth_attachment=self.shadow)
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
  self.env=ctx.texture_cube((512,512),4,dtype='f2')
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
 def use(self,k):
  if self.k==k:return
  ctx=self.ctx;pr=self.pr;self.k=k
  for node in self.nodes:node.release()
  self.nodes=[]
  def add(a):self.nodes.append(a);return a
  cfg=read(k);self.cfg=cfg;self.floor=0.
  stage=k;k=cfg['room'];self.room=k
  ms=np.zeros((4,4,4),'f');self.gates=gp=np.zeros((4,4),'f')
  for j,h in enumerate(cfg['portals']):
   ms[j,:3,:3]=matrix(h['yaw']);ms[j,:3,3]=h['org'];ms[j,3,3]=h['L'];gp[j,3]=h['style']
  pr['bridges'].write(ms.transpose(0,2,1).copy().tobytes());pr['gates'].write(gp)
  self.portals=cfg['portals']
  self.far=310 if k==3 else 90
  self.bg=(.043,.060,.091,1.) if k==3 else (.28,.29,.30,1.)
  env,tint,rate=settings(k)
  self.grade=json.loads((P/'src/grade.json').read_text('utf8')).get(str(k),{}) if (P/'src/grade.json').exists() else {}
  self.floor=self.grade.get('floor',0.)
  pr['floorLevel']=self.floor
  lamps=np.zeros((16,4),'f');powers=lamps.copy()
  for j,(pos,h,e,size) in enumerate(cfg['lights'][:16]):
   lamps[j]=[*pos,size];powers[j]=[*rgb(h),e*rate]
  pr['lamp'].write(lamps);pr['power'].write(powers)
  pr['room']=k;pr['env']=env;pr['tint']=tuple(rgb(tint));pr['countL']=min(16,len(cfg['lights']))
  data=np.load(W/'data'/(name(stage)+'.npz'))
  self.draw=[];self.buf=[]
  for j in range(3):
   ar=data['arr_'+str(j)]
   if len(ar):
    buf=add(ctx.buffer(ar));self.buf.append(buf)
    self.draw.append(add(ctx.vertex_array(pr,[(buf,'3f 3f 3f 4f 1f','xyz','normal','rgb','params','glass')])))
   else:self.buf.append(None);self.draw.append(None)
  self.cmd=data['cmd'];self.center=data['centers'];self.hasglass=bool(len(self.cmd))
  if self.hasglass:self.order=add(ctx.buffer(self.cmd,dynamic=True))
  data.close()
  low,high=np.array(cfg['bounds'])
  origin=low-.5;span=high-low+1.
  for pg in [pr,self.volprog]:pg['origin']=tuple(origin);pg['span']=tuple(span)
  dim=(512,512,192)
  tex=add(ctx.texture3d(dim,1,data=bytes(math.prod(dim)),dtype='f1'))
  tex.repeat_x=tex.repeat_y=tex.repeat_z=False
  tex.bind_to_image(0,read=False,write=True)
  self.vf.use();ctx.enable_only(0)
  for buf in self.buf[:2]:
   if buf:add(ctx.vertex_array(self.volprog,[(buf,'3f 44x','xyz')])).render()
  ctx.memory_barrier();ctx.finish()
  ar=np.frombuffer(tex.read(),dtype='u1').reshape(dim[::-1])
  for i in range(4):
   z,y,x=ar.shape
   ar=ar.reshape(z//2,2,y//2,2,x//2,2).mean(axis=(1,3,5),dtype='f').astype('u1')
   # Filter the voxel occupancy before trilinear sampling. Suppresses lattice patterns on curved walls.
   from scipy.ndimage import gaussian_filter
   blurred=gaussian_filter(ar.astype('f'),.93 if k in (4,9,11) else .63,mode='nearest',truncate=2.45)
   mip=add(ctx.texture3d(ar.shape[::-1],1,np.rint(blurred).astype('u1').tobytes(),dtype='f1'))
   mip.repeat_x=mip.repeat_y=mip.repeat_z=False
   mip.use(6+i);pr['vol'+str(i)]=6+i
  self.sf.use();self.sf.clear();ctx.enable_only(gl.DEPTH_TEST)
  depths=[add(ctx.vertex_array(self.sh,[(buf,'3f 44x','xyz')])) for buf in self.buf[:1] if buf]
  for i,(src,_,_,_) in enumerate(cfg['lights'][:16]):
   x,y,z=src;ctx.viewport=((i%4)*1536,(i//4)*1536,1536,1536)
   put(self.sh,'vp',look(src,(x,y,z-1),18/2.7,1,(0,1,0),.06,120))
   for va in depths:va.render()
  self.shadow.use(1)
  eye=self.grade.get('probe',cfg['cams'][0][1]);eye=np.array(eye,dtype=float);eye[1]-=1.65;eye[2]=max(eye[2],1.56)
  for j,face in enumerate([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]):
   up=(0,-1,0) if j not in (2,3) else (0,0,1 if j==2 else -1)
   vp=look(eye,np.array(eye)+face,18,1,up,far=self.far)
   self.tmp.use();self.tmp.clear(*self.bg);put(pr,'vp',vp);pr['eye']=tuple(eye);pr['mode']=2
   for va in self.draw[:2]:
    if va:va.render()
   self.env.write(j,self.tmp.read(components=4,dtype='f2'))
  self.env.build_mipmaps();self.env.use(2)
  ctx.finish()
 def tick(self,f,m):
  for j,h in enumerate(self.portals):
   edge=h['edge'];self.gates[j,:2]=m['state'][f,edge]
   if edge==11:self.gates[j,2]=m['dz'][f]-(RISE if h['head'] else 0)
  self.pr['gates'].write(self.gates);self.neutral=m['plate'][f]
 def render(self,cam,frame=0,fade=1.,transition=(0.,0.),raw=False,nograde=False):
  eye,tar,mm,focus,ap=cam
  ctx=self.ctx;pr=self.pr;vp=look(eye,tar,mm,far=self.far)
  ctx.enable_only(gl.DEPTH_TEST)
  if self.hasglass:
   idx=np.argsort(self.center@(eye-tar),kind='stable');self.order.write(self.cmd[idx])
  self.mf.use();self.mf.clear(*self.bg)
  put(pr,'vp',vp@np.array([[1,0,0,0],[0,1,0,0],[0,0,-1,2*self.floor],[0,0,0,1]]));pr['mode']=1;pr['eye']=(eye[0],eye[1],2*self.floor-eye[2])
  self.draw[0].render()
  self.mir.build_mipmaps(0,5);self.mir.use(3)
  self.ms.use();self.ms.clear(*self.bg)
  put(pr,'vp',vp);pr['mode']=0;pr['eye']=tuple(eye)
  for va in self.draw[:2]:
   if va:va.render()
  if self.hasglass:
   ctx.enable(gl.BLEND);self.ms.depth_mask=False;self.draw[2].render_indirect(self.order,count=len(self.cmd));self.ms.depth_mask=True;ctx.disable(gl.BLEND)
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
