"""Finish the outer faces where the added passages extend into the room."""
import bridges,math
from forms import mat
def dress(g,h,k):
 p=bridges._finish(h['style']);e=h['edge'];L=h['L'];B=g.box
 if k==8 and e==3:
  for s in (-1,1):
   B('Planter closeout',(s*1.939,-.457,.586),(.092,1.185,1.172),p.stone,.012)
   B('Planter bead',(s*1.939,-.457,1.193),(.099,1.197,.037),p.edge,.005)
 if e==11:
  # The lift car is independently animated. These fixed guides remain in the shaft.
  for s in (-1,1):
   low=-4.68 if h['head'] else -.095;high=4.28 if h['head'] else 8.95
   mid=(low+high)/2
   B('Well side',(s*1.994,.5*L,mid),(.156,L+.28,high-low),p.steel,.025)
   for u in range(10):
    y=.113+u*(L-.226)/9
    B('Vertical fluting',(s*2.09,y,mid),(.062,.166,high-low),p.oak,.013)
   for x in [1.937,2.068]:
    B('Station post',(s*x,L+.117 if h['head'] else -.117,mid),(.131,.199,high-low),p.edge,.015)
   B('Shaft lining',(s*1.936,.5*L,mid),(.035,L,high-low),p.dark)
  if k==11:
   B('Landing spandrel',(0,-.071,5.986),(3.854,.222,5.932),p.steel,.01)
   B('Architrave',(0,-.222,3.104),(4.23,.29,.161),p.edge,.015)
   B('Luminaire',(0,-.375,3.089),(3.6,.024,.03),p.glow)
   for j in range(-9,10):B('Reeded surround',(j*.197,-.216,6.01),(.12,.075,5.665),p.wood,.007)
  else:
   B('Upper spandrel',(0,L+.04,3.50),(3.86,.177,.985),p.steel)
   B('Apron',(0,L+.365,-2.397),(3.86,.116,4.765),p.oak)
   B('Lower cap',(0,L+.014,4.048),(4.194,.395,.175),p.edge,.006)
   for x in (-1.63,-.49,.49,1.63):B('Blind fluting',(x,L+.445,-2.432),(.16,.035,4.806),p.edge)
 elif e in (1,2,3,5,6,7,8,9,10):
  for s in (-1,1):
   B('Porcelain lining',(s*1.95,L*.5,1.55),(.099,L,3.09),p.case,.007)
   for j in range(9):
    B('Exterior mullion',(2.032*s,(j+.5)*L/9,1.537),(.094,.085,3.058),p.edge,.008)
   B('Pediment',(s*1.99,L*.5,.13),(.145,L,.254),p.rib,.013)
  if k==4 and e==1:
   B('Soffit infill',(0,L*.5,3.663),(3.988,L,1.161),p.stone,.027)
   for j in range(-10,11):
    B('Desk reprise',(j*.189,-.025,3.635),(.078,.105,1.114),p.wood,.012)
   B('Cornice',(0,-.079,3.154),(4.189,.196,.293),p.tile,.032)
   B('Concealed edge',(0,-.182,3.105),(3.956,.012,.025),p.band)
def motif(g,h,at):
 # Repeated door details vary by wing. Retain the centre joint on both moving leaves.
 e=h['edge'];p=bridges._finish(h['style']);B=g.box
 if h['style']==3:return
 if h['style']==2:
  for s in (-1,1):
   for z in (.44,2.236):
    B('Pressure plate',(s*.825,-.002,z),(.405,.009,.162),p.rib,.002)['slide']=s*.5
    for x in (.70,.82,.94):
     B('Pressure stud',(s*x,-.01,z),(.026,.019,.042),p.edge,.002)['slide']=s*.5
 if h['style']==1 or e==2:
  for s in (-1,1):
   for j in range(3):
    x=s*(.063+.116*j);z=1.456
    B('Datum bar',(x,-.091,z),(.033,.007,.06+(2-j)*.045),p.edge,.002)['slide']=s
 if e in (0,1,2,4):
  for s in (-1,1):
   for j in range(6):
    fj=.12+.062*j
    for z in [.62,2.125]:
     B('Ribbed enamel',(s*fj,-.088,z),(.019,.006,.59-(.076*j)),p.stone,.001)['slide']=s
 if e in (1,4,6,8,10):
  for s in (-1,1):
   B('Skirting line',(s*.276,-.09,.296),(.47,.006,.011),p.band)['slide']=s
