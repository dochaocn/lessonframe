"""Original course artwork: 2.5D instrument bays, shadowed media and schematic overlays."""
import json, math
from pathlib import Path
import numpy as np
import manimgx as m
from components.classroom import text, watermark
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


def beam(a,b,c=A):
    return group(line(a,b,c,9).set_stroke(opacity=.18),line(a,b,c,3))


def photo(x,y=0,w=5.55):
    return plate(x,y,w,3.66)


def datum(x,y,v,c=A):
    return group(panel(x,y,2.28,.50,'#0D172A',c,.84,radius=.12,stroke=1.5),label(v,x,y,24,c))


def swatch(x,y,r):
    return group(ring(x,y,r,A,2,.34),disc(x,y,A,r*.54),disc(x-.02,y+.02,W,r*.24))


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


def v27(i):
    if i==1:
        base=group(photo(-3),photo(3),label('第一次观测',-3,1.54,28,V),label('约半年后',3,1.54,28,V))
        for tx in [-3,3]:
            for x,y,r in [(-1.74,.60,.09),(1.67,.22,.07),(-1.55,-.79,.09),(1.52,-.67,.12),(.34,.93,.055)]:
                base.add(swatch(tx+x,y,r))
        return base,[group(ring(-3.36,.05,.21,G,2),ring(3.39,.05,.21,G,2)),group(copper(-3.36,.05,.19),copper(3.39,.05,.19)),
          group(dash((2.64,.04),(3.39,.04),A,3),ring(2.64,.04,.19,A,2)),label('背景相同，是我们的观察位置换了',0,-1.95,27,W)]
    if i in (2,3):
        base=group(plate(0,.02,11.75,3.91),ellipse(-3.58,.01,3.23,1.88,L,0,3),
          copper(-3.58,.01,.43),shaded_earth(-3.58,.97,.24),shaded_earth(-3.58,-.95,.24),
          label('地球 A',-4.25,1.25,22,A),label('地球 B',-4.25,-1.21,22,V))
        if i==2:
            return base,[copper(.47,.01,.25),group(beam((-3.27,.96),(.22,.08)),beam((-3.27,-.95),(.22,-.07),V)),
              group(dash((.68,-.07),(4.29,-.87),A,2),dash((.68,.07),(4.29,.87),V,2)),
              group(swatch(4.41,.91,.12),swatch(4.41,-.92,.12),label('远背景',4.20,1.38,24,DIM))]
        return base,[group(copper(-.13,.01,.22),copper(4.20,.01,.22)),
          group(beam((-3.29,.96),(3.98,.05),G),beam((-3.29,-.95),(3.98,-.02),G),datum(4.28,.71,'远星：角度小',G)),
          group(beam((-3.29,.96),(-.33,.07)),beam((-3.29,-.95),(-.33,-.07)),datum(.27,1.35,'近星：角度大')),
          label('同一条基线，较大的视差对应较近的星',.41,-1.59,27,W)]
    base=group(plate(0,.02,11.75,3.91),copper(3.90,.09,.62),shaded_earth(-3.76,1.17,.30),shaded_earth(-3.76,-1.09,.30),copper(-3.76,.02,.29),
        dash((-3.42,.02),(3.26,.02),DIM,2))
    return base,[group(beam((-3.42,1.17),(3.34,.20)),beam((-3.42,-1.09),(3.34,-.10),V)),
      group(line((-4.21,.02),(-4.21,1.17),G,3),label('1 天文单位',-4.78,.61,23,G)),
      group(orbit(3.55,.02,1.23,1,math.pi-.16,math.pi,G,4),datum(.28,.55,'p：总偏移的一半',G)),
      label('地球的轨道，给出了尺度已知的基线',.44,-1.52,29,W)]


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
    y=-h*(.14 if wide else .08); x=w*(.17 if wide else .0)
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


EP=27
illustration=v27
