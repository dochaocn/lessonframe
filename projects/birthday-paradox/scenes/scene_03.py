from calendar import monthrange
import manimgx as m
from components.quality import check_text,check_caption
from components.lesson import shots,hold_question
from art import header,shot,data,group,label,plate,disc,line,p,replace,fraction,A,M,G,W,NAVY

class Calendar(m.Scene):
    def construct(self):
        header(self,'要让每个人的生日都不同……','平年  /  每格 1 天')
        dates=data()['occupied']
        days=data()['days']
        assert len(set(dates))==len(dates)==22
        def pos(month,day):
            return -5.29+(day-1)*.216,1.79-(month-1)*.304
        cells={}
        rows=[]
        for month in range(1,13):
            row=group(label(f'{month}月',-5.84,pos(month,1)[1],18,M,.54))
            for day in range(1,monthrange(2025,month)[1]+1):
                xy=pos(month,day)
                cells[f'{month:02d}/{day:02d}']=xy
                row.add(plate(*xy,.161,.197,'#3F5B7D',.026))
            rows.append(row)
        assert len(cells)==days
        def occupied(date):
            x,y=cells[date]
            return group(plate(x,y,.177,.21,G,.028),disc(x,y,NAVY,.032))
        x=3.91
        self.add(line((1.64,2.02),(1.64,-1.76),'#324C68',1.8),
                 *(label(str(day),pos(1,day)[0],2.17,16,M) for day in (1,5,10,15,20,25,31)))
        s=shot(self,'model')
        model=group(label('365 天',x,1.13,44,A),label('每天机会相同',x,.04,29),
                    label('生日相互独立',x,-.79,29))
        s.play('grid',m.LaggedStart(*(m.FadeIn(r) for r in rows),lag_ratio=.15))
        s.play('model',m.FadeIn(model))
        check_text(s.track,4100,group(*rows,model),'日历和假设')
        s.finish()
        def status(n):
            return label(f'已占 {n} 天',x,1.65,30,G)
        def choice(i):
            return group(label(f'第 {i} 人避开的概率',x,.77,25,M,4.2),
                         fraction(days-i+1,days,x,-.57,1.4))
        s=shot(self,'second')
        first=status(1)
        second=choice(2)
        s.play('first',m.FadeIn(occupied(dates[0])),replace(model,first))
        s.play('available',m.FadeIn(second))
        check_text(s.track,5200,second,'第二人')
        s.finish()
        s=shot(self,'third')
        two=status(2)
        third=choice(3)
        s.play('second',m.FadeIn(occupied(dates[1])),replace(first,two),m.FadeOut(second))
        s.play('available',m.FadeIn(third))
        check_text(s.track,4100,third,'第三人')
        s.finish()
        s=shot(self,'question')
        prompt=group(status(22),label('第 23 人',x,.48,36),label('还剩几天可选？',x,-.52,31,A,4.1))
        s.play('fill',m.Succession(m.AnimationGroup(m.FadeOut(third),m.FadeOut(two),run_time=.32),m.Wait(2.08)),
               m.LaggedStart(*(m.FadeIn(occupied(d)) for d in dates[2:]),lag_ratio=.32))
        s.play('ask',m.FadeIn(prompt))
        check_text(s.track,4200,prompt,'题干')
        s.finish()
        pause=shots()['think']
        hold_question(self,pause)
        check_caption(pause,pause['duration_ms']//2,None)
        s=shot(self,'solve')
        arithmetic=label(f'{days} − 22 = {days-22}',x,1.65,31,G,4.28)
        result=choice(23)
        s.play('subtract',replace(prompt,arithmetic))
        s.play('ratio',m.FadeIn(result,shift=.1*m.UP))
        check_text(s.track,4200,group(arithmetic,result),'第23人')
        s.finish()
