import manimgx as m
from components.quality import check_text
from art import header,shot,data,label,group,plate,fraction,different,replace,A,G,M,W,NAVY,L

class Complement(m.Scene):
    def construct(self):
        header(self,'从生日全不同，算到至少一对相同','23 人  /  概率')
        d,n=data()['days'],data()['people']
        q=different(n,d)
        def step(i,x):
            return group(label(f'第 {i} 人',x,1.84,24,M),fraction(d-i+1,d,x,.77))
        factors=[step(i,x) for i,x in [(1,-4.8),(2,-2.4),(3,0),(n,4.8)]]
        etc=label('···',2.4,.76,38)
        signs=group(*(label('×',x,.77,35,G) for x in (-3.6,-1.2,1.2,3.6)))
        product=group(label('全都不同',-1.78,-1.13,32),label(f'≈ {q:.2%}',1.15,-1.13,49,A))
        s=shot(self,'chain')
        s.play('start',m.LaggedStart(*(m.FadeIn(f) for f in factors[:3]),lag_ratio=.38))
        s.play('last',m.FadeIn(etc),m.FadeIn(factors[-1]))
        s.play('multiply',m.FadeIn(signs))
        s.play('product',m.FadeIn(product,shift=.1*m.UP))
        check_text(s.track,8300,group(*factors,signs,product),'连乘和结果')
        s.finish()
        s=shot(self,'complement')
        width=10.8
        left=-width*(1-q)/2
        right=width*q/2
        base=group(plate(0,-.84,width,.47,L),plate(left,-.84,width*q,.47,A),
                   label(f'全不同  {q:.2%}',left,-1.57,28,A))
        rest=group(plate(right,-.84,width*(1-q),.47,G),
                   label(f'至少一对相同  {1-q:.2%}',right,-1.57,28,G,5.2))
        minus=group(label('至少一对同生日的概率',0,1.73,32,M),
                    label(f'100% − {q:.2%}',-1.85,.62,43,W),
                    label(f'= {1-q:.2%}',2.27,.62,46,G))
        s.play('whole',m.FadeOut(product),m.FadeIn(base))
        s.play('reveal',m.FadeIn(rest))
        s.play('minus',m.Succession(m.AnimationGroup(*(m.FadeOut(o) for o in [*factors,etc,signs])),
                                    m.FadeIn(minus)))
        check_text(s.track,7600,group(minus,base,rest),'互补概率')
        s.finish()
