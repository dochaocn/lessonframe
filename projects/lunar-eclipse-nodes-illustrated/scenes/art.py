"""课程布局：共用月面与地球材质，分幕图解保留照明方向与遮挡关系。"""
import math
import manimgx as m
from components.lunar_art import lunar_globe as moon
from components.orbital_art import relief_earth
from components.astronomy import rim_stars
from components.classroom import THEME,watermark
from components.drawing import disc,ring,poly,panel,line,arrow,rect,dash,p
from components.lesson import Shot,shots
from components.quality import check_caption
from styles.art import material_fill
W='#FFF1D8';G='#F9CB7B';C='#9CDEE3';V='#BCACF3';M='#B4C5DA';B='#24395D';R='#E98470'; K='#101B34'
def gg(*a):return m.Group(*a)
def tx(s,x,y,n=34,c=W):
 q=m.Text(s,font=THEME.font,font_size=n,color=c,weight=m.BOLD)
 return q.scale(min(1,11.9/q.width)).move_to(p(x,y))
def earth(x,y,r):
 q=relief_earth(390);q.width=2.24*r
 return q.move_to(p(x,y))
def sun(x,y,r):
 q=m.VGroup()
 for f,a in ((1.23,.08),(1.16,.14),(1.10,.24),(1.06,.31)):
  q.add(ring(x,y,r*f,'#F3A962',5,a))
 v=disc(x,y,'#FFB460',r)
 material_fill(v,'#FFB460',shades=['#E7914A','#FFC573','#FFEACC'],direction=(-.7,1.,0))
 q.add(v)
 return q
def neb(x=0,y=.1,r=3.9):
 q=m.VGroup()
 for a,col,sz in ((.17,'#111931',1.20),(.14,'#152140',.86),(.12,'#20264A',.61)):
  o=m.Ellipse(width=r*2*sz,height=r*.54*sz,stroke_width=0,fill_color=col,fill_opacity=a)
  q.add(o.rotate(.24).move_to(p(x,y)))
 return q
def ground():
 q=m.Rectangle(width=11.5,height=3.21,stroke_width=0).move_to(p(0,.06))
 material_fill(q,'#3D6D96',shades=['#294B78','#4E91B7','#99BFCE'],direction=(0,-1,0))
 hill=poly([(-5.75,-1.545),(-5.75,-1.03),(-4.0,-.83),(-2.5,-1.11),(-.87,-.89),(1.0,-1.12),(2.9,-.72),(4.0,-.97),(5.75,-.83),(5.75,-1.545)],'#263C57','#263C57',0)
 material_fill(hill,'#263C57',shades=['#10283F','#375970'],direction=(.1,.8,0))
 return gg(q,hill)
def plate(x,y,w=4.7,h=2.60):
 q=panel(x,y,w,h,'#101E36','#355375',.77)
 return gg(q,line((x-w*.36,y+h*.44),(x+w*.36,y+h*.44),'#455D7D',2))
def orbit(x,y,w,h,c):
 return m.Ellipse(width=w,height=h,stroke_width=2.6,color=c).move_to(p(x,y))
def aim(y):
 return arrow((4.25,y),(2.42,y),G,3.3)
def tags(series,y=-1.43):
 return gg(*(tx(t,x,y,27,col) for x,t,col in series))
def shapes(i):
 if EP==11:
  if i in (0,2):
   fs=(.11,.50,1.0) if i==0 else (.13,.50,.95)
   return [gg(plate(x,.36,3.52,2.46),moon(x,.45,.88,f,.19 if j==0 else .0),tx(label,x,-1.25,25,C))
           for j,(x,f,label) in enumerate(zip((-3.93,0,3.93),fs,('蛾眉月','弦月','满月附近')))]
  if i==1:
   pts=((1.96,.31),(0,1.76),(-1.96,.31))
   return [gg(neb(),orbit(0,.31,4.1,2.89,B),earth(0,.33,.59),sun(5.19,.33,.69)),
    gg(*(aim(y) for y in (-.15,.32,.80)),*(moon(x,y,.29,.5,0) for x,y in pts)),
    gg(*(dash((0,.33),(x,y),C,2.6) for x,y in pts),tx('同一方向照亮 · 不同方向观察',0,-1.72,30,C))]
  return [gg(plate(-2.89,.31),earth(-3.29,.44,.62),moon(-1.74,.92,.35),dash((-2.65,.44),(-1.14,.44),V,2),tx('错开了地影',-2.81,-1.55,28,C)),
          gg(plate(2.89,.31),moon(2.91,.46,.89,.25,.22),tx('只看见部分受光面',2.91,-1.55,27,G)),
          tx('月相是观察角度，月食才是进入地影',0,1.78,31,W)]
 if EP==12:
  if i==0:
   return [ground(),gg(sun(-3.43,1.08,.48),moon(3.39,.79,.74,.47,math.pi+.06,tint='#D2DCE2',shadow='#68A6C5')),
      tx('日光照亮天空，也照亮月面',0,-1.79,29,C)]
  if i==1:
   def horizon(th,col):
    u,v=math.cos(th),math.sin(th);x,y=1.08*u,-.29+1.08*v
    return gg(line((x-2.83*v,y+2.83*u),(x+2.83*v,y-2.83*u),col,4),disc(x,y,G,.083))
   return [gg(earth(0,-.29,1.08),sun(-4.64,1.41,.44),moon(4.54,1.43,.43,.49,math.pi),tx('青色短线为本地地平线',0,-1.97,24,C)),horizon(.84,V),
           gg(horizon(math.pi/2,C),tx('太阳和月球都在可见方向',2.53,-1.50,26,W))]
  if i==2:
   fs=(.5,.5,1)
   return [gg(plate(x,.22,3.50,2.45),moon(x,.35,.73,f,math.pi if j==1 else .0),tx(label,x,-1.37,24,C))
    for j,(x,f,label) in enumerate(zip((-3.9,0,3.9),fs,('上弦 · 午后','下弦 · 早晨','满月 · 大多在夜间')))]
  return [gg(ground(),sun(-3.35,1.05,.49)),moon(3.38,.74,.74,.22,math.pi,tint='#DFE0D1',shadow='#76AAC2'),
         gg(tx('地平线以上',-2.81,-1.77,28,C),tx('月面与天空有反差',2.81,-1.77,28,G))]
 if EP==13:
  if i==0:
   shadow=poly([(-.31,1.17),(5.70,.98),(5.70,-.10),(-.31,-.29)],'#4B5C82','#162943',2,.82)
   return [gg(sun(-4.79,.44,.77),earth(-1.14,.44,.83),moon(4.43,.44,.59),tx('俯视：高度被压平',0,-1.65,29,C)),
     dash((-3.99,.44),(3.74,.44),C,2),
     gg(sun(-4.79,.44,.77),shadow,earth(-1.14,.44,.83),moon(4.43,1.79,.56),
        dash((4.43,1.17),(4.43,.44),G,2),tx('侧视：月球高于本影',0,-1.65,29,G))]
  if i==1:
   x0=.26; y0=.18; angles=[k*math.tau/68 for k in range(69)]
   def pt(t,tilt):return (x0+4.48*math.cos(t),y0+.75*math.sin(t)+tilt*math.cos(t))
   flat=poly([pt(t,0) for t in angles],C,'#22526B',2,.30)
   moon_plane=poly([pt(t,.49) for t in angles],V,'#4E467C',2,.23)
   mid=earth(x0,y0,.42)
   return [gg(flat,tx('地球绕太阳的参考平面',-3.41,-1.35,26,C)),gg(moon_plane,mid,tx('两面相倾约 5°（放大）',2.3,1.66,28,V)),
      gg(*(ring(x0+4.48*math.cos(t),y0+.75*math.sin(t),.16,G,3) for t in (math.pi/2,3*math.pi/2)),tx('两个交点',3.85,-1.33,29,G))]
  shade=poly([(-1.67,.96),(5.8,.83),(5.8,-.49),(-1.67,-.63)],'#4B5C82','#162943',2,.73)
  base=gg(sun(-5.0,.17,.67),shade,earth(-2.59,.17,.92),dash((-1.65,.17),(5.72,.17),M,1.54))
  high=gg(moon(3.50,1.46,.42),moon(3.50,-1.11,.42),tx('错开：影区上方或下方',-.06,-1.62,27,C))
  center=gg(moon(3.50,.17,.42,1,.0,tint='#9A5E4D',shadow='#4B3F54'),tx('重叠：才可能发生月食',-.39,1.63,28,G))
  return [base,high,center]
 if EP==14:
  if i==1:
   return [gg(disc(-5.18,.19,C,.11),tx('眼睛',-5.18,-.52,23,C),dash((-5.12,.19),(5.16,.19),M,1.35)),
      gg(moon(-1.15,.19,.72,1),moon(3.86,.19,.72,1),tx('同一真实直径，两种位置',1.26,-1.52,29,M)),
      gg(*(line((-5.18,.19),(x,y),col,2.2) for x,col in [(-1.15,V),(3.86,C)] for y in (1.0,-.62)),tx('越远，张开的角越小',.70,1.74,31,G))]
  if i==2:
   return [gg(plate(-3.1,.25),plate(3.1,.25),sun(-3.1,.25,1.01),sun(3.1,.25,1.01)),
     gg(moon(-3.1,.25,1.045,0,math.pi,shadow='#101629'),moon(3.1,.25,.79,0,math.pi,shadow='#101629')),
     tags(((-3.1,'能全遮',C),(3.1,'留下光球边缘',G)))]
  return [gg(sun(-2.73,.35,1.36),moon(-2.73,.35,1.085,0,math.pi,shadow='#10162B')),
          gg(line((-1.47,.62),(.46,.62),G,2.7),tx('裸露的太阳光球',3.05,.70,34,G)),
          tx('日环食不能裸眼直视',3.07,-.31,30,W)]
 if i in (0,3):
  return [gg(plate(-3.15,.37),moon(-3.15,.37,1.07,1,.0),tx('普通满月',-3.15,-1.47,28,M)),
     gg(plate(3.15,.37),moon(3.15,.37,1.07,1,.0,tint='#A83E30',shadow='#402427'),tx('月全食',3.15,-1.47,28,R)),
     tx('同一个月球，不同的照明',0,1.92,31,G)]
 if i==1:
  x=-1.97; y=.15; r=1.05
  ray=[]
  for sign in (-1,1):
   z=y+sign*1.146
   ray.extend((line((-4.66,z),(x-.15,z),G,4.8),line((x-.15,z),(x+.24,z-sign*.025),G,4.2),
               line((x+.24,z-sign*.025),(4.51,y+sign*.34),R,5.1)))
  return [gg(sun(-5.19,.15,.66),earth(x,y,r),ring(x,y,1.12*r,C,5,.57),moon(4.50,.15,.86,1,0,tint='#9B5345')),
    gg(arrow((-4.48,.15),(-3.11,.15),G,5.5),tx('直射光被挡住',-3.36,-1.45,27,M)),gg(*ray,tx('部分光经边缘大气折射',2.08,1.66,28,R))]
 return [gg(plate(0,.25,11.13,2.99),arrow((-5.02,.28),(-1.66,.28),W,6),tx('入射日光',-3.47,-.50,26,W)),
   gg(ring(-.88,.27,.61,C,3),*(arrow((-.75,.31),(.37+k*.38,.74+k*.20),'#6BA3FA',2.6) for k in range(4)),tx('蓝光更易散向别处',2.58,1.08,25,C)),
   gg(arrow((-.25,.22),(4.72,.22),R,6.8),tx('透射光偏红橙',2.31,-.59,29,R))]
def show(s,i):
 title=TITLE if i==0 else HEADS[i]
 s.add(rim_stars(seed=200+EP),neb(),watermark(),tx('非等比 · 几何示意',4.59,3.53,19,M),tx(title,0,2.92,47,W),line((-6.15,2.43),(6.15,2.43),B,2))
 h=Shot(s,shots()['main']); groups=shapes(i)
 for j,(name,o) in enumerate(zip(('open','sample','explain'),groups)):
  if EP==12 and i==1 and j==2:h.play(name,m.FadeOut(groups[1]),m.FadeIn(o))
  elif EP==13 and i==0 and j==2:h.play(name,m.FadeOut(groups[0]),m.FadeOut(groups[1]),m.FadeIn(o))
  else:h.play(name,m.FadeIn(o))
 h.finish()
 check_caption(shots()['main'],6900,SUBS[i][1])

EP=13
TITLE="为什么月食不会每个月都发生？"
HEADS=["俯视看齐，侧视可能错开","两张倾斜平面有交会","三次满月，三条不同路线","必须同时满足两个条件"]
SUBS=[["满月时月球大致在背离太阳的一边，但这还不是月食。","把三个天体放到同一张俯视图里，看起来确实排得很整齐。","问题是，俯视抹掉了上和下，两个方向还要再检查。","从侧面看，月球完全可能从影子的边缘之外经过。"],["月球轨道相对地球绕太阳的平面，倾斜大约五度。","这两个平面相交，月球每绕一圈，会有两次穿过基准面。","轨道穿过基准面的位置叫交点。","图里的倾斜特意放大了，实际倾角比看起来的小。"],["地球背着太阳的一侧有影子，最暗的部分叫本影。","这次月球从本影上方经过，整个圆面依然在影子外面。","另一次从下面过去，也不会进入本影。","靠近交点时，本影才可能盖住一部分或整个月面。"],["第一，是满月，月球要来到地球的背日一侧。","第二，满月要够靠近交点，才会撞上地球的影子。","月球没必要穿过影子的正中心，也可能发生偏食。","每个月能等到满月，但两件事不是每个月都会碰在一起。"]]

