"""Original course artwork: 2.5D instrument bays, shadowed media and schematic overlays."""
import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text, watermark
from components.galaxy_art import spiral_galaxy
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


def v26(i):
    if i==1:
        base=group(plate(0,.0,11.75,3.97),shaded_earth(4.63,-.63,.83),scope(4.12,.37,.91),
                   body(-1.48,-.66,.50,'#8EA2B8','#F7F9DA','#354459',4),copper(-4.02,.86,.56))
        return base,[datum(4.27,-1.56,'同一观测时刻'),beam((-.91,-.55),(3.77,.64),A),
                     datum(-1.47,-1.49,'约 1.3 秒前',A),group(beam((-3.44,.88),(3.78,.69),G),datum(-4.04,1.65,'约 4 年前',G))]
    if i==2:
        base=group(plate(0,.2,11.75,3.73),scope(4.82,.09,.95),copper(-4.81,-.75,.34),copper(-1.78,.91,.34),
                   line((3.75,-1.15),(3.75,1.44),L,2),label('接收',3.75,1.64,25,A))
        return base,[beam((-1.43,.91),(3.75,.91)),datum(-3.37,1.51,'真空中的速度相同'),
                     group(beam((-4.43,-.75),(3.75,-.75),G),label('更长的路线',-1.25,-1.23,26,G)),
                     group(arrow((3.65,-.20),(-4.27,-.20),G,3),label('向过去倒推',-.43,.09,26,G))]
    if i==3:
        base=group(plate(0,.25,11.75,3.67),scope(4.6,.49,1.04),
           arrow((3.76,-1.02),(-4.95,-1.02),DIM,2),label('更早',-4.5,-1.37,24,DIM),label('现在',3.77,-1.37,24,DIM))
        return base,[line((3.77,-1.02),(3.77,1.60),A,2),
          group(beam((3.73,.83),(-.93,.83),A),datum(-1.01,1.34,'较晚出发')),
          group(beam((3.73,-.38),(-4.62,-.38),G),datum(-4.34,.11,'较早出发',G)),
          label('同一接收时刻：各束光的出发时间不同',-.32,-1.78,28,W)]
    base=group(plate(0,.08,11.75,3.97),scope(4.45,-.52,1.31),
           spiral_galaxy(-3.84,.38,1.46,inclination=.63),spiral_galaxy(-.23,.35,1.06,inclination=.40,color='#C6A3EB',seed=32))
    return base,[group(datum(-3.82,-.79,'更早的年代',G),datum(-.23,-.71,'较近的年代')),
           beam((-2.32,.44),(3.69,-.37),G),label('光行时不等于今天的距离直接除以光速',-.18,-1.31,27,V),
           label('我们看到的是光出发时的样子',-.22,-1.78,34,G)]


def transit_body(x,y,r=.29):
    return body(x,y,r,'#4A7193','#95D7CA','#0A172D',19)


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
    prior=None
    for j,g in enumerate(evidence,1):
        shot=Shot(s,shots()[f'evidence_{j}'])
        if EP==28 and i==2 and prior is not None:
            # The curve segments remain visible while the planet is replaced, never four planets at once.
            shot.play('show',m.FadeOut(prior[0]),m.FadeIn(g))
        else:
            shot.play('show',m.FadeIn(g))
        shot.finish()
        prior=g


def cover(s,project,w,h):
    wide=w>h; u=min(w,h)
    s.add(rim_stars(True).shift(m.DOWN*h*.27))
    # Separate visual grouping/setbacks based on the reading direction of the two poster formats.
    y=-h*(.115 if wide else .08); x=w*(.17 if wide else .0)
    if EP==26:
        feature=group(spiral_galaxy(x-u*(.17 if wide else .11),y+.08*u,.23*u,rotation=-.28),
          shaded_earth(x+.15*u,y-.18*u,.135*u),beam((x-u*.08,y+.03*u),(x+.12*u,y-.133*u),A))
    elif EP==27:
        feature=group(ellipse(x-.04*u,y-.07*u,.66*u,.27*u,L,0,3),copper(x-.04*u,y-.07*u,.111*u),
          shaded_earth(x-.26*u,y-.16*u,.080*u),shaded_earth(x+.18*u,y+.02*u,.078*u),
          copper(x+.23*u,y+.21*u,.075*u),beam((x-.22*u,y-.135*u),(x+.18*u,y+.17*u)),
          beam((x+.18*u,y+.07*u),(x+.23*u,y+.17*u),V))
    elif EP==28:
        feature=group(copper(x-.06*u,y+.02*u,.234*u),transit_body(x-.005*u,y+.02*u,.067*u),
         polyline([(x-.32*u,y-.27*u),(x-.18*u,y-.27*u),(x-.09*u,y-.35*u),(x+.05*u,y-.35*u),(x+.13*u,y-.27*u),(x+.28*u,y-.27*u)],A,4))
    elif EP==29:
        feature=group(cluster(x,y,.225*u),arc_image(x,y,.242*u,.07,1.44),arc_image(x,y,.242*u,2.29,3.13),arc_image(x,y,.242*u,4.19,5.32))
    else:
        feature=group(black(x,y,.225*u),arrow((x+.224*u,y+.146*u),(x+.33*u,y+.248*u),A,3),
          line((x-.10*u,y+.08*u),(x-.06*u,y-.08*u),V,3))
    s.add(feature)
    s.add_title(project['title'],w,h,split_after={26:'看得越远，',27:'绕太阳转',28:'有些星星',29:'同一个星系',30:'连光也'}[EP])


EP=26
illustration=v26
