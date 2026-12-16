"""Fit a per-room colour curve from two aligned images. Never writes source images."""
from pathlib import Path
import argparse
import json
import numpy as np
from PIL import Image

coeff=np.array([.2126,.7152,.0722])
def px(im):
 return np.asarray(im.convert('RGB').resize((512,288),Image.Resampling.LANCZOS),dtype='f').reshape(-1,3)/255.
def measure(im):
 p=px(im);y=p@coeff
 return np.array([*p.mean(0),*np.percentile(y,[10,50,90]),np.mean(y),np.std(y)])
def smooth(x,r):
 z=np.arange(-r,r+1);w=np.exp(-(z/(.52*r))**2);w/=w.sum()
 return np.convolve(np.pad(x,(r,r),mode='edge'),w,'valid')
def fit(render,ref,k):
 a=px(render);b=px(ref);u=a@coeff;v=b@coeff
 t=np.arange(256)/255.;p=np.array([1.,4.,10.,18.,30.,42.,50.,62.,73.,83.,90.,96.,99.])
 x,y=np.percentile(u,p),np.percentile(v,p)
 # Limit slope changes so gross differences in layout cannot collapse material contrast.
 xp=[0];yp=[0.013]
 for i,o in zip(x,y):
  if i>xp[-1]+.011 and i<.986:xp.append(i);yp.append(o)
 xp.append(1.);yp.append(.996)
 target=np.interp(t,xp,yp)
 strength={1:.89,3:.87,4:.82,5:.8,6:.9,8:.86,9:.88,10:.85,11:.81,13:.86}.get(k,.87)
 delta=smooth(np.clip(target-t,-.145,.145),11)
 tone=t+strength*delta
 # Retain a smooth shoulder and a slightly open toe.
 tone=np.clip(np.maximum.accumulate(tone),.009,.992)
 for _ in range(2):
  grad=np.clip(np.gradient(tone,t),.43,1.73)
  pts=np.cumsum(grad);pts=(pts-pts[0])/(pts[-1]-pts[0])
  pts=tone.min()+pts*(tone.max()-tone.min())
  tone=.65*tone+.35*pts
 # Last projected-light trim. Keep the toe protected for the underside close-up.
 if k in (5,8,13):
  trims={5:([0,24,58,104,155,201,221,249,255],[0,-2,-11,-6,5,9,11,2,0]),
         8:([0,92,138,175,211,226,251,255],[0,1,3,0,-10,-13,-2,0]),
         13:([0,22,45,78,128,190,255],[0,3,6,7,2,0,0])}
  xp,yp=trims[k];tone+=smooth(np.interp(tone*255.,xp,yp),6)/255.
 # Compare the casts in shadow, body colour and highlights.
 bins=np.linspace(0,1,11)
 def cast(p,l):
  co=p-l[:,None];vals=[]
  for c in bins:
   w=np.exp(-((l-c)/.122)**2)
   vals.append((np.einsum('i,ij->j',w,co)+280.*co.mean(0))/(w.sum()+280.))
  return np.array(vals)
 chA=cast(a,u);chB=cast(b,v)
 bias=np.stack([np.interp(tone,bins,chB[:,j])-np.interp(t,bins,chA[:,j]) for j in range(3)],axis=-1)
 bias=np.clip(bias,-.068,.068)*(.82 if k not in [5,13,11] else .73)
 bias*=np.clip(np.minimum(t+.052,1.1-t)*6.0,.22,1.)[:,None]
 return np.column_stack((tone,bias)).round(6).tolist()



def preset(room, rendered, reference):
    src = Path(__file__).with_name("grade.json")
    base = json.loads(src.read_text(encoding="utf8"))[str(room)]
    with Image.open(rendered) as a, Image.open(reference) as b:
        for image in (a, b):
            if image.width * 9 != image.height * 16:
                raise ValueError("Crop both images to a 16:9 frame first.")
        base["curve"] = fit(a, b, room)
        for label, image in (("render", a), ("target", b)):
            print(label, "P10 / P50 / P90", (measure(image)[3:6] * 255).round(1))
    return base


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("room", type=int, choices=(*range(1, 12), 13))
    cli.add_argument("rendered", type=Path, help="View from the same angle, before applying a curve")
    cli.add_argument("reference", type=Path, help="An authorised reference picture")
    cli.add_argument("destination", type=Path, help="A new JSON file for one candidate curve")
    args = cli.parse_args()
    data = preset(args.room, args.rendered, args.reference)
    with args.destination.open("x", encoding="utf8") as stream:
        json.dump({str(args.room): data}, stream, allow_nan=False)
