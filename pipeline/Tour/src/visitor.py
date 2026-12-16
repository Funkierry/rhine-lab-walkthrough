"""Create a portable local screening companion from decoded frames, CG and physical sections."""
from layout import *
from release import movie,hd,preview,chapters
from encode import FF,sha
import base64,io,subprocess as sp
from PIL import Image
C=W/'check'
# Each cue is in physical film time rather than an edit decision number.
STOPS=[
(2.72,'沿街灯走向檐下','从夜色里找入口。转向左边的暖光，沿五级石阶上行。',[(2.7,'特里蒙天际线'),(10.7,'石阶'),(13.42,'入口移门')]),
(22.9,'抬头找一棵树','先从下面看斜肋天窗和弧梯，记住长椅与树的方向。最后会从上层回到这里。',[(22.9,'树冠'),(28.05,'草坪与长椅'),(36.25,'双环前台')]),
(47.1,'从下沉座席旁经过','留意两侧的反射。视线跟着石材拼缝转向低处，顺着左侧通道离开。',[(47.1,'对称天光'),(51.9,'座席与边几')]),
(64.5,'绕过椭圆形的天灯','穿过前厅后，脚步绕着休息岛转弯。吧台、花槽和杯盘先后进入视野。',[(64.5,'休息岛'),(68.8,'托盘'),(73.8,'花槽')]),
(85.45,'从书架看到桌角','走过短短一段木地板，顺着桌沿看向靠背、台灯和远处的书架。',[(83.08,'书架'),(85.45,'桌面与台灯')]),
(94.36,'沿着灯带往上看','悬灯从桌面上方盘旋而上。沿桌外侧前行，回到视平线时转进研究区。',[(94.36,'环桌'),(96.45,'螺旋吊灯'),(103.6,'技术廊')]),
(111.98,'迈上玻璃廊的浅阶','同心圆从左边的玻璃后滑过。视线低下来找台阶，走完六级再抬起。',[(111.98,'回风口'),(115.1,'六级浅阶')]),
(124.18,'沿机柜进入控制区','经过仪表和观察窗。大厅的双环在隔断上再次出现，前面是通往实验室的气闸。',[(124.18,'仪表柜'),(127.95,'双环隔断'),(134,'气闸')]),
(139.92,'走近黑球与悬阵','隔着玻璃辨认两座检修塔。玻璃滑开后向左走，停下看表针，再从黑球旁边仰望黄铜端面。',[(139.92,'屏蔽玻璃'),(145.55,'黑球'),(151.26,'仪表近景'),(157.93,'仰望悬阵')]),
(171.03,'沿弧线穿过舱廊','左边是连续的观察窗，右边是密封门。顺着地面双轨走，侧头看一眼门套的嵌圈。',[(171.03,'连环肋骨'),(173.38,'舱门'),(177.39,'检修轨道')]),
(185.39,'经过一间安静的隔离室','房间突然收窄，音乐暂时退去。略微低头，可以看清床架拉索和对面的盥洗台。',[(185.39,'斜光'),(186.86,'悬床与织物')]),
(199.29,'从机械臂走向绿植','先看左侧的机械臂，再跟着穹灯的弧线靠近中央植床。绕到另一侧，木色的电梯出现在前方。',[(196.04,'机械臂'),(199.3,'穹灯'),(203.98,'弧形植床'),(211.74,'电梯厅')]),
(217.8,'乘电梯前往树庭上层','转头看右侧黄铜扶手和按键。等电机声停下，前方的门打开，天窗再次出现。',[(214.65,'进入轿厢'),(217.8,'扶手与按键'),(222.71,'开门')]),
(235.74,'从楼上认出走过的路','沿玻璃栏杆往前走。开场的树、地灯和门口的长椅重新出现在视野里。最后一步停在栏杆边。',[(227.74,'弧形天窗'),(233.18,'俯看树庭'),(236.7,'回望入口')])]
def embed(file,width=None):
 if width is None:raw=file.read_bytes();mime=file.suffix[1:]
 else:
  buf=io.BytesIO();im=Image.open(file).convert('RGB');im.resize((width,width*9//16),Image.Resampling.LANCZOS).save(buf,'JPEG',quality=89,subsampling=0);raw=buf.getvalue();mime='jpeg'
 return 'data:image/'+mime+';base64,'+base64.b64encode(raw).decode()
def still(p,t,dest,width):
 sp.run([FF,'-v','error','-y','-nostdin','-ss',f'{t:.9f}','-i',str(p),'-frames:v','1','-q:v','1','-vf',f'scale={width}:-2:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc,format=yuvj444p',str(dest)],check=True)
def build(fixture=False):
 plans=json.loads((W/'plans.json').read_text('utf8'));meta=[]
 base=T/'site_test' if fixture else O;base.mkdir(exist_ok=True)
 for i,row in enumerate(plans):
  j=12 if i==13 else min(11,i)
  t,title,desc,cues=STOPS[i]
  assert all(row['a']/120<=q<row['b']/120 for q,_ in cues)
  p=(C/f'{name(j)}_{[2,3,2,2,5,2,3,2,1,2,3,3,10,9][i]:02}.jpg' if fixture else C/f'hero_{i+1:02}.jpg')
  if not fixture:
   part=W/'parts'/f'{name(j)}.mp4'
   l=json.loads(part.with_suffix('.json').read_text('utf8'))
   assert l['a']-1<=round(t*FPS)<l['b']
   if not p.exists() or p.stat().st_mtime<part.stat().st_mtime:still(part,(round(t*FPS)-l['a']+1)/FPS,p,1600)
   meta.append(dict(index=i+1,name=row['name'],file=p.name,frame=round(t*FPS)+1,master=l['movie'],sha=sha(p)))
  row.update(sample=t,cues=cues,title=title,body=desc,map=embed(C/f'plan{i+1}.png'),thumb=embed(p,336),image=embed(p,960))
  art=P/'refs'/f"image-{row['ref']}.webp"
  row['art']=embed(art) if row['ref'] and art.is_file() else None
  if i==0:poster=embed(p,1280)
 if not fixture:jdump(W/'photos.json',meta)
 html=(W/'src'/'view.html').read_text('utf-8-sig')
 for a,b in [('@HIGH@',movie.name),('@HD@','../../Tour/check/Preview_960x540_30.mp4' if fixture else hd.name),('@ROUTE@',json.dumps(plans,ensure_ascii=False,separators=(',',':'))),('@POSTER@',poster)]:
  html=html.replace(a,b)
 if fixture:
  html=html.replace('观看版　1080p60','预演　540p30').replace('<a href="'+movie.name+'">原片　4K 120 fps ↗</a>','')
 out=base/'步行参观.html' ;out.write_text(html,'utf8')
 print(out,out.stat().st_size)
if __name__=='__main__':build('--fixture' in sys.argv)
