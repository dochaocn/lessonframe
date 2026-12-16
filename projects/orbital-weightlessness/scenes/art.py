"""EP04 的舱体、人物与轨道。坐标原点在画面中心，y 轴向上。"""
import json
import os
import manimgx as m
from components.astronomy import earth, small_station as station, stars
from components.cabin import FLOOR, astronaut, ball, cabin, inside, plate
from components.drawing import p, ring, disc as dot, bracket, arrow
from components.classroom import THEME as T, watermark

W, A, G, V, M = T.ink, T.primary, T.accent, "#B6A4FF", T.muted
STEEL = "#466184"
group = m.VGroup

def params():
    return json.loads(os.environ["VIDEO_PARAMETERS"])


def txt(s,x,y,size=30,c=W,bold=False):
    return m.Text(s,font=T.font,font_size=size,color=c,weight=m.BOLD if bold else m.NORMAL).move_to(p(x,y))

def line(a,b,c=STEEL,w=2):
    return m.Line(p(*a),p(*b),color=c,stroke_width=w)

def dash(a,b,c=STEEL):
    return m.DashedLine(p(*a),p(*b),color=c,stroke_width=2.4,dash_length=.10)


def header(scene,head,mode):
    scene.add(stars(),watermark(),txt(mode,4.99,3.46,21,V),
              txt(head,0,2.85,42,W,True),line((-6.16,2.42),(6.16,2.42),"#304661",1.5),
              line((-6.16,2.42),(-5.29,2.42),V,4))
