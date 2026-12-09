"""Original anonymous archive sheets; no pixels or words from the licensed game. Bake into a 4x4 UV atlas."""
from PIL import Image,ImageDraw,ImageFont
import random,math
from pathlib import Path
S=Path(__file__).resolve().parent;w=256;A=Image.new('RGB',(1024,1024));rg=random.Random(94262)
font='/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc'
def ft(n):return ImageFont.truetype(font,n,index=2)
for tile in range(16):
 o=Image.new('RGB',(w,w));p=o.load();tone=[(145,123,88),(159,136,99),(133,114,83),(165,142,106),(143,126,97),(152,136,106)][tile%6]
 for y in range(w):
  for x in range(w):
   z=2.5*math.sin(x*.015+tile*2.3)*math.sin(y*.017+.3)+1.25*math.sin(y*.06+tile)+1.1*math.sin(.017*x-.07*y)-3.7*math.exp(-min(x,y,w-x,w-y)*.09)
   p[x,y]=tuple(round(b+z) for b in tone)
 d=ImageDraw.Draw(o);ink=tuple(v-38 for v in tone);soft=tuple(v-19 for v in tone);faint=tuple(v-9 for v in tone);red=tuple(v+q for v,q in zip(tone,[-23,-31,-23]))
 d.line((13,15,241,15),fill=soft,width=1);d.text((16,18),['地層','水線','方位','礦誌'][tile%4] if tile<4 else ['井下','資料','記錄','索引'][tile%4],font=ft(25 if tile<4 else 15),fill=ink)
 d.text((176,23),'F %02d.%02d'%(tile+1,ri:=rg.randint(10,88)),font=ft(10),fill=soft);d.line((13,56,242,56),fill=faint,width=1)
 ty=77
 if tile%4==0:
  for j in range(8):d.line([(18+x,ty+9*j+5*math.sin(x/25+j*.31)+3*math.sin(x/14+j*.63)) for x in range(0,206,6)],fill=ink if j%3==0 else soft,width=1+(j==3))
 elif tile%4==1:
  for j in range(7):d.arc((37+6*j,ty+4*j,217-4*j,174-j),start=14+j*8,end=318-j,fill=soft,width=1+(j in [1,5]))
  d.line((35,163,220,81),fill=ink,width=1)
 elif tile%4==2:
  d.ellipse((74,ty-2,168,ty+84),outline=soft,width=2);d.ellipse((96,ty+17,149,ty+67),outline=soft,width=1)
  d.line((40,ty+72,200,ty+4),fill=ink,width=2)
  for j in range(4):d.line((52,ty+j*19,178,ty+j*19),fill=faint)
 else:
  for j in range(7):
   x=31+j*22;y0=ty+rg.randint(0,53);d.line((x,y0,x+22,y0,x+22,ty+74),fill=ink if j%3==0 else soft,width=2)
 for j in range(3+(tile%3)):
  yy=178+j*11
  for k in range(2+(j%2)):
   x=17+k*52;d.line([(x,yy),(x+rg.randint(10,23),yy+1),(x+rg.randint(29,40),yy)],fill=soft,width=1)
 d.rectangle((193,191,219,210),outline=red,width=2);d.line((197,201,212,195,211,206),fill=red,width=1)
 if tile<4:
  # Original oversized subject marks for the distant read. Do not trace the characters visible in the real shot.
  # Keep some grain through the ink rather than returning to the baseline's hard black cutouts.
  from PIL import ImageFilter
  mask=Image.new('L',(w,w));md=ImageDraw.Draw(mask);glyph=ft([130,145,131,138][tile]);content=['層','潮','井','脈'][tile]
  bound=md.textbbox((0,0),content,font=glyph);cx=[130,119,132,123][tile];cy=[134,137,134,133][tile]
  md.text((cx-(bound[2]+bound[0])/2,cy-(bound[3]+bound[1])/2),content,fill=163,font=glyph,stroke_width=0)
  mp=mask.load()
  for yy in range(57,205):
   for xx in range(27,226):
    if mp[xx,yy]:mp[xx,yy]=max(0,round(mp[xx,yy]*(.86+.14*math.sin(xx*.31+yy*.17)))-rg.randint(0,19))
  inkcoat=Image.new('RGB',(w,w),tuple(v-k for v,k in zip(tone,(81,74,58))))
  o.paste(inkcoat,(0,0),mask)
 A.paste(o,((tile%4)*w,(tile//4)*w))
A.save(S/'case_papers_atlas.png',optimize=True)
