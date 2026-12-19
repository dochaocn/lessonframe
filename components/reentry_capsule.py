"""外部再入舱：金属外壳、观察窗和底部防热盾，不含内部舱室。"""
import manimgx as m
from components.drawing import p, disc, line
from styles.art import material_fill

def _seam(a,b,color,width):
    return line(a,b,color,width)

def capsule(x,y,s=.55,tilt=.14):
    """在中心 x,y 绘制尺寸 s 的抽象载人返回舱，tilt 为逆时针弧度。"""
    silhouette=[(-.65,-.34),(.55,-.34),(.51,-.10),(.25,.43),(.08,.55),(-.18,.53),(-.53,.10)]
    hull=m.Polygon(*[p(a*s,b*s) for a,b in silhouette],stroke_width=1.8,color="#ACCBDB")
    material_fill(hull,"#819FB9",shades=["#E9F4F5","#95B2C4","#3A4C67"],direction=(-.65,1,0))
    shield=m.RoundedRectangle(width=1.23*s,height=.16*s,corner_radius=.066*s,color="#C39F72",stroke_width=1.1).move_to(p(-.05*s,-.34*s))
    material_fill(shield,"#614B46",shades=["#D6AB7B","#654E4E","#2C2734"],direction=(-.6,1,0))
    win=m.VGroup(disc(-.15*s,.245*s,"#304769",.10*s),disc(.095*s,.25*s,"#345277",.102*s),
                 disc(-.174*s,.27*s,"#B9EBF8",.039*s),disc(.07*s,.28*s,"#B9EBF8",.036*s))
    return m.VGroup(hull,shield,win,_seam((-.47*s,-.05*s),(.39*s,-.05*s),"#A7BDD7",1.1)).rotate(tilt).shift(p(x,y))
