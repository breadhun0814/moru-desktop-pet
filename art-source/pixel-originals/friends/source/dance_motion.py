from smooth_jump import *
from math import sin,pi
from PySide6.QtGui import QColor
from shutil import copy2

def dance():
 sheet=QImage(512,896,QImage.Format_ARGB32)
 sheet.fill(Qt.transparent)
 p=QPainter(sheet)
 for i in range(32):
  t=i/31
  sw=sin(4*pi*t)*min(1,t*9,(1-t)*9)
  dip=round(3*sw*sw)
  p.save()
  p.translate((i%4)*128+16,(i//4)*112+12)
  # Move the hips opposite the ears. Keep the paw layer anchored.
  pose=IDLE
  for y in range(18,72):
   dx=round(sw*key(y,(18,-3),(52,-2),(65,3),(71,0)))
   src=round(72-(72-y)*54/(54-dip))
   p.drawImage(dx,y,pose,0,src,96,1)
  p.drawImage(0,72,pose,0,72,96,24)
  if abs(sw)>.45:
   x,y=(89 if sw<0 else 2),36-round(7*abs(sw))
   ink=QColor('#ECAA52' if sw<0 else '#9B7AC1')
   p.fillRect(x-3,y,7,1,ink);p.fillRect(x,y-3,1,7,ink);p.fillRect(x-1,y-1,3,3,ink)
  p.restore()
 p.end()
 assert sheet.save(str(work/'moru/26.png'))
def soften_beats(ch):
 path=base/('music' if ch=='moru' else ch+'/music')/'79.png'
 backup=work/'original'/(ch+'-beat79.png')
 if not backup.exists():copy2(path,backup)
 im=Image.open(backup)
 out=im.copy()
 for i in range(32):
  x,y=i%4*128,i//4*112
  tile=im.crop((x,y,x+128,y+112))
  offset=[0,-3,0,0,0,0,0,-3][i%8] if ch=='moru' else [0,-4,1,1,1,1,1,-4][i%8]
  out.paste(tile.crop((0,-offset,128,112-offset)),(x,y))
  if offset:out.paste(tile.crop((0,0,128,abs(offset))),(x,y if offset>0 else y+112+offset))
 out.save(path,transparency=im.info['transparency'])
def blink():
 pose=face('focused')
 im=QImage(str(base/'motion/idle.png'))
 p=QPainter(im)
 for i in range(4):
  for x in (20,51):
   p.drawImage(QRect(i*96+x,50+int(i in (1,2)),22,13),pose,QRect(x,50,22,13))
 p.end()
 assert im.save(str(base/'motion/idle-blink.png'))
if __name__=='__main__':
 dance()
 blink()
 for ch in who[:2]:soften_beats(ch)
 target=base/'actions/26.png'
 backup=work/'original'/'moru-dance26.png'
 if not backup.exists():copy2(target,backup)
 copy2(work/'moru/26.png',target)

