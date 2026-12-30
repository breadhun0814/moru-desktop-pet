import sys
from pathlib import Path
from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import QBitmap, QImage, QPainter, QPixmap, QRegion
from PySide6.QtWidgets import QApplication
app = QApplication([])
atlas = QImage("outputs/Moru/moru/assets/moru-a-atlas.png")
names = ("idle", "blink", "attention", "walk-left", "walk-right", "carry", "sleep", "read", "choice")
out = Path("work/dot-editor")
out.mkdir(exist_ok=True)
for i, name in enumerate(names):
    x, y = i % 3, i // 3
    l, r = x * atlas.width() // 3, (x + 1) * atlas.width() // 3
    t, b = y * atlas.height() // 3, (y + 1) * atlas.height() // 3
    image = atlas.copy(l, t, r-l, b-t)
    bounds = QRegion(QBitmap.fromImage(image.createAlphaMask())).boundingRect()
    sprite = image.copy(bounds).scaledToWidth(88, Qt.FastTransformation)
    frame = QImage(96, 96, QImage.Format_ARGB32)
    frame.fill(Qt.transparent)
    painter = QPainter(frame)
    painter.drawImage(4, 90 - sprite.height(), sprite)
    painter.end()
    frame.save(str(out / (name + ".png")))
print(out.resolve())
