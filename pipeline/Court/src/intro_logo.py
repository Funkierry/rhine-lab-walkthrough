"""Build the two-second ASS opener from the same geometry as the signs."""
from pathlib import Path
from identity import outlines, _area
import math

work = Path(__file__).resolve().parents[1] / "opener"

def design():
 rings=outlines()
 pt=[p for _,gs in rings for g in gs for p in g]
 x,y=zip(*pt);scale=880/(max(x)-min(x))
 def path(g,inside):
  if (_area(g)>0)==inside:g=g[::-1]
  coords=[f'{round((a-min(x))*16*scale)} {round((b-min(y))*16*scale)}' for a,b in g]
  return 'm '+coords[0]+' l '+' '.join(coords[1:])
 drawing=' '.join(path(g,j>0) for _,loops in rings for j,g in enumerate(loops))
 script="""[Script Info]
ScriptType: v4.00+
PlayResX: 3840
PlayResY: 2160
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Logo,Arial,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
 # 0.45 second rise, one second hold, 0.55 second fall. A soft edge follows just the glyphs.
 for layer,(rgb,amount,blur,off) in enumerate([('0B1617',.50,17,5),('0C1314',.35,4,2),('FFFCF3',.972,0,0)]):
  bgr=rgb[4:]+rgb[2:4]+rgb[:2]
  styles=rf'{{\an5\pos(1920,{1080+off})\bord0\shad0\blur{blur}\1c&H{bgr}&\1a&HFF&'
  for start,duration,up in [(0,450,True),(1450,550,False)]:
   for i in range(1,13):
    q=i/12;f=.5-.5*math.cos(math.pi*q)
    val=round(255*(1-amount*(f if up else 1.-f)))
    styles+=rf'\t({round(start+duration*(i-1)/12)},{round(start+duration*i/12)},\1a&H{val:02X}&)'
  script+=f'Dialogue: {layer},0:00:00.00,0:00:02.00,Logo,,0,0,0,,'+styles+r'\p5}'+drawing+'\n'
 work.mkdir(parents=True, exist_ok=True)
 (work/'Rhine_Open.ass').write_text(script, 'utf-8-sig')

if __name__=='__main__':
 design()
