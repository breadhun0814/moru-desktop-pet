from dubu_walk import *
OUT=O/'Dubu-profile'
OUT.mkdir(exist_ok=True)
def dogstep(i):
 b,m,f=[Image.new('RGBA',(128,112)) for _ in range(3)]
 rear,body,face=[ImageDraw.Draw(layer) for layer in (b,m,f)]
 a=tau*i/32
 lift=round(1.1*cos(a*2-.65))
 def foot(hind,near):
  phase=(i+16*(not near)+7*hind)%32
  v=max(0,(phase-20)/12)
  dx=phase-10 if phase<=20 else round(10-20*(v-sin(tau*v)/tau))
  dy=round(6*sin(pi*v)**2)
  root=(83 if hind else 48)+(1 if near else -1)
  x=root+dx;y=94-dy
  draw=face if near else rear
  c=ivory if near else '#ddc7bf'
  k=outline if near else '#705753'
  elbow=root+round(dx*.42)+round((2 if hind else -2)*sin(pi*v))
  p=[(root-8,77+lift),(root-8,81+lift),(elbow-6,y-8),(x-6,y-6),(x-8,y-4),(x-8,y-1),(x-6,y),(x+3,y),(x+5,y-2),(x+5,y-5),(elbow+7,84+lift-dy*.6),(root+8,78+lift)]
  shape(draw,p,c);line(draw,p[1:],k,2)
  line(draw,[(x-5,y-1),(x+3,y-1)],mid if near else '#c7a99c')
  if near:line(draw,[(x-4,y-3),(x-4,y-1)],dark)
 for hind in [True,False]:foot(hind,False)
 # curled plume
 def tail(x,y):
  r=.19*sin(a-.55)+.045*sin(2*a)
  return (91+x*cos(r)-y*sin(r),67+lift+x*sin(r)+y*cos(r))
 def plume(p,c,k=None):shape(rear,[tail(*v) for v in p],c,k)
 plume([(1,5),(10,6),(17,2),(20,-4),(20,-11),(17,-17),(13,-20),(7,-21),(1,-19),(-2,-15),(-2,-10),(1,-8),(6,-10),(8,-7),(6,-4),(0,-3)],mid,outline)
 plume([(6,1),(13,0),(17,-5),(18,-11),(15,-16),(10,-19),(4,-18),(0,-15),(0,-11),(6,-13),(10,-11),(11,-7)],ivory)
 oval(body,69,67+lift,31,21,mid,outline)
 oval(body,69,65+lift,29,17,ivory)
 oval(body,72,64+lift,24,16,ivory)
 line(body,[(69,50+lift),(79,50+lift),(84,52+lift)],lit,2)
 for hind in [True,False]:foot(hind,True)
 cx=43;cy=60+round(1.35*cos(2*a-1.3))
 def pts(p):return [(cx+x,cy+y) for x,y in p]
 def fill(p,c,k=None):shape(face,pts(p),c,k)
 def ln(p,c,w=1):line(face,pts(p),c,w)
 # Maltese profile with short muzzle, button nose and a single sleepy eye.
 fill([(-23,-1),(-22,-8),(-18,-14),(-13,-18),(-6,-21),(4,-21),(12,-19),(18,-16),(23,-11),(27,-4),(28,6),(26,13),(20,18),(10,23),(-4,24),(-14,22),(-21,18),(-26,17),(-30,13),(-31,8),(-30,5),(-25,3)],mid,outline)
 fill([(-22,2),(-20,-8),(-16,-13),(-9,-17),(-4,-19),(3,-19),(12,-17),(20,-11),(24,1),(21,10),(11,17),(1,19),(-10,19),(-21,15),(-27,14),(-29,10),(-28,6)],ivory)
 ln([(-17,-10),(-13,-14),(-7,-17),(-3,-17)],lit,2)
 oval(face,cx-30,cy+6,3,2,outline)
 ln([(-29,7),(-28,11),(-25,12),(-22,12),(-20,10)],outline)
 if i%128 in (42,43,44,45):
  ln([(-17,2),(-14,3),(-8,3),(-5,1)],outline,2)
 else:
  for y,r in enumerate([8,8,7,7,6,5,4,3]):
   ln([(-11-r,y-3),(-11+r,y-3)],outline)
   if 2<=y<=5:
    ln([(-11-r+1,y-3),(-11+r-1,y-3)],lit)
    w=3 if y<5 else 2
    ln([(-12-w,y-3),(-12+w,y-3)],outline)
 oval(face,cx-5,cy+7,4,1,pink)
 q=round(2.2*sin(a*2-1.65));h=round(1.4*cos(a*2-2))
 ear=[(11,-19),(18,-16),(24,-11),(30,-3),(32+q,5+h),(31+q,11+h),(27+q,15+h),(22+q,17+h),(16+q,17+h),(11+q,14+h),(8+q,10+h),(6,4),(5,-4),(4,-9)]
 fill(ear,mid)
 fill([(8,-17),(16,-14),(23,-9),(28,-2),(30+q,5+h),(28+q,10+h),(23+q,13+h),(17+q,13+h),(11+q,10+h),(8,3),(7,-4)],ivory)
 ln(ear[:11],outline,2);ln(ear[10:],dark)
 return b,m,f

def make():
 frames=[dogstep(i) for i in range(128)]
 imgs=[Image.alpha_composite(Image.alpha_composite(*a[:2]),a[2]) for a in frames]
 dc.duration=lambda i:40
 for k in range(2):
  cells=[tuple(l.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for l in fr) if k else fr for fr in frames[:32]]
  (OUT/('right.aseprite' if k else 'left.aseprite')).write_bytes(dc.aseprite(cells))
 sheet=Image.new('RGB',(512,224),'#fff7ed')
 for j in range(8):
  m=imgs[4*j];sheet.paste(m,(128*(j%4),112*(j//4)),m)
 sheet.resize((1024,448),0).save(OUT/'cycle.png')
 movie=[]
 for i in range(256):
  v=Image.new('RGB',(384,180),'#fff7ed');d=ImageDraw.Draw(v)
  for j in range(2):
   base=77+j*90
   d.rectangle((0,base+1,383,base+12),'#efe1d3')
   for x in range(10,384,32):
    line(d,[(x,base+5),(x+5,base+5)],'#cebaa8')
    line(d,[(x+17,base+8),(x+19,base+8)],'#d4c2af')
   x=(360-2*i)%512-128
   m=imgs[(i*2+8*j)%128]
   if j:x=256-x;m=m.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
   oval(d,x+64,base+1,37,2,'#d6c3b2')
   v.paste(m,(x,base-94),m)
  movie.append(v.resize((768,360),0))
 movie[0].save(OUT/'Dubu-side.gif',save_all=True,append_images=movie[1:],duration=40,loop=0,disposal=2,optimize=False)
if __name__=='__main__':make()

