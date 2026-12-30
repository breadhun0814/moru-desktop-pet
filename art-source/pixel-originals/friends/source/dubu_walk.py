"""Dubu locomotion study. Render independently of the Moru installation."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dogrig import *
from PIL import ImageFont
OUT=O/'Dubu-walk'
OUT.mkdir(exist_ok=True)
outline='#30252a';ivory='#fff7ed';lit='#fffdf5';dark='#cbaea5';mid='#e5cfc6';pink='#f6b5ac'
def shape(d,ps,c,k=None,w=2):
 ps=[xy(*a) for a in ps]
 d.polygon(ps,c)
 if k:d.line(ps+ps[:1],k,w,joint='curve')
def oval(d,x,y,w,h,c,k=None,b=2):
 x,y=xy(x,y);d.ellipse((x-w,y-h,x+w,y+h),c,k,width=b)
def stride(phase,trot):
 u=phase%1;duty=.41 if trot else .625
 span=(48 if trot else 32)*duty
 if u<duty:return (u/duty-.5)*span,0,0
 s=(u-duty)/(1-duty)
 swing=(.5-s+sin(tau*s)/tau)*span
 return swing,(10 if trot else 7)*sin(pi*s)**2,sin(tau*s)
def pup(i,trot=False):
 t=i/(16 if trot else 32)
 w=t*tau
 bob=round((2.6 if trot else 1.1)*sin(w*2-.85))
 nod=round((2 if trot else .8)*sin(w*2-1.55))
 back,body,fore=[Image.new('RGBA',(128,112)) for _ in range(3)]
 b,d,f=[ImageDraw.Draw(q) for q in (back,body,fore)]
 # Trot pairs diagonal paws. At a walk, hind contact leads its forepaw.
 def leg(near,hind):
  c=ivory if near else mid;edge=outline if near else '#624c4b'
  phase=t+.5*(not near)+(.5 if trot else .22)*hind
  dx,lift,bend=stride(phase,trot)
  ax=83 if hind else 49
  ax+=(-2 if near else 2)
  px=round(ax+dx)-1;py=round(90-lift)
  joint=round(ax+.39*dx+(3 if hind else 4)*bend)
  y=78+bob
  heel=round((y+py)/2)-1
  ps=[(ax-8,y-6),(ax-8,y-1),(joint-6,heel),(px-6,py-2),(px-7,py+1),(px-6,py+4),(px+3,py+4),(px+5,py+2),(joint+6,heel),(ax+8,y-1),(ax+8,y-7)]
  q=f if near else b
  shape(q,ps,c)
  line(q,ps[1:-1],edge,2)
  line(q,[(px-5,py+3),(px+3,py+3)],mid if near else dark)
  if near:line(q,[(px-3,py+1),(px-3,py+3)],dark)
 leg(False,False);leg(False,True)
 # A curled plume, with greater travel towards the tip.
 def plume(x,y):
  a=.32*sin(w-.8*(x-90)/20)+.11*sin(w*2-.55)
  return (90+(x-90)*cos(a)-(y-66)*sin(a),66+bob+(x-90)*sin(a)+(y-66)*cos(a))
 shape(b,[plume(*p) for p in [(89,71),(101,73),(110,70),(115,64),(116,57),(113,52),(108,49),(103,49),(99,52),(99,56),(104,58),(104,61),(100,64),(90,63)]],mid,outline)
 shape(b,[plume(*p) for p in [(96,66),(105,62),(106,57),(101,55),(102,52),(108,51),(113,55),(114,61),(110,65),(105,67),(99,68)]],ivory)
 def trunk(ps):return [(x,y+bob) for x,y in ps]
 shape(d,trunk([(39,51),(52,45),(70,42),(84,43),(94,47),(101,54),(103,62),(102,70),(98,77),(91,82),(79,84),(65,85),(52,84),(40,80),(33,69)]),mid,outline)
 shape(d,trunk([(41,52),(58,45),(75,44),(86,46),(94,50),(100,57),(101,66),(97,71),(89,76),(74,78),(62,77),(51,73)]),ivory)
 line(d,trunk([(62,47),(70,46),(80,46)]),lit,2)
 leg(True,True);leg(True,False)
 # The head overlaps the shoulder. A single snapped anchor keeps the face stable.
 hx=41+round(1.2*cos(w));hy=56+bob+nod
 def head(ps):return [(hx+x,hy+y) for x,y in ps]
 def ln(ps,c,width=1):line(f,head(ps),c,width)
 def ov(x,y,rx,ry,c):oval(f,hx+x,hy+y,rx,ry,c)
 def piece(ps,c,k=None):shape(f,head(ps),c,k)
 sway=round((4 if trot else 2)*sin(2*w-2.2))
 lift=round((3 if trot else 1.5)*cos(2*w-.6))
 piece([(-12,-19),(-19,-17),(-25,-13),(-30,-5),(-31,4+lift),(-29,8+lift),(-22,9),(-13,1)],mid,outline)
 piece([(-26,-3),(-24,-11),(-18,-18),(-10,-22),(-4,-23),(5,-23),(10,-22),(18,-19),(24,-12),(28,-5),(28,8),(24,16),(17,21),(8,24),(-8,24),(-18,21),(-25,16),(-28,11),(-28,6)],mid,outline)
 piece([(-25,-4),(-22,-11),(-16,-17),(-9,-20),(-4,-21),(5,-21),(10,-20),(17,-17),(25,-8),(25,6),(19,12),(12,17),(-2,20),(-14,19),(-22,15),(-26,10)],ivory)
 ln([(-18,-13),(-13,-16),(-7,-18),(0,-18)],lit,2)
 # Soft drop ear springs behind the cheek.
 right=[(12,-20),(20,-17),(26,-12),(31,-4),(34+sway,5+lift),(33+sway,10+lift),(30+sway,14+lift),(24+sway,15+lift),(19+sway,13+lift),(16,8+lift),(14,1),(12,-9)]
 piece(right,mid);ln(right[:10],outline,2);ln(right[9:],dark)
 piece([(10,-17),(18,-16),(24,-11),(29,-3),(32+sway,5+lift),(29+sway,10+lift),(23+sway,11+lift),(19+sway,8+lift),(15,0),(13,-11)],ivory)
 # Approved eye construction, shortened in perspective on the far side.
 closed=i%128 in (39,40,95,96)
 for x,r in [(-19,5),(-2,7)]:
  if closed:
   ln([(x-r,0),(x-2,1),(x+2,1),(x+r,0)],outline,2)
  else:
   for row,trim in enumerate([0,0,1,1,2,3,4]):
    width=r-trim
    ln([(x-width,row-2),(x+width,row-2)],outline)
    if 2<=row<=5:
     ln([(x-width+1,row-2),(x+width-1,row-2)],lit)
     pupil=min(width-1,(3 if r==7 else 2)-(row==5))
     ln([(x-min(width-1,pupil+1),row-2),(x+pupil-1,row-2)],outline)
 ov(-23,6,2,1,pink);ov(6,6,3,1,pink)
 ov(-12,6,2,1,outline)
 ln([(-12,7),(-12,9)],outline)
 if trot:
  piece([(-14,10),(-9,10),(-8,13),(-10,15),(-13,14)],pink,outline)
 ln([(-16,9),(-15,10),(-13,10),(-12,9),(-10,10),(-8,10),(-7,9)],outline)
 if trot:
  for q in (back,body,fore):q.paste(q.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
 return back,body,fore
def render(i,r):
 b,d,f=pup(i,r)
 return Image.alpha_composite(Image.alpha_composite(b,d),f)
def sample():
 out=Image.new('RGB',(512,224),'#fcf1df')
 for r in range(2):
  for k in range(4):
   m=render(k*(3 if r else 6),r);out.paste(m,(128*k,r*112),m)
 out.resize((1280,560),0).save(OUT/'sample.png')


def preview():
 width=384
 stills=[]
 poses=[render(i,False) for i in range(128)]
 dc.duration=lambda i:40
 for right in (False,True):
  frames=[pup(i,False) for i in range(32)]
  if right:frames=[tuple(l.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for l in row) for row in frames]
  stem='right' if right else 'left'
  sheet=Image.new('RGBA',(512,896))
  for j,(b,m,f) in enumerate(frames):
   img=Image.alpha_composite(Image.alpha_composite(b,m),f)
   x,y,r,h=img.getbbox()
   assert 0<x<r<128 and 0<y<h<112
   sheet.paste(img,(j%4*128,j//4*112))
  sheet.save(OUT/(stem+'.png'))
  (OUT/(stem+'.aseprite')).write_bytes(dc.aseprite(frames))
 for i in range(256):
  scene=Image.new('RGB',(width,180),'#fcf6ec')
  d=ImageDraw.Draw(scene)
  for row in [0,1]:
   floor=77+90*row
   d.rectangle((0,floor+1,width,floor+12),'#f1e6d6')
   for j in range(13):
    sx=9+j*32
    line(d,[(sx,floor+5),(sx+4,floor+5)],'#d3bfac')
    line(d,[(sx+11,floor+8),(sx+13,floor+8)],'#e0c9b2')
   x=(384-2*i)%512-128
   m=poses[(2*i+row*8)%128]
   if row:x=width-x-128;m=m.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   oval(d,x+64,floor+1,37,2,'#d6c3b2')
   scene.paste(m,(x,floor-94),m)
  stills.append(scene.resize((width*2,360),0))
 stills[0].save(OUT/'Dubu-walk.gif',save_all=True,append_images=stills[1:],duration=40,loop=0,disposal=2,optimize=False)
 stills[28].save(OUT/'Dubu-walk.png')
if __name__=='__main__':preview()

