"""Original course artwork: 2.5D instrument bays, shadowed media and schematic overlays."""
import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text, watermark
from components.solar_art import photosphere
from components.astronomy import rim_stars
from components.orbital_art import relief_earth
from components.black_hole import orbit
from components.drawing import p, line, dash, disc, ring, panel, arrow, poly, polyline
from components.lesson import Shot, shots
from styles.art import material_fill

W='#FFF1DD'; DIM='#A9B7D6'; A='#7EECE3'; V='#B9A6F7'; G='#FFC46A'; L='#52678E'; I='#0D172A'
group=m.Group
def label(s,x,y,z=30,c=W):
    return text(s,size=z,color=c).move_to(p(x,y))


def ellipse(x,y,w,h,c,op=1,stroke=0):
    return m.Ellipse(width=w,height=h,fill_color=c,fill_opacity=op,stroke_color=c,stroke_width=stroke).move_to(p(x,y))


def plate(x,y,w,h):
    return group(panel(x+.07,y-.13,w,h,'#030710','#0A101B',.94,radius=.22,stroke=2),
      panel(x,y,w,h,'#172740','#415975',.45,radius=.22,stroke=1.8),
      line((x-w/2+.28,y+h/2-.04),(x+w/2-.30,y+h/2-.04),'#6484A6',1.2))


def shaded_earth(x,y,r):
    earth = relief_earth(420)
    earth.width = 2.24*r
    return earth.move_to(p(x,y))


def copper(x,y,r):
    return body(x,y,r,'#F8AC45','#FFE9AE','#65242D',1)


def body(x,y,r,c='#547DA5',light='#C9F3EB',shade='#132247',seed=3):
    g=group(ellipse(x+.22*r,y-.86*r,2.08*r,.44*r,'#020510',.55))
    b=disc(x,y,c,r)
    material_fill(b,c,shades=[light,c,shade],direction=(-.8,.55,0))
    g.add(b, ring(x,y,r,light,1.7,.26))
    rng=np.random.default_rng(seed)
    for _ in range(36):
        dx,dy=rng.uniform(-.87,.87,2)
        if dx*dx+dy*dy < .82:
            co=light if dx<.1 else shade
            z=ellipse(x+r*dx,y+r*dy,r*rng.uniform(.033,.13),r*rng.uniform(.017,.06),co,.21)
            g.add(z)
    return g


def spiral_galaxy(x,y,r,*,inclination=.62,rotation=-.25,color='#86BFFF',seed=11):
    """An illustrative two-arm galaxy, not a measured target. Radius r; inclination is projected axial ratio."""
    q=inclination; cs,sn=math.cos(rotation),math.sin(rotation)
    def xy(a,b): return x+a*cs-b*sn,y+a*sn+b*cs
    rng=np.random.default_rng(seed)
    g=group()
    for f in (1,.8,.59,.40):
        g.add(ellipse(x,y,2*r*f,2*q*r*f,color,.07).rotate(rotation))
    for arm in range(2):
        for i,t in enumerate(np.linspace(.24,5.0,39)):
            rr=r*(.1+.165*t); theta=t+arm*math.pi
            a,b=xy(rr*math.cos(theta),q*rr*math.sin(theta))
            g.add(ellipse(a,b,r*(.108-.009*t),r*(.075-.008*t), color,.55).rotate(theta+rotation))
            if i%3==0: g.add(disc(a+r*rng.uniform(-.06,.06),b+r*rng.uniform(-.06,.06),'#E4F8FF',r*.009))
    g.add(ellipse(x,y,r*.53,r*.32,'#FFD8AA',.47).rotate(rotation),ellipse(x,y,r*.36,r*.21,'#FFEAC9',.78).rotate(rotation),disc(x,y,'#FFF4DC',r*.075))
    return g


def scope(x,y,s=1):
    # Slanted optical bench; front blue lens and rear shutter are separate.
    u=group(ellipse(0,-.54,1.8,.31,'#020710',.72),
      poly([(-.16,.24),(-.43,-.46),(.34,-.46),(.07,.24)],'#283A58','#263A54',1),
      poly([(-.78,.15),(.56,-.06),(.68,.48),(-.62,.72)],'#384E72','#192D49',2),
      poly([(-.62,.72),(.68,.48),(.62,.63),(-.65,.86)],'#9BBBBF','#7396A7',1),
      ellipse(-.69,.43,.22,.58,'#192F55',1,2).rotate(-.25),
      ellipse(-.71,.44,.14,.42,'#6FDBE2',.81).rotate(-.25),
      line((-.26,.57),(.35,.45),'#9CB9D0',2.5),
      ring(.32,.33,.059,'#E4B769',2))
    return u.scale(s).shift(p(x,y))


def beam(a,b,c=A):
    return group(line(a,b,c,9).set_stroke(opacity=.18),line(a,b,c,3))


def trackers(points,c=A):
    return group(polyline(points,c,3),disc(*points[-1],W,.055))


def photo(x,y=0,w=5.55):
    return plate(x,y,w,3.66)


def datum(x,y,v,c=A):
    return group(panel(x,y,2.28,.50,'#0D172A',c,.84,radius=.12,stroke=1.5),label(v,x,y,24,c))


def black(x,y,r):
    g=group()
    for z in [1.41,1.5,1.58]:
        g.add(orbit(x,y,z*r,.31,0,math.pi,'#BB5838',2))
    g.add(disc(x,y,'#030611',r),ring(x,y,r,'#FFAF60',4,.9),ring(x,y,r*1.10,'#824F75',2,.64))
    for i,c in enumerate(['#AB5A4C','#EC8050','#FFC369','#F49B56']):
        g.add(orbit(x,y,(1.40+.065*i)*r,.31,math.pi,2*math.pi,c,2+i*.7))
    return g


def header(s,heading):
    s.add(rim_stars(),watermark(),label(heading,0,2.91,42),line((-6.1,2.37),(6.1,2.37),'#436182',1.8),line((-6.1,2.37),(-5.12,2.37),V,5),
          label('示意 · 非等比',5.36,3.51,19,V))


def lightcurve(x=2.97,y=-.03,repeat=False):
    a,b=x-2.12,x+2.1
    gg=group(arrow((a,y-1.08),(b+.14,y-1.08),DIM,2),arrow((a,y-1.08),(a,y+1.16),DIM,2),label('亮度',a+.37,y+1.22,22,DIM),
               label('时间',b-.10,y-1.36,22,DIM))
    if repeat:
        xx=np.linspace(a+.18,b,100); yy=y+.70-sum(.90*np.exp(-((xx-(a+k))/.178)**4) for k in (.78,2.08,3.38))
        return group(gg,polyline(list(zip(xx,yy)),G,3.6))
    return gg


def transit_probe(xstar):
    # Exact area overlap of two circular disks (uniform-intensity teaching model).
    d=abs(xstar+3.06); R=1.25; r=.29
    if d >= R+r: loss=0.
    elif d <= R-r: loss=(r/R)**2
    else:
        a=(d*d+r*r-R*R)/(2*d*r)
        b=(d*d+R*R-r*r)/(2*d*R)
        area=r*r*math.acos(max(-1,min(1,a)))+R*R*math.acos(max(-1,min(1,b)))
        area-=.5*math.sqrt(max(0,(-d+r+R)*(d+r-R)*(d-r+R)*(d+r+R)))
        loss=area/(math.pi*R*R)
    return .92+(xstar+5.02)*(3.76/3.69), .65-.70*loss/(r/R)**2

def transit_body(x,y,r=.29):
    return body(x,y,r,'#4A7193','#95D7CA','#0A172D',19)


def v28(i):
    if i==1:
        base=group(photo(-3),photo(3),photosphere(-3.16,.05,1.27),lightcurve(repeat=True))
        return base,[datum(-3.04,-1.45,'恒星圆面'),group(dash((1.64,.88),(2.96,.88),A,2),dash((2.96,.88),(4.27,.88),A,2)),
          transit_body(-3.37,.05,.31),label('接收器测的是恒星的总亮度',.23,-1.97,28,W)]
    if i==2:
        base=group(photo(-3),photo(3),copper(-3.06,.10,1.25),lightcurve(),label('恒星圆面',-3,-1.44,24,DIM))
        edges=(-4.85,-4.61,-3.05,-1.33)
        return base,[
            polyline([transit_probe(x) for x in np.linspace(lo,hi,28)],G,3.7)
            for lo,hi in zip((-5.02,)+edges[:-1],edges)]
    if i==3:
        base=group(plate(0,.08,11.75,3.98),ellipse(-1.98,-.11,6.30,1.86,L,0,2),copper(-1.98,.03,.98),scope(4.62,-.37,1),
               label('轨道倾斜示意',-4.22,1.50,23,DIM))
        return base,[transit_body(-4.92,-.08,.32),group(transit_body(-1.98,-.85,.32),beam((-.96,-.63),(3.96,-.12),A)),
          group(dash((-3.70,-1.03),(.85,-1.03),A,2),datum(2.10,1.07,'转完一圈再经过')),
          label('轨道方向不合适时，行星从视线上方或下方经过',.27,-1.53,26,W)]
    base=group(photo(-3),photo(3),label('候选 A：行星凌日',-3,1.37,25,A),label('候选 B：双星互相遮挡',3,1.37,25,V))
    return base,[group(copper(-3,.07,.88),transit_body(-3,.03,.24)),group(copper(2.81,.12,.75),copper(3.53,-.03,.38)),
      group(beam((-4.38,-1.27),(-1.55,-1.27)),beam((1.82,-1.27),(4.18,-1.27),V)),label('重复变暗是线索，还要交叉验证',0,-1.96,31,G)]


def arc_image(x,y,rr,start,stop,c=A):
    g=group()
    for dr,a in [(0,.9),(.033,.48),(-.034,.37),(.065,.22)]:
        z=polyline([(x+(rr+dr)*math.cos(t),y+(rr+dr)*math.sin(t)) for t in np.linspace(start,stop,34)],c,3.3)
        g.add(z.set_stroke(opacity=a))
    return g


def cluster(x,y,r):
    return group(spiral_galaxy(x,y,r,inclination=.72,color='#FFD5A4'),spiral_galaxy(x-r*.51,y-r*.18,r*.29,seed=7,color='#B9CDEF'),
       spiral_galaxy(x+r*.61,y+r*.23,r*.30,seed=9,color='#FFBAA7'))


def stage(s,i):
    project=json.loads((Path(__file__).resolve().parents[1]/'storyboard.json').read_text())
    header(s, json.loads((Path(__file__).resolve().parents[1]/'project.json').read_text())['title'] if i==1 else project['scenes'][i-1]['title'])
    base,evidence=illustration(i)
    s.add(base)
    if i==2:
        start=-5.02
        moving=transit_body(start,.10); trace=disc(*transit_probe(start),W,.055)
        s.add(moving,trace)
        for j,(end,path) in enumerate(zip((-4.85,-4.61,-3.05,-1.33),evidence),1):
            shot=Shot(s,shots()[f'evidence_{j}'])
            left=start; center=moving.get_center()[0]
            def animate_planet(ob,t,left=left,end=end,center=center):
                ob.shift(m.RIGHT*(center+(end-left)*t-ob.get_center()[0]))
            def animate_marker(ob,t,left=left,end=end):
                ob.move_to(p(*transit_probe(left+(end-left)*t)))
            shot.play('show',m.Create(path,rate_func=m.linear),
                m.UpdateFromAlphaFunc(moving,animate_planet,rate_func=m.linear),
                m.UpdateFromAlphaFunc(trace,animate_marker,rate_func=m.linear))
            shot.finish(); start=end
        return
    for j,g in enumerate(evidence,1):
        shot=Shot(s,shots()[f'evidence_{j}'])
        shot.play('show',m.FadeIn(g))
        shot.finish()

def cover(s,project,w,h):
    wide=w>h; u=min(w,h)
    s.add(rim_stars(True).shift(m.DOWN*h*.27))
    # Separate visual grouping/setbacks based on the reading direction of the two poster formats.
    y=-h*(.109 if wide else .08); x=w*(.17 if wide else .0)
    if EP==26:
        feature=group(spiral_galaxy(x-u*(.17 if wide else .11),y+.08*u,.23*u,rotation=-.28),
          shaded_earth(x+.15*u,y-.18*u,.135*u),beam((x-u*.08,y+.03*u),(x+.12*u,y-.133*u),A))
    elif EP==27:
        feature=group(ellipse(x-.04*u,y-.07*u,.66*u,.27*u,L,0,3),copper(x-.04*u,y-.07*u,.111*u),
          shaded_earth(x-.26*u,y-.16*u,.080*u),shaded_earth(x+.18*u,y+.02*u,.078*u),
          copper(x+.23*u,y+.21*u,.075*u),beam((x-.22*u,y-.135*u),(x+.18*u,y+.17*u)),
          beam((x+.18*u,y+.07*u),(x+.23*u,y+.17*u),V))
    elif EP==28:
        feature=group(photosphere(x-.06*u,y+.02*u,.234*u),transit_body(x-.005*u,y+.02*u,.067*u),
         polyline([(x-.32*u,y-.27*u),(x-.18*u,y-.27*u),(x-.09*u,y-.35*u),(x+.05*u,y-.35*u),(x+.13*u,y-.27*u),(x+.28*u,y-.27*u)],A,4))
    elif EP==29:
        feature=group(cluster(x,y,.225*u),arc_image(x,y,.242*u,.07,1.44),arc_image(x,y,.242*u,2.29,3.13),arc_image(x,y,.242*u,4.19,5.32))
    else:
        feature=group(black(x,y,.225*u),arrow((x+.224*u,y+.146*u),(x+.33*u,y+.248*u),A,3),
          line((x-.10*u,y+.08*u),(x-.06*u,y-.08*u),V,3))
    s.add(feature)
    s.add_title(project['title'],w,h,split_after={26:'看得越远，',27:'绕太阳转',28:'有些星星',29:'同一个星系',30:'连光也'}[EP])


EP=28
illustration=v28
