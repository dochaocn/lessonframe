import math
from functools import lru_cache
import numpy as np
import manimgx as m
from components.classroom import THEME,watermark
from components.drawing import p,disc,dot,line,panel,arrow,poly,polyline,ring
from components.lesson import shots,Shot
from components.quality import check_text
W='#FFF8EC'; M='#B6C4DA'; G='#FFD478'; C='#78D9EE'; L='#BAA8FA'
def text(v,x,y,s=28,c=W,b=False,w=11):
 ob=m.Text(v,font=THEME.font,font_size=s,color=c,weight=m.BOLD if b else m.NORMAL)
 if ob.width>w: ob.scale(w/ob.width)
 return ob.move_to(p(x,y))
def board(x,y,w,h):return panel(x,y,w,h,'#13243C','#354F70',.80,radius=.20)
def orbit(x,y,r):return ring(x,y,r,'#FEA65C',2,.60)
from components.solar_art import photosphere as sphere

def bead(x,y,r,neutron=False):
 dark,mid,light=('#274775','#578DC2','#AECFF4') if neutron else ('#653249','#B75866','#FFC3BC')
 return m.Group(disc(x,y,dark,r),disc(x-.11*r,y+.10*r,mid,r*.82),
                disc(x-.21*r,y+.20*r,light,r*.39),
                ring(x,y,r,light,1.3,.43))

def pill(t,x,y,c=G):
 ob=text(t,x,y,28,c,True,4.65); return m.Group(board(x,y,max(2.25,ob.width+.40),.54),ob)
def zig(a,b,c=C):
 ax,ay=a; bx,by=b
 pp=[(ax+(bx-ax)*j/12,ay+(by-ay)*j/12+(0 if j in (0,12) else (-1)**j*.13)) for j in range(13)]
 return polyline(pp,c,4)
def draw(s,heading,mode):
 s.add(watermark(),text(heading,0,2.88,44,W,True),line((-6.16,2.32),(6.16,2.32),'#3A5677',1.8))
 q=shots()['explain']; tracker=Shot(s,q)
 objs=[]; lessons=[]; panels=m.Group(board(-3.04,.07,5.76,3.97),board(3.00,.09,5.75,3.96));s.add(panels)
 if mode=='section':
  sun=sphere(-3.03,.08,1.51); s.add(sun,text('我们看见光球',3.03,1.35,30,M,True))
  obj=m.Group(sphere(-3.03,.08,1.51,section=True),text('剖面示意',-3.03,-1.63,23,M))
  tracker.play('step1',m.FadeOut(sun),m.FadeIn(obj))
  a=text('核心 ≈ 1500 万 °C',3.03,.39,34,G,True)
  tracker.play('step2',m.Create(line((-2.97,.09),(.58,.09),G,2)),m.FadeIn(a))
  b=text('表面发光，核心供能',3.03,-.70,30,C,True)
 elif mode=='fusion':
  s.add(text('反应前：氢核',-3.04,1.52,30,W,True),text('净反应后：氦核',3,1.52,30,W,True),text('净反应示意，不是逐步反应',-3.04,-1.27,22,M))
  left=m.Group(*[bead(x,y,.33) for x,y in [(-3.57,.42),(-2.54,.42),(-3.57,-.48),(-2.54,-.48)]])
  right=m.Group(*[bead(x,y,.43,neutron) for x,y,neutron in [(2.73,.35,False),(3.19,.33,True),(2.75,-.12,True),(3.20,-.11,False)]],text("粉：质子   蓝：中子",3,.94,21,M))
  tracker.play('step1',m.FadeIn(left))
  tracker.play('step2',m.FadeIn(right),m.Create(zig((.74,-.66),(5.17,-.66))))
  b=text('少量质量差 → 释放能量',3,-1.30,27,G,True)
 elif mode=='transfer':
  s.add(sphere(-2.96,.11,1.53,section=True),text('从核心到光球',3.02,1.43,30,W,True))
  r1=text('辐射区：能量慢慢向外传',3.02,.57,28,G,True)
  tracker.play('step1',m.Create(zig((-2.84,.04),(-1.86,.62),G)),m.FadeIn(r1))
  r2=text('对流区：热升，冷沉',3.02,-.10,29,C,True)
  tracker.play('step2',m.Create(zig((-1.86,.62),(-1.46,.83),C)),m.FadeIn(r2))
  b=text('光球：辐射进入太空',3.02,-.87,28,W,True)
 elif mode=='steady':
  s.add(sphere(-3.03,.13,1.44),text('长期稳定，不是无限燃烧',3.03,1.50,27,W,True))
  tracker.play('step1',m.FadeIn(text('主序约 100 亿年',3.03,.57,34,G,True)))
  tracker.play('step2',m.FadeIn(text('核心升温 → 膨胀',3.03,-.15,28,C,True)),m.Create(ring(-3.03,.13,1.64,G,3,.68)))
  b=text('膨胀降温 → 反应受到抑制',3.03,-.91,26,W,True)
 elif mode=='spot':
  s.add(sphere(-3.03,.10,1.51,spot=True))
  tracker.play('step1',m.FadeIn(sphere(3.04,.16,1.52,spot=True)),m.Create(line((-2.56,.40),(.26,.40),G,2)))
  tracker.play('step2',m.FadeIn(text('本影：中间较暗',3.03,-1.33,24,W,True)),m.Create(ring(3.04+.22*1.52,.16+.16*1.52,.39,G,2.3)))
  b=text('半影：相邻一圈略亮',-3.03,-1.68,25,G,True)
 elif mode=='contrast':
  # Control: the centers are intentionally the same flat fill; only surroundings change.
  s.add(sphere(-3.04,.09,1.18,n=220),disc(3.04,.09,'#101827',1.19),text('亮背景',-3.03,1.60,28,G,True),text('暗背景',3.03,1.60,28,C,True))
  tracker.play('step1',m.FadeIn(disc(-3.04,.09,'#9F5648',.55)),m.FadeIn(disc(3.04,.09,'#9F5648',.55)))
  tracker.play('step2',m.FadeIn(text('中心色块是同一种颜色',0,-1.49,28,W,True)))
  b=text('“黑”是相对周围而言',0,-2.03,26,G,True)
 elif mode=='fields':
  s.add(text('周围光球',-3.04,1.60,30,W,True),text('黑子区域',3.04,1.60,30,W,True),line((-5.47,.57),(-.71,.57),G,7),line((.72,.57),(5.38,.57),'#AC6758',7))
  arrows=[arrow((x,-1.13),(x,.36),G,4) for x in (-4.5,-3.05,-1.62)]
  tracker.play('step1',*[m.GrowArrow(a) for a in arrows])
  lines=[]
  for i in range(5):
   u=2.28+i*.32
   lines.append(polyline([(u+.32*math.sin(k*math.pi/48),-1.35+2.59*k/48) for k in range(49)],C,3.8))
  tracker.play('step2',*[m.Create(a) for a in lines],m.FadeIn(text('强磁场',4.44,1.10,24,C,True)))
  b=text('对流带来的热量较少',3.04,-1.64,26,G,True)
 else:
  s.add(sphere(-4.77,.29,.43,n=250),sphere(1.49,.29,.43,spot=True,n=250),text('周围光球',-2.71,1.24,28,W,True),text('黑子中央',3.65,1.24,28,W,True))
  tracker.play('step1',m.FadeIn(text('约 5800 K',-2.71,.31,36,G,True)),m.FadeIn(text('约 4000 K',3.65,.31,36,G,True)))
  tracker.play('step2',m.FadeIn(text('磁场强 → 对流弱 → 低温 → 相对暗',0,-1.28,31,C,True)))
  b=text('切勿直接观看太阳',0,-1.88,27,G,True)
 tracker.play('step3',m.FadeIn(b)); check_text(q,18500,b,'关键结论'); tracker.finish()
