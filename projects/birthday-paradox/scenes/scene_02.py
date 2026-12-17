from math import pi,cos,sin,comb
import manimgx as m
from components.quality import check_text
from art import header,shot,data,group,label,line,disc,ring,A,G,M,W,L,NAVY,replace

class Pairs(m.Scene):
    def construct(self):
        header(self,'23 个人，能配成多少对？','每个点代表一个人')
        n=data()['people']
        pts=[(-3.11+1.97*sin(2*pi*i/n),.12+1.97*cos(2*pi*i/n)) for i in range(n)]
        nodes=group(*(disc(*pt,A if i else G,.091) for i,pt in enumerate(pts)))
        self.add(nodes,ring(*pts[0],.145,G,2.5))
        def edge(i,j,color,w):
            x,y=pts[i]
            u,v=pts[j]
            length=((x-u)**2+(y-v)**2)**.5
            a=.095/length
            return line((x+(u-x)*a,y+(v-y)*a),(u+(x-u)*a,v+(y-v)*a),color,w)
        s=shot(self,'one')
        one=label('只和你比',2.87,1.58,32,M)
        count=label(f'{n-1} 对',2.87,.16,65,G)
        self.add(one)
        fan=[edge(0,i,G,2.3) for i in range(1,n)]
        s.play('fan',m.LaggedStart(*(m.Create(l) for l in fan),lag_ratio=.15))
        s.play('count',m.FadeIn(count,shift=.15*m.UP))
        check_text(s.track,4200,count,'只跟自己配对')
        s.finish()
        s=shot(self,'all')
        rest=[group(*(edge(i,j,'#378D99',1.45) for j in range(i+1,n))) for i in range(1,n-1)]
        assert sum(map(len,rest))+len(fan)==comb(n,2)
        all_pairs=label('任意两人都能比',2.87,1.58,32,A)
        equation=label(f'{n} × {n-1} ÷ 2',2.87,.52,42)
        total=label(f'{comb(n,2)} 对',2.87,-.89,62,G)
        s.play('rest',m.LaggedStart(*(m.FadeIn(g) for g in rest),lag_ratio=.22),
               replace(one,all_pairs),m.Succession(m.FadeOut(count,run_time=.32),m.Wait(2.78)))
        s.play('double',m.FadeIn(equation))
        s.play('pairs',m.FadeIn(total,shift=.1*m.UP))
        check_text(s.track,6950,group(all_pairs,equation,total),'配对算式')
        s.finish()
        s=shot(self,'overlap')
        tri=group(*(edge(i,j,G,6) for i,j in [(0,8),(8,15),(15,0)]),
                  *(disc(*pts[i],G,.135) for i in [0,8,15]))
        example=group(label('3 人同生日',2.87,1.48,33),label('3 对',2.87,.21,59,G))
        s.play('triangle',*(m.FadeOut(g) for g in [*rest,*fan]),m.FadeIn(tri),
               m.Succession(m.AnimationGroup(*(m.FadeOut(t) for t in [equation,total,all_pairs])),
                            m.FadeIn(example)))
        warning=label('同一组里，能撞上好几对',2.87,-1.16,26,M,6.15)
        s.play('warning',m.FadeIn(warning))
        check_text(s.track,4500,warning,'重复计数提示')
        s.finish()
