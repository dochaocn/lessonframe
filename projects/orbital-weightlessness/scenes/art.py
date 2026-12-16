"""EP04 的舱体、人物与轨道。坐标原点在画面中心，y 轴向上。"""
import math
import json
import os
import random
import manimgx as m
import numpy as np
from components.classroom import THEME as T, watermark

W, A, G, V, M = T.ink, T.primary, T.accent, "#B6A4FF", T.muted
NAVY, STEEL, PALE, BLUE = "#101F38", "#466184", "#C1D4ED", "#64AAFF"
group = m.VGroup

def params():
    return json.loads(os.environ["VIDEO_PARAMETERS"])

def p(x,y):
    return np.array([x,y,0.],float)

def txt(s,x,y,size=30,c=W,bold=False):
    return m.Text(s,font=T.font,font_size=size,color=c,weight=m.BOLD if bold else m.NORMAL).move_to(p(x,y))

def line(a,b,c=STEEL,w=2):
    return m.Line(p(*a),p(*b),color=c,stroke_width=w)

def dash(a,b,c=STEEL):
    return m.DashedLine(p(*a),p(*b),color=c,stroke_width=2.4,dash_length=.10)

def arrow(a,b,c):
    return m.Arrow(p(*a),p(*b),color=c,stroke_width=5,buff=0)

def dot(x,y,c,r):
    return m.Circle(radius=r,fill_color=c,fill_opacity=1,stroke_width=0).shift(p(x,y))

def ring(x,y,r,c,w=2,opacity=1):
    return m.Circle(radius=r,color=c,stroke_width=w,stroke_opacity=opacity).shift(p(x,y))

def plate(x,y,w,h,c,r=.04,angle=0):
    kw=dict(width=w,height=h,fill_color=c,stroke_width=0,fill_opacity=1)
    ob=m.RoundedRectangle(corner_radius=min(r,w/2,h/2),**kw) if r else m.Rectangle(**kw)
    return ob.rotate(angle).move_to(p(x,y))

def stars(cover=False):
    rng=random.Random(408)
    field=group()
    for i in range(185 if cover else 70):
        x,y=rng.uniform(-7,7),rng.uniform(-3.94,3.94) if cover else rng.uniform(-2,2.32)
        if cover and x<.9 and abs(y)<2.6:
            continue
        if not cover and abs(x)<5.6: continue
        field.add(dot(x,y,rng.choice(["#516A9F","#274163","#384375"]),rng.uniform(.006,.018)))
    return field

def header(scene,head,mode):
    scene.add(stars(),watermark(),txt(mode,4.99,3.46,21,V),
              txt(head,0,2.85,42,W,True),line((-6.16,2.42),(6.16,2.42),"#304661",1.5),
              line((-6.16,2.42),(-5.29,2.42),V,4))

def ball(x,y,r=.285):
    return group(dot(x,y,"#BE571D",r),dot(x-.024*r,y+.065*r,"#F99328",r*.91),
                 dot(x-.12*r,y+.19*r,G,.76*r),dot(x-.32*r,y+.42*r,"#FFFBDA",.275*r),
                 ring(x,y,r,"#FFE294",2))

def bracket(x,lo,hi,c=G):
    return group(line((x,lo),(x,hi),c,3),*[line((x-.115,y),(x+.115,y),c,3) for y in (lo,hi)])

# 与 EP03 相同的地球轮廓。
def earth(x,y,r):
    disk=m.Circle(radius=1,color="#76AFFF",stroke_width=3.1,fill_color="#18508C",fill_opacity=1)
    lands=[]
    for pts in [
        [(-.83,.42),(-.62,.65),(-.36,.76),(-.17,.67),(-.20,.53),(-.38,.41),(-.31,.28),(-.43,.18),(-.54,.26),(-.73,.28),(-.83,.32)],
        [(-.44,.11),(-.23,.12),(-.03,-.05),(-.15,-.21),(-.24,-.48),(-.38,-.64),(-.44,-.49),(-.39,-.25),(-.51,-.06)],
        [(.05,.43),(.20,.66),(.60,.65),(.84,.42),(.77,.30),(.53,.24),(.48,.12),(.31,.25),(.17,.14),(.07,.29)],
        [(.03,.08),(.25,.18),(.43,.01),(.29,-.13),(.22,-.37),(.07,-.32),(-.04,-.11)],
        [(.53,-.31),(.71,-.29),(.82,-.39),(.71,-.57),(.51,-.57),(.45,-.43)]
    ]:
        lands.append(m.Polygon(*[p(*pt) for pt in pts],color="#67C5AC",fill_color="#67C5AC",fill_opacity=.8,stroke_width=1.15))
    glow=ring(0,0,1.055,"#468BD5",4,.29)
    g=m.VGroup(glow,disk,*lands)
    return g.scale(r).shift(p(x,y))

def astronaut(standing=False):
    """返回身体、可绕肩转动的右臂和关节。靴子与地板是否接触可独立检查。"""
    ice,slate="#EAF6FF","#728DAF"
    body=group(plate(-.38,.08,.56,1.04,slate,.13),plate(-.46,.15,.32,.79,PALE,.09),
               plate(-.54,.19,.1,.63,V),plate(-.53,-.06,.26,.87,PALE,.12,-.32),
               dot(-.66,-.48,ice,.146))
    for d in [-1,1]:
        tilt=0 if standing else -d*.38
        x=d*(.21 if standing else .355)
        body.add(plate(d*.21,-.54,.355,.58,PALE,.12,-tilt),
                 plate(x,-.83,.35,.53,ice,.11,tilt),plate(x,-.83,.35,.10,slate,.02,tilt),
                 plate(x+.048,-1.06,.46,.235,PALE,.09,tilt),
                 plate(x+.048,-1.142,.47,.09,slate,.03,tilt))
    body.add(plate(0,.02,.91,1.03,PALE,.21),plate(.045,.075,.84,.86,ice,.19),
             plate(0,-.323,.9,.134,slate),plate(.058,-.32,.236,.156,NAVY),plate(.05,-.314,.146,.08,G),
             plate(.075,.063,.5,.345,slate,.064),plate(.074,.077,.434,.234,NAVY),
             plate(.07,.13,.326,.04,A),dot(-.036,.02,G,.031),dot(.07,.02,V,.031),
             plate(0,.46,.81,.203,slate,.08),plate(.015,.51,.83,.125,V),
             dot(0,1.015,PALE,.61),dot(.015,1.07,ice,.564),plate(-.535,1.0,.21,.414,slate,.092),
             plate(-.55,1.04,.135,.296,V,.062),plate(.11,1.01,.999,.81,"#7696C4",.393),
             plate(.121,1.027,.944,.728,"#0A1831",.358),plate(.128,1.055,.861,.592,"#142E59",.29),
             plate(.123,.976,.84,.462,"#102345",.222),plate(-.08,1.22,.247,.069,"#95CBFF",.034,.36),
             dot(.104,1.266,W,.036),plate(.22,.808,.339,.034,A,.017,.09))
    arm=group(dot(.36,.28,slate,.2),plate(.66,.28,.68,.336,PALE,.14),
              plate(.71,.317,.59,.231,ice,.11),plate(.635,.28,.102,.332,V),
              plate(.968,.28,.128,.302,slate),plate(1.22,.28,.42,.29,ice,.107),
              plate(1.4,.28,.104,.294,slate),plate(1.601,.28,.355,.23,PALE,.111),
              plate(1.613,.315,.34,.16,ice,.072),plate(1.507,.38,.149,.079,ice,.039,.3))
    if standing:
        arm.rotate(-1.34,about_point=p(.36,.28))
    return body,arm,p(.36,.28)

FLOOR=-1.61
def cabin():
    hull=group(plate(0,.14,10.8,3.98,"#486083",.64),
               plate(0,.14,10.68,3.86,"#233D60",.59),
               plate(0,.14,10.36,3.53,NAVY,.48),
               plate(0,1.965,5.4,.065,"#99C5E9"),
               plate(0,FLOOR-.05,9.44,.11,"#326A80"),
               line((-4.72,FLOOR),(4.72,FLOOR),A,4))
    for d in (-1,1):
        for y in [-.89,.14,1.17]:
            hull.add(plate(d*5.313,y,.086,.663,"#94ABCB"))
        for i in range(5):
            hull.add(plate(d*(3.18+i*.23),1.95,.123,.061,V,.02))
        for i in range(10):
            hull.add(plate(d*(.25+i*.46),FLOOR-.13,.135,.046,STEEL,.02))
    return hull

def window(x,y):
    g=group(dot(x,y,"#344F77",.875),ring(x,y,.793,"#6884A6",3),
            dot(x,y,T.background,.69),earth(x-.04,y-.07,.466))
    for i in range(8):
        a=i*math.pi/4
        g.add(dot(x+.79*math.sin(a),y+.79*math.cos(a),PALE,.028))
    return g

def inside(released=False):
    body,arm,pivot=astronaut()
    if released:
        arm.rotate(-.95,about_point=pivot)
    shift=p(-1.65,0)
    room=group(cabin(),window(-3.89,.22))
    for y in (-.8,.18,1.16):
        room.add(plate(4.22,y,1.15,.77,"#243956",.11),plate(4.22,y,1.07,.69,"#142945",.08),
                 plate(4.22,y+.105,.61,.079,STEEL),plate(4.05,y-.099,.275,.05,V),
                 dot(4.48,y-.099,A,.04))
    return room,body.shift(shift),arm.shift(shift),ball(0,.69),pivot+shift

def station(x,y):
    obj=group(plate(0,0,1.42,.075,PALE),plate(0,0,.304,.492,W,.09),plate(0,.012,.34,.111,V))
    for d in [-1,1]:
        for j in range(3):
            obj.add(plate(d*(.285+.166*j),0,.153,.386,BLUE,.011),
                    plate(d*(.285+.166*j),.018,.122,.31,"#325098",.009))
        obj.add(line((.232*d,0),(.686*d,0),PALE,1.1))
    return obj.shift(p(x,y))
