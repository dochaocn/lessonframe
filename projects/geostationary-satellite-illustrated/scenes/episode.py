if __package__:
    from .visuals import *
else:
    from visuals import *
TITLE="为什么有的卫星看起来停在空中？"
x,y=-2.65,.04
def scene1(sc):
    space(sc,TITLE,"地面仰视 · 位置示意")
    sc.add(globe(-1.8,-3.25,4),ring(0,.65,.29,A,1.5,.3),
           station(-.05,.68,.50,.09),txt("地面站",-.92,-1.67,22,A))
    base=p(-.92,-1.43)
    aim=m.VGroup(m.Polygon(p(-1.22,-1.42),p(-.62,-1.42),p(-.92,-1.16),color=V,fill_color=V,fill_opacity=.8),
                 path(lambda t:(-.92+.23*math.cos(t*tau),-1.15+.14*math.sin(t*tau)),W,4))
    sight=dash((-.92,-1.11),(-.05,.68),A,2)
    shadow=m.Rectangle(width=14.4,height=.88,stroke_width=0,fill_color=T.background,fill_opacity=.89).move_to(p(0,-3.59))
    sc.add(aim,shadow)
    run(sc,[lambda:show(dots(0,.65,.16,Y))],[lambda:show(sight)],[lambda:show(txt("总在同一个方向",3.50,.78,33,Y,True),txt("不是卫星没在动",3.50,.19,23,M))])
def polar(sc,title,tag,ro=2.1):
    space(sc,title,tag)
    sc.add(sphere(x,y,1.03,"earth"),ring(x,y,ro,GRID,2),ring(x,y,1.036,"#50A9E0",1,.7))
    return coast(x,y,.95)
def spin(obj,a): return m.Rotate(obj,angle=a,about_point=p(x,y),rate_func=m.linear)
def scene2(sc):
    world=polar(sc,"一起跟着地球转","北极上空 · 向东同转")
    a=-.46
    ground=dots(*xy(x,y,1.04,a),.095,A)
    ship=vehicle(*xy(x,y,2.1,a),.33)
    radial=ln((x,y),xy(x,y,2.1,a),A,1.6); radial.set_opacity(.62)
    sc.add(world,ground,ship,radial)
    panel(sc,"同一条地心射线","青：赤道地面站","金色亮边：轨道卫星")
    run(sc,[lambda:show(txt("同一经度",3.69,-.96,27,A))],
        [lambda:[spin(o,math.pi/2) for o in [world,ground,ship,radial]]],
        [lambda:show(txt("两者都向东转了四分之一圈",3.65,-1.46,22,Y))])
def scene3(sc):
    world=polar(sc,"一圈用时完全一样","北极上空 · 时间压缩")
    a=-.25; ground=dots(*xy(x,y,1.04,a),.088,A); ship=vehicle(*xy(x,y,2.1,a),.33)
    radial=ln((x,y),xy(x,y,2.1,a),A,1.6); radial.set_opacity(.54)
    sc.add(world,ground,ship,radial)
    run(sc,[lambda:show(txt("地球自转一圈",3.7,1.2,25,M),txt("约 23 小时 56 分",3.7,.63,35,Y,True))],
        [lambda:[spin(o,tau) for o in [world,ground,ship,radial]]+[m.FadeIn(txt("卫星也恰好绕一圈",3.7,-.03,29,A))]],
        [lambda:show(txt("赤道上空约 35,800 公里",3.7,-.83,29,W))])
def scene4(sc):
    world=polar(sc,"低一点、快一点，就不再对齐","北极上空 · 时间压缩",1.78)
    a=-.56; ground=dots(*xy(x,y,1.04,a),.090,A); ship=vehicle(*xy(x,y,1.78,a),.31)
    earthline=ln((x,y),xy(x,y,1.68,a),A,2)
    shipline=ln((x,y),xy(x,y,1.78,a-.015),Y,1.5)
    sc.add(world,ground,ship,earthline)
    panel(sc,"用同一只钟计时","低轨卫星先到","同一时刻 · 比较扫过的角度")
    run(sc,[lambda:show(shipline)],
        [lambda:[spin(o,math.pi*.42) for o in [world,ground,earthline]]+[spin(o,math.pi*.75) for o in [ship,shipline]]],
        [lambda:show(path(lambda t:xy(x,y,1.45,a+math.pi*(.42+.33*t)),Y,4),txt("天线不再对着原方向",3.71,-1.01,27,Y))])
def scene5(sc):
    space(sc,"不是卫星停住，是相对方向不变","赤道侧视 · 轨道倾角示意")
    cx,cy=-2.45,.10
    o=globe(cx,cy,1.14)
    def fl(t,a): return (cx+2.1*math.cos(t*tau)*math.cos(a)-.55*math.sin(t*tau)*math.sin(a),cy+2.1*math.cos(t*tau)*math.sin(a)+.55*math.sin(t*tau)*math.cos(a))
    sc.add(path(lambda t:fl(t,0),GRID,4),o,path(lambda t:fl(.5*t+.5,0),A,4))
    v=vehicle(*fl(.06,0),.41)
    sc.add(v)
    run(sc,[lambda:show(txt("赤道圆轨道 · 向东",3.73,1.13,30,A))],
        [lambda:show(path(lambda t:fl(t,.35),V,3),txt("有倾角：仍会南北摆动",3.73,.33,29,V))],
        [lambda:show(txt("同向、同周期、还要在赤道上空",3.72,-.53,23,Y,True),txt("地面看到的方向不变",3.72,-1.12,26,W))])
def hero(sc,w,h):
    horizontal=w>h
    x=-w*.14 if horizontal else 0; y=-h*.22 if horizontal else -h*.17
    r=min(w,h)*(.22 if horizontal else .24)
    def e(t):return (x+1.80*r*math.cos(t*tau),y+.58*r*math.sin(t*tau))
    sc.add(path(e,"#3E6B9D",5),globe(x,y,r),
           path(lambda t:e(.5+.5*t),"#79C8EA",5))
    sx,sy=e(.095 if horizontal else .078)
    sc.add(vehicle(sx,sy,r*(.40 if horizontal else .32),-.13),dots(x+.84*r,y+.16*r,.10*r,A))

