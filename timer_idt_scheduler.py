"""Минутная анимация без озвучки: таймер, IDT, планировщик.

Manim Community:
    python -m manim -qm timer_idt_scheduler.py TimerIDTScheduler
    python -m manim -ql timer_idt_scheduler.py TimerIDTScheduler

Номер 0x20 выбран для учебного примера; это не фиксированный вектор таймера.
"""
from manim import *
import os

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

    def show(self,*mobs,t=.4):
        moves=[]
        for m in mobs:
            if isinstance(m,Arrow): moves.append(GrowArrow(m))
            elif isinstance(m,Text): moves.append(Write(m))
            elif isinstance(m,VGroup):
                moves.append(AnimationGroup(*[Write(x) if isinstance(x,Text) else Create(x) for x in m],lag_ratio=.14))
            else: moves.append(Create(m))
        self.play(*moves,run_time=t)

    def clear(self,*mobs,t=.3):
        self.play(*[FadeOut(x) for x in mobs],run_time=t)

    def pause_until(self,t):
        remaining=t-self.renderer.time
        if remaining>1/config.frame_rate:
            self.wait(remaining)

    def header(self,index,title):
        new=VGroup(self.text(title,640,72,40,bold=True,width=1050),
                   self.text(f"{index}/6",1194,50,21,MUTED,mono=True))
        if self.head is None: self.show(new,t=.6)
        else: self.play(ReplacementTransform(self.head,new),run_time=.4)
        self.head=new

    def note(self,line,c=MUTED):
        new=self.text(line,640,666,25,c,width=1130)
        if self.caption is None: self.show(new,t=.38)
        else: self.play(ReplacementTransform(self.caption,new),run_time=.35)
        self.caption=new

    def instr(self,thread):
        entries=("mov eax, 1","add eax, 2","cmp eax, 4") if thread=="A" else ("mov ecx, 0","inc ecx","cmp ecx, 8")
        c=ORANGE if thread=="A" else BLUE
        return VGroup(self.text("Поток "+thread,622,237,24,c,bold=True),
                      *[self.text(s,663,282+53*i,24,mono=True) for i,s in enumerate(entries)])

    def rip(self,step,c):
        y=282+53*step
        return VGroup(self.rect(459,y-19,326,38,c,r=.07),
                      self.text("RIP",497,y,21,c,mono=True,bold=True),
                      self.arr(535,y,571,y,c))

    def queue_card(self,s,c):
        return VGroup(self.rect(458,558,329,37,c,r=.07),
                      self.text(s,622,576,22,c,mono=True,width=307))

    def table(self):
        components=[self.rect(895,171,327,271,DIM),
                    self.text("IDT (ТАБЛИЦА ПРЕРЫВАНИЙ)",1058,204,21,bold=True,width=297),
                    self.text("IDTR.base (начало таблицы IDT)",1058,234,19,MUTED,mono=True,width=295),
                    self.text("ВЕКТОР",951,272,17,MUTED,bold=True),
                    self.text("СМЕЩЕНИЕ ЗАПИСИ",1102,272,17,MUTED,bold=True)]
        for i,(v,o) in enumerate((("0x1F","+0x1F0"),("0x20","+0x200"),("0x21","+0x210"))):
            y=307+i*42
            components.extend([self.rect(907,y-16,303,32,DIM,1,r=.06),
                               self.text(v,951,y,20,MUTED,mono=True),
                               self.text(o,1102,y,20,MUTED,mono=True)])
        return VGroup(*components)

    def snapshot(self,i):
        p=os.getenv("SNAPSHOT_DIR")
        if p:
            from pathlib import Path
            from PIL import Image
            out=Path(p); out.mkdir(parents=True,exist_ok=True)
            Image.fromarray(self.renderer.get_frame()).save(out/f"{i:02}.png")

    def construct(self):
        from manimpango import list_fonts
        fonts=list_fonts()
        self.sans=next((x for x in ("Arial","Liberation Sans","DejaVu Sans") if x in fonts),"sans-serif")
        self.mono=next((x for x in ("Consolas","Liberation Mono","DejaVu Sans Mono") if x in fonts),"monospace")
        self.head=None
        self.caption=None
        # 0:00–0:08 · Обычное выполнение.
        self.header(1,"Поток на процессоре")
        cpu=self.panel(435,171,375,271,"CPU (x86-64)",c=BLUE,n=27)
        queue=self.panel(435,505,375,110,"ОЧЕРЕДЬ ГОТОВЫХ",c=DIM,n=21)
        cardb=self.queue_card("Поток B",BLUE)
        instra=self.instr("A")
        marker=self.rip(0,ORANGE)
        self.show(cpu,queue,cardb,instra,marker,t=1.0)
        self.note("RIP (адрес следующей инструкции)")
        self.pause_until(4.0)
        self.play(Transform(marker,self.rip(1,ORANGE)),run_time=.35)
        self.pause_until(8.0)
        self.snapshot(1)
        # 0:08–0:17 · Независимый отсчёт.
        self.header(2,"Аппаратный таймер")
        timer=self.panel(66,206,270,173,"АППАРАТНЫЙ ТАЙМЕР",(("Local APIC Timer",MUTED),),ORANGE,n=21)
        number=self.text("3",201,324,58,ORANGE,mono=True)
        self.show(timer,number,t=.65)
        self.note("Таймер считает независимо от инструкций CPU")
        self.pause_until(10.2)
        self.play(Transform(number,self.text("2",201,324,58,ORANGE,mono=True)),run_time=.3)
        self.pause_until(11.4)
        self.play(Transform(marker,self.rip(2,ORANGE)),run_time=.35)
        self.pause_until(12.7)
        self.play(Transform(number,self.text("1",201,324,58,ORANGE,mono=True)),run_time=.3)
        self.pause_until(14.1)
        self.play(Transform(number,self.text("0",201,324,58,RED,mono=True)),run_time=.3)
        irq=self.arr(344,291,426,291,RED)
        v=self.text("0x20",385,264,19,RED,mono=True)
        self.show(irq,v,t=.45)
        self.note("Счётчик = 0 → Аппаратное прерывание (Вектор 0x20 передаётся в CPU)",RED)
        self.pause_until(17.0)
        self.snapshot(2)
        # 0:17–0:32 · Расчёт места записи, а не адреса кода.
        self.header(3,"Запись в таблице прерываний")
        self.clear(irq,v,instra,marker,queue,cardb)
        lookup=VGroup(self.text("Вектор 0x20",622,240,26,ORANGE,bold=True),
                      self.text("IDTR.base",622,307,34,mono=True),
                      self.text("Адрес записи = база + смещение",622,357,21,MUTED,width=340))
        idt=self.table()
        self.show(lookup,idt,t=.85)
        formula=VGroup(self.rect(428,494,388,98,GREEN),
                       self.text("0x20 × 16 байт = 0x200",622,526,25,GREEN,mono=True,width=365),
                       self.text("Адрес = IDTR.base + 0x200",622,560,22,mono=True,width=365))
        self.show(formula,t=.85)
        self.note("0x200 - байтовое смещение дескриптора от IDTR.base")
        self.pause_until(24.2)
        row=VGroup(self.rect(907,333,303,32,ORANGE,3,r=.06),
                   self.text("0x20",951,349,20,ORANGE,mono=True),
                   self.text("+0x200",1102,349,20,GREEN,mono=True))
        self.play(idt[-5].animate.set_opacity(0),idt[-4].animate.set_opacity(0),run_time=.25)
        lookarrow=self.arr(819,349,901,349,ORANGE)
        self.show(lookarrow,row,t=.6)
        self.pause_until(32.0)
        self.snapshot(3)
        # 0:32–0:42 · CPU передаёт управление по адресу из дескриптора.
        self.header(4,"Переход к обработчику")
        self.clear(timer,number,formula,lookup,lookarrow)
        saved=self.panel(435,502,375,77,"Поток A (сохранен в RIP)",c=ORANGE,n=23)
        self.show(saved,t=.45)
        offset=self.panel(895,467,327,89,"Offset",(("адрес обработчика",WHITE),),PURPLE,n=25)
        from_idt=self.arr(1058,444,1058,461,PURPLE)
        self.show(from_idt,offset,t=.65)
        wire=VGroup(Line(self.xy(887,513),self.xy(857,513),color=PURPLE,stroke_width=3),
                    Line(self.xy(857,513),self.xy(857,296),color=PURPLE,stroke_width=3))
        back=self.arr(857,296,819,296,PURPLE)
        self.show(wire,back,t=.5)
        handler=VGroup(self.text("Обработчик таймера",622,238,25,GREEN,bold=True),
                       self.rect(457,270,331,53,PURPLE),
                       self.text("RIP ← адрес обработчика",622,296,24,PURPLE,mono=True,width=307),
                       self.text("CPU выполняет код ОС",622,367,24,MUTED))
        self.show(handler,t=.8)
        self.note("Offset в записи IDT загружается в регистр RIP")
        self.pause_until(42.0)
        self.snapshot(4)
        # 0:42–0:51 · В этом примере ядро решает сменить поток.
        self.header(5,"Выбор следующего потока")
        self.clear(idt,row,offset,from_idt,wire,back,handler,saved)
        handler2=VGroup(self.text("Код ядра ОС",622,236,23,GREEN,bold=True),
                        self.rect(462,272,321,42,GREEN,r=.07),
                        self.text("Обработчик таймера",622,292,23,GREEN))
        sched=VGroup(self.rect(462,355,321,49,GREEN,3,r=.07),
                     self.text("Планировщик ОС",622,380,26,GREEN,bold=True))
        link=self.arr(622,321,622,345,GREEN)
        self.show(handler2,queue,cardb,t=.6)
        self.note("Обработчик → запрос на переключение")
        self.pause_until(45.2)
        self.show(link,sched,t=.6)
        choose=self.arr(622,451,622,497,BLUE)
        self.show(choose,t=.4)
        self.play(cardb[0].animate.set_stroke(width=4),run_time=.25)
        self.note("В этом примере планировщик выбирает поток B")
        self.pause_until(51.0)
        self.snapshot(5)
        # 0:51–1:00 · Сохранение и восстановление контекста.
        self.header(6,"Переключение контекста")
        self.clear(handler2,sched,link,choose)
        save_a=self.queue_card("Поток A (сохранён контекст)",ORANGE)
        stateb=self.panel(895,224,327,135,"КОНТЕКСТ ПОТОКА B",
                          (("RIP (следующая инструкция)",MUTED),("RSP (вершина стека)",MUTED)),BLUE,n=23)
        load_b=self.arr(887,333,819,333,BLUE)
        self.show(stateb,t=.6)
        self.note("Сохраняем состояние A и восстанавливаем состояние B")
        self.show(load_b,t=.4)
        self.play(ReplacementTransform(cardb,save_a),run_time=.6)
        instrb=self.instr("B")
        r_b=self.rip(0,BLUE)
        self.show(instrb,r_b,t=.65)
        self.pause_until(56.7)
        self.play(Transform(r_b,self.rip(1,BLUE)),run_time=.35)
        self.note("Контекст B восстановлен → CPU продолжает поток B")
        self.pause_until(60.0)
        self.snapshot(6)

