from dance_motion import *
from redraw_six import lift_front_paws,OUTLINE,FUR,LIT_FUR,SHADOW_FUR
from make_motions import poly,step,spark,GOLD
def paw(p,start,tip,far):
 x,y=tip
 ax,ay=start
 # The elbow stays on the chest; the toes rotate toward the lure.
 p.save();p.translate(x,y)
 from math import atan2,degrees,hypot
 p.rotate(degrees(atan2(ay-y,ax-x))-90)
 length=round(hypot(ax-x,ay-y))
 base='#938386' if far else FUR
 poly(p,[(-7,length-2),(-8,0),(-6,-5),(-3,-8),(4,-8),(7,-5),(8,1),(6,length-1),(1,length+3)],OUTLINE)
 poly(p,[(-5,length),(-6,0),(-4,-4),(-2,-6),(3,-6),(5,-4),(6,0),(4,length)],base)
 poly(p,[(-6,0),(-4,-4),(-2,-6),(3,-6),(5,-4),(6,1),(3,3),(-4,3)],FUR if far else LIT_FUR)
 step(p,[(-2,-5),(-2,-2)],SHADOW_FUR,1);step(p,[(2,-5),(2,-2)],SHADOW_FUR,1)
 p.restore()
def pose(p,phase,i):
 t=i/15
 if phase=='windup':
  for y in range(90):
   dy=round(7*min(1,t*4)*max(0,(74-y)/54))
   dx=round(5*sin(4*pi*t)*min(1,max(0,(76-y)/18)))
   if y>=dy:p.drawImage(dx+16,y+12,IDLE,0,y-dy,96,1)
  return
 if phase=='swat':r=key(t,(0,0),(.1,0),(.34,1),(.45,1),(.92,0))
 elif phase=='pounce':r=key(t,(0,0),(.14,.1),(.65,1))
 elif phase=='proud':r=key(t,(0,1),(.12,.9),(.41,0))
 else:r=1
 look=IDLE
 if phase=='catch' or phase=='proud' and i<4:look=face('closed')
 if phase=='proud' and 4<=i<14:look=face('happy',.55*sin((i-4)*pi/10))
 both=phase!='swat'
 body=lift_front_paws(look,both,True) if r>.01 else look
 if r>.01 and both:
  for y in range(77,87):
   body.setPixelColor(44,y,body.pixelColor(43,y))
 dip=round(7*max(0,1-t*5)) if phase=='pounce' else 0
 if phase=='catch':dip=round(2*sin(pi*t))
 if phase=='proud':dip=round(4*max(0,1-abs(t-.36)*6))
 shift=round(5*r) if both else 0
 p.drawImage(QRect(16+shift,12+dip,96,72-dip),body,QRect(0,0,96,72))
 p.drawImage(16+shift,84,body,0,72,96,24)
 if r>.01:
  def xy(a,b):return tuple(round(x+r*(y-x)) for x,y in zip(a,b))
  paw(p,xy((69,86),(91,81)),xy((69,94),(109,68)),both)
  if both:paw(p,xy((49,86),(82,88)),xy((49,94),(103,80)),False)
 if phase=='proud' and 5<=i<=12:
  spark(p,105,46-i,GOLD,3);spark(p,112,55-i,GOLD,2)
def bake():
 sheet=QImage(512,112*20,QImage.Format_ARGB32);sheet.fill(Qt.transparent)
 p=QPainter(sheet)
 for j,phase in enumerate(['windup','pounce','catch','proud','swat']):
  for i in range(16):
   p.save();p.translate(i%4*128,(j*4+i//4)*112)
   pose(p,phase,i)
   p.restore()
 p.end()
 assert sheet.save(str(work/'moru/feather.png'))
 a=frames(Image.open(work/'moru/feather.png'))
 page=Image.new('RGB',(8*128,5*112),'#fff2e5')
 for j in range(5):
  for z,i in enumerate([0,2,4,5,6,8,10,15]):
   m=a[j*16+i];page.paste(m,(z*128,j*112),m)
 page.save(work/'newpaw.png')
if __name__=='__main__':bake()

