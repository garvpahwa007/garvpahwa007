from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import math,random
# Optional artwork rebuild: pip install Pillow, then python3 .github/scripts/make_command_center.py
# This is not run by the daily statistics workflow.
ROOT=Path(__file__).resolve().parents[2]
W,H=960,384
original=Image.open(ROOT / 'assets/robotics-lab-art.png').convert('RGB').resize((W,H),Image.Resampling.LANCZOS)
def available(*paths):
 for p in paths:
  if Path(p).exists(): return p
 raise RuntimeError('Install DejaVu Sans fonts or adjust font paths in this script.')
reg=available('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf','/System/Library/Fonts/Menlo.ttc')
bold=available('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf','/System/Library/Fonts/Menlo.ttc')
sans=available('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/System/Library/Fonts/Helvetica.ttc')
f=lambda p,s:ImageFont.truetype(p,s)
F1=f(bold,11); F2=f(reg,11); F3=f(sans,52); F4=f(bold,14); F5=f(reg,14); F6=f(bold,13)
random.seed(9); points=[(random.randrange(550,942),random.randrange(48,337),random.randrange(2,5),random.randrange(0,24)) for _ in range(26)]
frames=[]
for n in range(36):
 im=original.copy().convert('RGBA')
 lay=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(lay)
 d.rectangle((0,0,510,H), fill=(3,8,24,105))
 d.rectangle((0,0,W,31), fill=(4,9,24,220));d.line((0,31,W,31),fill=(72,178,238,130))
 for i,c in enumerate(('#ff6b96','#ffcc70','#63f3d4')):d.ellipse((20+i*15,12,26+i*15,18),fill=c)
 d.text((82,9),'GP // ROBOTICS LAB',font=F1,fill='#a8d0e8')
 d.text((723,9),'CREATIVE ENGINEERING / 01',font=F2,fill='#7ae9e6')
 d.text((38,62),'HELLO WORLD. I AM',font=F4,fill='#74f8e8')
 d.text((35,88),'GARV PAHWA',font=F3,fill='#f7f7ff')
 d.rounded_rectangle((38,158,475,188),radius=5,fill=(14,30,57,230),outline=(74,154,193,180))
 d.text((50,165),'CODE   /   ROBOTICS   /   CAD',font=F6,fill='#9ddbff')
 d.text((39,208),'Ideas are just the beginning.',font=F5,fill='#c3d3eb')
 d.text((39,231),'I build to see what is possible.',font=F5,fill='#c3d3eb')
 d.rounded_rectangle((38,275,493,317),radius=5,fill=(6,14,34,230),outline=(70,146,185,200))
 d.text((49,288),'garv@lab:~$',font=F2,fill='#71f8dc')
 lines=['build --learn --repeat','compile ideas into reality','explore robotics && code']
 line=lines[(n//12)%3]; k=(n%12)
 visible=line[:min(len(line),k*3+2)]
 d.text((143,288),visible,font=F2,fill='#f0ebff')
 pos=143+int(d.textlength(visible,font=F2))+1
 if n%6<4:d.rectangle((pos,287,pos+6,300),fill='#ff7fca')
 # Flickering HUD particles and a sweeping diagnostic arc are decoration.
 for i,(x,y,r,phase) in enumerate(points):
  if (n+phase)%9<5:
   d.ellipse((x-r,y-r,x+r,y+r),fill=(115,228,255,190))
   if r>=4:d.line((x-7,y,x+7,y),fill=(150,239,255,150));d.line((x,y-7,x,y+7),fill=(150,239,255,150))
 a=n*10
 d.arc((670,54,925,309),start=a,end=a+70,fill=(111,231,255,150),width=2)
 d.arc((658,42,937,321),start=210-a,end=250-a,fill=(241,103,219,150),width=2)
 # precise visual frame
 d.line((18,40,18,76),fill=(103,238,230,220),width=2);d.line((18,40,64,40),fill=(103,238,230,220),width=2)
 d.line((942,335,942,345,908,345),fill=(231,107,217,220),width=2)
 d.rectangle((0,352,W,383),fill=(4,9,24,220));d.line((0,352,W,352),fill=(73,130,177,130))
 d.text((38,363),'DESIGNED TO BUILD  /  WIRED TO LEARN',font=F2,fill='#9eb5cd')
 d.text((722,363),'DEHRADUN, INDIA  /  001',font=F2,fill='#70eee1')
 im=Image.alpha_composite(im,lay).convert('RGB')
 frames.append(im.quantize(colors=128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE))
frames[0].save(str(ROOT / 'assets/command-center.gif'),save_all=True,append_images=frames[1:],duration=110,loop=0,optimize=True,disposal=2)
