import manimgx as m
from components.lesson import Shot, shots
from visuals import ui, earth, dot, line, txt, vec, params, launch, FLOW, GRAV, ORANGE, MUTED

class SameAltitudeDifferentSpeeds(m.Scene):
    def construct(self):
        ui(self,3,"同一个起点，只改变横向速度")
        s=Shot(self,shots()["paths"])
        d=params(); x,y,R=-3.06,-.03,1.38
        r0=R*d["r0_over_R"]
        st=(x,y+r0)
        s.play("setup",m.FadeIn(m.VGroup(earth(x,y,R),dot(*st,FLOW,.082),vec((x+.13,y+r0),(x+.96,y+r0),FLOW))),
               m.FadeIn(txt("同向出发 · 轨迹按模型计算",3.30,1.63,27,MUTED)))
        for id,f,col,yy,caption in zip(["slow","mid","circle"],d["v_over_vc"],[ORANGE,GRAV,FLOW],[.90,.24,-.42],
                ["圆轨道速度的 70%：较早触地","圆轨道速度的 90%：仍会触地","圆轨道速度的 100%：绕行"]):
            path,end=launch(x,y,R,r0,f,col)
            trail=m.Succession(m.Create(path,rate_func=m.linear),m.FadeIn(dot(*end,col,.073))) if f<1 else m.Create(path,rate_func=m.linear)
            s.play(id,trail,m.FadeIn(txt(caption,3.19,yy,29,col)))
        s.play("sum",m.FadeIn(txt("一直落向地球，却一直绕过地面",3.18,-1.35,27,FLOW)))
        s.finish()
