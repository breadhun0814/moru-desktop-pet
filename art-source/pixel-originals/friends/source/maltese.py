"""Maltese A. Key poses on the same 128x112 grid as draw_classic."""
from pathlib import Path
import sys, math
O=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(O.parents[1]/'work/runtime/pdf'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import draw_classic as dc
from draw_classic import Image,ImageDraw,line,xy,key
from math import sin,cos,pi,tau
K='#2c2226'; A='#fff6ed'; S='#e8d7d2'; D='#d1b7b0'; R='#ae8d89'; H='#fffcf6'; P='#f9c7bf'
N=128
dc.duration=lambda i:40
def pose(action,i):
 t=i/N
 def k(*p):return key(t,*p)
 def bump(a,b,c):return k((0,0),(a,0),(b,1),(c,0))
 def hold(a,b,c,d):return k((0,0),(a,0),(b,1),(c,1),(d,0))
 layers=[Image.new('RGBA',(128,112)) for j in range(3)]
 tail,d,front=map(ImageDraw.Draw,layers)
 def poly(q,pts,c,stroke=None,w=2):
  pts=[xy(*p) for p in pts];q.polygon(pts,c)
  if stroke:q.line(pts+pts[:1],stroke,w,joint='curve')
 def oval(q,x,y,w,h,c):
  x,y=xy(x,y);q.ellipse((x-w,y-h,x+w,y+h),c)
 listen=action==1; wave=action==2
 play=action==3
 focus=play*hold(.025,.27,.61,.92)
 tap=play*k((0,0),(.22,0),(.39,1),(.47,.66),(.56,.92),(.75,0))
 notice=hold(.11,.28,.65,.88)*listen
 offer=hold(.18,.36,.66,.85)*wave
 lean=hold(.1,.27,.73,.95)*wave
 perk=listen*(bump(.08,.16,.28)+.55*bump(.4,.46,.54))
 wag=hold(.15,.32,.66,.93)*(listen or wave or play)
 breathe=(1-cos(tau*2*t))/2


 tilt=notice*.083-lean*.028-.056*focus
 dip=2*bump(.095,.16,.26)*wave+1.7*bump(.77,.84,.94)*wave
 dx=2*notice+2*lean-focus*2
 dy=-1.7*breathe-2*notice-1.4*offer+dip+focus*2
 # Anatomical anchor between planted paws. Neck shifts taper out before ground.
 def at(x,y):
  a=min(1,max(0,(57-y)/22))
  return (60+x+a*(dx-(y-25)*tilt),35+y+a*(dy+x*tilt))
 def fill(pts,c,stroke=None,w=2):poly(d,[at(x,y) for x,y in pts],c,stroke,w)
 def ln(pts,c,w=1):line(d,[at(x,y) for x,y in pts],c,w)
 def spot(x,y,w,h,c):oval(d,*at(x,y),w,h,c)
 # Curled plume follows the base with a short delay.
 def plume(u,v):
  a=sin(tau*2*t-.9*u/20)*.11+wag*.34*sin(tau*5*t-1.05*u/20)
  return (86+u*cos(a)+v*sin(a),89-u*sin(a)+v*cos(a)-max(0,-sin(a))*13)
 poly(tail,[plume(x,y) for x,y in [(-7,-3),(3,-5),(9,-8),(13,-13),(16,-12),(19,-8),(19,-4),(16,1),(10,4),(3,4),(-7,3)]],S,K)
 poly(tail,[plume(x,y) for x,y in [(-3,-2),(4,-4),(10,-7),(13,-11),(16,-10),(17,-6),(13,-3),(8,-1),(3,0)]],A)
 # Low, pear-shaped body. The edge under the paws remains level.
 half=[(0,0),(3,0),(7,0),(9,1),(12,1),(18,3),(24,6),(29,11),(32,18),(34,28),(34,36),(33,42),(30,48),(25,53),(19,56),(11,58),(0,58)]
 contour=half+[(-u,v) for u,v in reversed(half[1:-1])]
 fill(contour,S,K,2)
 inner=[(0,3),(5,3),(12,4),(19,6),(26,10),(29,16),(31,26),(30,36),(27,41),(22,46),(16,49),(8,51),(0,51)]
 fill(inner+[(-u,v) for u,v in reversed(inner[1:-1])],A)
 ln([(-18,7),(-15,6),(-11,5),(-7,5)],H,2)
 # Ear roots move with the skull. Tips lag on the return.
 for j in [-1,1]:
  flick=(bump(.45,.50,.60) if j<0 else bump(.51,.55,.63))*(action==0)
  lift=(4*perk if j==1 else 1.2*perk)+flick*2+notice*(2 if j==1 else 0)
  sway=sin(2*tau*t-.75)*.9+lift*.7+offer*1.6
  def ear(u,v):
   a=min(1,max(0,(v-10)/25));return at(j*(u+sway*a),v-lift*a)
  edge=[(16,3),(23,6),(28,9),(33,14),(38,20),(41,26),(42,31),(41,35),(38,38),(34,39),(30,38),(27,36),(25,32),(23,25),(21,19),(19,16)]
  poly(d,[ear(*v) for v in edge],S)
  poly(d,[ear(*v) for v in [(15,6),(23,8),(29,11),(35,17),(39,24),(40,29),(38,32),(34,34),(30,33),(26,29),(23,20),(18,14)]],A)
  line(d,[ear(*v) for v in edge[:13]],K,2)
  line(d,[ear(*v) for v in edge[11:14]],R,1)
  line(d,[ear(*v) for v in edge[13:]],D,1)
 # Ink the crown as continuous two-pixel columns, including ear junctions.
 body=layers[1]
 for col in range(33,89):
  y=next(r for r in range(22,59) if body.getpixel((col,r))[3])
  mid=60+dx+25*tilt
  if abs(col-mid)<=21:
   top=round(35+dy+((col-mid)/9.0)**2+(col-mid)*tilt)
   if top>y:d.rectangle((col,y,col,top-1),fill=(0,0,0,0))
   line(d,[(col,top),(col,top+4)],A,1)
   y=top
  line(d,[(col,y),(col,y+1)],K,1)
 # Eyes are drawn as pairs of lids. Pupil stays inside the lower contour.
 # Both lids share one clock and one snapped head anchor.
 smile=hold(.24,.39,.61,.74)*wave
 def shut(start):
  return k((0,0),(start,0),(start+.025,1),(start+.04,1),(start+.091,0))
 blink=shut([.32,.69,.84,.78][action])
 gaze=k((0,0),(.073,0),(.119,2),(.625,2),(.701,0)) if listen else -k((0,0),(.065,0),(.13,2),(.67,2),(.88,0))*play
 anchorX,anchorY=xy(*at(0,28))
 for j in [-1,1]:
  x=j*12
  spot(x+j*6,35,3,1,P)
  ex,ey=anchorX+x,anchorY+j*round(12*tilt)
  def row(v,a,b,color=K):
   d.line((ex+a,ey+v,ex+b,ey+v),color)
  # Clip a stationary iris behind descending lids. Lower lid rises in a smile.
  amount=max(blink,min(1,smile*2))
  if amount>.64:
   curve=1-4*max(0,smile*2-1)
   for u in range(-7,8):
    v=round(1+curve*(1-(abs(u)/7)**2)) if smile<.5 else 1-round(-curve*(1-(abs(u)/7)**2))
    d.line((ex+u,ey+v,ex+u,ey+v+1),K)
  else:
   upper=-3+round(5*amount)
   lower=4-round(1.7*amount)
   for v in range(upper,lower+1):
    w=[8,8,8,7,7,6,5,4][v+3]
    row(v,-w,w)
    if upper+1<v<lower:
     row(v,2-w,w-2,H)
     tip=min(lower-1,2)
     if v<=tip:
      pupil=3 if v<tip else 2
      p=round(gaze*.65)
      row(v,max(2-w,p-pupil),min(w-2,p+pupil))
 spot(0,31,3,1,K);spot(0,32,2,1,K)
 if smile>.55:
  fill([(-3,36),(3,36),(2,40),(0,41),(-2,40)],'#ed9691',K,1)
 ln([(-5,35),(-4,37),(-2,37),(0,35),(2,37),(4,37),(5,35)],K)
 # Each forepaw has one instance. The raised foreleg replaces the resting one.
 for j in [-1,1]:
  u=offer+tap if j<0 else 0
  px=60+9*j-offer*(9+2*sin(tau*3*t))*(j<0)-int(j<0)*play*k((0,0),(.22,0),(.38,7),(.49,14),(.75,0));py=89-u*(11+1.5*sin(tau*3*t))+tap*play*2*(j<0)
  if u>.15:
   poly(d,[(47,89),(px-6,py+2),(px+5,py+1),(55,84),(54,89)],S)
   line(d,[(48,90),(px-6,py+2)],K,2);line(d,[(54,86),(px+6,py+1)],R)
  pts=[(-8,2),(-8,-1),(-6,-4),(-3,-6),(3,-6),(6,-4),(8,-1),(8,2),(6,5),(-6,5)]
  poly(d,[(px+h,py+v) for h,v in pts],S,K)
  poly(d,[(px+h,py+v) for h,v in [(-6,1),(-5,-2),(-2,-4),(3,-4),(6,-1),(6,1),(3,3),(-4,3)]],A)
  for q in [-1,1]:line(d,[(px+q*2,py+1),(px+q*2,py+3)],D,1)
 if play:
  # Soft ball rolls in, compresses at contact, and rolls away.
  bx=k((0,10),(.1,10),(.46,23),(.83,10),(1,10))
  by=86-3*bump(.48,.58,.7)-1*bump(.7,.75,.8)
  r=8-round(bump(.42,.46,.51))
  oval(front,bx,by,r,8,K);oval(front,bx,by,r-2,6,'#b2bf66')
  oval(front,bx,by-1,r-2,5,'#d7dc78')
  angle=(bx-10)/7
  line(front,[(bx+u*cos(angle)-v*sin(angle),by+u*sin(angle)+v*cos(angle)) for u,v in [(-5,-2),(-2,-2),(1,1),(3,2),(5,2)]],H,2)
  oval(front,bx-3,by-3,1,1,H)
 return layers
def frame(a,i):
 b,d,f=pose(a,i)
 return Image.alpha_composite(Image.alpha_composite(b,d),f)


def export():
 directory=O/'Maltese-A'
 directory.mkdir(exist_ok=True)
 frames=[]
 for a,name in enumerate(['idle','listen','paw','ball']):
  cells=[pose(a,i) for i in range(N)]
  (directory/(name+'.aseprite')).write_bytes(dc.aseprite(cells))
  sheet=Image.new('RGBA',(512,112*(N//4)))
  ims=[]
  for i,(b,d,f) in enumerate(cells):
   im=Image.alpha_composite(Image.alpha_composite(b,d),f)
   l,t,r,h=im.getbbox()
   assert l>0 and t>0 and r<128 and h<112
   assert all(d.getpixel((x,next(y for y in range(22,59) if d.getpixel((x,y))[3])))[:3]==(44,34,38) for x in range(33,89))
   sheet.paste(im,(128*(i%4),112*(i//4)));ims.append(im)
  print(name,len(set(im.tobytes() for im in ims)))
  sheet.save(directory/(name+'.png'));frames.append(ims)
 def board(cols,rows,order,scale):
  v=Image.new('RGB',(cols*114,rows*86),'#faf2e8')
  for j,(a,i) in enumerate(order):
   im=frames[a][i]
   v.paste(im,(114*(j%cols)-1,86*(j//cols)-20),im)
  return v.resize((v.width*scale,v.height*scale),0)
 movie=[board(2,2,[(a,i) for a in range(4)],3) for i in range(N)]
 movie[0].save(directory/'Maltese-A.gif',save_all=True,append_images=movie[1:],duration=40,loop=0,disposal=2)
 board(3,1,[(0,0),(1,58),(2,68)],3).save(directory/'face.png')
 board(4,4,[(a,i) for a in range(4) for i in (14,32,60,94)],2).save(directory/'check.png')
if __name__=='__main__':export()

