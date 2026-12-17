"""蛋糕上的一对生日烛，两个画幅分别布局。"""
from math import pi, sin, cos, sqrt
import random
import manimgx as m
from components.cover import CourseCover
from components.drawing import disc, plate, p, line, poly

cream, rose, mint, gold = '#FFF5D4','#FF6379','#59E6CF','#FFBC4C'

def oval(x,y,w,h,c):
    return m.Ellipse(width=w,height=h,fill_color=c,fill_opacity=1,stroke_width=0).move_to(p(x,y))

def sparkle(x,y,r,c):
    return poly([(x+r*cos(i*pi/4)*(.22 if i%2 else .7),
                  y+r*sin(i*pi/4)*(.22 if i%2 else 1)) for i in range(8)],c,w=0)

def cake():
    g=m.VGroup(oval(0,-1.92,5.74,1.08,'#081020'),oval(0,-1.83,5.58,1.04,'#297692'),
        oval(0,-1.73,5.64,1.07,mint),oval(0,-1.70,5.34,.94,'#CCFFF6'))
    # 层层侧面与椭圆底边共用同一宽度。
    for y,c in [(-1.66,'#A3405A'),(-1.52,'#E1795F'),(-1.22,'#FFCB81'),
                (-1.05,'#BD4453'),(-.93,'#FF6986'),(-.74,cream),(-.58,'#FFB366'),(-.3,'#FFDA9D')]:
        g.add(oval(0,y,4.56,.87,c),plate(0,y/2,4.56,-y,c))
    g.add(oval(0,-.08,4.62,.95,'#F2907A'))
    for i in range(15):
        x=(i-7)*.302
        y=-.39*sqrt(1-(x/2.3)**2)
        d=[.24,.53,.33,.21,.36,.62,.28][i%7]
        g.add(plate(x,y-d/2+.105,.37,d+.39,cream,.18))
    g.add(oval(0,.055,4.66,1.04,cream),oval(0,.106,4.29,.82,'#FFFCEF'))
    for x,col,dark in [(-.61,rose,'#CE335D'),(.61,mint,'#18A1A9')]:
        g.add(oval(x,.08,.65,.142,'#FFCB97'),plate(x,.74,.31,1.35,dark,.06),
              plate(x-.025,.76,.26,1.34,col,.055))
        for i in range(4):
            y=.16+.308*i
            g.add(poly([(x-.15,y),(x+.15,y+.14),(x+.15,y+.25),(x-.15,y+.11)],cream,w=0))
        g.add(oval(x,1.414,.31,.067,cream),line((x,1.42),(x,1.63),'#713557',4))
        for radius,op in [(.76,.038),(.59,.06),(.43,.10)]:
            g.add(disc(x,1.89,gold,radius).set_opacity(op))
        g.add(oval(x,1.835,.49,.58,'#FF793F'),
              poly([(x-.235,1.9),(x-.08,2.16),(x+.066,2.45),(x+.21,1.97),(x+.23,1.88)],'#FF793F',w=0),
              oval(x,1.81,.358,.49,'#FFCE4D'),oval(x-.015,1.737,.19,.32,'#FFFBD8'))
    for x in (-1.72,1.72):
        g.add(oval(x,.047,.7,.18,'#FCB48B'),disc(x,.27,'#D83054',.304),
              disc(x-.02,.324,rose,.254),oval(x-.114,.419,.126,.081,'#FFEADD'))
        side=x/abs(x)
        g.add(line((x,.53),(x+.2*side,.94),mint,5),
              oval(x+.32*side,.91,.43,.18,mint).rotate(side*.42))
    for i in range(13):
        x=(i-6)*.34
        g.add(disc(x,-1.48-.432*sqrt(1-(x/2.28)**2),cream,.054))
    return g

class BirthdayCover(CourseCover):
    def draw_cover(self,project,w,h):
        wide=w>h
        x,y=(w*.125,-h*.15) if wide else (0,-h*.145)
        k=min(w,h)*(.125 if wide else .15)
        for i,c in enumerate(['#101C35','#142444','#1A2D50']):
            self.add(disc(x,y,c,(3.88-i*.56)*k))
        rng=random.Random(23)
        for i in range(64):
            a=rng.uniform(0,2*pi)
            r=rng.uniform(2.95,5.35)
            u,v=x+r*k*cos(a),y+r*k*sin(a)
            if abs(u)>.475*w or v<-.45*h or v>(.06 if wide else .16)*h:
                continue
            if i%4==0:
                self.add(sparkle(u,v,.15*k,cream))
            else:
                self.add(plate(u,v,.065*k,.18*k,[mint,rose,gold][i%3],.018*k,angle=a+.65))
        for a,b,r in [(-2.2,1.49,.25),(1.56,1.86,.17),(2.74,-.18,.18),(-2.81,-.63,.14)]:
            self.add(sparkle(x+a*k,y+b*k,r*k,gold))
        self.add(cake().scale(k,about_point=p(0,0)).shift(p(x,y)))
        self.add_title(project['title'],w,h,split_after='里')
