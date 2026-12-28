from random import choice
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle, Line, Ellipse
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.widget import Widget

BG=(.035,.055,.075,1)
GREEN=(.20,.92,.48,1)
PANEL=(.07,.10,.13,1)
RED=(1,.25,.30,1)
WHITE=(.92,.96,.98,1)

class Board(Widget):
    def __init__(self, score, msg, **kw):
        super().__init__(**kw); self.score_label=score; self.msg=msg
        self.cols=18; self.rows=22; self.bind(pos=self.draw,size=self.draw)
        self.reset(); Clock.schedule_interval(self.step,.14)
    def reset(self,*a):
        self.snake=[(5,10),(4,10),(3,10)]; self.direction=(1,0); self.pending=(1,0)
        self.points=0; self.running=True; self.food=(12,10)
        self.score_label.text="SCORE   0"; self.msg.text="Collect the red food!"; self.draw()
    def turn(self,d):
        if (d[0]+self.direction[0],d[1]+self.direction[1])!=(0,0): self.pending=d
    def new_food(self):
        free=[(x,y) for x in range(self.cols) for y in range(self.rows) if (x,y) not in self.snake]
        if free: self.food=choice(free)
    def step(self,dt):
        if not self.running:return
        self.direction=self.pending; x,y=self.snake[0]; dx,dy=self.direction; head=(x+dx,y+dy)
        if head[0]<0 or head[0]>=self.cols or head[1]<0 or head[1]>=self.rows or head in self.snake:
            self.running=False; self.msg.text="GAME OVER - Tap RESTART"; return
        self.snake.insert(0,head)
        if head==self.food:
            self.points+=10; self.score_label.text=f"SCORE   {self.points}"; self.msg.text="Nice! Keep going."; self.new_food()
        else:self.snake.pop()
        self.draw()
    def draw(self,*a):
        self.canvas.clear()
        if self.width<=0 or self.height<=0:return
        cell=min(self.width/self.cols,self.height/self.rows); bw=cell*self.cols; bh=cell*self.rows
        ox=self.x+(self.width-bw)/2; oy=self.y+(self.height-bh)/2
        with self.canvas:
            Color(*PANEL); RoundedRectangle(pos=(ox,oy),size=(bw,bh),radius=[dp(12)])
            Color(.11,.15,.18,1)
            for x in range(1,self.cols): Line(points=[ox+x*cell,oy+4,ox+x*cell,oy+bh-4],width=.45)
            for y in range(1,self.rows): Line(points=[ox+4,oy+y*cell,ox+bw-4,oy+y*cell],width=.45)
            fx,fy=self.food; Color(*RED); Ellipse(pos=(ox+fx*cell+cell*.16,oy+fy*cell+cell*.16),size=(cell*.68,cell*.68))
            Color(.35,1,.45,1); Ellipse(pos=(ox+fx*cell+cell*.53,oy+fy*cell+cell*.70),size=(cell*.22,cell*.12))
            for i,(sx,sy) in enumerate(self.snake):
                Color(*(GREEN if i==0 else (.08,.68,.34,1)))
                pad=cell*.07; RoundedRectangle(pos=(ox+sx*cell+pad,oy+sy*cell+pad),size=(cell-2*pad,cell-2*pad),radius=[cell*.22])
            hx,hy=self.snake[0]; Color(.02,.08,.06,1); eye=max(dp(2),cell*.09)
            if self.direction==(1,0): eyes=[(hx+.72,hy+.68),(hx+.72,hy+.28)]
            elif self.direction==(-1,0): eyes=[(hx+.20,hy+.68),(hx+.20,hy+.28)]
            elif self.direction==(0,1): eyes=[(hx+.28,hy+.72),(hx+.68,hy+.72)]
            else: eyes=[(hx+.28,hy+.20),(hx+.68,hy+.20)]
            for ex,ey in eyes: Ellipse(pos=(ox+ex*cell,oy+ey*cell),size=(eye,eye))

class SnakeApp(App):
    def build(self):
        Window.clearcolor=BG
        root=BoxLayout(orientation="vertical",padding=dp(14),spacing=dp(8))
        header=BoxLayout(size_hint_y=None,height=dp(52))
        title=Label(text="SNAKE",font_size="27sp",bold=True,color=GREEN,halign="left")
        self.score=Label(text="SCORE   0",font_size="17sp",bold=True,color=WHITE,halign="right")
        header.add_widget(title); header.add_widget(self.score); root.add_widget(header)
        self.msg=Label(text="Collect the red food!",size_hint_y=None,height=dp(28),color=(.55,.65,.70,1))
        root.add_widget(self.msg)
        self.board=Board(self.score,self.msg); root.add_widget(self.board)
        controls=BoxLayout(orientation="vertical",size_hint_y=None,height=dp(155),spacing=dp(5))
        top=BoxLayout(spacing=dp(5)); top.add_widget(Widget()); top.add_widget(self.btn("UP",(0,1))); top.add_widget(Widget()); controls.add_widget(top)
        bottom=BoxLayout(spacing=dp(5))
        for t,d in [("LEFT",(-1,0)),("DOWN",(0,-1)),("RIGHT",(1,0))]: bottom.add_widget(self.btn(t,d))
        controls.add_widget(bottom)
        restart=Button(text="RESTART",size_hint_y=None,height=dp(42),background_normal="",background_color=(.10,.48,.30,1),color=WHITE,bold=True)
        restart.bind(on_press=self.board.reset); controls.add_widget(restart); root.add_widget(controls)
        Window.bind(on_key_down=self.key_down); return root
    def btn(self,t,d):
        b=Button(text=t,font_size="18sp",bold=True,background_normal="",background_color=(.12,.19,.22,1),color=WHITE)
        b.bind(on_press=lambda *_:self.board.turn(d)); return b
    def key_down(self,w,key,scancode,codepoint,mods):
        d={273:(0,1),274:(0,-1),276:(-1,0),275:(1,0)}
        if key in d:self.board.turn(d[key]); return True
        return False

if __name__=="__main__": SnakeApp().run()
