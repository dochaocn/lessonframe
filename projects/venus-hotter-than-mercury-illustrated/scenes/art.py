import math
from functools import lru_cache
import numpy as np
import manimgx as m
from components.classroom import THEME,watermark
from components.drawing import p,disc,dot,line,panel,arrow,poly,polyline,ring,bar,rect
from components.lesson import shots,Shot
from components.quality import check_text
W='#FFF8F0'; M='#A7BAD4'; G='#FFD483'; H='#FF9B9C'; C='#78D9EE'; L='#C3B2FB'
def text(s,x,y,k=29,c=W,b=False,w=11):
 ob=m.Text(s,font=THEME.font,font_size=k,color=c,weight=m.BOLD if b else m.NORMAL)
 if ob.width>w:ob.scale(w/ob.width)
 return ob.move_to(p(x,y))
def board(x,y,w,h):return panel(x,y,w,h,'#102440','#365273',.85,radius=.2)
@lru_cache(maxsize=12)
def bmp(n,venus):
 s=(np.arange(n,dtype=np.float32)+.5)/n*2.48-1.24
 x,y=np.meshgrid(s,-s);r=np.hypot(x,y);z=np.sqrt(np.maximum(1-r*r,0))
 light=np.clip(-.56*x+.38*y+.72*z,0,1)**.74
 if venus:
  belt=.24*np.sin(16*(y+.16*x*x)+1.8*np.sin(5*x-2*y))+.10*np.sin(31*y-4*x)+.035*np.cos(x*90+31*y)
  t=np.clip((.69+belt)*(.11+.89*light),0,1)
  rgb=np.dstack((78+177*t,35+170*t,39+122*t));halo=np.exp(-np.maximum(0,r-1)*17)*.35
 else:
  t=.68+.035*np.sin(x*32-y*17)+.022*np.sin(x*143-y*91)
  bump=np.zeros_like(t)
  for cx,cy,k in [(-.26,.12,.19),(.22,.48,.14),(-.58,-.32,.15),(-.41,.39,.09),(.16,-.32,.12),(.37,-.16,.07),(-.22,-.44,.08)]:
   rr=np.hypot(x-cx,(y-cy)*1.08)/k
   t-=.12*np.exp(-(rr/.91)**4)
   bump+=.008*np.exp(-((rr-1)/.16)**2)-.014*np.exp(-(rr/.75)**4)
  dy,dx=np.gradient(bump,2.48/n);t*=np.clip(.09+.86*light+.13*dx-.21*dy,0,1)
  rgb=np.dstack((31+205*t,27+197*t,37+194*t));halo=0
 a=np.maximum(np.clip(.5+(1-r)*n/2.48,0,1),halo*np.clip((1.24-r)*11,0,1))
 if venus:rgb=np.where((r>1)[...,None],np.array([228,117,66]),rgb)
 return np.clip(np.dstack((rgb,a*255)),0,255).astype(np.uint8)
def planet(x,y,r,venus,n=440):
 ob=m.ImageMobject(bmp(n,venus).copy());ob.width=2.48*r;return ob.move_to(p(x,y))
def halo(x,y,w,h):
 q=np.linspace(-1,1,176);x1,y1=np.meshgrid(q,q)
 a=np.clip(1-(x1*x1*.95+y1*y1*.94),0,1)**1.2
 rgb=np.dstack((134+76*a,61+41*a,124+37*a,128*a))
 o=m.ImageMobject(np.asarray(rgb,dtype=np.uint8));o.stretch_to_fit_width(w).stretch_to_fit_height(h);return o.move_to(p(x,y))
def wave(a,b,c=H):
 ax,ay=a;dx=b[0]-ax;dy=b[1]-ay;ds=math.hypot(dx,dy);nx=-dy/ds;ny=dx/ds
 q=[]
 for i in range(30):
  t=i/29; k=.045*math.sin(t*math.pi*2*max(2,round(ds*3)))
  q.append((ax+dx*t*.9+k*nx,ay+dy*t*.9+k*ny))
 x,y=q[-1]
 return m.Group(polyline(q,c,3.3),poly([b,(x+.074*nx,y+.074*ny),(x-.074*nx,y-.074*ny)],c,w=0))
def draw(s,heading,mode):
 s.add(watermark(),text(heading,0,2.91,42,W,True),line((-6.18,2.33),(6.18,2.33),'#3A5675',1.8),board(-3.13,.12,5.65,3.96),board(3.13,.12,5.65,3.96))
 q=shots()['explain']; act=Shot(s,q)
 if mode=='compare':
  s.add(planet(-3.1,.72,.64,False),planet(3.10,.72,.77,True),text('水星',-3.13,1.62,30,W,True),text('金星',3.13,1.62,30,W,True))
  act.play('step1',m.FadeIn(text('日距约 5790 万千米',-3.13,-.17,26,L,True)),m.FadeIn(text('日距约 1.082 亿千米',3.13,-.17,26,L,True)))
  act.play('step2',m.FadeIn(text('表面均温约 167°C',-3.13,-.83,28,C,True)),m.FadeIn(text('表面均温约 464°C',3.13,-.83,28,G,True)))
  t=text('水星白昼表面可达约 430°C',-3.13,-1.45,22,M)
 elif mode=='shortwave':
  s.add(text('水星 · 极稀薄外逸层',-3.12,1.57,27,L,True),text('金星 · 厚大气与云',3.12,1.57,27,L,True))
  s.add(halo(3.10,-.04,5.34,3.66))
  for x,clr in [(-3.13,'#7B839B'),(3.13,'#D4926F')]:
   s.add(bar(x,-1.40,5.04,.20,clr))
  s.add(bar(3.13,.86,5.04,.15,'#C08B8D'))
  rays=[arrow((-4.64,1.23),(-4.64,-1.24),G,4.7),arrow((1.88,1.23),(1.88,-1.24),G,4.7)]
  act.play('step1',*[m.GrowArrow(r) for r in rays],m.Create(arrow((2.62,1.19),(2.62,.86),G,3.4)),m.Create(arrow((2.62,.86),(3.09,1.22),G,3.4)))
  act.play('step2',m.Create(wave((-2.21,-1.27),(-2.21,1.04))),m.Create(wave((3.94,-1.27),(3.94,-.37))))
  t=text('金色直线：短波入射   粉色波线：热红外',0,-1.79,25,W,True)
 elif mode=='greenhouse':
  s.add(halo(-3.10,-.01,5.37,3.77),bar(-3.1,-1.39,5.1,.23,'#D69064'),text('金星大气剖面',-3.1,1.61,28,L,True),text('很厚，以二氧化碳为主',3.1,1.46,26,L,True))
  low=(-4.20,-.46); hi=(-2.33,.88)
  act.play('step1',m.Create(wave((-4.20,-1.26),low)),m.FadeIn(dot(*low,G,.10)),m.FadeIn(text('红外被吸收',3.1,.60,29,H,True)))
  act.play('step2',m.Create(wave(low,hi)),m.Create(wave(low,(-3.40,-1.26))),m.FadeIn(dot(*hi,C,.10)),m.FadeIn(text('也向上、向下再辐射',3.1,-.08,27,H,True)))
  s.add(wave(hi,(-1.34,1.45)))
  t=text('较冷的高层向太空放热',3.1,-.85,27,W,True)
 else:
  s.add(text('暂时失衡',-3.12,1.55,28,L,True),text('较热时恢复平衡',3.12,1.55,28,L,True))
  def parts(x,o):
   return m.Group(text('吸收短波',x-1.18,.79,24,G),text('散出红外',x+1.28,.79,24,H),bar(x-1.18,.30,1.75,.13,G),bar(x+1.28,.30,o,.13,H))
  act.play('step1',m.FadeIn(parts(-3.12,.89)),m.FadeIn(text('吸收 > 散热',-3.12,-.64,29,G,True)))
  act.play('step2',m.FadeIn(parts(3.12,1.75)),m.FadeIn(text('吸收 = 散热',3.12,-.64,29,C,True)))
  t=text('升到新的平衡温度，不会无限升温',0,-1.75,29,W,True)
 act.play('step3',m.FadeIn(t));check_text(q,18500,t,'关键结论');act.finish()
