import manimgx as m
from components.lesson import Shot,shots,hold_question
from visuals import ui,txt,panel,ship,water,params,AQUA,GOLD,MUTED

class ApplyToSeawater(m.Scene):
    def construct(self):
        ui(self,7,"想一想：淡水驶入海水，吃水怎么变？")
        t=shots(); s=Shot(self,t["ask"])
        xs=[-4.09,0,4.09]
        options=m.VGroup(*[m.VGroup(panel(x,.24,3.5,.73),txt(k,x,.24,29))
                    for k,x in zip(["吃水更深","不变","吃水更浅"],xs)])
        q=m.VGroup(txt("同一艘船，不加减货。海水密度比淡水大。",0,1.56,34),txt("哪种水里，露出水面的船体更多？",0,.90,28,MUTED))
        s.play("question",m.FadeIn(options),m.FadeIn(q))
        s.finish()
        hold_question(self,t["think"])
        s=Shot(self,t["answer"])
        answer=m.VGroup(panel(xs[-1],.24,3.5,.73,edge=AQUA,op=1),txt("吃水更浅",xs[-1],.24,29,AQUA))
        a=m.VGroup(water(-2.58,-.95,3.15,.67),ship(-2.58,-.76,.50),txt("淡水",-2.58,-1.86,21,MUTED))
        b=m.VGroup(water(2.58,-.95,3.15,.67),ship(2.58,-.61,.50),txt("海水",2.58,-1.86,21,AQUA))
        s.play("reveal",m.FadeIn(answer),m.FadeIn(a),m.FadeIn(b))
        s.play("summary",m.FadeIn(txt("排水重量相同，海水排水体积更小",0,-1.61,21,GOLD)))
        s.finish()
