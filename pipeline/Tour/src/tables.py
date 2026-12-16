"""Export camera, door and chapter annotation sheets directly after motion.py."""
from layout import W, ORDER, N, np
from release import chapters
from visitor import STOPS
import csv

def stamp(f):
 t=f/120
 return '%02d:%05.2f'%(int(t//60),t%60)
def tables():
 m=dict(np.load(W/'motion.npz'))
 with (W/'camera.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  out=csv.writer(fp);out.writerow('帧号 秒数 场景_1起 世界X 世界Y 眼高Z_世界 偏航角 俯仰角 对焦距离_m 升降高度_m 连廊过渡系数'.split())
  for f in range(N):
   out.writerow([f+1,round(f/120,6),int(m['seg'][f])+1,*np.round([*m['eye'][f],*m['angles'][f],m['focus'][f],m['dz'][f],m['plate'][f]],6)])
 with (W/'doors.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  out=csv.writer(fp);out.writerow('顺序 连接组 门位 开始开启帧 完全开启帧 开始关闭帧 完全关闭帧 开门秒数'.split())
  for j,(a,b,c,d) in enumerate(m['doors']):
   active=m['state'][a+1]-m['state'][a]
   s,l=np.unravel_index(np.argmax(active),active.shape)
   out.writerow([j+1,'L%02d'%(s+1),('屏蔽玻璃' if s==12 else '出口' if l else '入口'),a+1,b+1,c+1,d+1,round(a/120,4)])
 with (W/'locations.csv').open('w',encoding='utf-8-sig',newline='') as fp:
  out=csv.writer(fp);out.writerow(['章节','位置','开始帧','结束帧','时间','动作','说明','参考'])
  for i,((a,lab),b) in enumerate(zip(chapters,[j for j,_ in chapters[1:]]+[N])):
   ref=0 if i==12 else 4 if i==13 else ORDER[i]
   out.writerow([i+1,lab,a+1,b,stamp(a),STOPS[i][1],STOPS[i][2],('CG %02d'%ref if ref else '拍摄补全')])

if __name__=='__main__':
 tables()
