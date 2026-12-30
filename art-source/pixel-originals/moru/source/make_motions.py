"""Bake the action-specific pixel layers into transparent sprite sheets."""
from math import sin, cos, pi
from pathlib import Path

from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPolygon

ROOT = Path("outputs/Moru")
ASSETS = ROOT / "moru/assets"
IN = Path("work/dot-editor")
W, H, COUNT = 128, 112, 16
INK, FUR, LIGHT = "#3c3234", "#a79b98", "#c1b3ad"
PAPER, PINK, BLUE, GOLD, PURPLE = "#f4e9df", "#dc9aa7", "#8ac7dc", "#e9be70", "#aa93ca"
BASE = {name: QImage(str(IN / f"{name}.png")) for name in
        ("idle", "blink", "attention", "choice", "walk-left", "walk-right")}
SHEETS = {name: QImage(str(ASSETS / "motion" / f"{name}.png"))
          for name in ("idle", "read", "carry", "sleep", "copy", "search")}


def fill(p, x, y, w, h, color):
    p.fillRect(round(x), round(y), round(w), round(h), QColor(color))


def poly(p, points, color):
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(color))
    p.drawPolygon(QPolygon([QPoint(round(x), round(y)) for x, y in points]))


def step(p, points, color, thickness=2):
    for (x, y), (right, bottom) in zip(points, points[1:]):
        count = max(round(abs(right-x)), round(abs(bottom-y)), 1)
        for index in range(count + 1):
            fill(p, x + (right-x)*index/count, y + (bottom-y)*index/count, thickness, thickness, color)


def oval(p, x, y, w, h, outer, inner):
    def shape(x, y, w, h, color):
        inset = max(1, w//5)
        poly(p, [(x+inset,y),(x+w-inset,y),(x+w,y+2),(x+w,y+h-2),
                 (x+w-inset,y+h),(x+inset,y+h),(x,y+h-2),(x,y+2)], color)
    shape(x, y, w, h, outer)
    shape(x+2, y+2, w-4, h-4, inner)


def paw(p, x, y, w=12, h=11):
    oval(p, x, y, w, h, INK, LIGHT)
    fill(p, x+w//2, y+h-4, 1, 2, FUR)


def heart(p, x, y, size=2, color=PINK):
    for row, bits in enumerate(("0110110","1111111","1111111","0111110","0011100","0001000")):
        for col, bit in enumerate(bits):
            if bit == "1":
                fill(p, x+col*size, y+row*size, size, size, color)


def spark(p, x, y, color=GOLD, r=4):
    fill(p, x-r, y, 2*r+1, 1, color)
    fill(p, x, y-r, 1, 2*r+1, color)
    fill(p, x-1, y-1, 3, 3, color)


def eyes(p, style):
    for x in (36, 66):
        fill(p, x-2, 55, 22, 14, FUR)
        if style == "happy":
            step(p, [(x,64),(x+4,59),(x+11,59),(x+16,64)], INK, 3)
        elif style == "sad":
            step(p, [(x,61),(x+5,64),(x+12,63),(x+16,59)], INK, 2)
        else:
            oval(p, x+2, 56, 12, 12, INK, PAPER)
            fill(p, x+7, 59, 3, 5, INK)


def mouth(p, w, h):
    oval(p, 61-w/2, 71-h/2, w, h, INK, "#825961")
    if h > 7:
        fill(p, 58, 73, 6, 2, PINK)


def file_icon(p, x, y, w=19, h=23):
    poly(p, [(x,y),(x+w-6,y),(x+w,y+6),(x+w,y+h),(x,y+h)], INK)
    poly(p, [(x+2,y+2),(x+w-7,y+2),(x+w-2,y+7),(x+w-2,y+h-2),(x+2,y+h-2)], "#e5dcf3")
    step(p, [(x+w-7,y+2),(x+w-7,y+7),(x+w-3,y+7)], "#8774a0", 1)
    for offset in (11,15,19):
        if offset < h-2:
            fill(p, x+4, y+offset, w-9, 1, "#9c8aad")


def body(p, name, index, x=0, y=0, sx=1, sy=1, angle=0, flip=False):
    src = BASE.get(name)
    if src is None:
        src = SHEETS[name].copy((index%4)*96, 0, 96, 96)
    p.save()
    p.translate(64+x, 102+y)
    p.rotate(angle)
    p.scale(-sx if flip else sx, sy)
    p.drawImage(QRect(-48, -90, 96, 96), src)
    p.restore()


def render(action, index):
    frame = QImage(W,H,QImage.Format_ARGB32)
    frame.fill(Qt.transparent)
    p = QPainter(frame)
    phase = index/COUNT
    wave = sin(2*pi*phase)
    swing = sin(4*pi*phase)
    rise = sin(pi*phase)**2
    dash = sin(2*pi*phase)**2
    if action in (1,2,23,25,27):
        pose = "walk-left" if index//(2 if action in (2,25) else 4)%2 == 0 else "walk-right"
        x = wave*(5 if action == 1 else 9)
        y = -dash*(5 if action == 2 else 2)
        if action == 25:
            body(p, pose, index, x=x, y=-2-dash*3, angle=wave*7, flip=wave>0)
            step(p, [(111,82),(117,77),(118,70),(114,67)], INK, 3)
            spark(p, 111-wave*6, 52+dash*4, PURPLE, 3)
        else:
            body(p, pose, index, x=x, y=y, flip=action == 27)
        if action == 2:
            for k in range(3):
                fill(p, 111-k*3, 64+k*8, 9-(index+k)%4, 1, "#af9f96")
        if action == 23:
            bx, by = 22-wave*12, 45-dash*13
            poly(p, [(bx,by),(bx-7,by-5),(bx-6,by+2),(bx,by+4)], GOLD)
            poly(p, [(bx,by),(bx+6,by-5+wave*4),(bx+7,by+2),(bx,by+4)], PURPLE)
            fill(p,bx,by,2,6,INK)
        if action == 27:
            fill(p, 28+wave*10, 93, 16, 1, "#9589a2")
            spark(p, 103, 62-dash*8, BLUE, 3)
    elif action == 3:
        leap = sin(pi*max(0,min(1,(phase-.16)/.69)))**1.23
        compress = 0.10*sin(pi*min(1,phase/.18)) if phase < .18 else .1*max(0,1-abs(phase-.88)*10)
        body(p,"attention" if leap > .4 else "idle",index,y=-23*leap, sx=1+compress*.5,sy=1-compress+leap*.04)
        if leap > .35:
            step(p, [(27,88),(23,96)], PAPER, 2)
            step(p, [(101,87),(105,95)], PAPER, 2)
    elif action in (4,5,6,7,13,18,19,26,30,37,39):
        if action == 4:
            body(p,"idle",index,sy=.91+.09*cos(pi*phase),sx=1+.035*rise)
        elif action == 5:
            body(p,"sleep",index//4)
            for k in range(2):
                x,y = 85+k*9,49-k*10-7*phase
                step(p,[(x,y),(x+5,y),(x,y+5),(x+5,y+5)],PURPLE,1)
        elif action == 6:
            body(p,"blink",index,sx=1+.13*rise,sy=1-.20*rise)
            for side in (-1,1):
                paw(p, 58+side*(15+15*rise), 91+3*rise)
        elif action == 7:
            body(p,"blink",index,y=-rise*2)
            mouth(p, round(7+14*rise),round(5+13*rise))
            spark(p, 97, 52-rise*7, "#d6c5b7",2)
        elif action == 13:
            if phase < .25:
                body(p,"choice",index,sx=1-rise*.45)
            else:
                body(p,"blink",index,sx=.91+.09*rise,sy=.97)
                fill(p,35,52,57,34,FUR)
                step(p,[(60,52),(64,62),(63,76),(58,83)],"#978987",2)
                step(p,[(75,91),(85,87),(89,78),(98,75),(104,80)],INK,5)
                step(p,[(75,91),(85,87),(89,78),(98,75),(104,80)],LIGHT,2)
        elif action == 18:
            body(p,"blink" if dash>.6 else "idle",index,sy=1-.11*dash,y=2*dash)
        elif action == 19:
            body(p,"choice" if rise>.25 else "idle",index,angle=-4*rise)
            if rise>.4:
                step(p,[(101,30),(106,27),(112,30),(111,35),(106,39)],PURPLE,2)
                fill(p,106,43,2,2,PURPLE)
        elif action == 26:
            body(p,"choice",index,x=wave*5,y=-dash*5,angle=wave*8,flip=wave>.3)
            spark(p, 27, 50+wave*5,PURPLE,3)
            spark(p, 104, 45-wave*6,GOLD,3)
        elif action == 30:
            body(p,"blink",index,sy=1-.24*rise,angle=-7*rise)
            if phase>.55:
                spark(p, 95, 46,GOLD,3)
                spark(p, 32, 61,PURPLE,2)
        elif action == 37:
            body(p,"attention" if rise>.25 else "idle",index,sy=1+.03*rise)
            if rise>.25:
                step(p,[(34,36),(30,30),(30,25)],GOLD,2)
                step(p,[(92,35),(97,29),(97,24)],GOLD,2)
        else:
            body(p,"read",index//4)
            oval(p,104,21,14,14,INK,"#e8e1f2")
            step(p,[(111,24),(111,29),(114,31)],INK,1)
            if phase>.5:
                step(p,[(71,94),(77,91),(82,90)],PAPER,1)
    else:
        face = ("attention" if action in (12,17,20,24,40) else
                "blink" if action == 14 else "idle")
        body(p,face,index,x=(wave*3 if action in (8,16,28,29) else 0),
             y=(-dash*4 if action in (11,12,17,20,28,40) else -23+13*rise if action == 33 else 0))
        draw_detail(p, action, phase, wave, swing, rise, dash)
    p.end()
    return frame


def draw_detail(p, action, phase, wave, swing, rise, dash):
    if action == 8:
        paw(p, 41+wave*15, 61+dash*10)
        for x,y in ((32,57),(91,57),(91,76)):
            spark(p,x,y-wave*4,BLUE,2)
    elif action == 9:
        oval(p,52,84,22,15,INK,"#bd8f62")
        for x,y in ((56,88),(62,93),(68,88)):
            fill(p,x,y,2,2,"#735448")
        paw(p,75-17*rise,85-20*rise)
        if rise>.65:
            mouth(p,8,6)
            fill(p,71,68-wave*6,2,2,GOLD)
    elif action == 10:
        poly(p,[(39,88),(84,88),(79,101),(44,101)],INK)
        poly(p,[(42,90),(81,90),(76,99),(47,99)],BLUE)
        fill(p,48,91,26,1,PAPER)
        fill(p,59,76,5,6+3*dash,PINK)
        for x in (53,72):
            fill(p,x+wave*4,84-5*dash,2,3,BLUE)
    elif action == 11:
        eyes(p,"happy")
        mouth(p, 19,10)
        spark(p,29,52+wave*5,GOLD,3)
        spark(p,96,54-wave*5,GOLD,3)
    elif action == 12:
        eyes(p,"wide")
        mouth(p,8,10)
        fill(p,100,31-rise*8,3,10,GOLD)
        fill(p,100,44-rise*8,3,3,GOLD)
    elif action == 14:
        fill(p,34,70,9,3,PINK)
        fill(p,81,70,9,3,PINK)
        paw(p,34+7*rise,77-17*rise,17,15)
        paw(p,72-5*rise,77-17*rise,17,15)
    elif action == 15:
        eyes(p,"sad")
        fill(p,83,67+7*dash,3,7,BLUE)
        paper_x, paper_y = 88-9*rise,84-17*rise
        fill(p,paper_x,paper_y,11,8,PAPER)
        paw(p,paper_x+8,paper_y+4,8,8)
    elif action == 16:
        paw(p,83+6*wave,66-8*dash,14,16)
        step(p,[(103,58),(107,52),(106,47)],PURPLE,2)
        step(p,[(110,59),(114,51)],PURPLE,1)
    elif action == 17:
        paw(p,84+9*rise,74-19*rise,16,18)
        if rise>.55:
            spark(p,107,49,GOLD,7)
    elif action == 20:
        paw(p,29+wave*3,63-dash*10)
        paw(p,92-wave*3,63-dash*10)
        for x in (26,100):
            oval(p,x,48-dash*8,12,12,PURPLE,GOLD)
            spark(p,x+6,54-dash*8,PAPER,2)
    elif action == 21:
        x = 72+26*phase
        oval(p,x,86,20,20,INK,"#c4a3df")
        step(p,[(x+4,92),(x+10+wave*4,95),(x+15,100)],"#8468a1",2)
        paw(p,69+12*rise,86)
    elif action == 22:
        y = 88-24*rise
        poly(p,[(27,y),(32,y+18),(95,y+18),(101,y)],INK)
        poly(p,[(30,y+2),(35,y+16),(93,y+16),(98,y+2)],"#bf9b7d")
        fill(p,29,y+3,70,3,"#dec0a1")
        fill(p,62,y+4,6,13,"#9e795f")
        if rise>.65:
            paw(p,38,y-6,10,8)
            paw(p,78,y-6,10,8)
    elif action == 24:
        paw(p,78+13*rise,80-24*rise)
        if phase<.57:
            oval(p,102,49-8*phase,17,16,BLUE,"#dad4ec")
            fill(p,105,51-8*phase,4,2,PAPER)
        else:
            for dx,dy in [(-7,0),(0,-7),(5,6),(6,-3)]:
                spark(p,109+dx*(1+phase),47+dy*(1+phase),BLUE,2)
    elif action == 28:
        paw(p,34+17*dash,79-5*dash)
        paw(p,77-17*dash,79-5*dash)
        if dash>.65:
            spark(p,62,78,GOLD,5)
    elif action == 29:
        oval(p,43,85,41,18,INK,"#bb827b")
        oval(p,43,79,41,14,INK,"#e3c6a8")
        for x in (49,62,75):
            step(p,[(x,91),(x+3,100)],PAPER,1)
        for x,t in ((44,wave),(78,-wave)):
            paw(p,x,73-t*8,10,9)
            step(p,[(x+6,76-t*8),(x+10,84-t*2)],"#896148",2)
    elif action in (31,32,33,34,35):
        if action == 31:
            file_icon(p,95+8*rise,79)
            paw(p,79+13*rise,80)
            if rise>.6:
                spark(p,103,75,PURPLE,4)
        elif action == 32:
            file_icon(p,55,32-18*rise)
            paw(p,39,55-10*rise)
            paw(p,77,55-10*rise)
        elif action == 33:
            file_icon(p,51,85,27,21)
            paw(p,35,70+10*rise,12,10)
            paw(p,78,70+10*rise,12,10)
        elif action == 34:
            file_icon(p,34+25*rise,45,40,57)
        else:
            file_icon(p,68+30*phase,74+7*phase)
            paw(p,64+15*phase,84)
            if phase>.55:
                spark(p,103,77,GOLD,3)
    elif action == 36:
        x,y=78,22-4*rise
        oval(p,x,y,39,22,INK,"#ece3f7")
        poly(p,[(x+9,y+18),(x+4,y+29),(x+19,y+21)],INK)
        poly(p,[(x+10,y+17),(x+8,y+25),(x+17,y+19)],"#ece3f7")
        for k in range(1+int(phase*4)%3):
            fill(p,x+9+k*9,y+10,3,3,PURPLE)
    elif action == 38:
        eyes(p,"happy")
        heart(p,53,72-35*rise,3)
        heart(p,90,49-15*rise,1)
        paw(p,49,86-3*rise)
        paw(p,71,86-3*rise)
    elif action == 40:
        for cx,cy,color in [(25,44,GOLD),(102,34,PURPLE),(76,23,BLUE)]:
            for k in range(6):
                a=k*pi/3
                r=3+16*rise
                spark(p,cx+cos(a)*r,cy+sin(a)*r,color,1 if k%2 else 2)
        mouth(p,14,8)


if __name__ == "__main__":
    destination = ASSETS / "actions"
    destination.mkdir(exist_ok=True)
    for action in range(1,41):
        sheet = QImage(W*4,H*4,QImage.Format_ARGB32)
        sheet.fill(Qt.transparent)
        painter = QPainter(sheet)
        for index in range(COUNT):
            painter.drawImage((index%4)*W, (index//4)*H, render(action,index))
        painter.end()
        if not sheet.save(str(destination / f"{action:02}.png")):
            raise RuntimeError(action)
    print("Baked 40 sequences with 16 frames each")

