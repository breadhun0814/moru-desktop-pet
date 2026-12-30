"""Original, layered pixel animation previews for 30 proposed Moru actions."""
from __future__ import annotations

import base64
import json
import math
from pathlib import Path
import struct
import sys
import zlib
from zipfile import ZIP_DEFLATED, ZipFile

WORK = Path(__file__).resolve().parent
sys.path.insert(0, str(WORK / "runtime/pdf"))
from PIL import Image, ImageDraw, ImageFont

OUT = WORK.parent / "outputs/moru-new-actions"
W, H, N = 128, 112, 24
INK, DARK, SHADE, FUR, LIGHT = "#3a2934", "#604954", "#876b77", "#aa929b", "#c8afb2"
CREAM, PAW, EAR, NOSE = "#f7e5d9", "#d8bdb6", "#cb899b", "#dd94a1"
PURPLE, LILAC, GOLD, BLUE, MINT, CORAL = "#876bb3", "#c3ade7", "#edba68", "#78b6c9", "#83bdab", "#d68490"

GROUPS = ["관찰", "놀이", "표정", "생활 소품", "몸짓"]
TITLES = [
    "꽃향기 킁킁", "소리 쪽으로 귀 돌리기", "반딧불 따라보기", "돋보기 들여다보기", "커튼 뒤에서 빼꼼", "별자리 바라보기",
    "종이비행기 날리기", "종이배 띄우기", "털실 풀기", "도미노 쓰러뜨리기", "팽이 돌리기", "연 날리기",
    "한쪽 눈 윙크", "장난스럽게 메롱", "볼 빵빵하게 부풀리기", "조용히 쉿", "생각하다 번뜩", "못 본 척 곁눈질",
    "실로폰 두드리기", "사진 찍기", "화분에 물 주기", "봉투 열기", "작은 등 켜기", "우산 펼치기",
    "앞발 접고 식빵 자세", "옆으로 데굴", "깜짝 뒤로 한 발", "낮은 턱에서 내려오기", "발끝으로 살짝 일어서기", "담요 끌어 덮기",
]
NOTES = [
    "고개를 꽃 쪽에 내밀고 두 번 킁킁", "양쪽 귀가 서로 다른 박자로 소리 찾기", "눈이 먼저 움직이고 고개가 뒤따라가기", "한쪽 눈을 가리지 않게 렌즈 들어 올리기", "눈과 얼굴이 조금씩 나타나는 엿보기", "고개를 천천히 들고 별자리 눈으로 잇기",
    "앞발에서 날개가 떠난 뒤 부드럽게 활공", "물결을 타고 배가 고개를 까딱", "한쪽 앞발로 실을 당기고 다른 쪽으로 지지", "모루가 민 첫 조각부터 순서대로 쓰러짐", "앞발로 돌린 팽이가 흔들리다 천천히 멈춤", "늘어진 줄이 팽팽해지고 연이 좌우로 흔들림",
    "한쪽만 먼저 감겼다가 양쪽 눈 높이로 복귀", "작은 혀가 짧게 나왔다 들어가기", "입은 작게 유지하고 볼만 부풀었다 풀림", "한쪽 앞발을 입 아래에 대고 살며시 내리기", "시선이 멈췄다가 작은 전구가 켜짐", "몸은 그대로 두고 시선만 옮겼다가 돌아오기",
    "번갈아 들어 올린 앞발이 서로 다른 음을 두드림", "셔터를 누르고 한 박자 뒤 사진이 나타남", "물이 도착한 뒤 잎이 위로 고개를 듦", "봉투에서 카드가 조금씩 올라옴", "발이 스위치에 닿은 뒤 따뜻한 빛이 들어옴", "우산살이 한 칸씩 펴지고 물방울이 가장자리로 떨어짐",
    "앞발을 차례로 몸 아래 접어 넣고 몸이 내려앉음", "옆구리가 닿은 상태로 기울었다가 천천히 복귀", "앞발을 교대로 디디며 몸이 짧게 후퇴", "앞발 접촉 지점을 고정하고 몸의 눌림만 복원", "발끝으로 몸을 올리고 다시 같은 자리에 내림", "앞발로 끝을 당긴 담요가 몸을 덮음",
]


def mix(a, b, t):
    return a + (b - a) * t


def key(t, *points):
    for (a, x), (b, y) in zip(points, points[1:]):
        if t <= b:
            u = max(0, (t - a) / (b - a))
            return mix(x, y, u * u * (3 - 2 * u))
    return points[-1][1]


def xy(x, y):
    return round(x), round(y)


def poly(d, points, fill, outline=None):
    d.polygon([xy(*p) for p in points], fill=fill, outline=outline)


def line(d, points, fill, width=1):
    d.line([xy(*p) for p in points], fill=fill, width=width)


def box(d, x, y, w, h, fill, outline=None, radius=2):
    d.rounded_rectangle((round(x), round(y), round(x+w-1), round(y+h-1)), radius=radius, fill=fill, outline=outline)


def dot(d, x, y, r, fill, outline=None):
    d.ellipse((round(x-r), round(y-r), round(x+r), round(y+r)), fill=fill, outline=outline)


def spark(d, x, y, radius=3, color=GOLD):
    poly(d, [(x,y-radius),(x+1,y-1),(x+radius,y),(x+1,y+1),
             (x,y+radius),(x-1,y+1),(x-radius,y),(x-1,y-1)], color)


def strokes(d, x, y, count=3, color=LILAC):
    for index in range(count):
        line(d, [(x+3*index, y+3*index), (x+5+4*index, y+3*index-3)], color)


def paw(d, end, shoulder=None, *, dark=False):
    x, y = end
    skin = LIGHT if dark else PAW
    if shoulder is not None:
        sx, sy = shoulder
        line(d, [(sx,sy),(x,y-2)], INK, 11)
        line(d, [(sx,sy-1),(x,y-2)], SHADE if dark else FUR, 7)
        line(d, [(sx-1,sy-3),(x-1,y-2)], LIGHT, 2)
    poly(d, [(x-6,y+1),(x-6,y-3),(x-3,y-6),(x+2,y-6),
             (x+5,y-4),(x+6,y),(x+5,y+3),(x-4,y+3)], skin, INK)
    line(d, [(x-4,y-3),(x-2,y-4),(x+1,y-4)], CREAM)
    for shift in (-2, 1):
        line(d, [(x+shift,y+1),(x+shift,y+2)], SHADE)


def eye(d, x, y, style, gaze, *, far=False):
    width = 13 if far else 15
    if style in {"blink", "wink", "happy"}:
        sign = -1 if style == "happy" else 1
        line(d, [(x-6,y),(x-3,y+2*sign),(x+2,y+3*sign),(x+5,y+sign),(x+7,y)], INK, 2)
        return
    if style == "soft":
        line(d, [(x-6,y-1),(x-2,y+2),(x+3,y+2),(x+6,y)], INK, 2)
        return
    height = 10 if style == "wide" else 8
    left, right = x-width//2, x+width//2
    poly(d, [(left,y),(left+3,y-4),(right-3,y-4),(right,y-1),(right-1,y+3),
             (right-4,y+height-4),(left+4,y+height-4),(left+1,y+3)], INK)
    poly(d, [(left+2,y),(left+4,y-2),(right-4,y-2),(right-2,y),(right-3,y+2),
             (right-5,y+height-5),(left+5,y+height-5),(left+3,y+2)], CREAM)
    pupil = x + round(max(-2, min(2, gaze)))
    box(d, pupil-2,y-2,6,6, DARK, radius=2)
    box(d, pupil,y-2,3,5, INK, radius=1)
    d.point(xy(pupil-1,y-1), fill="#fff7ec")


def cat(x=0, y=0, *, gaze=0, blink="open", mouth="smile", lean=0, ears=0, squat=0,
        left=None, right=None, tuck=(0,0), tail=0, puff=0, turn=False):
    """The cat is built from fresh contours, with two independent front legs."""
    image = Image.new("RGBA", (W,H))
    d = ImageDraw.Draw(image)
    x, y, lean, ears, squat, puff = [round(n) for n in (x,y,lean,ears,squat,puff)]

    def q(points, *, head=False, torso=False):
        return [(a+x+(lean if head else 0),
                 b+y+(squat if head else squat*max(0,min(1,(94-b)/28)) if torso else 0)) for a,b in points]

    # The tail sits behind the haunch, and bends independently at the tip.
    tail_points = q([(82,92),(94,93),(103,88),(105+tail,80-abs(tail)),(102+tail,75-abs(tail))])
    for width, tone, rise in ((13,INK,0),(9,SHADE,0),(3,LIGHT,-3)):
        points = [(a,b+rise) for a,b in tail_points]
        line(d, points, tone, width)
        dot(d, *points[-1], width//2, tone)

    poly(d,q([(40,92),(41,73),(51,63),(69,60),(83,64),(91,71),(96,82),
              (95,92),(91,98),(82,102),(47,102),(41,99),(37,96)],torso=True),INK)
    poly(d,q([(41,93),(44,74),(52,66),(69,63),(82,66),(89,73),(93,82),
              (92,91),(88,97),(80,100),(47,100),(41,97)],torso=True),SHADE)
    poly(d,q([(44,85),(47,74),(54,67),(70,65),(81,69),(89,76),(91,85),
              (87,92),(80,96),(55,96),(47,91)],torso=True),FUR)
    line(d,q([(66,66),(77,67),(85,72),(88,77)],torso=True),LIGHT,2)
    poly(d,q([(80,83),(85,83),(89,86),(89,91),(86,94),(80,94),(82,91),(82,87)]),SHADE)
    poly(d,q([(68,86),(74,83),(80,84),(84,88),(83,95),(79,99),(69,99),(65,96)]),INK)
    poly(d,q([(69,87),(75,85),(80,87),(82,90),(80,96),(77,97),(69,97),(67,95)]),LIGHT)
    line(d,q([(73,95),(73,97)]),SHADE)
    line(d,q([(76,95),(76,97)]),SHADE)

    for cx, tip, side in ((42,28,1),(69,23,-1)):
        ear_x = cx + ears*side
        poly(d,q([(cx-11,49),(cx-11,36),(ear_x-7,tip+2),(ear_x-4,tip),
                  (ear_x+1,tip+1),(cx+11,42),(cx+11,48)],head=True),INK)
        poly(d,q([(cx-9,46),(cx-9,37),(ear_x-6,tip+4),(ear_x-3,tip+2),
                  (cx+8,43),(cx+8,47)],head=True),DARK if side<0 else SHADE)
        poly(d,q([(cx-6,44),(cx-7,38),(ear_x-4,tip+7),(cx+5,43)],head=True),EAR)
        line(d,q([(cx-7,35),(ear_x-4,tip+5)],head=True),LIGHT)

    poly(d,q([(30,55),(36,47),(47,42),(60,40),(72,43),(81,49),(86,57),
              (86+puff,69),(82+puff,77),(74,83),(61,86),(44,85),(32-puff,79),
              (25-puff,70),(26-puff,62)],head=True),INK)
    poly(d,q([(32,55),(39,48),(48,44),(60,42),(71,45),(79,50),(83,58),
              (83+puff,69),(80+puff,76),(72,81),(60,84),(44,82),(34-puff,77),
              (28-puff,69),(29-puff,62)],head=True),SHADE)
    poly(d,q([(31-puff,62),(36,54),(44,48),(53,46),(66,45),(75,49),(81,57),
              (81+puff,68),(76+puff,75),(68,80),(53,81),(41,79),(32-puff,73)],head=True),FUR)
    line(d,q([(31,60),(34,55),(40,49),(46,47),(52,46)],head=True),LIGHT,2)
    for (a,b) in ((53,45),(57,43),(61,43)):
        line(d,q([(a,b),(a-1,b+4)],head=True),SHADE,2)
    for a,b,c in ((30,69,7),(31,73,5),(76,68,7),(77,72,5)):
        line(d,q([(a,b),(a+c,b-1)],head=True),CREAM,2)

    eye_l, eye_r = ("wink", "open") if blink == "wink" else (blink,blink)
    for (ex,ey), style, far in zip(q([(43,63),(67,61)], head=True),(eye_l,eye_r),(False,True)):
        eye(d,ex,ey,style,gaze,far=far)
    nose_x, nose_y = q([(54,69)],head=True)[0]
    poly(d, [(nose_x-3,nose_y),(nose_x+3,nose_y),(nose_x+1,nose_y+3),(nose_x-1,nose_y+3)],NOSE)
    if mouth in {"tongue", "o", "puff"}:
        r = 1 if mouth == "puff" else 3
        dot(d,nose_x,nose_y+6,r,INK)
        if mouth == "tongue":
            box(d,nose_x-1,nose_y+6,4,6,EAR,INK,radius=2)
    else:
        line(d,[(nose_x-6,nose_y+4),(nose_x-4,nose_y+6),(nose_x-2,nose_y+6),
                (nose_x,nose_y+4),(nose_x+2,nose_y+6),(nose_x+4,nose_y+6),(nose_x+6,nose_y+4)],INK)

    for index, (end, root, position) in enumerate(((left,(43,84),(43,99)),(right,(57,86),(57,99)))):
        if end is not None:
            paw(d,(end[0]+x,end[1]+y),(root[0]+x,root[1]+y+squat//2),dark=index==0)
        elif tuck[index] < .96:
            px, py = position
            paw(d,(px+x+(4 if index==0 else -3)*tuck[index],py+y),dark=index==0)
    return image.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if turn else image


def stem(d, x, y, bend=0, color=CORAL):
    line(d,[(x,y+18),(x+1,y+7),(x+bend,y)],"#578674",2)
    poly(d,[(x+1,y+13),(x-5,y+10),(x-7,y+5),(x-2,y+7)],MINT,"#578674")
    poly(d,[(x+1,y+14),(x+5,y+9),(x+8,y+9),(x+6,y+14)],MINT,"#578674")
    for dx,dy in ((-4,0),(0,-4),(4,0),(0,4)):
        dot(d,x+bend+dx,y+dy,3,color,"#a25b73")
    dot(d,x+bend,y,2,GOLD,"#af7648")


def music(d, x, y, color=PURPLE):
    line(d,[(x,y+7),(x,y),(x+5,y+1),(x+5,y+3)],color,2)
    dot(d,x-2,y+7,2,color)


def lamp(d, lit):
    if lit:
        poly(d,[(89,65),(114,65),(122,95),(81,95)],"#ffebba")
    box(d,93,98,23,4,DARK,INK)
    line(d,[(104,69),(104,98)],INK,4)
    line(d,[(103,72),(103,97)],GOLD)
    poly(d,[(95,53),(112,53),(118,70),(90,70)],GOLD if lit else PURPLE,INK)
    poly(d,[(97,55),(110,55),(113,66),(94,66)],CREAM if lit else LILAC)
    line(d,[(91,69),(117,69)],"#af7648",2)


def render(number, frame):
    t = frame / (N-1)
    back, front = (Image.new("RGBA",(W,H)) for _ in range(2))
    b, f = ImageDraw.Draw(back), ImageDraw.Draw(front)
    pulse = key(t,(0,0),(.15,0),(.36,1),(.74,1),(1,0))
    motion = math.sin(t*math.pi)
    opts = {"tail": round(2*math.sin(2*math.pi*t))}
    n = number - 41

    if n == 0:
        sniff = max(0,math.sin(t*math.pi*10))*pulse
        opts.update(x=8,lean=-5*pulse,squat=3+3*sniff,gaze=-2,blink="soft" if sniff>.5 else "open")
        stem(f,23,73,-2*sniff)
        if .24<t<.74:
            line(f,[(29,67),(32,64),(35,64)],CREAM)
            line(f,[(31,72),(35,70)],LILAC)

    elif n == 1:
        swivel=key(t,(0,0),(.24,-4),(.43,-2),(.63,4),(.82,3),(1,0))
        opts.update(ears=swivel,lean=swivel/2,gaze=swivel/2)
        if .15<t<.43: strokes(f,15,40,color=BLUE)
        if .53<t<.86: strokes(f,103,38,color=GOLD)

    elif n == 2:
        fx=key(t,(0,20),(.28,27),(.5,63),(.74,99),(1,110))
        fy=42-17*math.sin(math.pi*t)+4*math.sin(t*12)
        opts.update(lean=key(t,(0,-3),(.3,-2),(.63,2),(1,4)),gaze=(fx-60)/15,blink="wide" if .23<t<.75 else "open")
        spark(f,fx,fy,5,"#f7de9a")
        dot(f,fx,fy,1,"#fff4c2")
        dot(f,fx-5,fy+3,1,GOLD)
        dot(f,fx-10,fy+4,1,"#c6a170")

    elif n == 3:
        x,y=33+11*pulse,87-26*pulse
        opts.update(x=7,lean=-2*pulse,gaze=-2,left=(x-6,y+7) if pulse>.07 else None)
        leaf=[(19,91),(14,86),(13,80),(21,82),(26,87),(27,94)]
        poly(f,leaf,MINT,"#578674")
        line(f,[(15,82),(25,91)],"#578674")
        line(f,[(x+3,y+9),(x+12,y+18)],INK,5)
        line(f,[(x+3,y+9),(x+12,y+18)],GOLD,2)
        f.ellipse((round(x-9),round(y-9),round(x+9),round(y+9)),outline=INK,width=3)
        f.arc((round(x-6),round(y-6),round(x+6),round(y+6)),205,325,fill=BLUE,width=2)

    elif n == 4:
        opts.update(x=key(t,(0,-9),(.22,-8),(.48,8),(.74,8),(1,-9)),gaze=2,blink="wide")
        edge=key(t,(0,60),(.25,58),(.52,45),(.74,45),(1,60))
        poly(f,[(10,27),(edge+1,27),(edge-5,50),(edge-2,72),(edge-7,96),(10,103)],PURPLE,INK)
        for shift in (8,17,25):
            line(f,[(10+shift,29),(11+shift,53),(14+shift,72),(12+shift,98)],LILAC,2)
        line(f,[(9,27),(edge+5,27)],DARK,3)
        dot(f,edge+5,27,2,GOLD)

    elif n == 5:
        opts.update(squat=-3*pulse,gaze=key(t,(0,-2),(.5,0),(1,2)),blink="wide" if pulse>.6 else "open")
        points=[(32,23),(53,15),(76,19),(93,12)]
        for i,(x,y) in enumerate(points):
            if t>.10+i*.11:
                spark(b,x,y,2+(i%2),GOLD)
                if i:
                    line(b,[points[i-1],(x,y)],"#ad95cb")

    elif n == 6:
        release=.37
        flight=max(0,(t-release)/(1-release))
        x=73+43*flight
        y=81-55*math.sin(flight*math.pi/1.68)-12*pulse*(1-flight)
        opts.update(lean=3*pulse,gaze=2,right=(73,93-17*pulse) if .12<t<.53 else None)
        poly(f,[(x-8,y),(x+8,y-6),(x+5,y+6),(x+1,y+1),(x-3,y+4)],CREAM,INK)
        line(f,[(x-7,y),(x+5,y-4),(x+1,y+1)],PURPLE)
        if flight>.14: strokes(f,x-15,y+7,2,PURPLE)

    elif n == 7:
        opts.update(x=-6,lean=4*pulse,gaze=2,right=(69,92-9*pulse) if .24<t<.60 else None)
        x,y=85+22*motion,96+2*math.sin(t*15)
        for dy in (2,6):
            line(f,[(70+dy,y+dy),(80+dy,y+dy-1),(96+dy,y+dy),(114,y+dy-1)],BLUE)
        poly(f,[(x-10,y),(x+10,y),(x+6,y+6),(x-6,y+6)],PURPLE,INK)
        poly(f,[(x-5,y),(x,y-10),(x+5,y)],CREAM,INK)

    elif n == 8:
        x,y=33-9*pulse,96
        opts.update(x=7,gaze=-2,left=(31-7*pulse,99-10*pulse) if .13<t<.87 else None)
        line(f,[(x+2,y),(28,y-6),(35,y-5),(39,y-2),(47,y-5)],PURPLE)
        dot(f,x,y-5,9,CORAL,INK)
        for offset in (-4,0,4):
            line(f,[(x-6,y-8+offset),(x,y-10+offset),(x+6,y-7+offset)],"#a45d78")
        line(f,[(x-6,y-7),(x-2,y-11),(x+3,y-11)],CREAM)

    elif n == 9:
        push=key(t,(0,0),(.30,0),(.45,1),(.71,0),(1,0))
        opts.update(x=-8,gaze=2,right=(68+7*push,96-10*push) if push>.02 else None)
        for i in range(4):
            x=79+i*11
            angle=key(t,(0,0),(.36+i*.075,0),(.56+i*.075,1),(1,1))
            top=(x+angle*7,89+angle*12)
            poly(f,[(x-2,102),(x+2,102),(top[0]+2,top[1]),(top[0]-2,top[1])],(LILAC,GOLD,MINT,CORAL)[i],INK)
            dot(f,top[0],top[1]+3,1,CREAM)

    elif n == 10:
        opts.update(x=-7,gaze=2,right=(69,88) if .18<t<.36 else None)
        u=max(0,t-.25)
        x,y=88+4*math.sin(u*6),100
        wobble=math.sin(u*36)*min(4,u*8)
        poly(f,[(x-11,y-8),(x+wobble,y-12),(x+11,y-8),(x+4,y-4),(x,y),(x-4,y-4)],BLUE,INK)
        line(f,[(x-6,y-7),(x+5,y-7)],CREAM,2)
        line(f,[(x+wobble,y-12),(x+wobble,y-17)],DARK,2)
        if .3<t<.82: line(f,[(x-13,y-3),(x-9,y),(x+9,y),(x+14,y-3)],PURPLE)

    elif n == 11:
        x,y=91+12*math.sin(2*math.pi*t),32-13*motion
        opts.update(x=-6,gaze=2,right=(69,90-8*pulse) if pulse>.08 else None)
        line(f,[(62,86-8*pulse),(73,76),(x-14,y+23),(x,y+8)],SHADE)
        poly(f,[(x,y-10),(x+9,y),(x,y+10),(x-8,y)],CORAL,INK)
        poly(f,[(x,y-8),(x,y+8),(x-7,y)],GOLD)
        line(f,[(x,y+10),(x+3,y+16),(x+1,y+20)],PURPLE)
        for k in range(2): poly(f,[(x+k,y+12+5*k),(x+6,y+14+5*k),(x,y+17+5*k)],LILAC)

    elif n == 12:
        opts.update(blink="wink" if .28<t<.70 else "open",lean=-2*pulse,gaze=1)
        if .39<t<.64: spark(f,24,51,4)

    elif n == 13:
        opts.update(mouth="tongue" if .32<t<.72 else "smile",blink="happy" if .31<t<.77 else "open",lean=2*pulse)
        if .39<t<.67: strokes(f,86,52,2,CORAL)

    elif n == 14:
        opts.update(puff=round(5*pulse), mouth="puff" if pulse>.18 else "smile",blink="soft" if pulse>.85 else "open")
        if .71<t<.91:
            line(f,[(71,80),(76,78),(80,79),(83,77)],BLUE)

    elif n == 15:
        opts.update(left=(50,100-22*pulse) if pulse>.045 else None,blink="soft" if pulse>.5 else "open",mouth="o" if pulse>.5 else "smile")
        if .40<t<.66:
            line(f,[(76,49),(79,51),(79,56)],LILAC,2)
            line(f,[(84,47),(88,51),(88,58)],PURPLE,2)

    elif n == 16:
        opts.update(gaze=-2 if t<.46 else 1,blink="soft" if .14<t<.48 else "wide" if .48<t<.82 else "open",lean=-2*pulse)
        if .20<t<.48:
            for i in range(3): dot(f,75+i*6,33,1,PURPLE)
        if .48<t<.91:
            dot(f,92,31,7,GOLD,INK)
            box(f,89,35,7,7,SHADE,INK)
            line(f,[(90,34),(93,30),(95,34)],CREAM)
            spark(f,106,29,3)
            spark(f,78,20,2)

    elif n == 17:
        opts.update(gaze=key(t,(0,0),(.22,0),(.40,-2),(.63,-2),(.79,2),(1,0)),blink="blink" if .65<t<.73 else "open")
        if .41<t<.62:
            line(f,[(90,61),(94,61),(97,60)],PURPLE)

    elif n == 18:
        swing=max(0,math.sin(t*math.pi*6))*pulse
        other=max(0,-math.sin(t*math.pi*6))*pulse
        opts.update(x=-8,left=(50,96-16*swing) if swing>.05 else None,right=(68,96-17*other) if other>.05 else None,gaze=1)
        box(f,47,96,57,9,DARK,INK)
        for i, color in enumerate((CORAL,GOLD,MINT,BLUE,LILAC)):
            x=49+i*10
            box(f,x,98-i,9,7+2*i,color,INK)
            f.point((x+3,100-i),fill=CREAM)
        if .25<t<.81: music(f,92,52-17*pulse)

    elif n == 19:
        opts.update(left=(45,100-12*pulse) if pulse>.05 else None,right=(69,100-12*pulse) if pulse>.05 else None,blink="blink" if .46<t<.56 else "open")
        y=91-13*pulse
        box(f,47,y,25,17,DARK,INK)
        box(f,53,y-3,11,5,PURPLE,INK)
        dot(f,60,y+9,6,BLUE,INK)
        dot(f,60,y+9,3,"#46758b",CREAM)
        f.point(xy(51,y+3),fill=GOLD)
        if .48<t<.59: spark(f,77,y-8,8,CREAM)
        if .60<t<.94:
            box(f,89,87-18*pulse,15,18,CREAM,INK)
            box(f,92,90-18*pulse,9,10,LILAC)

    elif n == 20:
        opts.update(x=-12,lean=3*pulse,gaze=2,right=(71,92-13*pulse) if pulse>.07 else None)
        stem(f,104,68,-3*(1-pulse),GOLD)
        poly(f,[(93,88),(114,88),(111,103),(97,103)],CORAL,INK)
        box(f,92,87,23,5,"#c77781",INK)
        x,y=73,88-10*pulse
        box(f,x,y,16,10,BLUE,INK)
        poly(f,[(x+13,y+4),(x+24,y+1),(x+24,y+4),(x+14,y+9)],BLUE,INK)
        if .34<t<.78:
            for i in range(3):
                dy=(t*34+i*4)%12
                line(f,[(96+i*3,77+dy),(96+i*3,79+dy)],BLUE)

    elif n == 21:
        opts.update(left=(47,96-8*pulse) if pulse>.06 else None,right=(70,96-10*pulse) if pulse>.06 else None,blink="soft" if pulse>.8 else "open")
        y=91-7*pulse
        box(f,46,y,29,16,"#e7c3a5",INK)
        poly(f,[(46,y+2),(59,y-12*pulse),(74,y+2)],GOLD,INK)
        box(f,51,y-13*pulse,20,11,CREAM,INK)
        for i in range(2): line(f,[(55,y+4+3*i-13*pulse),(67,y+4+3*i-13*pulse)],PURPLE)
        poly(f,[(47,y+3),(59,y+8),(74,y+3),(74,y+14),(47,y+14)],"#e7c3a5",INK)

    elif n == 22:
        lit=.48<t<.93
        lamp(b,lit)
        reach=key(t,(0,0),(.18,0),(.47,1),(.7,0),(1,0))
        opts.update(x=-7,gaze=2,right=(64+17*reach,99-17*reach) if reach>.05 else None)
        line(b,[(114,72),(112,86),(104,98),(84,98),(76,91),(74,83)],DARK)
        dot(f,74,82,2,GOLD if lit else LILAC,INK)
        if lit: spark(f,119,47,3,GOLD)

    elif n == 23:
        radius=key(t,(0,5),(.21,5),(.43,34),(.8,34),(1,5))
        opts.update(right=(68,95-11*pulse) if pulse>.05 else None,blink="soft" if .47<t<.65 else "open")
        line(f,[(66,34),(66,84),(63,87)],DARK,2)
        poly(f,[(66-radius,45),(66-radius*.72,39),(66-radius*.38,32),(66,29),(66+radius*.38,32),
                (66+radius*.72,39),(66+radius,45),(66+radius*.44,43),(66,46),(66-radius*.44,43)],PURPLE,INK)
        poly(f,[(66-radius*.73,40),(66-radius*.38,33),(66,30),(66-radius*.15,40),(66-radius*.44,42)],LILAC)
        line(f,[(66,30),(66+radius*.2,35),(66+radius*.44,42)],LILAC)
        if .43<t<.9:
            for i in range(5):
                x=18+20*i
                yy=18+(frame*5+11*i)%42
                line(b,[(x,yy),(x-2,yy+5)],BLUE)

    elif n == 24:
        left_tuck=key(t,(0,0),(.22,0),(.48,1),(.8,1),(1,0))
        right_tuck=key(t,(0,0),(.36,0),(.59,1),(.8,1),(1,0))
        opts.update(squat=8*pulse,tuck=(left_tuck,right_tuck),blink="happy" if .39<t<.89 else "open")

    elif n == 25:
        opts.update(blink="happy" if pulse>.5 else "open",tuck=(.3*pulse,.6*pulse))

    elif n == 26:
        move=key(t,(0,0),(.30,0),(.72,-16),(1,-16))
        step=max(0,math.sin(t*math.pi*6))*4*pulse
        other=max(0,-math.sin(t*math.pi*6))*4*pulse
        opts.update(x=move,gaze=2,blink="wide" if t<.68 else "open",left=(45,99-step) if step>.6 else None,
                    right=(58,99-other) if other>.6 else None)
        if .25<t<.50: strokes(f,95,47,2,GOLD)

    elif n == 27:
        travel=key(t,(0,-5),(.28,-5),(.60,10),(1,10))
        drop=key(t,(0,-14),(.29,-14),(.59,0),(1,0))
        squash=key(t,(0,0),(.58,0),(.65,8),(.82,0),(1,0))
        opts.update(x=travel,y=drop,squat=squash,blink="soft" if .54<t<.73 else "open",gaze=2)
        if .26<t<.59:
            stride=math.sin((t-.26)/.33*math.pi)
            opts.update(left=(43-7*stride,99-8*stride),right=(57+4*stride,99-3*stride))
        box(b,13,88,41,14,"#af8292",INK,3)
        line(b,[(15,89),(51,89)],LIGHT,2)
        line(b,[(17,98),(37,98)],DARK)
        if .6<t<.72:
            for x in (84,92,99): dot(f,x,100-(t-.6)*30,1,"#b6a2ba")

    elif n == 28:
        lift=key(t,(0,0),(.20,0),(.47,10),(.67,10),(1,0))
        # The face and chest rise above the stationary foot sprites.
        opts.update(squat=-lift,gaze=1,blink="wide" if pulse>.6 else "open")
        if .4<t<.7: spark(f,65,16,3,LILAC)

    elif n == 29:
        x=84-19*pulse
        y=84-14*pulse
        opts.update(squat=7*pulse,right=(68,95-16*pulse) if pulse>.07 else None,
                    tuck=(0,.5*pulse),blink="blink" if .45<t<.86 else "soft")
        poly(f,[(x-12,y+6),(x-3,y),(x+16,y+5),(x+28,y+17),(x+20,y+24),
                (x-11,y+25),(x-20,y+20)],LILAC,INK)
        poly(f,[(x-18,y+19),(x-11,y+17),(x+15,y+17),(x+24,y+14),(x+20,y+23),(x-11,y+24)],PURPLE)
        line(f,[(x-11,y+7),(x-4,y+2),(x+12,y+6)],CREAM,2)
        for cx,cy in ((x-4,y+10),(x+8,y+14),(x+15,y+10)):
            spark(f,cx,cy,2,GOLD)

    body = cat(**opts)
    if n == 25:
        # Tilt around the silhouette's contact point, then snap its lowest pixel back to the floor.
        tilt=key(t,(0,0),(.19,0),(.49,-60),(.71,-60),(1,0))
        if abs(tilt) > .5:
            silhouette=body.crop(body.getbbox()).rotate(tilt,Image.Resampling.NEAREST,expand=True)
            crop=silhouette.getbbox()
            silhouette=silhouette.crop(crop)
            body=Image.new("RGBA",(W,H))
            body.alpha_composite(silhouette,(round(63-silhouette.width/2),103-silhouette.height))
    return back,body,front


def duration(frame):
    return 150 if frame == 0 else 460 if frame == N-1 else 72


def ase_chunk(kind, body):
    return struct.pack("<IH", len(body)+6, kind) + body


def ase_string(value):
    text = value.encode("utf-8")
    return struct.pack("<H",len(text))+text


def aseprite(frames):
    packed = []
    for index, layers in enumerate(frames):
        chunks = []
        if index == 0:
            for title in ("뒤 소품 · Back", "새 모루 · Moru", "앞 소품 · Front"):
                spec = struct.pack("<6HB",3,0,0,0,0,0,255) + bytes(3)
                chunks.append(ase_chunk(0x2004, spec+ase_string(title)))
        for layer, image in enumerate(layers):
            bounds = image.getbbox()
            if bounds is None:
                continue
            cropped = image.crop(bounds)
            cel = struct.pack("<HhhBHh",layer,bounds[0],bounds[1],255,2,0) + bytes(5)
            cel += struct.pack("<HH",*cropped.size) + zlib.compress(cropped.tobytes())
            chunks.append(ase_chunk(0x2005,cel))
        data = b"".join(chunks)
        packed.append(struct.pack("<IHHHHI",len(data)+16,0xF1FA,len(chunks),duration(index),0,0)+data)
    header = bytearray(128)
    struct.pack_into("<I5HI",header,0,128+sum(map(len,packed)),0xA5E0,len(frames),W,H,32,1)
    struct.pack_into("<H",header,18,72)
    header[34:36] = bytes((1,1))
    return bytes(header) + b"".join(packed)


def gallery(data):
    template = (WORK / "moru-new-actions-gallery.html").read_text(encoding="utf-8")
    (OUT / "모루-새-행동-30가지.html").write_text(template.replace("__MORU_DATA__",json.dumps(data,ensure_ascii=False)),encoding="utf-8")


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT / "편집원본").mkdir(exist_ok=True)
    (OUT / "스프라이트시트").mkdir(exist_ok=True)
    data = []
    poster = Image.new("RGB", (1420, 1088), "#f3ede9")
    draw = ImageDraw.Draw(poster)
    face = ImageFont.truetype("C:/Windows/Fonts/malgun.ttf",17)
    bold = ImageFont.truetype("C:/Windows/Fonts/malgunbd.ttf",35)
    draw.text((40,20),"모루 · 새로 그린 행동 30가지",font=bold,fill="#392a38")
    draw.text((42,70),"41–70  /  5가지 주제  /  움직임은 HTML 미리보기에서 확인",font=face,fill="#69596a")
    checks = []
    for index,title in enumerate(TITLES):
        number = 41+index
        frames = [render(number,i) for i in range(N)]
        images = [Image.alpha_composite(Image.alpha_composite(back,body),front) for back,body,front in frames]
        assert len({image.tobytes() for image in images}) >= 8, title
        for image in images:
            left,top,right,bottom = image.getbbox()
            assert 0<left<right<W and 0<top<bottom<H, (title,image.getbbox())
        if number == 68:
            # Both planted forepaws stay at the same pixel after contact.
            ground_band = (46,97,75,104)
            after_contact = frames[14][1].crop(ground_band).tobytes()
            assert all(frame[1].crop(ground_band).tobytes() == after_contact for frame in frames[14:]), title
        sheet = Image.new("RGBA",(W*6,H*4))
        for i,image in enumerate(images):
            sheet.paste(image, (i%6*W,i//6*H))
        sheet_path = OUT / "스프라이트시트" / f"{number}.png"
        sheet.save(sheet_path,optimize=True)
        (OUT / "편집원본" / f"{number:02} {title}.aseprite").write_bytes(aseprite(frames))
        thumbnail_frame = (12,15,12,13,14,17,12,13,11,13,14,14,12,12,12,12,14,10,
                           12,12,13,13,14,13,15,13,10,15,13,15)[index]
        data.append(dict(number=number,title=title,group=GROUPS[index//6],note=NOTES[index],
                         thumbnail=thumbnail_frame,durations=[duration(i) for i in range(N)],
                         sheet=base64.b64encode(sheet_path.read_bytes()).decode("ascii")))
        x,y = 36+index%6*227,114+index//6*192
        draw.rounded_rectangle((x,y,x+212,y+173),radius=15,fill="#fffaf8",outline="#ded0db",width=1)
        visible=images[thumbnail_frame].resize((160,140),Image.Resampling.NEAREST)
        poster.paste(visible,(x+25,y-6),visible)
        draw.line((x+17,y+132,x+195,y+132), fill="#efe1e8")
        draw.text((x+17,y+141),f"{number}  {title}",font=face,fill="#463342")
        checks.append(f"{number} {title}: {len(images)} frames, {len({im.tobytes() for im in images})} distinct, canvas edges clear")
    poster.save(OUT / "모루-새-행동-30가지.png",optimize=True)
    gallery(data)
    (OUT / "읽어보기.txt").write_text(
        "모루 새 행동 30종 검토본\n\nHTML을 열어 동작을 재생하거나 프레임을 하나씩 볼 수 있어요.\n"
        "편집원본에는 24프레임, 프레임별 재생 시간, 뒤 소품·모루·앞 소품 레이어가 들어 있습니다.\n"
        "스프라이트시트는 투명 배경, 6열 × 4행, 프레임당 128 × 112px입니다.\n"
        "기존 모루 앱에는 적용하지 않았습니다.\n", encoding="utf-8")
    (WORK / "moru-new-actions-check.txt").write_text("\n".join(checks),encoding="utf-8")
    with ZipFile(OUT.parent / "모루-새-행동-30가지-편집판.zip","w",ZIP_DEFLATED) as archive:
        for path in OUT.rglob("*"):
            if path.is_file(): archive.write(path,path.relative_to(OUT))
    print(f"Exported {len(data)} animations / {len(data)*N} frames")


if __name__ == "__main__":
    main()
