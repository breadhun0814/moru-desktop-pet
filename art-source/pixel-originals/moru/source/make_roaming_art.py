from pathlib import Path
from PySide6.QtCore import QRect
from PySide6.QtGui import QImage, QPainter

assets = Path("outputs/Moru/moru/assets")
left = QImage(str(assets / "actions" / "01.png"))
right = QImage(512,448,QImage.Format_ARGB32)
right.fill(0)
painter = QPainter(right)
for index in range(16):
    x,y=index%4*128,index//4*112
    painter.drawImage(x,y,left.copy(x,y,128,112).mirrored(True,False))
painter.end()
assert right.save(str(assets/"motion"/"walk-right.png"))

climb = QImage(512,224,QImage.Format_ARGB32)
climb.fill(0)
painter = QPainter(climb)
for index in range(8):
    sprite=right.copy(index%4*128,index//4*112,128,112)
    reach=(0,1,2,1,0,1,2,1)[index]
    painter.save()
    painter.translate(index%4*128+80-reach,index//4*112+55)
    painter.rotate(-90)
    painter.scale(.83,.91)
    painter.drawImage(QRect(-64,-56,128,112),sprite)
    painter.restore()
painter.end()
assert climb.save(str(assets/"motion"/"wall-climb.png"))

