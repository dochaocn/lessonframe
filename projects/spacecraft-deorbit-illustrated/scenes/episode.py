from components.reentry_capsule import capsule
if __package__:
    from .visuals import *
else:
    from visuals import *
TITLE="为什么绕地球飞行的飞船要减速才能回来？"
x,y=-2.88,.08
ra,R,ATM=1.95,1.15,1.35
def basics(sc,title,tag):
    space(sc,title,tag)
    sc.add(ring(x,y,ATM,"#3C79BE",12,.24),
           ring(x,y,ATM,"#75B8E5",1.5,.72),globe(x,y,R),ring(x,y,ra,GRID,2.7))
def ellipse(theta,rp):
    ecc=(ra-rp)/(ra+rp)
    r=ra*(1-ecc)/(1-ecc*math.cos(theta))
    return xy(x,y,r,theta)
def reach(rp):
    ecc=(ra-rp)/(ra+rp)
    return math.acos((1-ra*(1-ecc)/ATM)/ecc)
def craft(theta=0,r=ra):
    a,b=xy(x,y,r,theta)
    return capsule(a,b,.52,.23 if theta==0 else -.32)
def scene1(sc):
    basics(sc,TITLE,"轨道侧视 · 尺度夸张")
    a0=-.26; ship=craft(a0); sc.add(ship)
    run(sc,[lambda:show(txt("地球一直在拉它",3.54,1.04,30,A,True))],
        [lambda:[move(ship,path(lambda t:xy(x,y,ra,a0+2.12*t),A,4)),m.Create(path(lambda t:xy(x,y,ra,a0+2.12*t),A,4))]],
        [lambda:show(txt("轨道仍在大气上方",3.54,.25,31,W,True),txt("要回来，先让这条路线改变",3.54,-.52,24,M))])
def scene2(sc):
    basics(sc,"在原地瞬间改变的是速度","切向速度 · 示意箭头")
    sx,sy=xy(x,y,ra,0); ship=craft();sc.add(ship)
    old=arrow((sx,sy+.03),(sx,sy+1.64),A,6)
    new=arrow((sx,sy+.03),(sx,sy+.88),Y,6)
    push=arrow((sx+.48,sy+.12),(sx+.48,sy-.62),V,5)
    run(sc,[lambda:show(old,txt("原来的速度沿切线",3.56,.98,29,A,True))],
        [lambda:[m.FadeOut(old),m.FadeIn(new),m.FadeIn(push),m.FadeIn(txt("向后的推力",3.56,.24,29,V,True))]],
        [lambda:show(dots(sx,sy-.44,.092),txt("速度仍向前，只是更小",3.56,-.61,29,Y,True))])
def scene3(sc):
    basics(sc,"圆轨道的一侧向地球靠拢","同一切点 · 圆与椭圆叠加")
    hit=reach(1.23)
    rpath=path(lambda t:ellipse(t*hit,1.23),Y,4.4)
    rest=path(lambda t:ellipse(hit+t*(math.pi-hit),1.23),V,2)
    ship=craft();sc.add(ship)
    run(sc,[lambda:show(dots(*xy(x,y,ra,0),.095,Y),txt("点火处：新轨最远点",3.54,1.15,29,Y,True))],
        [lambda:[m.Create(rpath,rate_func=m.linear),move(ship,rpath),m.FadeIn(rest),m.FadeIn(txt("对面一侧的高度降低",3.54,.43,28,W))]],
        [lambda:show(dots(*ellipse(hit,1.23),.11,Y),txt("新路线先碰到大气",3.54,-.38,31,Y,True))])
def scene4(sc):
    basics(sc,"减得少和减得够，结果不同","点火处相同 · 只改变减速幅度")
    hi=path(lambda t:ellipse(t*tau,1.58),A,3.3); highend=ellipse(math.pi,1.58)
    hit=reach(1.23); lowend=ellipse(hit,1.23)
    lo=path(lambda t:ellipse(t*hit,1.23),Y,4.3)
    run(sc,[lambda:[m.Create(hi),m.FadeIn(dots(*highend,.08,A)),m.FadeIn(txt("只减一点：仍绕行",3.58,.94,29,A,True))]],
        [lambda:[m.Create(lo),m.FadeIn(dots(*lowend,.088,Y)),m.FadeIn(txt("减得够：进入大气",3.58,.22,29,Y,True))]],
        [lambda:show(txt("空气接着减速 · 需要防热",3.58,-.79,26,W))])
def scene5(sc):
    basics(sc,"发动机改路线，大气继续减速","保留点火与大气边界")
    hit=reach(1.23)
    sc.add(path(lambda t:ellipse(t*hit,1.23),Y,5),dots(*xy(x,y,ra,0),.085,A),craft())
    run(sc,[lambda:show(txt("① 先减小横向速度",3.57,1.15,30,A,True))],
        [lambda:show(txt("② 沿新路线进入大气",3.57,.27,30,Y,True),dots(*ellipse(hit,1.23),.09,Y))],
        [lambda:show(txt("不是直直往下掉",3.57,-.82,29,W,True))])
def hero(sc,w,h):
    q=min(w,h); wide=w>h
    cx=-w*.14 if wide else -.07; cy=-h*.20 if wide else -h*.21; r=q*(.22 if wide else .204)
    k=1.83
    def old(t):return (cx+k*r*math.cos(t*tau),cy+.61*k*r*math.sin(t*tau))
    def new(t):
        a=t*2.88; z=k*r*.66/(1-.34*math.cos(a))
        return (cx+z*math.cos(a),cy+.61*z*math.sin(a))
    sc.add(path(old,"#6079B4",5),globe(cx,cy,r),path(lambda t:old(.5+.5*t),A,5),path(new,Y,6))
    a,b=old(.065 if wide else .087); sc.add(capsule(a,b,q*(.15 if wide else .14),.31))

