if __package__:
    from .visuals import *
else:
    from visuals import *
TITLE="为什么我们总能看到月球大致相同的一面？"
x,y=-2.70,.11; r=1.89; rmoon=.39
def loc(a):return xy(x,y,r,a)
def mark(a,n):
    u,v=loc(a); return xy(u,v,rmoon*.91,n)
def pair(sc,a=0,n=math.pi):
    sc.add(ring(x,y,r,GRID,2.1),globe(x,y,.78))
    m0=sphere(*loc(a),rmoon,"station"); z=dots(*mark(a,n),.085,Y)
    sc.add(m0)
    for n0,rr,sz in [(1.17,.55,.062),(-.94,.62,.053),(2.38,.59,.075)]:
        u,v=loc(a); cx,cy=xy(u,v,rr*rmoon,n+n0)
        crater=m.VGroup(disc(cx,cy,"#50637D",sz),ring(cx,cy,sz,"#ACB8CC",1.2,.85))
        if not hasattr(m0,"terrain_marks"): m0.terrain_marks=[]
        m0.terrain_marks.append((crater,n0,rr)); sc.add(crater)
    sc.add(z)
    return m0,z
def anim(m0,z,a,b,n1,n2):
    return [move(m0,path(lambda t:loc(a+(b-a)*t))),
            move(z,path(lambda t:mark(a+(b-a)*t,n1+(n2-n1)*t)))]+[
                move(obs,path(lambda t,n0=n0,rr=rr:xy(*loc(a+(b-a)*t),rr*rmoon,n1+(n2-n1)*t+n0))) for obs,n0,rr in getattr(m0,"terrain_marks",[])]
def lineof(a):
    return dash((x,y),loc(a),A,2)
def scene1(sc):
    space(sc,TITLE,"从月球轨道上方看 · 尺度不按比例")
    ray=lineof(0); sc.add(ray); m0,z=pair(sc)
    run(sc,[lambda:show(txt("金点：月面上的地标",3.48,1.03,28,Y,True))],
        [lambda:anim(m0,z,0,math.pi/2,math.pi,math.pi*1.5)+[m.Rotate(ray,angle=math.pi/2,about_point=p(x,y),rate_func=m.linear)]],
        [lambda:show(txt("它为什么还朝着地球？",3.48,-.39,31,W,True))])
def scene2(sc):
    space(sc,"试一次：不自转会怎样？","星空坐标 · 标记一直朝画面左侧")
    ray=lineof(0); sc.add(ray); m0,z=pair(sc)
    def beat(a,b):
        return anim(m0,z,a,b,math.pi,math.pi)+[m.Rotate(ray,angle=b-a,about_point=p(x,y),rate_func=m.linear)]
    run(sc,[lambda:show(txt("假想：金点方向保持不变",3.53,1.03,27,Y,True))],
        [lambda:beat(0,math.pi/2)+[m.FadeIn(txt("四分之一圈：不再正对",3.53,.32,25,W))]],
        [lambda:beat(math.pi/2,math.pi)+[m.FadeIn(txt("半圈：另一面朝地球",3.53,-.48,28,V,True))]])
def scene3(sc):
    space(sc,"真实月球：每走一段，也转同样角度","公转和自转同向 · 角度同步")
    ray=lineof(0); sc.add(ray); m0,z=pair(sc)
    def beat(a,b):
        return anim(m0,z,a,b,math.pi+a,math.pi+b)+[m.Rotate(ray,angle=b-a,about_point=p(x,y),rate_func=m.linear)]
    run(sc,[lambda:beat(0,math.pi/2)+[m.FadeIn(txt("公转 90° · 自转 90°",3.53,1.03,32,Y,True))]],
        [lambda:beat(math.pi/2,math.pi)+[m.FadeIn(txt("公转 180° · 自转 180°",3.53,.28,32,Y,True))]],
        [lambda:beat(math.pi,tau)+[m.FadeIn(txt("公转 360° · 自转 360°",3.53,-.55,32,Y,True))]])
def scene4(sc):
    space(sc,"一圈公转，一圈自转","都以远处恒星为参照")
    sc.add(globe(-3.8,.05,.98),sphere(-.77,.05,.75),dots(-1.34,.08,.085,Y),
           path(lambda t:(-3.53+2.28*math.cos(t*tau),-.09+.46*math.sin(t*tau)),A,3))
    run(sc,[lambda:show(txt("公转约 27.3 天",3.53,1.06,34,A,True))],
        [lambda:show(txt("自转也约 27.3 天",3.53,.26,34,Y,True))],
        [lambda:show(txt("长期潮汐作用锁定节奏",3.53,-.74,27,W,True))])
def scene5(sc):
    space(sc,"朝向地球，不等于永远被照亮","太阳光方向示意 · 天平动非比例")
    left,right=-4.56,-.76; y=.09
    s1,s2=sphere(left,y,.86),sphere(right,y,.86)
    sc.add(s1,s2,dots(left-.72,y,.083,Y),dots(right+.72,y,.083,Y))
    run(sc,[lambda:show(arrow((-6.02,1.37),(-5.17,1.37),Y,3),arrow((-2.33,1.37),(-1.48,1.37),Y,3),txt("阳光也会照亮月球背面",3.41,.96,27,Y,True))],
        [lambda:show(path(lambda t:xy(left,y,.90,.87+1.31*t),A,3),txt("轻微摇摆，让边缘多露一些",3.41,.16,26,A))],
        [lambda:show(txt("所以是“大致同一面”",3.41,-.71,30,W,True))])
def hero(sc,w,h):
    q=min(w,h); wide=w>h
    ax=-w*.17 if wide else -w*.075
    ay=-h*.18 if wide else -h*.25
    bx=w*.23 if wide else w*.22; by=-h*.15 if wide else -h*.08
    rr=q*(.18 if wide else .177)
    sc.add(path(lambda t:(ax+q*.36*math.cos(t*tau),ay+q*.22*math.sin(t*tau)),"#6675A8",3),
           globe(ax,ay,rr),sphere(bx,by,rr*.72))
    k=math.atan2(ay-by,ax-bx)
    sc.add(dots(*xy(bx,by,rr*.59,k),q*.023,Y))

