from pathlib import Path
import sys
from math import sin, pi
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QImage, QPainter, QPolygon, QRegion
from redraw_six import IDLE, lift_front_paws, face_patch, grin, OUTLINE, FUR, LIT_FUR, SHADOW_FUR, poly, step

OUT = Path("outputs/Moru/moru/assets/motion/held.png")
COUNT = 8
W,H = 128,112
base = lift_front_paws(IDLE,left=True,right=True)
face_patch(base,39,53,61,67,68,71)
mouth = QPainter(base)
grin(mouth,.38,"gasp")
mouth.end()

def dangling_paw(painter,x,y,angle):
    painter.save()
    painter.translate(x,y)
    painter.rotate(angle)
    # The upper edge blends into the belly. Small steps at the bottom mark the toes.
    poly(painter,[(-7,-9),(-5,-12),(3,-12),(6,-8),(7,2),(5,7),(2,9),
                  (-3,9),(-6,7),(-8,3)],OUTLINE)
    poly(painter,[(-5,-10),(3,-10),(4,-7),(5,2),(3,6),(1,7),
                  (-3,7),(-5,5),(-6,2)],LIT_FUR)
    poly(painter,[(-5,-10),(3,-10),(4,-6),(3,-2),(-4,0),(-6,-2)],FUR)
    step(painter,[(-2,5),(-2,7)],SHADOW_FUR,1)
    step(painter,[(1,5),(1,7)],SHADOW_FUR,1)
    painter.restore()

sheet = QImage(W*4,H*2,QImage.Format_ARGB32)
sheet.fill(Qt.transparent)
painter=QPainter(sheet)
painter.setRenderHint(QPainter.SmoothPixmapTransform,False)
for frame in range(COUNT):
    sway = sin(frame*pi/4)
    settle = abs(sway)
    painter.save()
    painter.translate(frame%4*W,frame//4*H)
    painter.translate(64+sway*1.8,22)
    painter.rotate(sway*3)
    painter.scale(.91, .97+settle*.03)
    painter.drawImage(QRect(-48,-20,96,96),base)
    dangling_paw(painter,-12+sway*1.1,67+sway*2,7+sway*6)
    dangling_paw(painter,8+sway*1.8,68-sway*2,-7+sway*6)
    painter.restore()
painter.end()
assert sheet.save(str(OUT))

# 12 poses. The feet move toward the floor first, then the torso compresses
# around that contact point. Keep the final height aligned with the idle sprite.
landing = QImage(W*4,H*3,QImage.Format_ARGB32)
landing.fill(Qt.transparent)
painter = QPainter(landing)
painter.setRenderHint(QPainter.SmoothPixmapTransform,False)
blink = QImage("work/dot-editor/blink.png")
idle_rectangle = QRect(7,3,114,112)
contact_mask = QRegion()
for start,end in ((24,43),(45,62)):
    outline = [(start,83),(start+2,79),(start+7,76),(end-5,76),
               (end-1,79),(end+1,83),(end+1,90),(start,90)]
    points = [QPoint(round(7+x*114/96),round(3+y*112/96)) for x,y in outline]
    contact_mask = contact_mask.united(QRegion(QPolygon(points)))

paw_layer = QImage(W,H,QImage.Format_ARGB32)
paw_layer.fill(Qt.transparent)
paw_painter = QPainter(paw_layer)
paw_painter.setClipRegion(contact_mask)
paw_painter.drawImage(idle_rectangle,IDLE)
paw_painter.end()

compressed_body = lift_front_paws(blink,left=True,right=True)
idle_body = lift_front_paws(IDLE,left=True,right=True)

for frame in range(12):
    painter.save()
    painter.translate(frame%4*W,frame//4*H)
    if frame < 4:
        drop = (0,2,5,8)[frame]
        reach = (0,1,3,4)[frame]
        painter.translate(64,22+drop)
        painter.scale(.91+frame*.025,.97-frame*.018)
        painter.drawImage(QRect(-48,-20,96,96),base)
        dangling_paw(painter,-12-reach*.5,67+reach,7-frame*2)
        dangling_paw(painter,8+reach*.5,68+reach,-7+frame*2)
    else:
        width = (105,114,118,117,114,112,113,114)[frame-4]
        height = (104,98,95,98,104,109,113,112)[frame-4]
        top = 108-round(90*height/96)
        painter.drawImage(QRect((128-width)//2,top,width,height),
                          compressed_body if frame in (5,6,7) else idle_body)
        painter.save()
        painter.setClipRegion(contact_mask,Qt.IntersectClip)
        painter.setCompositionMode(QPainter.CompositionMode_Source)
        painter.drawImage(0,0,paw_layer)
        painter.restore()
    painter.restore()
painter.end()
assert landing.save(str(OUT.with_name("landing.png")))

