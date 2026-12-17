from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,random
out=Path(__file__).resolve().parents[1]/'GameModels';fnt=next((str(v) for v in map(Path,['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf','C:/Windows/Fonts/georgia.ttf','C:/Windows/Fonts/times.ttf','/System/Library/Fonts/Supplemental/Georgia.ttf']) if v.is_file()),None);rng=random.Random(305)
for name,typ in [('OpenLeaf',0),('FrontFolio',1),('BackGuide',2)]:
 im=Image.new('RGB',(512,512),('#cabba2','#b89e80','#d3c6aa')[typ]);d=ImageDraw.Draw(im);ink=('#8b7964','#786651','#99866c')[typ]
 def text(x,y,s,size):d.text((x,y),s,fill=ink,font=ImageFont.truetype(fnt,size) if fnt else ImageFont.load_default())
 if typ==0:
  d.line((256,0,256,512),fill='#9e8d73',width=4);text(20,27,'GARDEN',23);text(275,31,'FIELD NOTES',20)
  for side in [0,256]:
   for j in range(24):
    y=83+j*15;d.line((side+23,y,side+rng.randrange(187,230),y),fill=ink,width=2)
  for j in range(7):d.arc((292+j,318+j,380-j,391-j),230,365,fill=ink,width=1)
 elif typ==1:
  d.rectangle((18,18,494,494),outline=ink,width=3);text(44,40,'THE COURTYARD',42);text(50,108,'SUNDAY  /  ARTS AND GARDENS',18)
  for j in range(5):d.polygon([(45,291-j*4),(135,167+j*5),(181,225+j*4),(251,157+j*4),(342,292-j*3)],outline=ink)
  for col in range(3):
   for jj in range(12):
    y=312+jj*11;d.line((42+col*149,y,42+col*149+rng.randrange(100,132),y),fill=ink,width=2)
 else:
  text(39,45,'Garden Almanac',33);d.line((36,104,468,104),fill=ink,width=3)
  for j in range(7):d.arc((60+j*4,140+j*5,455-j*6,417-j*6),188,342,fill=ink,width=2)
 im.save(out/(name+'.png'))
