if __package__:
    from .visuals import *
else:
    from visuals import *
TITLE="为什么高轨道上的卫星绕一圈更久？"
x,y=-2.77,.17
r1,r2=1.02,2.04
a0=-.57
rad1=222.36*math.pi/180; rad2=78.62*math.pi/180
def earthscene(sc,title,tag):
    space(sc,title,tag)
    sc.add(globe(x,y,.87),ring(x,y,r1,"#427190",2.5),ring(x,y,r2,"#45658E",2.5))
def marker(r,c): return dots(*xy(x,y,r,a0),.092,c)
def arp(r,a,b,c,w=4):return path(lambda t:xy(x,y,r,a+(b-a)*t),c,w)
def pair(r,a,b,c):
    o=marker(r,c); return o,arp(r,a,b,c)
def fly(sc,a,b):
    i,j=marker(r1,A),marker(r2,Y)
    sc.add(i,j)
    return (i,j,arp(r1,a0,a0+a,A),arp(r2,a0,a0+b,Y))
def scene1(sc):
    earthscene(sc,TITLE,"北极上空 · 两条圆轨道")
    i,j,ip,jp=fly(sc,rad1*.28,rad2*.28)
    run(sc,[lambda:show(txt("青色：内轨     金色：外轨",3.45,1.16,29,W,True))],
        [lambda:show(dash((x,y),xy(x,y,2.14,a0),V,2),txt("同一个起跑方向",3.45,.53,24,M))],
        [lambda:[move(i,ip),move(j,jp),m.Create(ip),m.Create(jp),m.FadeIn(txt("两颗同时出发",3.45,-.3,33,A,True))]])
def scene2(sc):
    earthscene(sc,"拨同一只钟：一小时","按同一段实时时间压缩")
    i,j,ip,jp=fly(sc,rad1,rad2)
    sc.add(dash((x,y),xy(x,y,2.16,a0),V,1.8))
    run(sc,[lambda:[move(i,ip),move(j,jp),m.Create(ip),m.Create(jp)]],
        [lambda:show(txt("内轨扫过半圈以上",3.55,.97,34,A,True),txt("外轨不足四分之一圈",3.55,.32,30,Y,True))],
        [lambda:show(txt("约 222°              约 79°",3.55,-.49,35,W,True))])
def length(sc,i,j,c,labelx,text):
    return [ln((i,j),(labelx,j),c,8),txt(text,(i+labelx)/2,j+.32,25,c)]
def scene3(sc):
    earthscene(sc,"把两条圆轨道各自展开","相同比例比较路径长度")
    sc.add(dash((x,y),xy(x,y,2.19,0),V,2),txt("从地心量半径",x,-2.04,23,V))
    run(sc,[lambda:show(*length(sc,.10,.66,A,2.84,"内轨一圈"))],
        [lambda:show(*length(sc,.10,-.52,Y,5.58,"外轨一圈"))],
        [lambda:show(txt("半径 7,000 千米 → 14,000 千米",2.84,-1.27,24,W),txt("半径 ×2 → 一圈的路 ×2",2.84,-1.84,26,Y,True))])
def scene4(sc):
    earthscene(sc,"同样一秒，外轨走得更短","同一标尺 · 距离按速度比例")
    sc.add(dots(*xy(x,y,r1,.30),.084,A),dots(*xy(x,y,r2,.30),.100,Y))
    run(sc,[lambda:show(*length(sc,.42,1.0,A,5.23,"内轨约 7.5 千米"))],
        [lambda:show(*length(sc,.42,-.07,Y,.42+(5.23-.42)*5.336/7.546,"外轨约 5.3 千米"))],
        [lambda:show(arrow(xy(x,y,r2,.30),xy(x,y,r2-.48,.30),Y,4),arrow(xy(x,y,r1,.30),xy(x,y,r1-.47,.30),A,5),txt("越远，引力越弱",3.02,-.95,28,W,True),txt("圆轨速度也越低",3.02,-1.58,28,V))])
def scene5(sc):
    earthscene(sc,"外圈为什么绕得更久？","只比较同一天体周围的圆轨道")
    i,j,ip,jp=fly(sc,rad1*.70,rad2*.70)
    run(sc,[lambda:[move(i,ip),move(j,jp),m.Create(ip),m.Create(jp)]],
        [lambda:show(txt("内轨一圈   约 1.6 小时",3.57,1.03,32,A,True),txt("外轨一圈   约 4.6 小时",3.57,.20,32,Y,True))],
        [lambda:show(txt("绕得远，又飞得慢",3.57,-.92,36,W,True))])
def hero(sc,w,h):
    q=min(w,h); iswide=w>h
    x=-w*.12 if iswide else .0
    y=-h*.19 if iswide else -h*.20
    r=q*(.17 if iswide else .176)
    def e(t,k):return (x+k*r*math.cos(t*tau),y+k*.41*r*math.sin(t*tau))
    sc.add(path(lambda t:e(t,1.65),"#3D8FAF",4),path(lambda t:e(t,2.17),"#6A65A2",4),globe(x,y,r))
    for k,c,t in [(1.65,A,.715),(2.17,Y,.53)]:
        sc.add(path(lambda u:e(.5+.5*u,k),c,5))
        a,b=e(t,k);sc.add(vehicle(a,b,q*.065,.12),dots(a,b,q*.013,c))

