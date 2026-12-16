import manimgx as m
from components.lesson import Shot,shots
from visuals import ui,txt,arrow,panel,rect,seg,params,AQUA,GOLD,MUTED,ORANGE

class JudgeTheTwoForces(m.Scene):
    def construct(self):
        ui(self,4,"浮力和重力，谁更大？")
        s=Shot(self,shots()["balance"])
        d=params(); W=d["weight_n"]; scale=.082
        xs=[-4.18,0,4.18]; rows=m.VGroup()
        for x in xs: rows.add(panel(x,.09,3.66,3.76),rect(x,.14,.80,.50,"#B6D5E3","#53758B"))
        s.play("panels",m.FadeIn(rows))
        for key,x,B,label,c in zip(["down","up","equal"],xs,d["buoyant_n"],["浮力小：向下加速","浮力大：向上加速","两力相等：可静止漂浮"],[ORANGE,AQUA,GOLD]):
            up=arrow((x-.21,.46),(x-.21,.46+B*scale),AQUA)
            down=arrow((x+.21,-.17),(x+.21,-.17-W*scale),GOLD)
            word=txt(label,x,-1.52,24,c)
            s.play(key,m.FadeIn(m.VGroup(up,down,word,txt(f"{B} N",x-.77,1.04,22,AQUA),txt(f"{W} N",x+.79,-.80,22,GOLD))))
        s.finish()
