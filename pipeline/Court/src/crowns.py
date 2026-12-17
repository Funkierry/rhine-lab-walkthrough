"""Weather skins over the existing interior diffusers. Elevations in campus metres."""
from math import cos,sin,tau
from arb_geometry import lathe
from forms import mat

def build(g):
    g.group('SITE   08 · 双馆采光顶与屋面压檐')
    B=g.box
    ivory=mat('Roof / Ceramic enamel','ddd9c6',.42,.10,.014,kind=3)
    metal=mat('Roof / Standing seam zinc','b7b8ab',.37,.34,.015,kind=4)
    trim=mat('Roof / Folded flashings','737d74',.34,.49,.019,kind=4)
    joint=mat('Roof / Recess','324340',.43,.24,.016,kind=4)
    bronze=mat('Roof / Anodised bronze','bd985f',.29,.57,.019,kind=4)
    glass=mat('Roof / Sky blue interlayer','5a8384',.16,.47,.055,kind=9)
    def ring(name,a,b,z,h,m):
        lathe(g,name,[(a,z),(a,z+h),(b,z+h),(b,z)],m,180)
    def cone(name,a,b,z,w,d,m):
        lathe(g,name,[(a,z-d),(a,z),(b,w),(b,w-d)],m,180)
    # Measured interior crowns: R04 16.44m (offset -9.2,-7.35),
    # R11 9.56m + 0.4m. Original illumination remains below each deck.
    for x,y,base,top,r in [(0,0,13.41,17.18,15.6),(50.4,21.1,9.94,11.48,13.55)]:
        g.push((x,y,0),0)
        e=base+.73
        ring('Edge / shadow gap',24.84,25.28,base+.038,.22,joint)
        ring('Edge / coping',24.92,25.46,base+.251,.675,ivory)
        ring('Edge / rolled bead',24.9,25.50,base+.921,.077,bronze)
        ring('Drainage channel',23.72,25.0,e-.183,.156,trim)
        ring('Drainage / curb',23.61,23.83,e-.11,.24,ivory)
        cone('Weather skin / outer pitch',r,23.69,top,e,.136,ivory)
        ring('Standing seam / rim',r-.21,r+.16,top-.178,.269,trim)
        # Offset is kept inside the 15.6m crown so the outer pitch stays
        # concentric with the projecting fins on the facade.
        g.cyl('Roof deck',(0,0,top-.095),r,.166,metal,180)
        for i in range(72):
            a=i*tau/72
            g.rod('Standing seam',(r*cos(a),r*sin(a),top+.012),
                  (23.69*cos(a),23.69*sin(a),e+.012),.065 if i%3==0 else .031,trim if i%3==0 else metal,6)
        g.push((-2.15,-1.69,0) if x==0 else (0,0,0),0)
        z=top+.56
        ring('Lantern / curb',11.24,12.24,top-.028,.209,joint)
        ring('Lantern / folded skirt',11.4,12.03,top+.151,.326,ivory)
        ring('Lantern / cap',11.3,12.13,top+.458,.112,bronze)
        ring('Lantern / gasket',10.96,11.49,z-.127,.163,joint)
        peak=z+1.21
        cone('Insulated glazing',1.8,11.22,peak,z,.111,glass)
        for t in [0,.2,.4,.6,.8,1]:
            d=1.8+9.42*t
            ring('Pressure plate',d-.046,d+.046,peak-1.21*t-.044,.108,trim)
        for j in range(36):
            a=j*tau/36
            g.rod('Lantern / mullion',(1.8*cos(a),1.8*sin(a),peak+.02),
                  (11.28*cos(a),11.28*sin(a),z+.02),.097 if j%3==0 else .047,ivory if j%3==0 else trim,8)
        g.cyl('Lantern / vent',(0,0,peak+.035),1.94,.34,joint,96)
        g.cyl('Lantern / ventilator hood',(0,0,peak+.236),2.11,.119,ivory,96)
        ring('Vent / hem',1.94,2.13,peak+.128,.076,bronze)
        g.pop()
        g.pop()

    g.group('SITE   09 · 研究翼与理事厅屋面')
    for x,y,Z,w,d in [(-16.15,87.08,11,32.63,36.63),(-25.85,41.201,4.95,37.78,32.6),
                      (57.56,80.41,10.51,32.61,22.23),(7.6,41.58,4.123,18.22,23.97),
                      (32.61,79.95,5.525,17.88,13.53)]:
        g.push((x,y,Z),0)
        B('Canopy / drip edge',(0,0,.047),(w+.08,d+.08,.132),joint,.018)
        B('Canopy / coping',(0,0,.207),(w+.25,d+.25,.199),ivory,.026)
        B('Canopy / zinc field',(0,0,.316),(w-.53,d-.53,.034),metal)
        for s in (-1,1):
            B('Parapet',(0,s*(d/2-.08),.45),(w+.17,.33,.33),ivory,.042)
            B('Parapet',(s*(w/2-.08),0,.45),(.33,d-.51,.33),ivory,.042)
        for j in range(1,int(w/1.6)):
            B('Zinc fold',((j/int(w/1.6)-.5)*w,0,.353),(.054,d-.64,.055),trim)
        # Recessed strip lantern with twin rows of insulated roof lights
        L=d*.61
        B('Linear lantern / upstand',(0,0,.524),(w*.43,L,.39),joint,.055)
        B('Linear lantern / glazing',(0,0,.726),(w*.43-.3,L-.3,.066),glass,.024)
        for i in range(3):
            B('Linear lantern / crest',((i-1)*(w*.215-.092),0,.797),(.193,L,.134),ivory,.022)
        n=int(L/1.22)
        for i in range(n+1):
            B('Linear lantern / rib',(0,(i/n-.5)*(L-.146),.783),(w*.43,.129,.091),ivory if i%4==0 or i==n else trim,.015)
        g.pop()
