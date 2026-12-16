import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,sky,ground,rainbow,dot,line,AQUA,MUTED,SUN

class GroundVersusHeight(m.Scene):
    def construct(self):
        ui(self,5,"换个高度，圆的下半部就可能出现")
        s=Shot(self,shots()["views"])
        L,R=-3.15,3.15; r=1.42; cy=-.08; h=.13
        left=m.VGroup(sky(L,-.06,5.83,3.67),ground(L,h,5.55,1.92),txt("地面视角",L,1.99,29))
        right=m.VGroup(sky(R,-.06,5.83,3.67),txt("高处视角",R,1.99,29))
        s.play("compare",m.FadeIn(left),m.FadeIn(right))
        s.play("ground",m.Create(rainbow(L,cy,r,h,gap=.049)),m.FadeIn(txt("下方被挡，或缺少可见水滴",L,-1.41,24,SUN)))
        s.play("air",m.Create(rainbow(R,cy,r,gap=.049)),m.FadeIn(m.VGroup(dot(R,cy,MUTED),
               *[dot(R+dx,cy+dy,AQUA,.048) for dx,dy in [(-1.49,-.64),(1.56,-.79),(.69,-1.40),(-.82,-1.41)]])))
        s.play("condition",m.FadeIn(txt("下方有受光水滴，才可能看全圆",R,-1.83,22,AQUA)))
        s.finish()
