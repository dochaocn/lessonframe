from collections import Counter
import manimgx as m
from components.lesson import hold_question, shots
from components.quality import check_text, check_caption
from art import header, label, card, shot, data, p, group, G, replace

class BirthdayCards(m.Scene):
    def construct(self):
        header(self,'为什么二十三个人里就很可能有两人同一天生日？','23 张生日卡  /  示例')
        dates=data()['dates']
        counts=Counter(dates)
        pair=[i for i,d in enumerate(dates) if counts[d]>1]
        assert len(pair)==2 and dates[pair[0]]=='07/16'
        def pos(i):
            return ((i%8-3.5)*1.53,1.57-1.42*(i//8))
        cards=[card(day,*pos(i)) for i,day in enumerate(dates)]
        ask=group(label('哪两张',5.355,-1.04,25,G,1.45),label('相同？',5.355,-1.53,25,G,1.45))
        s=shot(self,'deal')
        self.add(cards[0])
        s.play('deal',m.LaggedStart(*(m.FadeIn(c,shift=.12*m.UP) for c in cards[1:]),lag_ratio=.115))
        s.play('ask',m.FadeIn(ask))
        check_text(s.track,3000,group(*cards,ask),'全部生日卡')
        s.finish()
        hold_question(self,shots()['search'])
        check_caption(shots()['search'],2100,None)
        s=shot(self,'twins')
        outlines=[m.RoundedRectangle(width=1.41,height=1.27,corner_radius=.16,
                     color=G,stroke_width=5).move_to(p(*pos(i))) for i in pair]
        s.play('spot',
               *(c.animate.set_opacity(.24) for i,c in enumerate(cards) if i not in pair),
               *(m.Create(o) for o in outlines))
        answer=group(label('7 月',5.355,-1.04,26,G),label('16 日',5.355,-1.54,26,G))
        s.play('answer',replace(ask,answer))
        check_text(s.track,3000,answer,'同一天')
        s.finish()
