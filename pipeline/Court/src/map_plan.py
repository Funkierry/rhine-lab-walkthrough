"""Generate the architectural circulation plate from the current Court geometry.
Run python -B src/map_plan.py in Court. Coordinates and elevations in metres.
The SVG is self-contained. For a raster proof install playwright-core and Chromium, then pass --png.
Set RHINE_BROWSER to use a local Chromium executable.
"""
from pathlib import Path
import os,sys,json,math,subprocess,shutil
from xml.sax.saxutils import escape
from math import cos,sin,pi,tau
import xml.etree.ElementTree as ET
from plan import roots,doors,nodes,spans,frames,world,names,trims,P,W,S,T,O,RISE
from identity import outlines
from random import Random

paper='#f5f3e9';panel='#103433';dark='#143d39';mid='#496861';sub='#63827a'
dim='#c6ccbd';fine='#93a89b';fresh='#fcfcf7';white='#fffefa'
gold='#e3b570';red='#c05a29';teal='#17695f';blue='#5866a6';mint='#bed5be'
sand='#f3e7d2';ice='#e5eeeb';leaf='#e3eddc';gray='#eaebe3'
WID=2130;HEI=1710;F=9.60
def X(x):return round(1100+x*F,2)
def Y(y):return round(1190-y*F,2)
def pt(x,y):return X(x),Y(y)
svg=[]
def add(s):svg.append(s)
def rect(x,y,w,h,bg,fg='none',sw=1,r=0,extra=''):
    add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{bg}" stroke="{fg}" stroke-width="{sw}" rx="{r:.2f}" {extra}/>')
def text(x,y,txt,fs=20,c=dark,weight=400,loc='start',extra=''):
    add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" fill="{c}" font-weight="{weight}" text-anchor="{loc}" {extra}>{escape(txt)}</text>')
def line(ps,c=mid,sw=1,d='',fill='none',extra=''):
    data=' '.join('%0.2f,%0.2f'%tuple(p) for p in ps)
    add(f'<polyline points="{data}" stroke="{c}" stroke-width="{sw}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{d or "none"}" {extra}/>')
def dot(x,y,r,c,fg='none',sw=1):
    add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{c}" stroke="{fg}" stroke-width="{sw}"/>')
def path(ps,*args,**kw):line([pt(*q) for q in ps],*args,**kw)
def block(x,y,w,h,c,*args,**kw):rect(X(x-.5*w),Y(y+.5*h),F*w,F*h,c,*args,**kw)
def disk(x,y,r,*args,**kw):dot(X(x),Y(y),r*F,*args,**kw)
def polar(x,y,r,t):return x+r*cos(t),y+r*sin(t)
def arc(x,y,r,a,b,c,w=1,d=''):path([polar(x,y,r,a+(b-a)*j/80) for j in range(81)],c,w,d)
def ellipse(x,y,w,h,c,fg='none',sw=1,angle=0):
    add(f'<ellipse cx="{X(x)}" cy="{Y(y)}" rx="{w*.5*F:.2f}" ry="{h*.5*F:.2f}" fill="{c}" stroke="{fg}" stroke-width="{sw}" transform="rotate({angle} {X(x)} {Y(y)})"/>')
def txt(x,y,label,*args,**kw):text(X(x),Y(y),label,*args,**kw)
def dash(ps,c,lw,spec=''):
    path(ps,white,lw+3.8);path(ps,c,lw,spec)
def heading(x,y,a,c=red):
    add(f'<path d="M-7 -7 L9 0 L-7 7 L-4 0Z" fill="{c}" stroke="{white}" stroke-width="1.6" transform="translate({X(x)} {Y(y)}) rotate({a})"/>')
def badge(x,y,n,color=dark):
    dot(x,y,16.6,color,white,1.5)
    text(x,y+5.5,n,15.5,white,650,'middle')
def label(x,y,n,s,c=dark,leader=None):
    width=58+len(s)*20
    if leader:
        a,b=pt(x,y)
        line([pt(*v) for v in leader]+[(a,b)],sub,1.5)
        disk(*leader[0],.31,mid)
    rect(X(x)-19,Y(y)-19,width,38,fresh,'#d6dbce',1,19)
    badge(X(x),Y(y),n,c)
    text(X(x)+24,Y(y)+7,s,19.6,c,600)
def small(x,y,s,c=mid,fs=17,loc='middle'):
    txt(x,y,s,fs,c,550,loc,'paint-order="stroke" stroke="#fbfaf3" stroke-width="5.5" stroke-linejoin="round"')
def base():
    add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WID} {HEI}" width="{WID}" height="{HEI}" role="img">')
    add('<title>莱茵实验室 · 双庭参观动线总平面</title>')
    add('<desc>南侧入口经树庭、前厅、理事厅到主实验室，转向生态馆，乘电梯回到树庭上层。非官方拍摄设计。</desc>')
    add('<g font-family="Microsoft YaHei, Noto Sans CJK SC, Arial, sans-serif">')
    rect(0,0,WID,HEI,paper)
    for n in range(-50,101,10):path([(n,-42),(n,113.5)],'#dfe1d5',.95)
    for n in range(-40,111,10):path([(-53,n),(100,n)],'#dfe1d5',.95)
    path([(-53,-29),(-53,113.5),(100,113.5),(100,-29)],'#a9b7a6',1.7,'9 6')
    path([(-49,-27),(-49,110.5),(95,110.5),(95,-27)],'#e2e1d6',21)
    path([(-49,-27),(-49,110.5),(95,110.5),(95,-27)],paper,1.2,'1 9')
    for x,y,dx,dy,n in [(-46.35,-22,0,8.1,16),(98.,-23,0,8.15,17),(94.,107.5,-8.1,0,17),
                         (10,58.51,7.4,0,9),(28.,-23.27,7.43,0,8)]:
        for i in range(n):disk(x+i*dx,y+i*dy,.21,fine)
    for x,y,w,d in [(-30,-25.5,35,2.9),(54,-25.5,79,2.9),(-34.5,21,26,2.45),
                     (40,60.56,68,2.44),(85.4,1,2.8,50),(84.5,34,18,2.45)]:
        block(x,y,w,d,'#e5e3d8')
    # Southern forecourt is diagrammed only to the first shallow steps.
    block(22,-36.2,146,11.5,'#e2e2d8')
    path([(-51,-38.2),(95,-38.2)],white,2,'28 15')
    path([(-51,-31.4),(95,-31.4)],white,2)
    for j in (-1,1):
        block(j*12.1,-31,15,2,'#d3d9c9',fine,1.3)
        for q in range(6):
            disk(j*(6.03+q*2.38),-31,.84,'#c1ceaf',fine,.9)
    block(0,-31.94,8,4,white,mid,1.4)
    for j in range(6):path([(-4,-30.5-j*.55),(4,-30.5-j*.55)],fine,1.3)
    text(593,62,'01    /    园区总平面',26,dark,700)
    text(2076,61,'CAMPUS PLAN     ·     N ↑     /     +Y',17,mid,500,'end','letter-spacing="2"')
    line([(585,79),(2076,79)],fine,1.3)
    # Faint grid and a true metric bar; paper scale depends on print settings.
    st=1740;sy=1634
    for q in range(4):rect(st+q*5*F,sy,5*F,10,dark if q%2==0 else fresh,dark,1)
    for q in (0,1,2,4):text(st+q*5*F,sy+34,str(q*5),16,mid,550,'middle')
    text(st+4*5*F+30,sy+32,'m',16,mid,550)
    text(592,1655,'非官方空间设计   /   房间轮廓与通道按工程坐标绘制，设施及路线为示意。',18,mid,400)
    x,y=1957,189
    add(f'<path d="M{x} {y-38} L{x-17} {y+17} L{x} {y+9} L{x+17} {y+17}Z" fill="{dark}"/>')
    add(f'<path d="M{x} {y-32} L{x} {y+6} L{x+13} {y+13}Z" fill="{paper}"/>')
    text(x,y-50,'N',20,dark,700,'middle')

def rooms():
    for k in (4,1,8,7,10,2,6,5,9,13,11):
        a,b=json.loads((P/f'scenes/room{k:02}.json').read_text('utf-8-sig'))['bounds']
        if k in trims:
            a[1]=trims[k][0][1][1];b[1]=trims[k][1][0][1]
        if k==10:a,b=[-16,-18,0],[16,18,0]
        x,y,z,r=roots[k]
        base=sand if k in (8,10) else ice if k in (2,5,6,9) else leaf if k in (4,11) else gray
        if k in (4,11):
            disk(x+.38,y-.52,25.16,dim)
            disk(x,y,25,base,dark,3.3)
            for j in range(72):
                a=tau*j/72
                path([polar(x,y,24.65,a),polar(x,y,25.5,a)],mid,1.4)
            disk(x,y,23.9,'none',fine,1.3)
        else:
            l,bot,_=world(k,a);rr,top,_=world(k,b)
            x,y=(l+rr)/2,(bot+top)/2;w,h=abs(l-rr),abs(bot-top)
            block(x+.34,y-.51,w+.08,h+.08,dim)
            block(x,y,w,h,base,dark,3.15,.8)
            block(x,y,w-.91,h-.91,'none',fine,1.2)
            if w>10 and h>8:
                for j in range(1,round(w/3.5)):
                    for ss in (-1,1):block(x-w/2+j*w/round(w/3.5),y+(h/2-.4)*ss,.36,.74,mid)
    # Physical furnishings are represented by their plan silhouettes.
    for a in (10.5,18.5):arc(0,0,a,-1.19,2.63,mid,2.2)
    for j in range(57):
        ang=-1.19+2.128*j/56
        path([polar(0,0,t,ang)for t in (10.5,18.5)],fine,1.35)
    for r in (11.1,11.6,14.4,17.55):arc(0,0,r,-1.19,.938,white,1.7)
    arc(0,0,14.5,.938,2.63,'#d4e4cd',68)
    arc(0,0,14.5,.938,2.63,'#77998a',1.2,'7 6')
    ellipse(-9.21,-1.54,15.9,22,white,mid,2)
    ellipse(-9.21,-1.54,14.1,19.3,'#c7d9bc',fine,1.2)
    for r,color in ((4.88,fresh),(4.1,'#c2af86'),(3.67,'#dbcdb0')):disk(-.33,14.71,r,color,mid,1.3)
    for j in range(21):
        path([polar(-.33,14.71,t,tau*j/21) for t in (3.35,3.97)],mid,1.45)
    block(7.6,41.58,8.8,11.03,'#ddd9c9',fine,1.2)
    block(7.6,41.58,7.56,9.67,'#f8f4e5',fine,1.2)
    for s in [-1,1]:
        block(7.6+s*3.32,41.58,.84,7.94,'#d1b894',sub,1.2)
    for a,b in [(-1.51,-8.39),(-8.56,.18),(5.84,7.46),(-1.55,5.21)]:
        x,y,_=world(8,[a,b,0])
        ellipse(x,y,4.2,5.59,fresh,sub,1.6)
        ellipse(x,y,1.87,3.85,'#bccdb1',fine,1)
        for j in range(6):disk(x+2.47*cos(j*pi/3),y+3.18*sin(j*pi/3),.49,'#cda589',fine,1)
    block(-41.7,40,2.3,21,'#d3bd99',sub,1.2)
    block(-2.44,60.73,2.1,4.17,'#d7c29e',sub,1)
    for x,y in [(-4.52,61.8),(-4.52,59.6),(-.3,60.7)]:disk(x,y,.72,white,sub,1)
    for r,fill in ((5.04,'#d0b687'),(3.35,fresh)):disk(-16.15,87.08,r,fill,mid,1.4)
    for j in range(22):
        disk(*polar(-16.15,87.08,5.82,tau*j/22),.505,white,mid,1.15)
    for i in range(6):block(14.5+i*.58,80.45,.54,6.1,white,fine,1.)
    for i in range(7):
        block(29.75+i*1.31,84.22,1.14,1.6,'#c2d1c8',sub,1.25)
        block(27.05+i*1.47,76.55,1.26,2.57,fresh,sub,1.)
    for side in (-1,1):
        block(62.96,80.4+side*5.92,11.3,1.29,'#9eaea6',sub,1)
        block(66.73,80.4+side*4.75,3.17,1.63,white,sub,1.2)
        for i in range(8):block(57.92+i*1.3,80.4+side*5.92,.88,.64,'#dde5df')
    for r,c in ((2.29,white),(1.96,dim),(.99,dark)):disk(62.96,80.41,r,c,dark,1)
    path([(54,70.03),(54,90.74)],sub,2.3)
    for i in range(7):block(73.98,61.11+i*2.02,3.18,1.9,white,fine,1.1)
    x,y=roots[11][:2]
    for i in range(-5,6):
        a=-pi/2+.169*i
        disk(*polar(x,y,15.37,a),1.22,white,sub,1.4)
        disk(*polar(x,y,15.37,a),.77,mint,fine,1)
    for r,c in ((6.02,white),(5.45,mint),(4.59,'#a6c8a7')):disk(x,y,r,c,sub,1.2)
    for s in [-1,1]:
        disk(x+s*13.29,y+3.35,2.57,fresh,sub,1.3)
        disk(x+s*13.29,y+3.35,2.09,mint,fine,1)
    for xx,yy,w in ((-9.2,-1.5,4.5),(50.4,21.1,3.7)):
        rng=Random(55)
        for j in range(15):
            a,b=polar(xx,yy,w*.6,tau*j/15)
            disk(a,b,w*rng.uniform(.34,.5),'#a9bb90',sub,1.1)
        disk(xx,yy,w*.72,'#9eb68a',sub,1.1)
        for j in range(9):path([(xx,yy),polar(xx,yy,w*rng.uniform(.58,1.03),tau*j/9)],sub,1.1)
        disk(xx,yy,w*.1,mid)

def connections():
    links=spans+[(15.94,41.201,19,41.201,0,0,0)]
    for col,r in ((dark,4.32),(white,3.88)):
        for x,y,u,v,*_ in links:
            block((x+u)/2,(y+v)/2,abs(x-u) or r,abs(y-v) or r,col)
        for x,y,*_ in nodes:block(x,y,r,r,col)
    for x,y,_,a,_ in [*doors.values(),*frames.values()]:
        t=math.radians(a)
        def cross(d):return x+d*cos(t),y-d*sin(t)
        path([cross(-1.89),cross(1.89)],white,6)
        for s in (-1,1):path([cross(.67*s),cross(1.99*s)],dark,4)
    block(21,18.85,4.4,4.39,'#d1d8ef',dark,2)
    dash([(0,-39),(0,1),(6.4,9.1),(7.6,17),(7.6,32),(2,36),(2,41.201),(-12.7,41.201),(-14.3,43.1),(-14.3,78.7),(-12.5,80.45),(57.5,80.41),(61.3,83.65),(65.2,83.65),(68.4,80.41),(78.41,80.41),(78.41,64),(77.88,59.71),(77.88,54),(50,54),(50,30),(48,28),(45,28),(43.1,30),(43.1,49.5),(21,49.5),(21,18.85)],red,5.5)
    for x,y,a in [(0,-35,-90),(0,-11,-90),(7.6,26,-90),(-4,41.201,180),(-14.3,68,-90),(2,80.45,0),(42,80.41,0),(78,62,90),(62,54,180),(50,34,90),(43.1,43,-90),(29,49.5,180),(21,28,90)]:heading(x,y,a)
    for ps in [[(-14.3,64),(-2,64)],[(77.88,54),(88,54)]]:
        dash(ps,teal,5,'9 7');disk(*ps[-1],.5,teal,white,1.5)
    dash([(7.6,32),(13.6,35),(13.6,41.201),(21,41.201)],blue,4.8,'3 6')
    dash([(21,18.85),(21,14.65),(9.25,14.65),(6,11),(1,10.6),(-2,11)],blue,5.6)
    heading(12,14.65,180,blue)
    for x,y in [(-14.3,64),(77.88,54),(21,41.201),(7.6,32),(0,-39)]:
        disk(x,y,.56,white,red,2)
    for x,y in [(-2,11),(21,18.85)]:disk(x,y,.59,blue,white,1.6)
    for x,y,n,s in [(-19,-35,'01','南入口'),(-14.7,-15.35,'02','日光树庭'),(2,51,'03','下沉前厅'),(-38,53,'04','休息花园'),(-22,101,'06','理事厅'),(52,96,'09','主实验室'),(46.5,11.01,'12','生态馆')]:label(x,y,n,s)
    label(8,64,'05','办公室',teal,[(.4,64)])
    label(7,93,'07','玻璃连廊',dark,[(11,84),(11,89)])
    label(29,93,'08','控制室',dark,[(33,86),(33,89)])
    label(84.7,68,'10','环形舱廊',dark,[(80,68)])
    label(83,46,'11','隔离室',teal,[(88,52),(88,50)])
    label(26,14,'13','电梯',blue,[(22.1,18.85)])
    label(-23,15,'14','上层回廊',blue,[(-2,11),(-8,15)])
    small(15.51,72.10,'+0.400 m')
    small(4.6,25.97,'±0.000 m',mid,16,'end')
    small(9,-34.5,'−0.830 m')
    small(14.65,18.75,'+4.985 m',blue)
    small(23.5,40.54,'前厅捷径',blue,17,'start')
    block(60.2,-14.1,43.7,14.7,fresh,dim,1.2,5)
    small(40.4,-10.15,'电梯剖面示意',dark,18,'start')
    line([pt(40.5,-13.0),pt(61,-13.0)],blue,3)
    line([pt(62.9,-19.2),pt(79.6,-19.2)],red,3)
    block(62,-15.45,5.1,9.7,'#e4e6ed',mid,1.35)
    block(62,-17.26,3.1,3.62,white,blue,1.5)
    path([(62,-17.26),(62,-12.1)],blue,2.1)
    heading(62,-12,-90,blue)
    small(40.4,-15.66,'树庭上层回廊',blue,17,'start')
    small(66.25,-13.65,'上行 4.585 m',blue,17,'start')
    small(72.66,-18.15,'生态馆',red)

def sidebar():
    rect(0,0,529,1710,panel)
    add('<g transform="translate(332 41) scale(.54)">')
    for _,rings in outlines():
        data=' '.join('M'+' '.join('%.2f,%.2f'%(x,y)for x,y in ring)+'Z'for ring in rings)
        add(f'<path d="{data}" fill="{paper}" fill-rule="evenodd"/>')
    add('</g>')
    def t(y,s,size=21,col=paper,w=500,x=52):text(x,y,s,size,col,w)
    def rule(y):line([(52,y),(477,y)],'#61827a')
    t(82,'莱茵实验室',28,white,650)
    t(119,'R H I N E    L A B',16,mint)
    t(240,'双庭环线',71,white,650)
    t(302,'从树庭出发，沿空中回廊归来。',24,mint)
    rule(351)
    t(408,'图例     /     KEY',21,gold,600)
    for i,(c,d,s) in enumerate([('#ff9a62','','主参观路线'),('#72d2bd','9 7','支线 · 原路返回'),('#b4bdfc','3 6','前厅至电梯捷径'),('#b4bdfc','','电梯与上层回廊')]):
        y=465+52*i
        line([(55,y),(122,y)],c,5,d)
        t(y+7,s,21,white,500,151)
    rule(682)
    t(745,'参观序列     /     ROUTE',21,gold,600)
    for i,(seq,s,u) in enumerate([
        ('01 – 04','入庭','从入口台阶穿过树庭，向西进入花园。'),
        ('05 – 06','会面','办公室位于理事厅南侧，沿支线往返。'),
        ('07 – 09','研究','沿玻璃连廊东行，经过控制室进入主实验室。'),
        ('10 – 12','转向','沿舱廊南行，可向东探访隔离室，再折向西。'),
        ('13 – 14','俯瞰','从生态馆西门离开，乘电梯回望树冠。')]):
        y=810+i*109
        t(y,seq,19,mint,600)
        t(y,s,24,white,600,162)
        t(y+40,u,18,paper,400)
    rule(1344)
    t(1406,'楼面标高     /     LEVELS',21,gold,600)
    for i,(s,d) in enumerate([('街道','−0.830 m'),('树庭与前厅','±0.000 m'),('研究区与生态馆','+0.400 m'),('上层回廊','+4.985 m')]):
        y=1466+i*52
        t(y,s,21,white)
        text(477,y,d,20,mint,600,'end')

def main():
    base();rooms();connections();sidebar()
    add('</g></svg>')
    data='\n'.join(svg)
    ET.fromstring(data)
    O.mkdir(parents=True,exist_ok=True)
    f=O/'总平面.svg'
    f.write_text(data,'utf8')
    if '--png' not in sys.argv or '--svg-only' in sys.argv:return
    tmp=T/'identity'
    tmp.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ,TMP=str(tmp),TEMP=str(tmp),TMPDIR=str(tmp))
    js="""const {chromium}=require("playwright-core");(async()=>{const b=await chromium.launch({executablePath:process.env.RHINE_BROWSER || undefined,headless:true,args:['--disable-gpu','--disable-background-networking','--no-first-run']});try{const p=await b.newPage({viewport:{width:2130,height:1710},offline:true});await p.goto(require('url').pathToFileURL(process.argv[1]).href);await p.screenshot({path:process.argv[2]});}finally{await b.close()}})().catch(e=>{console.error(e);process.exitCode=1});"""
    subprocess.run([shutil.which('node'),'-e',js,str(f),str(f.with_suffix('.png'))],check=True,env=env)

if __name__=='__main__':main()
