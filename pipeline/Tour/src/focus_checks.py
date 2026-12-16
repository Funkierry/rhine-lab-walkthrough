from release import movie,C,FF,sp
from PIL import Image,ImageDraw
import io
spots=[(2.72,.55,.52),(22.9,.58,.29),(94.36,.47,.48),(111.98,.19,.61),(139.92,.5,.59),(151.26,.49,.52),(157.93,.54,.41),(217.8,.56,.54),(235.74,.61,.73)]
pieces=Image.new('RGB',(1536,954),'#12342e')
for i,(sec,x,y) in enumerate(spots):
 n=round(sec*120)
 vf=f'crop=512:288:{2*int((3840*x-256)/2)}:{2*int((2160*y-144)/2)}'
 data=sp.check_output([FF,'-nostdin','-v','error','-ss',str(n/120),'-i',str(movie),'-frames:v','1','-vf',vf,'-an','-c:v','png','-f','image2pipe','pipe:1'])
 m=Image.open(io.BytesIO(data))
 px=i%3*512;py=i//3*318;pieces.paste(m,(px,py))
 ImageDraw.Draw(pieces).text((px+12,py+296),'%02d:%05.2f    /    %05d    /    1:1'%(sec//60,sec%60,n+1))
pieces.save(C/'focus.png')
