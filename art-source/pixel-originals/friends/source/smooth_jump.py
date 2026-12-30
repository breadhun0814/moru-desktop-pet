"""Bake an in-place jump using Moru's original poses and a fixed contact strip."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from motion_check import *
sys.path.insert(0,str(O.parents[1]/'work'))
from redraw_six import face,IDLE
from PySide6.QtGui import QImage,QPainter
from PySide6.QtCore import Qt,QRect
def jump():
 sheet=QImage(512,896,QImage.Format_ARGB32)
 sheet.fill(Qt.transparent)
 p=QPainter(sheet)
 for i in range(32):
  q=min(1,max(0,(i-8)/16));lift=round(24*4*q*(1-q))
  squash=round(key(i,(0,0),(2,0),(6,8),(8,0),(10,-2),(15,0),(21,0),(23,-2),(24,0),(26,7),(31,0)))
  pose=face('focused') if i in (5,6,7,24,25,26) else IDLE
  p.save();p.translate((i%4)*128+16,(i//4)*112+12-lift)
  # Preserve both forepaws and the underside of the tail at every squash depth.
  p.drawImage(QRect(0,squash,96,72-squash),pose,QRect(0,0,96,72))
  p.drawImage(QRect(0,72,96,24),pose,QRect(0,72,96,24))
  p.restore()
 p.end()
 assert sheet.save(str(work/'moru/03.png'))
if __name__=='__main__':jump()
