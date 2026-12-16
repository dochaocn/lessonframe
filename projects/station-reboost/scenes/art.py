"""EP05 的轨道、空间站和高度图。坐标以画面中心为原点。"""
import json
import math
import os
import random
import manimgx as m
import numpy as np
from components.classroom import THEME as theme, watermark
from components.lesson import Shot, shots

W, A, G, V, M = theme.ink, theme.primary, theme.accent, "#B6A4FF", theme.muted
L, B, SKIN, INK = "#597097", "#88C3FF", "#DBE8FE", theme.background
group = m.VGroup

def params():
    return json.loads(os.environ["VIDEO_PARAMETERS"])

def shot(scene, key):
    return Shot(scene, shots()[key])

def p(x,y):
    return np.array([x,y,0.])

def label(s,x,y,size=28,color=W,bold=False):
    return m.Text(s,font=theme.font,font_size=size,color=color,
                  weight=m.BOLD if bold else m.NORMAL).move_to(p(x,y))

def line(a,b,c=L,w=2):
    return m.Line(p(*a),p(*b),stroke_width=w,color=c)

def dash(a,b,c=M,w=2.5):
    return m.DashedLine(p(*a),p(*b),dash_length=.11,stroke_width=w,color=c)

def arrow(a,b,c):
    return m.Arrow(p(*a),p(*b),color=c,buff=0,stroke_width=5)

def ring(x,y,r,c,w=3,op=1):
    return m.Circle(radius=r,color=c,stroke_width=w,stroke_opacity=op).shift(p(x,y))

def dot(x,y,r,c):
    return m.Circle(radius=r,fill_color=c,fill_opacity=1,stroke_width=0).shift(p(x,y))

def plate(x,y,w,h,c,r=0):
    kw=dict(width=w,height=h,fill_color=c,fill_opacity=1,stroke_width=0)
    obj=m.RoundedRectangle(corner_radius=r,**kw) if r else m.Rectangle(**kw)
    return obj.move_to(p(x,y))

def poly(vertices,c):
    return m.Polygon(*[p(x,y) for x,y in vertices],fill_color=c,fill_opacity=1,stroke_width=0)

def curve(fn,c=A,w=4,n=180):
    obj=m.VMobject(color=c,stroke_width=w)
    obj.set_points_as_corners([p(*fn(t)) for t in np.linspace(0,1,n+1)])
    return obj

def broken(fn,n=52,c=V):
    return group(*(line(fn(i/n),fn((i+.58)/n),c,2.6) for i in range(n)))

def beacon(x,y,c=A):
    return group(ring(x,y,.14,c,4,.45),dot(x,y,.092,c),dot(x,y,.04,W))

def stars(cover=False):
    g=group()
    rng=random.Random(505)
    for i in range(220):
        x,y=rng.uniform(-7,7),rng.uniform(-3.9,3.9)
        if cover and (x<1.45 and abs(y)<2.8): continue
        if not cover and (abs(x)<6.27 or abs(y)>2.29): continue
        g.add(dot(x,y,rng.uniform(.008,.022),rng.choice([L,"#364C71","#304465"])))
    return g

def header(scene,title,tag):
    mode=label(tag,0,3.51,21,V)
    mode.shift((6.15-mode.get_right()[0])*m.RIGHT)
    scene.add(stars(),watermark(),mode,label(title,0,2.87,43,W,True),
              line((-6.13,2.42),(6.13,2.42),"#2C405F",1.6),
              line((-6.13,2.42),(-5.2,2.42),V,5))

def earth(x,y,r):
    sea=group(ring(0,0,1.05,"#2463A4",9,.35),dot(0,0,1,"#132D59"),
              dot(-.07,.065,.90,"#194575"),dot(-.18,.16,.744,"#255C98"))
    for pts in [[(-.86,.35),(-.68,.62),(-.33,.81),(-.09,.69),(-.19,.51),(-.39,.40),(-.33,.21),(-.48,.09),(-.63,.27)],
                [(-.52,.04),(-.29,.12),(-.12,-.03),(-.01,-.14),(-.21,-.34),(-.38,-.72),(-.43,-.41),(-.57,-.24)],
                [(.1,.63),(.3,.74),(.55,.65),(.87,.34),(.62,.32),(.39,.13),(.31,.25),(.13,.22),(.02,.39)],
                [(.04,.08),(.25,.14),(.44,-.03),(.24,-.39),(.09,-.36),(-.02,-.11)],
                [(.49,-.43),(.73,-.32),(.78,-.53),(.54,-.59)]]:
        sea.add(poly(pts,"#56B7B2"))
    for cx,cy,w in [(-.28,.52,.62),(.36,.48,.32),(.55,-.18,.49),(-.45,-.22,.65),(-.08,-.65,.32)]:
        sea.add(plate(cx,cy,w,.044,"#C1E6FF",.021))
    sea.add(ring(0,0,1,B,2.8))
    return sea.scale(r,about_point=m.ORIGIN).shift(p(x,y))

def station(x,y,k=1,tilt=0):
    # 桁架、四对太阳翼和舱段分别绘制，保留翼板的细栅线。
    g=group(plate(0,0,4.9,.19,"#607597"),plate(0,.036,4.9,.056,SKIN))
    for d in (-1,1):
        for i in range(2):
            u=d*(1.22+.89*i)
            g.add(plate(u,0,.1,2.18,"#EDB965"))
            for sign in (-1,1):
                v=sign*.76
                g.add(plate(u,v,.76,1.17,"#F3BE78",.025),
                      plate(u,v,.707,1.11,"#344898",.015),
                      plate(u-.175,v,.32,1.08,"#4967BF"),
                      plate(u,v,.028,1.09,B))
                for j in range(-2,3):
                    g.add(plate(u,v+j*.186,.705,.017,"#97B8F2"))
        g.add(plate(d*.63,0,.24,.94,L,.045),plate(d*.615,.06,.2,.79,SKIN,.035),
              plate(d*.62,.06,.21,.09,V),plate(d*.53,0,.53,.26,W,.04))
    g.add(plate(0,0,.34,2.28,L,.08))
    for yy,h in [(-.81,.52),(0,.75),(.79,.51)]:
        g.add(plate(0,yy,.59,h,"#8DAACE",.098),plate(-.037,yy+.015,.48,h-.03,SKIN,.077),
              plate(-.143,yy+.019,.145,h-.065,W,.047),plate(0,yy-h*.24,.58,.066,V))
    g.add(plate(0,0,1.11,.37,SKIN,.06),dot(0,0,.28,W),dot(0,0,.205,L),
          dot(0,0,.162,"#163568"),dot(-.048,.05,.06,A),plate(0,-1.15,.42,.09,G,.02))
    return g.scale(k,about_point=m.ORIGIN).rotate(tilt,about_point=m.ORIGIN).shift(p(x,y))

def portrait():
    g=group(earth(-3.48,-.53,1.39))
    for r,c in [(1.63,"#365082"),(2.02,"#243958")]:
        g.add(ring(-3.48,-.53,r,c,2))
    return g

def axes(left,right,bottom=-1.34,top=1.48):
    return group(line((left,bottom),(left,top),M,2.6),line((left,bottom),(right,bottom),M,2.6),
                 poly([(right+.14,bottom),(right-.04,bottom+.067),(right-.04,bottom-.067)],M),
                 label("时间",right-.21,bottom-.35,24,M),
                 label("平均高度",left+.63,top+.36,25,M))

def delta():
    d=params()
    return f"{d['after_km']-d['before_km']:.1f} 公里"
