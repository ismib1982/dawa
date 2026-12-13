import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import arabic_reshaper
from bidi.algorithm import get_display
W,H=2560,1440
FONT='/tmp/claude-0/s/360316513898/scratchpad/fonts/Cairo.ttf'
def ar(t): return t
def font(size,weight):
    f=ImageFont.truetype(FONT,size)
    try: f.set_variation_by_name(weight)
    except Exception as e: print(e)
    return f
# gradient background
bg=Image.new('RGB',(W,H))
px=bg.load()
c1=(38,166,160); c2=(16,110,120)
for y in range(H):
    for x in range(0,W):
        t=min(1,math.hypot(x-W/2,y-H/2)/1500)
        px[x,y]=tuple(int(c1[i]*(1-t)+c2[i]*t) for i in range(3))
d=ImageDraw.Draw(bg)
random.seed(7)
gold=(255,214,102)
def star(cx,cy,r,col):
    pts=[]
    for i in range(10):
        a=math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.45
        pts.append((cx+rr*math.cos(a),cy-rr*math.sin(a)))
    d.polygon(pts,fill=col)
for _ in range(70):
    x=random.randint(0,W); y=random.randint(0,H)
    if 480<x<2080 and 480<y<960: continue
    star(x,y,random.randint(6,16),(255,236,170))
# soft glow behind safe area
glow=Image.new('L',(W,H),0); gd=ImageDraw.Draw(glow)
gd.ellipse((600,420,1960,1020),fill=110)
glow=glow.filter(ImageFilter.GaussianBlur(120))
bg.paste((120,220,210),(0,0),glow)
d=ImageDraw.Draw(bg)
# profile circle on the left of safe area
prof=Image.open('قناة-زين-ولين/هوية-القناة/profile.png').convert('RGB').resize((400,400),Image.LANCZOS)
m=Image.new('L',(400,400),0); ImageDraw.Draw(m).ellipse((0,0,400,400),fill=255)
cx,cy=580,522
d.ellipse((cx-10,cy-10,cx+410,cy+410),fill=(255,255,255))
bg.paste(prof,(cx,cy),m)
# crescent
cm=Image.new('L',(W,H),0); cd=ImageDraw.Draw(cm)
cd.ellipse((560,170,700,310),fill=255); cd.ellipse((600,150,730,280),fill=0)
bg.paste(gold,(0,0),cm); d=ImageDraw.Draw(bg)
# text right-aligned inside safe area
right=2020
t1=ar('زين ولين'); f1=font(170,'Black')
w=d.textlength(t1,font=f1,direction='rtl')
d.text((right-w+6,470+6),t1,font=f1,fill=(10,80,90),direction='rtl')
d.text((right-w,470),t1,font=f1,fill=(255,255,255),direction='rtl')
t2=ar('أناشيد وحكايات إسلامية للأطفال'); f2=font(66,'Bold')
w=d.textlength(t2,font=f2,direction='rtl'); d.text((right-w,735),t2,font=f2,fill=(255,236,170),direction='rtl')
t3='Zain & Leen  •  Islamic Nasheeds for Kids'; f3=font(42,'SemiBold')
w=d.textlength(t3,font=f3); d.text((right-w,835),t3,font=f3,fill=(225,245,242))
bg.save('قناة-زين-ولين/هوية-القناة/banner.png')
# preview of safe area
bg.crop((507,508,2053,931)).save('/tmp/claude-0/s/360316513898/scratchpad/banner_safe.png')
print('done')
