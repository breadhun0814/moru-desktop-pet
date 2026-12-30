"""Dubu walk study, hand-keyed at the Moru action grid."""
from dubu_walk import *
OUT=O/'Dubu-puppy'
OUT.mkdir(exist_ok=True)
def puppy(i,joy):
 layers=[Image.new('RGBA',(128,112)) for _ in range(3)]
 b,d,f=[ImageDraw.Draw(v) for v in layers]
 z=tau*i/32; bounce=round(1.2*cos(2*z-.5))
 def step(near,back):
  phase=(i+16*(not near)+7*back)%32
  u=max(0,(phase-20)/12)
  offset=phase-10 if not u else round(10-20*(u-sin(tau*u)/tau))
  rise=round(6*sin(pi*u)**2)
  root=(81 if back else 49)+(-2 if near else 2)
  x=root+offset;y=99-rise
  c=ivory if near else '#e1cdc6';k=outline if near else '#674948'
  draw=f if near else b
  p=[(root-8,82+bounce),(root-7,87+bounce),(x-6,y-7),(x-7,y-5),(x-7,y-2),(x-4,y),(x+2,y),(x+5,y-2),(x+6,y-6),(root+7,87+bounce),(root+7,81+bounce)]
  shape(draw,p,c);line(draw,p[1:-1],k,2)
  line(draw,[(x-4,y-1),(x+2,y-1)],mid if near else dark)
  if near:line(draw,[(x-3,y-3),(x-3,y-1)],dark)
 step(False,False);step(False,True)
 def plume(u,v):
  a=.28*sin(z-.6)+.08*cos(2*z)
  return 89+u*cos(a)-v*sin(a),77+bounce+u*sin(a)+v*cos(a)
 shape(b,[plume(*p) for p in [(0,5),(10,6),(16,3),(20,-2),(20,-8),(17,-13),(13,-15),(8,-15),(5,-12),(5,-8),(8,-6),(6,-3),(0,-3)]],mid,outline)
 shape(b,[plume(*p) for p in [(6,1),(13,0),(17,-4),(18,-8),(15,-12),(11,-13),(8,-12),(8,-9),(11,-7),(9,-3)]],ivory)
 oval(d,67,70+bounce,31,21,mid,outline)
 oval(d,67,68+bounce,29,17,ivory)
 line(d,[(65,52+bounce),(75,52+bounce),(81,54+bounce)],lit,2)
 step(True,True)
 step(True,False)
 # Three-quarter face nestled into the shoulder.
 X=47;Y=63+round(1.5*cos(2*z-1.1))
 def p(a):return [(X+x,Y+y) for x,y in a]
 def part(a,c,k=None):shape(f,p(a),c,k)
 def ln(a,c,w=1):line(f,p(a),c,w)
 def spot(x,y,w,h,c):oval(f,x+X,y+Y,w,h,c)
 q=round(1.55*sin(2*z-2.3));r=round(1.3*cos(2*z-2))
 part([(-12,-19),(-20,-15),(-27,-9),(-32,0),(-33,6-r),(-31,10-r),(-27,11-r),(-20,9),(-15,3)],mid,outline)
 oval(f,X,Y,27,24,mid,outline)
 oval(f,X,Y-2,25,20,ivory)
 ln([(-17,-14),(-12,-18),(-7,-19)],lit,2)
 edge=[(10,-22),(16,-20),(22,-16),(28,-9),(33,-1),(34+q,5+r),(32+q,11+r),(29+q,14+r),(24+q,15+r),(19+q,14+r),(15,10+r),(13,5),(12,-2),(10,-9)]
 part(edge,mid)
 part([(8,-20),(14,-19),(20,-15),(27,-8),(31,-1),(32+q,5+r),(30+q,9+r),(27+q,11+r),(22+q,11+r),(18,8+r),(14,1),(11,-10)],ivory)
 ln(edge[:11],outline,2);ln(edge[10:],dark)
 # Chest fur covers the neck seam.
 part([(14,15),(18,16),(24,17),(30,15),(27,20),(20,22),(11,20)],ivory)
 ln([(13,19),(16,18),(17,16)],dark)
 spot(-21,8,2,1,pink);spot(7,8,3,1,pink)
 for x,radius in [(-17,5),(1,7)]:
  if i%128 in (48,49,50,51):
   ln([(x-radius,2),(x-2,3),(x+2,3),(x+radius,2)],outline,2)
  elif joy:
   spot(x,2,3 if radius==5 else 4,4,outline)
   spot(x-1,0,1,1,lit)
   spot(x+1,4,1,0,'#88554b')
  else:
   for row,trim in enumerate([0,0,1,1,2,3,4]):
    w=radius-trim;h=row-1
    ln([(x-w,h),(x+w,h)],outline)
    if 2<=row<=5:
     ln([(x-w+1,h),(x+w-1,h)],lit)
     width=min(w-1,(3 if radius==7 else 2)-int(row==5))
     ln([(x-width,h),(x+width,h)],outline)
 spot(-9,6,2,1,outline)
 if joy:
  tongue=round(.75*sin(2*z))
  part([(-11,10),(-6,10),(-6,13+tongue),(-8,15+tongue),(-10,14+tongue)],pink,outline)
  ln([(-9,11),(-8,12+tongue)],'#ec8582',2)
 ln([(-14,9),(-12,10),(-10,10),(-9,9),(-7,10),(-5,10),(-4,9)],outline)
 return layers
def composite(q):
 return Image.alpha_composite(Image.alpha_composite(*q[:2]),q[2])
def check():
 v=Image.new('RGB',(512,224),'#fcf3e5')
 for j in range(8):
  im=composite(puppy(4*(j%4)+j//4*16,j>=4));v.paste(im,(j%4*128,j//4*112),im)
 v.resize((1280,560),0).save(OUT/'poses.png')


def preview():
 cat=Image.open(O.parent/'Moru/moru/assets/actions/01.png').convert('RGBA')
 dc.duration=lambda j:40
 for joy in [False,True]:
  seq=[puppy(i,joy) for i in range(32)]
  (OUT/('B.aseprite' if joy else 'A.aseprite')).write_bytes(dc.aseprite(seq))
 def sprites(j):
  r=(j//2)%16
  x=r%4*128;y=r//4*112
  return [cat.crop((x,y,x+128,y+112)),composite(puppy(j,False)),composite(puppy(j,True))]
 frames=[]
 for i in range(192):
  scene=Image.new('RGB',(528,105),'#fff7ed');d=ImageDraw.Draw(scene)
  for k,m in enumerate(sprites(i)):
   x=k*176
   d.rounded_rectangle((x+2,2,x+173,102),10,fill=['#f1e8df','#f7ead9','#f7e5de'][k])
   d.text((x+10,9),['MORU','A','B'][k],fill='#805849')
   oval(d,x+90,89,39,2,'#decdbe')
   for j in range(6):
    p=x+15+(24*j+i)%144
    line(d,[(p,94),(p+4,94)],'#cbb8a9')
   scene.paste(m,(x+26,-11),m)
  frames.append(scene.resize((1056,210),0))
 frames[0].save(OUT/'compare.gif',save_all=True,append_images=frames[1:],duration=40,loop=0,disposal=2,optimize=False)
 frames[5].save(OUT/'compare.png')
 actual=[]
 for i in range(192):
  scene=Image.new('RGB',(256,164),'#fff7ed');d=ImageDraw.Draw(scene)
  for j in [0,1]:
   x=(304-2*i)%384-128
   y=71+j*82
   d.rectangle((0,y+1,255,y+8),'#f1e1d1')
   for step in range(12,256,28):line(d,[(step,y+4),(step+3,y+4)],'#c6b7a6')
   m=composite(puppy(i*2,j))
   if j:x=128-x;m=m.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   oval(d,x+64,y,35,2,'#ddcbbb')
   scene.paste(m,(x,y-99),m)
  actual.append(scene.resize((768,492),0))
 actual[0].save(OUT/'across.gif',save_all=True,append_images=actual[1:],duration=40,loop=0,disposal=2,optimize=False)
if __name__=='__main__':preview()

