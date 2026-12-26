from manim import *

config.background_color = "#000000"
WHITE = "#E5E7EB"
MUTED = "#AAB7C4"
DIM = "#8291A3"
BLUE = "#60A5FA"
ORANGE = "#F59E0B"
GREEN = "#4ADE80"
RED = "#F87171"
PURPLE = "#A78BFA"

class TimerIDTScheduler(Scene):
    def xy(self, x, y):
        return [(x - 640) * config.frame_width / 1280,
                (360 - y) * config.frame_height / 720, 0]

    def text(self, s, x, y, px=24, color=WHITE, mono=False, bold=False, width=None):
        font = self.mono if mono else self.sans
        mob = Text(s, font=font, font_size=px * config.frame_height / 10,
                   color=color, weight=BOLD if bold else NORMAL)
        mob.move_to(self.xy(x, y))
        if width:
            mw = width * config.frame_width / 1280
            if mob.width > mw:
                mob.scale_to_fit_width(mw).move_to(self.xy(x,y))
        return mob

    def rect(self,x,y,w,h,color=DIM,weight=2,r=.10):
        return RoundedRectangle(width=w*config.frame_width/1280,
                                height=h*config.frame_height/720,
                                corner_radius=r, stroke_color=color,
                                stroke_width=weight,fill_opacity=0).move_to(self.xy(x+w/2,y+h/2))

    def arr(self,x1,y1,x2,y2,c):
        return Arrow(self.xy(x1,y1),self.xy(x2,y2),buff=0,
                     color=c,stroke_width=3,tip_length=.16,
                     max_tip_length_to_length_ratio=.35)

    def panel(self,x,y,w,h,title,lines=(),c=DIM,n=22):
        mobs=[self.rect(x,y,w,h,c)]
        a=x+w/2
        mobs.append(self.text(title,a,y+31,n,bold=True,width=w-30))
        for i,line in enumerate(lines):
            label,col=line if isinstance(line,tuple) else (line,WHITE)
            mobs.append(self.text(label,a,y+63+i*30,20,col,mono=True,width=w-30))
        return VGroup(*mobs)

    def construct(self):
        target_seconds = 75
        # Исходные фазы суммарно занимают 60 с. Задаём темп 75-секундной
        # версии здесь, а остаток времени оставляем на чтение финального кадра.
        pace = 1.21
        fps = float(config.frame_rate)
        target_frames = round(target_seconds * fps)
        elapsed = 0.0
        frames = 0

        def run_time(seconds):
            nonlocal elapsed, frames
            elapsed += seconds * pace
            end = round(elapsed * fps)
            frame_count = end - frames
            frames = end
            return frame_time(frame_count)

        def frame_time(frame_count):
            # В Cairo кадры берутся в моменты 0, 1/fps, ..., пока t < run_time.
            # Запас в четверть кадра исключает лишний кадр из-за округления.
            return (frame_count - 0.25) / fps

        from manimpango import list_fonts
        fonts=list_fonts()
        self.sans=next((x for x in ('DejaVu Sans','Liberation Sans') if x in fonts),'sans-serif')
        self.mono=next((x for x in ('DejaVu Sans Mono','Liberation Mono') if x in fonts),'monospace')
        tick_width, switch_gap = 68, 54
        quantum_width = 3 * tick_width
        first, second, third, again = [i * (quantum_width + switch_gap) for i in range(4)]
        hold = first + quantum_width + switch_gap / 2
        clock=ValueTracker(0)
        x=lambda:228+clock.get_value()
        head=self.text('Многозадачность процессора',640,76,39,bold=True,width=1050)
        caption=self.text('Три готовых процесса, одно логическое ядро',640,671,23,MUTED,width=1140)
        def h(s): return Transform(head,self.text(s,640,76,39,bold=True,width=1050))
        def n(s): return Transform(caption,self.text(s,640,671,23,MUTED,width=1140))
        colors={1:ORANGE,2:BLUE,3:GREEN}
        cpu=VGroup(self.rect(74,153,682,308,BLUE),
                   self.text('CPU (x86-64)',415,183,28,bold=True))
        timer=VGroup(self.rect(105,245,225,171,ORANGE),
                     self.text('АППАРАТНЫЙ ТАЙМЕР',217,272,18,bold=True,width=200),
                     self.text('Local APIC Timer',217,305,19,MUTED,mono=True))
        def number(s): return self.text(str(s),217,361,55,RED if s==0 else ORANGE,mono=True,bold=True)
        digit=number(3)
        ram=VGroup(self.rect(849,153,357,308,BLUE),self.text('RAM',1028,183,28,bold=True))
        table=VGroup(self.rect(870,215,315,199,PURPLE),
                     self.text('ТАБЛИЦА ПРЕРЫВАНИЙ (IDT)',1028,242,18,bold=True,width=287))
        for j,(v,field) in enumerate((('0x1F','…'),('0x20','Offset'),('0x21','…'))):
            yy=280+37*j
            table.add(self.rect(898,yy-15,258,30,DIM,1,r=.05),
                      self.text(v,933,yy,17,MUTED,mono=True),self.text(field,1108,yy,17,MUTED,mono=True))
        table.save_state(); table.fade(.55)
        axis=self.arr(222,625,1204,625,'#808080')
        axislabel=self.text('ВРЕМЯ CPU',128,578,15,MUTED,bold=True)
        cursor=always_redraw(lambda:self.arr(x(),564,x(),583,RED))
        cast=VGroup()
        for pp in (1,2,3):
            y=238+52*pp
            cast.add(self.rect(420,y-20,219,38,colors[pp],r=.07),
                     self.text(f'Процесс {pp}',530,y,21,colors[pp],mono=True))
        self.add(clock)
        self.play(FadeIn(VGroup(head,caption,cpu,timer,digit,ram,table,axis,axislabel,cast)),run_time=run_time(1.2))
        self.wait(run_time(1.8), frozen_frame=False)
        code={
            1:('mov eax, 1','add eax, 2','cmp eax, 4'),
            2:('mov ebx, 3','sub ebx, 1','cmp ebx, 0'),
            3:('mov ecx, 2','inc ecx','cmp ecx, 8'),
        }
        def process(p,j):
            c=colors[p]; y=282+j*51
            return VGroup(self.text(f'Процесс {p}',540,240,26,c,bold=True),
                          self.rect(387,y-20,307,40,c,r=.07),
                          self.text('RIP',420,y,20,c,mono=True,bold=True),
                          self.arr(445,y,476,y,c),
                          *[self.text(s,582,282+k*51,22,mono=True) for k,s in enumerate(code[p])])
        body=process(1,0)
        def phase(target,sec,*animations,motion=False):
            # Keep labels readable: transitions settle quickly while the playhead keeps moving.
            sec = run_time(sec)
            moment=min(sec,1.35 if motion else .55)
            cue=AnimationGroup(*animations,run_time=moment)
            items=[clock.animate.set_value(target)]
            if animations:
                items.append(Succession(cue,Wait(sec-moment)) if sec-moment>.001 else cue)
            self.play(*items,run_time=sec,rate_func=linear)
        def interval(start,p,sec,step_order=(0,1,2),extras=(),width=tick_width):
            c=colors[p]; tag=self.text(f'Процесс {p}',228+start+width*1.5,550,17,c,bold=True)
            for k,idx in enumerate(step_order):
                left=start+k*width
                def cell(left=left,c=c,width=width):
                    w=max(.8,min(width,clock.get_value()-left))
                    return self.rect(228+left,589,w,36,c,1.8,r=.001)
                block=always_redraw(cell)
                label=self.text(str(3-k),228+left+width/2,607,19,c,mono=True,bold=True)
                opening=list(extras) if k==0 else []
                if k==0: opening.append(FadeIn(tag))
                else: opening.extend([Transform(digit,number(3-k)),Transform(body,process(p,idx))])
                self.add(block)
                phase(left+width*.54,sec*.54,*opening)
                phase(left+width,sec*.46,FadeIn(label))
                block.clear_updaters()
        self.add(cursor)
        interval(first,1,4,extras=(FadeOut(cast),FadeIn(body),h('Аппаратный таймер'),
                              n('Таймер считает независимо от инструкций CPU')))
        # Timer expires; hardware preserves an interrupt-return frame. Then the OS saves remaining task state.
        vec=VGroup(self.arr(334,328,380,328,RED),self.text('0x20',357,310,14,RED,mono=True))
        pause=self.text('Процесс 1 приостановлен',545,420,19,MUTED)
        self.add(pause.set_opacity(0))
        phase(hold,3,h('Прерывание таймера'),Transform(digit,number(0)),body.animate.fade(.73),
              GrowArrow(vec[0]),FadeIn(vec[1]),pause.animate.set_opacity(1),
              axis.animate.set_opacity(.41),n('Local APIC передаёт ядру вектор прерывания 0x20'))
        lookup=self.arr(757,262,845,262,RED)
        index=VGroup(self.rect(898,302,258,30,RED,2,r=.05),
                     self.text('0x20',933,317,17,RED,mono=True),self.text('Offset',1108,317,17,RED,mono=True))
        addr=VGroup(self.text('IDTR.base + 0x200',1028,390,19,PURPLE,mono=True),
                    self.text('0x20 × 16 = 0x200',1028,437,18,MUTED,mono=True))
        phase(hold,4,GrowArrow(lookup),Restore(table),FadeIn(index),FadeIn(addr),
              n('CPU находит запись IDT по её номеру'))
        handler=VGroup(self.rect(387,248,325,98,RED),self.text('Обработчик прерывания',549,281,21,bold=True,width=285),
                       self.text('RIP ← адрес из Offset',549,315,19,RED,mono=True))
        ret=self.arr(846,326,759,326,PURPLE)
        phase(hold,4,FadeOut(body),FadeIn(handler),GrowArrow(ret),
              n('CPU сохраняет прежний RIP и загружает адрес обработчика из Offset'))
        sched=VGroup(self.rect(387,248,325,98,PURPLE),self.text('Планировщик ОС',549,280,22,bold=True),
                     self.text('Следующий: процесс 2',549,316,19,BLUE,mono=True))
        def context(p,sx,sy):
            c=colors[p]
            return VGroup(self.rect(sx-127,sy-29,254,58,c,r=.07),
                   self.text(f'Контекст процесса {p}',sx,sy-10,17,c,bold=True),
                   self.text('RIP · RSP · регистры',sx,sy+13,17,MUTED,mono=True))
        ctx1=context(1,550,402)
        ctx2=context(2,1028,377)
        memory=self.text('ПАМЯТЬ ЯДРА',1028,235,19,MUTED,bold=True)
        phase(hold,3,FadeOut(handler),FadeIn(sched),FadeOut(pause),FadeOut(vec),FadeOut(lookup),
              FadeOut(ret),FadeOut(addr),FadeOut(index),FadeOut(table),FadeIn(memory),
              h('Переключение контекста'),n('Планировщик выбирает следующий готовый процесс'))
        phase(hold,.5,FadeIn(ctx1),n('Состояние процесса 1 сохраняется в памяти ядра'))
        phase(hold,3.5,ctx1.animate.move_to(self.xy(1028,293)),FadeIn(ctx2),motion=True)
        phase(hold,3.5,ctx2.animate.move_to(self.xy(550,402)),
              n('Из памяти ядра восстанавливается контекст процесса 2'),motion=True)
        phase(second,.5)
        body=process(2,0)
        interval(second,2,3,extras=(h('Следующий квант'),FadeOut(sched),FadeOut(ctx2),FadeIn(body),
                         Transform(digit,number(3)),axis.animate.set_opacity(1),
                         n('Процесс 2 продолжает выполнение со своего сохранённого RIP')))
        # Compressed second cycle. Gaps remain unfilled on the time axis.
        phase(third,2,Transform(digit,number(0)),FadeOut(body),FadeIn(handler),axis.animate.set_opacity(.42),
              n('Снова прерывание: процесс 2 уступает CPU процессу 3'))
        body=process(3,0)
        interval(third,3,2,extras=(FadeOut(handler),FadeIn(body),Transform(digit,number(3)),
                        axis.animate.set_opacity(1),n('Теперь на CPU новый процесс 3')))
        phase(again-switch_gap/2,2,Transform(digit,number(0)),FadeOut(body),FadeIn(handler),axis.animate.set_opacity(.42),
              n('Очередь снова доходит до процесса 1'))
        body=process(1,0)  # в финале RIP на первой инструкции процесса 1
        saved=ctx1.copy()
        self.add(saved)
        phase(again,1,saved.animate.move_to(self.xy(550,402)),
              n('ОС восстанавливает сохранённый контекст процесса 1'))
        final_cell=always_redraw(lambda:self.rect(228+again,589,max(.8,clock.get_value()-again),36,ORANGE,1.8,r=.001))
        self.add(final_cell)
        phase(again+tick_width,3,FadeOut(saved),FadeOut(handler),FadeIn(body),Transform(digit,number(3)),
              axis.animate.set_opacity(1),h('Процесс 1 возвращается'),FadeIn(self.text('3',228+again+tick_width/2,607,17,ORANGE,mono=True)),
              n('RIP указывает на первую инструкцию процесса 1'))

        final_cell.clear_updaters()
        self.wait(frame_time(target_frames - frames), frozen_frame=False)
