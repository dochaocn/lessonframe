if __package__:
    from .visuals import *
else:
    from visuals import *
TITLE="为什么月球绕着地球转，地球也在动？"
x,y=-2.88,.13
rh,rl=.69,2.27
a0=0
def cross(x,y,r=.104,c=Y):
    return m.VGroup(ln((x-r,y),(x+r,y),c,2.4),ln((x,y-r),(x,y+r),c,2.4),ring(x,y,r*1.8,c,1.4,.6))
def link(a,rh=rh,rl=rl):
    return ln(xy(x,y,rh,a+math.pi),xy(x,y,rl,a),V,2)
def move_arc(o,r,p0,p1):
    return move(o,path(lambda t:xy(x,y,r,p0+(p1-p0)*t)))
def initial(sc,withtrack=True,a=a0):
    if withtrack:sc.add(ring(x,y,rl,GRID,2),ring(x,y,rh,A,2,.72))
    ea=xy(x,y,rh,a+math.pi);la=xy(x,y,rl,a)
    e=globe(*ea,.86); l=sphere(*la,.47)
    ed=dots(*ea,.072,A);ld=dots(*la,.057,V)
    sc.add(e,l,ed,ld,cross(x,y))
    return e,l,ed,ld
def action(items,a,b,h=rh,k=rl):
    e,l,ed,ld=items
    return [move_arc(e,h,a+math.pi,b+math.pi),move_arc(ed,h,a+math.pi,b+math.pi),
        move_arc(l,k,a,b),move_arc(ld,k,a,b)]
def scene1(sc):
    space(sc,TITLE,"固定远星 · 球心位置示意")
    it=initial(sc,False); seg=link(0)
    run(sc,[lambda:show(txt("两颗球的球心",3.54,1.12,31,W,True))],
        [lambda:show(seg,txt("观察星空参照，不跟着地球走",3.54,.23,23,M))],
        [lambda:action(it,0,.92)+[m.Rotate(seg,angle=.92,about_point=p(x,y),rate_func=m.linear),m.FadeIn(ring(x,y,rh,A,3,.75)),m.FadeIn(txt("蓝色地球的球心也动了",3.54,-.57,25,A,True))]])
def scene2(sc):
    space(sc,"地球与月球互相拉","同一时刻 · 两力画成等长")
    e=globe(-3.94,.15,1.10); l=sphere(.25,.15,.51)
    sc.add(e,l,dash((-3.94,.15),(.25,.15),GRID,2))
    run(sc,[lambda:show(arrow((-3.3,.48),(-1.96,.48),A,6),txt("月球拉地球",3.42,.94,30,A,True))],
        [lambda:show(arrow((-.33,-.18),(-1.67,-.18),Y,6),txt("地球拉月球",3.42,.17,30,Y,True))],
        [lambda:show(txt("力等大；月球质量较小",3.42,-.71,27,W,True))])
def scene3(sc):
    space(sc,"一起绕共同质心转","轨道圆化 · 小圈故意放大")
    it=initial(sc); ray=link(0); sc.add(ray)
    run(sc,[lambda:show(txt("十字：共同质心",3.52,1.13,29,Y,True))],
        [lambda:action(it,0,2.07)+[m.Rotate(ray,angle=2.07,about_point=p(x,y),rate_func=m.linear)]],
        [lambda:show(txt("同一时间扫过同样角度",3.52,.30,28,W,True),txt("地球更重，球心走小圈",3.52,-.47,26,A))])
def scene4(sc):
    space(sc,"共同质心其实在地球里","以平均地月距离估算 · 地球局部放大")
    cx=-2.75; rr=1.75
    sc.add(globe(cx,.07,rr),dots(cx,.07,.092,A))
    xb=cx+rr*4670/6371
    run(sc,[lambda:show(arrow((cx,.40),(cx+rr,.40),A,4),txt("地球半径约 6,400 千米",3.21,.95,29,A,True))],
        [lambda:show(cross(xb,.07),arrow((cx,-.34),(xb,-.34),Y,4),txt("质心离地心约 4,700 千米",3.21,.18,28,Y,True))],
        [lambda:show(txt("在地球轮廓以内",3.21,-.76,32,W,True))])
def scene5(sc):
    space(sc,"假如两颗球一样重","假想对照 · 质量相同")
    k=1.70; e=globe(x-k,y,.59);l=sphere(x+k,y,.59)
    ed=dots(x-k,y);ld=dots(x+k,y,c=V)
    sc.add(ring(x,y,k,GRID,2.5),e,l,ed,ld,cross(x,y))
    ray=link(0,k,k);sc.add(ray)
    run(sc,[lambda:show(txt("质心正好在中点",3.42,1.02,30,Y,True))],
        [lambda:action((e,l,ed,ld),0,math.pi*.73,k,k)+[m.Rotate(ray,angle=math.pi*.73,about_point=p(x,y),rate_func=m.linear),m.FadeIn(txt("两边的圆一样大",3.42,.30,28,W))]],
        [lambda:show(txt("真实地月：大质量的一侧走小圈",3.42,-.74,24,A,True))])
def hero(sc,w,h):
    wide=w>h;q=min(w,h)
    x=-w*.11 if wide else -w*.075
    y=-h*.17 if wide else -h*.19
    a=.31 if wide else .42; rr=q*.255
    k=0.94 if wide else .88
    def E(t):
        return (x+rr*1.43*math.cos(t*tau),y+rr*.57*math.sin(t*tau))
    sc.add(path(E,"#536C9E",5),globe(x-q*.04,y-q*.035,rr*.84),
           path(lambda t:E(.51+.49*t),A,5))
    u,v=E(a*.27)
    sc.add(sphere(u,v,q*.11),cross(x+rr*.42,y+.05,q*.018))

