from dance_motion import *
from make_motions import step,fill,GOLD,PURPLE
def act(n):
 sheet=QImage(512,448,QImage.Format_ARGB32);sheet.fill(Qt.transparent)
 p=QPainter(sheet)
 for i in range(16):
  p.save();p.translate(16+i%4*128,12+i//4*112)
  if n==4:
   dip=round(key(i,(0,0),(2,0),(6,9),(9,7),(11,7),(15,0)))
   p.drawImage(QRect(0,dip,96,72-dip),IDLE,QRect(0,0,96,72))
  if n==19:
   a=key(i,(0,0),(1,0),(5,1),(8,.92),(10,1),(14,0))
   for x in range(96):
    dy=round(a*(46-x)*.18)
    p.drawImage(x,dy,IDLE,x,0,1,64)
    p.drawImage(QRect(x,64+dy,1,8-dy),IDLE,QRect(x,64,1,8))
   if a>.5:
    p.save();p.translate(-16,-12+round((1-a)*8))
    step(p,[(101,30),(106,27),(112,30),(111,35),(106,39)],PURPLE,2)
    fill(p,106,43,2,2,PURPLE);p.restore()
  if n==37:
   for x in range(96):
    lag=0 if x<46 else 2
    up=key(i-lag,(0,0),(3,1),(6,.58),(8,1),(12,0))
    dy=round(up*5*min(1,abs(x-46)/15))
    p.drawImage(QRect(x,-dy,1,39+dy),IDLE,QRect(x,0,1,39))
    p.drawImage(x,39,IDLE,x,39,1,33)
   if 2<=i<=9:step(p,[(18,23),(14,18),(14,13)],GOLD,2)
   if 4<=i<=11:step(p,[(76,23),(81,17),(81,12)],GOLD,2)
  p.drawImage(0,72,IDLE,0,72,96,24)
  p.restore()
 p.end()
 assert sheet.save(str(work/f'moru/{n:02}.png'))
 target=base/f'actions/{n:02}.png'
 backup=work/'original'/('moru-pose-'+target.name)
 if not backup.exists():copy2(target,backup)
 copy2(work/f'moru/{n:02}.png',target)
if __name__=='__main__':
 for n in [4,19,37]:act(n)

