from math import cos, pi, sin
from pathlib import Path
import sys
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QColor, QImage, QPainter
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_motions import W, H, INK, PAPER, PINK, BLUE, GOLD, PURPLE, fill, poly, step, spark

ROOT = Path("outputs/Moru")
IDLE = QImage(str(ROOT / "art-source/moru-a-face-base.png"))
REVISED = (3, 7, 8, 11, 12, 20)
OUTLINE = "#32292c"
FUR = "#a99a96"
LIT_FUR = "#c1b0aa"
SHADOW_FUR = "#8e7c7d"
CREAM = "#f6e8df"
MOUTH = "#5b4348"
TONGUE = "#ce8a95"


def face_patch(source, x0, x1, y0, y1, sample_top, sample_bottom):
    """Rebuild only the fur under the expression, using the original fur as colour reference."""
    for x in range(x0, x1):
        above = source.pixelColor(x, sample_top)
        below = source.pixelColor(x, sample_bottom)
        for y in range(y0, y1):
            t = (y-y0+1)/(y1-y0+1)
            color = [round(a+(b-a)*t) for a,b in
                     zip(above.getRgb()[:3], below.getRgb()[:3])]
            source.setPixelColor(x,y,type(above)(*color))


def prepare():
    clean = IDLE.copy()
    for x0,x1 in ((20,41),(50,72)):
        face_patch(clean,x0,x1,51,62,49,69)
    face_patch(clean,39,53,61,67,68,71)
    return clean


CLEAN = prepare()

def lift_front_paws(pose, left=False, right=False):
    """Replace each lifted paw's ground sprite with the sitting torso and its outline."""
    result = pose.copy()
    for lifting, start, end in ((left,24,43),(right,45,62)):
        if not lifting:
            continue
        for y in range(77,90):
            for x in range(start,end+1):
                if y >= 89:
                    color = Qt.transparent
                elif y >= 87:
                    color = pose.pixelColor(44,88)
                else:
                    color = pose.pixelColor(x,76)
                    color = color.darker(100+(y-76)*2)
                result.setPixelColor(x,y,QColor(color))
    return result


def lid(p, x, style, y=54):
    if style == "happy":
        step(p,[(x,y+4),(x+3,y+1),(x+6,y),(x+9,y+1),(x+13,y+4)],OUTLINE,2)
    elif style == "closed":
        step(p,[(x,y),(x+2,y+2),(x+5,y+3),(x+9,y+3),(x+13,y+1),(x+14,y)],OUTLINE,2)
    elif style == "focused":
        step(p,[(x,y),(x+4,y+2),(x+12,y+2),(x+14,y)],OUTLINE,2)
        fill(p,x+4,y+4,8,1,"#796b6c")
    elif style == "wide":
        poly(p,[(x-1,y+1),(x+2,y-2),(x+6,y-3),(x+11,y-3),(x+14,y-1),(x+16,y+2),(x+14,y+6),
                (x+10,y+9),(x+4,y+9),(x+1,y+6)],OUTLINE)
        poly(p,[(x+1,y+2),(x+5,y-1),(x+11,y-1),(x+13,y+1),(x+14,y+3),(x+11,y+7),
                (x+5,y+7),(x+3,y+5)],CREAM)
        poly(p,[(x+5,y),(x+11,y),(x+12,y+3),(x+9,y+6),(x+6,y+5),(x+5,y+3)],OUTLINE)
        fill(p,x+7,y+1,2,1,CREAM)


def grin(p, opening, shape):
    if opening <= .08:
        step(p,[(40,62),(42,64),(45,64),(46,62),(48,64),(51,64),(53,62)],OUTLINE,1)
        return
    if shape in ("laugh","cheer"):
        spread = round(2*opening)
        step(p,[(40-spread,62),(42-spread,64),(44,65),(46,63),(49,65),
                (51+spread,64),(53+spread,62)],OUTLINE,1)
        if opening > .56:
            poly(p,[(43,64),(46,63),(50,64),(49,67),(44,67)],OUTLINE)
            fill(p,45,65,3,1,TONGUE)
        return
    width = round(5+9*opening) if shape == "yawn" else round(4+4*opening)
    height = round(3+10*opening) if shape == "yawn" else round(3+4*opening)
    cx, y = 46, 62
    left, right = cx-width//2,cx+width//2
    poly(p,[(left+3,y),(right-3,y),(right,y+3),(right-1,y+height-3),(right-4,y+height),
            (left+4,y+height),(left+1,y+height-3),(left,y+3)],OUTLINE)
    if right-left >= 7 and height >= 6:
        poly(p,[(left+3,y+2),(right-3,y+2),(right-2,y+4),(right-4,y+height-2),
               (left+4,y+height-2),(left+2,y+4)],MOUTH)
        if shape != "gasp":
            fill(p,cx-max(2,width//5),y+height-4,max(4,width//2),2,TONGUE)


def face(style, opening=0, shape="laugh", soft=False):
    image = CLEAN.copy()
    painter = QPainter(image)
    for x in (23,53):
        lid(painter,x,style,53 if style == "wide" else 54)
    grin(painter, opening if opening > .08 else 0, shape)
    if soft:
        for x in (19,69):
            fill(painter,x,63,5,2,"#c6a4a4")
    painter.end()
    return image


def foreleg(p,x,y,angle=0):
    """Closed front paw with a tapered arm, drawn over the torso."""
    p.save()
    p.translate(x,y)
    p.rotate(angle)
    poly(p,[(-5,15),(-7,5),(-7,-2),(-5,-6),(-2,-8),(3,-8),(6,-5),(7,1),
            (5,12),(3,16)],OUTLINE)
    poly(p,[(-3,14),(-5,4),(-5,-2),(-3,-6),(2,-6),(4,-4),(5,1),(3,12),(2,15)],LIT_FUR)
    poly(p,[(-3,12),(-4,5),(-3,2),(3,2),(4,7),(2,14)],FUR)
    step(p,[(-2,-5),(-2,-2)],SHADOW_FUR,1)
    step(p,[(1,-5),(1,-3)],SHADOW_FUR,1)
    p.restore()

def wash_paw(p, x, y):
    # Foreshorten the foreleg on the upswing and blend its lower edge into the shoulder.
    elbow_x = min(51, x + 5)
    elbow_y = min(94, y + 18)
    poly(p,[(elbow_x-8,elbow_y+7),(elbow_x-11,elbow_y),
            (x-9,y+5),(x-10,y-2),(x-7,y-7),(x-3,y-9),(x+4,y-8),
            (x+8,y-4),(x+8,y+2),(x+6,y+8),(elbow_x+5,elbow_y+4),
            (elbow_x+1,elbow_y+10)],OUTLINE)
    poly(p,[(elbow_x-7,elbow_y+8),(elbow_x-9,elbow_y),
            (x-7,y+4),(x-8,y-2),(x-5,y-6),(x-2,y-7),(x+3,y-6),
            (x+6,y-3),(x+6,y+1),(x+4,y+7),(elbow_x+3,elbow_y+4),
            (elbow_x,elbow_y+10)],FUR)
    poly(p,[(x-7,y-1),(x-5,y-6),(x-2,y-7),(x+3,y-6),
            (x+6,y-3),(x+6,y+1),(x+3,y+3),(x-4,y+3)],LIT_FUR)
    step(p,[(x-3,y-6),(x-2,y-3)],SHADOW_FUR,1)
    step(p,[(x+1,y-6),(x+2,y-4)],SHADOW_FUR,1)

WASH_PATH = (
    (49,96),(50,92),(52,87),(56,82),(59,79),(59,78),(59,79),(59,78),
    (57,79),(53,74),(46,66),(40,57),(36,49),(35,44),(37,42),(40,43),
    (43,47),(46,54),(48,61),(49,68),(50,75),(53,81),(55,79),(51,72),
    (43,58),(39,48),(41,46),(45,50),(48,58),(50,68),(50,85),(49,96),
)
LICK_DIP = {3:1,4:2,5:3,6:1,7:3,8:1,21:1,22:2}
LICK_TONGUE = {5:3,7:3,22:2}


def grooming():
    closed = face("closed")
    focused = face("focused")
    for index, (x,y) in enumerate(WASH_PATH):
        frame = QImage(W,H,QImage.Format_ARGB32)
        frame.fill(Qt.transparent)
        p = QPainter(frame)
        rinse = 12 <= index <= 20 or 25 <= index <= 29
        tilt = min(5, max(0, 60-y)*.27) if rinse else 0
        if index < 2 or index == 31:
            pose = IDLE
        elif index < 9 or index in (21,22,30):
            pose = focused
        else:
            pose = closed
        if 1 <= index < 31:
            pose = lift_front_paws(pose,left=True)
        dip = LICK_DIP.get(index, 0)
        p.save()
        p.translate(64,102+dip)
        p.rotate(tilt)
        p.drawImage(QRect(-48,-90,96,96),pose)
        p.restore()
        if 1 <= index < 31:
            # On the upswing the paw tracks outside the ear, then rolls in over the temple.
            wash_paw(p,x,y)
            if index in LICK_TONGUE:
                reach = LICK_TONGUE[index]
                step(p,[(62,74+dip),(62-reach,76+dip),(59-reach,77+dip)],TONGUE,2)
        p.end()
        yield frame


def render(action,index):
    frame = QImage(W,H,QImage.Format_ARGB32)
    frame.fill(Qt.transparent)
    p = QPainter(frame)
    t = index / 15
    wave = sin(pi*t)
    pose = IDLE
    sx = sy = 1
    dx = dy = 0
    if action == 3:
        # Grounded anticipation, launch, apex, landing compression, then settle.
        lift = [0,0,0,1,6,13,19,23,24,22,18,12,5,0,0,0][index]
        squat = [0,.055,.12,.16,.03,0,0,0,0,0,0,0,0,.16,.05,0][index]
        stretch = [0,0,0,0,.11,.10,.06,.02,0,.01,.04,.07,.10,0,0,0][index]
        sy = 1-squat+stretch
        sx = 1+squat*.56-stretch*.32
        dx = [0,0,0,0,1,2,3,4,5,6,7,8,8,6,3,0][index]
        dy = -lift
        if index in (2,3,13):
            pose = face("focused")
        for start in (4,13):
            if start <= index <= start+1:
                extent = (index-start)*3
                for sign in (-1,1):
                    px=64+sign*(37+extent)
                    fill(p,px,99-extent*.25,4,2,"#b7a6a1")
                    fill(p,px+sign*5,96-extent*.4,2,2,"#c9b9ad")
    elif action == 7:
        amount=[0,.12,.26,.48,.74,.93,1,1,.96,.84,.60,.38,.18,.07,0,0][index]
        if 1 <= index <= 13:
            pose=face("closed" if amount>.25 else "focused",amount,"yawn")
        sy=1+amount*.035
        dy=-2*amount
    elif action == 11:
        amount=[0,.10,.38,.66,.90,.60,.83,1,.65,.84,.94,.62,.42,.20,0,0][index]
        if 1 <= index <= 13:
            pose=face("happy",amount,"laugh",True)
        # Small breathing bounces accompany the changing jaw.
        sy=1-.025*amount
        dy=-1.6*amount
    elif action == 12:
        amount=[0,.18,.62,.94,1,.89,.76,.65,.55,.43,.33,.21,.11,.04,0,0][index]
        if 2 <= index <= 12:
            pose=face("wide",amount,"gasp")
        sy=1+[0,-.04,.045,.11,.08,.043,.015,-.025,-.018,0,0,0,0,0,0,0][index]
        sx=1-.06*amount
        dy=-[0,0,2,7,9,7,4,1,0,0,0,0,0,0,0,0][index]
    elif action == 20:
        energy=[0,.18,.52,.73,1,.72,.48,.69,1,.69,.49,.71,.95,.58,.23,0][index]
        if 2<=index<=13:
            pose=face("happy",energy,"cheer",True)
        if 1<=index<=14:
            pose=lift_front_paws(pose,left=True,right=True)
        dy=-energy*3
        sy=1-.025*energy
    p.save()
    p.translate(64+dx,102+dy)
    p.scale(sx,sy)
    p.drawImage(QRect(-48,-90,96,96),pose)
    p.restore()

    if action == 11 and 4 <= index <= 11:
        for x,y in ((25,57),(96,57)):
            fill(p,x,y-2*(index%3),2,3,PINK)
            fill(p,x+3,y+1-2*(index%3),2,1,PINK)
    if action == 12 and 2 <= index <= 9:
        for x,y,s in ((27,34,-1),(99,30,1),(108,43,1)):
            d=(index-2)*.7
            step(p,[(x+s*d,y-d),(x+s*(d+4),y-d-5)],GOLD,2)
    if action == 20 and 1 <= index <= 14:
        # The paws lift in opposite phases, then meet the ground on the last frame.
        left=[0,3,8,13,18,20,13,7,9,16,20,15,8,6,3,0][index]
        right=[0,2,5,9,15,12,7,11,19,21,13,8,17,12,4,0][index]
        foreleg(p,48-left*.9,90-left*1.03, -12-left*.65)
        foreleg(p,72+right*.9,90-right*1.03,12+right*.65)
        if 3 <= index <= 12:
            for x,y,c in ((19,51,PURPLE),(108,45,GOLD),(63,24,GOLD)):
                spark(p,x,y-(index%4)*2,c,2+index%3)
    p.end()
    return frame


if __name__ == "__main__":
    for action in REVISED:
        count = len(WASH_PATH) if action == 8 else 16
        sheet = QImage(W*4,H*(count//4),QImage.Format_ARGB32)
        sheet.fill(Qt.transparent)
        painter = QPainter(sheet)
        frames = grooming() if action == 8 else (render(action,i) for i in range(count))
        for index, frame in enumerate(frames):
            painter.drawImage(index%4*W,index//4*H,frame)
        painter.end()
        if not sheet.save(str(ROOT/"moru/assets/actions"/f"{action:02}.png")):
            raise RuntimeError(action)
    print("Rebuilt six action sheets")

