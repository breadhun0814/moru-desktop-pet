"""Pixel props for the Maltese preview. All art is authored in 128 x 112 local coordinates."""
from dogrig import *
from draw_classic import box,poly,dot,spark
from math import sin,cos,pi,tau
GOLD="#ffc874"
ink='#493038';wood='#ac6242';bark='#743d34';honey='#ecaa67';sun='#ffd68b';cream='#fff2c9'
wine='#863a45';red='#d95951';salmon='#fa8b6a'
pine='#244e53';jade='#34857d';sea='#61c4aa';ice='#b1ecd4'
plum='#523e6b';purple='#8261ae';lilac='#b692da';mist='#e2ccfa'
def oval(d,x,y,a,b,c,stroke=None,w=1):
 x,y=xy(x,y);a,b=xy(a,b);d.ellipse((x-a,y-b,x+a,y+b),c,stroke,width=w)
def path(d,p,c,w=1):line(d,p,c,w)
def rod(d,start,end,palette):
 for j,c in enumerate(palette):
  r=len(palette)-j
  line(d,[start,end],c,2*r+1)
  for x,y in (start,end):dot(d,x,y,r,c)
def patch(d,x,y,c=red):
 for u,v in [(-2,0),(2,0),(0,-2),(0,2)]:dot(d,x+u,y+v,1,c)
 dot(d,x,y,1,sun)
def bolt(d,x,y):
 dot(d,x,y,2,bark);dot(d,x,y,1,sun);d.point(xy(x,y+1),wood)
def bone(d,x,y):
 for r,c in [(3,bark),(2,cream)]:
  for u in [-6,6]:
   for v in [-2,2]:dot(d,x+u,y+v,r,c)
  line(d,[(x-6,y),(x+6,y)],c,2*r-1)
def glints(d,x,y):
 line(d,[(x,y-3),(x,y+3)],sun);line(d,[(x-2,y),(x+2,y)],sun);dot(d,x,y,1,H)
def shadow(d,x=64,y=103,w=56):
 oval(d,x,y,w,5,'#d8c5b2');oval(d,x,y,w-9,3,'#bc9d8e')
def leaf(d,x,y,j):
 poly(d,[(x,y),(x+j*3,y-6),(x+j*7,y-8),(x+j*6,y-3),(x+j*2,y)],jade,pine)
 line(d,[(x,y),(x+4*j,y-5)],sea)
def lawn(d):
 shadow(d,64,102,59)
 oval(d,64,99,60,6,'#75a26b','#566844')
 oval(d,64,98,56,4,'#aacc72')
 for i in range(13):
  x=15+i*8
  line(d,[(x,99+sin(i)),(x+2,98+sin(i))],'#d5df8a')
def scene(n,t,b,f,x,y):
 z=t*tau
 if n==71:
  shadow(b)
  # Solid timber gable behind the ridge and the sign, down to the arch.
  poly(b,[(11,38),(61,10),(115,38)],wood,bark)
  for j in range(7):
   x=27+j*10
   y=round(12+abs(x+4-61)*.53)
   box(b,x,y,9,39-y,honey,None,0)
   line(b,[(x+1,y),(x+1,37)],sun)
  # Cedar siding and a deep arch.
  box(b,10,32,106,70,wood,ink,3)
  for a in range(12,114,10):
   box(b,a,34,9,66,honey,None,1)
   line(b,[(a+1,39),(a+1,98)],sun)
   for h in (49,75,91):line(b,[(a+5,h),(a+5,h+4)],'#d58b54')
  for j,col in enumerate([bark,sun,honey,bark,'#532f36','#432735']):
   box(b,15+j,26+j,94-2*j,77-j,col,None,36-j)
  for a in (14,109):
   box(b,a-2,43,6,48,wood,bark,1);line(b,[(a-1,44),(a-1,89)],honey)
  for r,c in [(7,ink),(6,bark),(5,wine),(4,red)]:
   path(b,[(6,38),(61,9),(120,38)],c,r*2)
  for j in [-1,1]:
   for q in range(7):
    ax=61+j*(q*8);ay=8+4.15*q
    path(b,[(ax,ay-3),(ax+j*8,ay+1),(ax+j*8,ay+5)],wine,2)
    path(b,[(ax,ay-2),(ax+j*6,ay+1)],salmon,2)
   path(b,[(61,15),(61+55*j,43)],wood,2)
   path(b,[(61,13),(61+55*j,41)],sun,2)
  b.point((7,43),bark)
  # Cap the meeting point of the two diagonal roof tiles.
  poly(b,[(54,7),(59,4),(63,4),(69,7),(69,10),(54,10)],wine,ink)
  line(b,[(58,6),(64,6)],salmon)
  box(b,48,8,27,15,honey,bark,5);bone(b,61,15)
  oval(b,61,93,44,7,red,wine)
  box(f,15,94,94,7,red,wine,3);line(f,[(18,95),(105,95)],salmon,2)
  for i in range(22,105,6):line(f,[(i,98),(i+2,98)],cream)
  box(f,7,99,112,7,wood,ink,2);line(f,[(10,100),(116,100)],sun)
  for a in [14,110]:bolt(f,a,102)
  for a in [11,111]:
   leaf(f,a,96,1);leaf(f,a,96,-1);patch(f,a,90,cream)
  q=sin(pi*max(0,min(1,(t-.55)/.27)))**2
  ax=111+q*5*sin(5*z)
  line(f,[(111,39),(ax,54)],ink,2)
  dot(f,ax,65,2,bark)
  oval(f,ax,58,6,7,'#e99436',ink);oval(f,ax-1,57,4,5,sun)
  line(f,[(ax-3,54),(ax-4,58)],H)
  box(f,ax-8,61,17,4,honey,ink,1);line(f,[(ax-6,62),(ax+6,62)],sun)
  if q>.24:glints(f,95,49-q*9)
 if n==72:
  shadow(b)
  box(b,7,99,114,7,wood,ink,3);line(b,[(10,100),(116,100)],honey,2)
  for j in (-1,1):
   foot=(64+j*44,101);top=(64+j*57,23)
   rod(b,foot,top,[ink,bark,wood,honey])
   rod(b,foot,(64+j*49,84),[ink,wood,honey])
   bolt(b,*foot)
   oval(b,*top,5,5,honey,bark);dot(b,*top,2,ink)
   for off in (0,4):
    line(b,[top,(x+j*(44-off),y+76+off)],bark,3)
    line(b,[top,(x+j*(44-off),y+76+off)],sun)
   for q in range(3):line(b,[(top[0]-3,27+q*2),(top[0]+3,28+q*2)],cream)
   leaf(b,foot[0],98,-j);patch(b,foot[0]-j*7,91,red)
  for i in range(9):
   a=11+i*13;h=27+8*sin(pi*i/8)
   if i<8:line(b,[(a,h),(a+13,27+8*sin(pi*(i+1)/8))],bark)
   if i%2:poly(b,[(a-4,h),(a+4,h),(a,h+6)],red if i%4==1 else sea,bark)
  # The stitched seat and tassels sag towards the weight of the pup.
  def sag(v):return y+76+15*(1-(v/44)**2)
  shape=[(x+i,sag(i)) for i in range(-44,45,2)]
  poly(f,shape+[(x+i,sag(i)+10*(1-abs(i)/55)) for i in range(44,-45,-2)],jade,pine)
  for off,c in [(1,cream),(3,sea),(5,ice)]:
   path(f,[(x+i,sag(i)+off) for i in range(-44+off,45-off)],c,2)
  for i in range(-34,36,7):
   v=sag(i)+10*(1-abs(i)/55)
   line(f,[(x+i,v),(x+i+sin(z),v+3)],pine)
   dot(f,x+i+sin(z),v+3,1,salmon)
  for j in [-1,1]:dot(f,x+44*j,y+76,3,sun,bark)
 if n==73:
  lawn(b)
  q=b if .41<=t<=.94 else f
  for a,j in [(10,1),(117,-1)]:
   box(q,a-7,94,15,8,jade,pine,3)
   box(q,a-4,51,9,47,sea,pine,2);line(q,[(a-2,53),(a-2,95)],ice,2)
   for h in [65,74,85]:bolt(q,a,h)
   path(q,[(a,52),(a,33)],bark,2)
   poly(q,[(a,34),(a+j*15,37+sin(z)),(a+j*11,40),(a+j*15,44),(a,43)],red,wine)
   line(q,[(a+j*3,36),(a+j*8,37)],salmon)
   dot(q,a,33,2,GOLD,bark)
   box(q,a-5,49,11,7,honey,bark,2)
  box(q,13,81,102,9,cream,ink,2)
  for j in range(16,108,13):
   poly(q,[(j,88),(j+4,82),(j+10,82),(j+6,88)],red)
   line(q,[(j+4,83),(j+8,83)],salmon)
  line(q,[(15,89),(112,89)],bark)
  for a in [21,102]:patch(q,a,99,H)
 if n==74:
  shadow(b,64,97,51)
  power=key(t,(0,0),(.06,0),(.26,1),(.7,1),(.95,0))
  q=power*sin(3*z);x0=60-6*q;y0=75+4*power-1.7*(1-cos(2*z))/2
  X=110+q*3;Y=81-8*q
  def rope(v):return (x0+(X-9-x0)*v,y0+(Y-y0)*v+4*sin(pi*v)*(1-power))
  oval(f,X,Y,11,11,wine,ink,2);oval(f,X,Y,9,9,salmon);oval(f,X,Y,5,5,cream,wine,2)
  for i in range(8):
   a=i*pi/4+q*.4;line(f,[(X+7*cos(a),Y+7*sin(a)),(X+10*cos(a+.2),Y+10*sin(a+.2))],red,2)
  for off,c in [(7,ink),(5,jade)]:path(f,[rope(i/18) for i in range(19)],c,off)
  for i in range(11):
   a,b2=rope(i/11);line(f,[(a-1,b2+2),(a+2,b2-2)],cream if i%2 else sea,3)
  for v in [0,.96]:
   a,r=rope(v);oval(f,a,r,4,4,wood,ink);oval(f,a-1,r-1,3,3,sun)
  for j in range(-2,3):line(f,[(x0-3,y0),(x0-8+abs(j),y0+2*j+2*sin(z*3))],red if j%2 else honey,2)

 if n==75:
  lawn(b)
  for a in (96,105,113):oval(b,a,79+sin(a)*3,6,6,sea if a==93 else salmon,ink)
  box(b,89,79,33,18,wood,ink,4)
  for j in range(4):
   for a in range(88+j%2*3,116,7):line(b,[(a,82+j*4),(a+4,82+j*4)],honey,2)
  box(b,84,78,39,5,honey,bark,2);bone(b,109,89)
  for a in (9,33,76):patch(b,a,99,H)
 if n==76:
  shadow(b)
  # Ribbed U-tube with a canvas seam and recessed openings.
  box(b,3,12,122,73,plum,ink,23)
  box(b,5,14,118,61,purple,None,20)
  for u in range(18,115,13):
   line(b,[(u,16),(u-5,23),(u-4,32)],plum,4)
   line(b,[(u+1,16),(u-3,23),(u-3,31)],lilac,2)
  for cx in (33,94):
   for a,h,c in [(32,43,ink),(30,41,plum),(29,39,lilac),(26,36,mist),(25,35,plum),(23,33,'#352a48')]:
    oval(b,cx,63,a,h,c)
   for j in range(24):
    r=j*tau/24;path(b,[(cx+28*cos(r),63+38*sin(r)),(cx+28*cos(r+.09),63+38*sin(r+.09))],cream)
   for j in range(3):
    edge=4+j*3
    path(b,[(cx-16+edge,35),(cx-19+edge,43),(cx-21+edge,58)],'#4d3c66',1)
   for a in (-1,1):
    box(f,cx+a*20-6,94,13,8,wood,bark,2);line(f,[(cx+a*20-4,96),(cx+a*20+4,96)],honey)
   path(f,[(cx-20,87),(cx-14,94),(cx-6,98),(cx+6,98),(cx+14,94),(cx+20,87)],plum,3)
   path(f,[(cx-19,89),(cx-10,97),(cx+8,98),(cx+18,91)],mist,1)
  bone(b,63,21)
 if n==77:
  shadow(b)
  box(b,8,79,108,25,wine,ink,10);box(b,9,77,106,23,red,wine,10)
  oval(b,62,85,52,13,salmon,wine);oval(b,62,86,44,9,'#c25251')
  for j in [-1,1]:
   ax=62+j*45;oval(b,ax,81,10,10,salmon,wine);oval(b,ax-2,78,6,4,'#ffc298')
  box(f,10,91,104,12,red,wine,6)
  path(f,[(13,93),(28,94),(61,96),(98,94),(111,93)],'#ffb794',3)
  for i in range(18,108,6):line(f,[(i,99),(i+2,99)],cream)
  box(f,50,92,24,13,honey,wine,5);bone(f,62,98)
 if n==78:
  shadow(b)
  box(b,6,78,116,28,pine,ink,8);box(b,7,77,114,26,sea,pine,8)
  for i in range(11,118,5):line(b,[(i,101),(i+2,101)],ice)
  for j in range(2):
   for i in range(12):
    ax=12+9*i+2*j;ay=88+10*j+sin(i*3);q=sin(z*3+i)*1.4
    pal=[(jade,sea,ice),(wood,honey,sun),(plum,purple,lilac),(wine,red,salmon)][(i+j*3)%4]
    dest=f if j or i in (0,1,10,11) else b
    for v in (-1,1):
     poly(dest,[(ax,ay),(ax+4*v,ay-3),(ax+4*v+q,ay-9),(ax+q,ay-8),(ax-2*v,ay-3)],pal[1],pal[0])
     line(dest,[(ax,ay-3),(ax+v*2+q,ay-7)],pal[2])
  for j in [15,105]:
   patch(f,j,93,cream);patch(f,j+6,87,sun)
  q=key(t,(0,0),(.53,0),(.68,1),(.82,1),(.99,0))
  xx=74-14*q+7*sin(z)*q;yy=95-16*q
  bone(f,xx,yy)
  if q>.7:glints(f,xx+18,yy-7)
