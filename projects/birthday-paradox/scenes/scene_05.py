import manimgx as m
from components.quality import check_text,check_caption
from art import header,shot,data,label,group,plate,different,line,card,A,G,M,W,L,p

class Threshold(m.Scene):
    def construct(self):
        header(self,'至少两人同一天生日，概率有多大？','生日问题  /  概率')
        n,d=data()['people'],data()['days']
        left,width=-4.31,8.04
        mid=left+width/2
        for frac in (0,.5,1):
            x=left+width*frac
            self.add(label(f'{frac:.0%}',x,1.96,25,W if frac==.5 else M))
        self.add(line((mid,1.62),(mid,-.63),W,2.6))
        for key,i,y,c in [('before',n-1,1.14,A),('after',n,.04,G)]:
            s=shot(self,key)
            prob=1-different(i,d)
            row=group(label(f'{i} 人',-5.31,y,30),plate(mid,y,width,.46,L))
            result=label(f'{prob:.2%}',4.98,y,35,c,2.12)
            segment=plate(left+width*prob/2,y,width*prob,.46,c)
            self.add(row)
            s.play('bar',m.GrowFromEdge(segment,m.LEFT))
            self.add(line((mid,y-.24),(mid,y+.24),W,2.6))
            s.play('number',m.FadeIn(result))
            check_text(s.track,3500,group(row,result),'人数和百分比')
            s.finish()
        s=shot(self,'return_pair')
        pair=group(card('07/16',-3.65,-1.34,.88,G),card('07/16',-2.34,-1.34,.88,G),
                   label('有一对同生日就够了',1.77,-1.36,32,W,6.6))
        s.play('again',m.FadeIn(pair,shift=.12*m.UP))
        check_text(s.track,3100,pair,'回到生日卡')
        check_caption(s.track,3100,'253 对里，任意一对都算，机会略高于一半。')
        s.finish()
