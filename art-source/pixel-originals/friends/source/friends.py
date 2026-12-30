"""Moru friends / 128 x 112. Run with Pillow. All points drawn on the native pixel grid."""
import sys,math,base64,json
from pathlib import Path
O=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(O.parents[1]/'work/runtime/pdf'))
import draw_classic as lab
from draw_classic import Image,ImageDraw,ImageFont,key,xy,box,line,dot,spark
from math import sin,cos,pi,tau
N=40
lab.duration=lambda i:80
names=['말티즈','아기 펭귄','아기 물범','사막여우']
ids=['maltese','penguin','seal','fennec']
labels=[['꼬리 살랑','총총 걷기','귀 덮고 낮잠','앞발 인사','간식 냄새 킁킁','테니스공 톡','허들 넘기','방석에 폭삭'],
['날개 꼼지락','뒤뚱뒤뚱','꾸벅꾸벅','날개 파닥','물고기 꿀꺽','얼음판 활주','눈더미 점프','눈사람 짝꿍'],
['지느러미 살랑','배로 통통','말랑 낮잠','물개 박수','콧잔등 물방울','공 묘기','튜브 둥둥','조개 속 진주'],
['귀 쫑긋','사뿐사뿐','꼬리 이불','소리 따라 갸웃','모래 파기','반딧불 추적','모래 언덕 숨기','선인장 꽃 피우기']]
K='#302329'; W='#fff8ef'; L='#fffcf6'; P='#f3b9ad'; M='#cb8280'; G='#ffc475'; B='#7fb3ce'; U='#4a5773'; V='#a69acb'
fur=['#fff9f3','#ada3b1','#fffafa','#ffdbab']
shade=['#e5d2ce','#8c8193','#e7dce0','#edb77d']
def ell(d,x,y,w,h,c,k=K,b=2):
 x,y=xy(x,y); w,h=xy(w,h)
 d.ellipse((x-w,y-h,x+w,y+h),c,k,width=b)
def shape(d,pts,c,k=K,b=2):
 pts=[xy(*p) for p in pts]
 d.polygon(pts,c)
 if k: d.line(pts+pts[:1],k,b,joint='curve')
def limb(d,a,b,w,c,k=K):
 for r,col in [(w,k),(w-2,c)]:
  line(d,[a,b],col,r*2+1);dot(d,*a,r,col);dot(d,*b,r,col)
def heart(d,x,y):
 shape(d,[(x+i,y+j) for i,j in [(-5,-1),(-4,-4),(-2,-4),(0,-2),(2,-4),(4,-4),(5,-1),(0,5)]],'#fa9394','#ac5260',1)
 dot(d,x-3,y-2,1,W)
def ball(d,x,y,r,c):
 ell(d,x,y,r,r,c)
 line(d,[(x-r+3,y-3),(x-2,y-1),(x+1,y+2),(x+r-3,y+3)],L,2)
 dot(d,x-2,y-r+3,1,L)
def draw(s,a,i):
 layers=[Image.new('RGBA',(128,112)) for _ in range(3)]
 b,d,f=[ImageDraw.Draw(k) for k in layers]
 t=i/N; z=t*tau; wave=sin(z); fast=sin(3*z); up=(1-cos(z))/2
 def pulse(start,end):
  return sin(pi*(t-start)/(end-start))**2 if start<t<end else 0
 def hold(start,end):return key(t,(0,0),(start,0),(start+.13,1),(end-.13,1),(end,0))
 x=61 if s!=1 else 64
 ground=94; swing=0; move=0; lift=0; duck=0; look=0; incline=0
 close=pulse(.16,.27)+pulse(.82,.93)
 happy=False; ears=0; paw=[0,0];flap=0;tail=sin(2*z); mouth=0; tuck=0
 if a==0:
  ears=pulse(.3,.46)-pulse(.46,.62);flap=up*.25
 if a==1:
  move=fast; x+=round([12,10,10,12][s]*wave)
  swing=fast*[2,4,1,2][s];lift=abs(fast)*[2,1.5,0,3][s];look=cos(z)*2
  ears=.45*fast;flap=.4*fast;tail=sin(4*z)
  if s==2:duck=fast*3;lift=max(0,-fast)*2
 if a==2:
  tuck=hold(.01,.99);close=tuck;duck=tuck*(9+1.5*sin(2*z))
  tail*=1-tuck;ears=-tuck
  if tuck>.8:
   for j in range(2):
    v=(t*2+j*.5)%1
    if v<.86:
     X=88+v*10;Y=32-v*21
     line(f,[(X,Y),(X+5,Y),(X,Y+5),(X+5,Y+5)],'#81799d',2)
 if a==3:
  h=hold(.03,.97)
  if s==0:paw[0]=h*(16+3*fast);incline=h*2
  if s==1:flap=h*(.68+.45*sin(4*z));lift=flap*3
  if s==2:flap=h*(.52-.48*cos(4*z))
  if s==3:ears=fast*h;incline=wave*4;look=wave*2
  happy=h>.45 and s!=3
  if s==2 and flap>.88:
   for j in [-1,1]:line(f,[(x+j*5,65),(x+j*8,61)],G,2)
 if a==4:
  h=hold(.03,.97)
  if s==0:
   X=109-10*h;Y=91-8*h
   for j in [-1,1]:
    for k in [-1,1]:ell(f,X+j*8,Y+k*3,4,4,'#ffdda1',K,1)
   box(f,X-8,Y-3,17,7,'#ffdda1')
   x+=5*h;look=2*h;duck=h*(6+3*fast);swing=3*h;incline=3*h;tail=sin(5*z)
   for j in range(2):
    v=(t*3+j*.5)%1;line(f,[(X+3*j,Y-10-v*9),(X-2+3*j,Y-13-v*9),(X+3*j,Y-16-v*9)],'#c89562')
  if s==1:
   u=key(t,(0,0),(.15,0),(.56,1)); X=14+50*u;Y=77-13*u-47*sin(pi*u)
   if t<.56:
    shape(f,[(X-6,Y),(X-13,Y-5),(X-13,Y+5)],B,U,1)
    ell(f,X,Y,8,5,'#91d3de',U,1);dot(f,X+4,Y-1,1,K);line(f,[(X-3,Y-2),(X-2,Y+1)],U)
   mouth=pulse(.38,.69);look=-2*(1-u);flap=mouth;duck=pulse(.54,.78)*6;happy=t>.56 and t<.89
   if happy:heart(f,99,34-9*pulse(.56,.89))
  if s==2:
   u=sin(pi*t);r=round(8*u);Y=57-25*u+2*fast
   if r>0:
    ell(f,x,Y,r,r,'#c2e6ee','#639fc2',1);dot(f,x-2,Y-r+3,1,L)
   look=0;duck=-3*u;flap=.25*u
  if s==3:
   duck=6*h;paw=[h*(5+6*fast),h*(5-6*fast)];ears=-h*.7
   for j in range(9):
    v=(t*3+j/9)%1;X=x+(-1)**j*(12+36*v)
    dot(f,X,97-16*sin(pi*v),1+j%2,['#d39355','#f4c480'][j%2])
   ell(b,x,97,33,6,'#efc48b','#d9a363',1)

 if a==5:
  if s==0:
   q=abs(sin(z));X=37-25*q;Y=87-20*q
   ball(f,X,Y,8,'#bed369');paw[0]=14*max(0,1-3*q);look=-2;incline=-2;duck=3*(1-q);tail=fast
  if s==1:
   ell(b,64,95,61,10,'#c5e4ef','#82b3d0');line(b,[(28,97),(57,97)],W,2)
   x+=12*wave;look=2*cos(z);swing=5*cos(z);flap=.8;duck=5*abs(cos(z))
   for j in range(3):
    X=x-(39+j*4)*cos(z);Y=91+j*3
    line(f,[(X,Y),(X+6*cos(z),Y)],'#fafafa',2)
  if s==2:
   x+=8*wave;flap=.36+.25*fast;duck=4*(1-abs(sin(2*z)))
   X=x;Y=41-25*abs(sin(2*z))
   ball(f,X,Y,10,'#f08075');dot(f,X+3*cos(z),Y+4*sin(z),2,G)
  if s==3:
   X=64+49*cos(z);Y=37+22*wave
   x+=10*cos(z);look=2*cos(z);ears=cos(z);incline=2*cos(z);paw[int(cos(z)>0)]=12*max(0,wave)
   for j in range(3):dot(f,64+49*cos(z-.14*j),37+22*sin(z-.14*j),1,'#e9a740')
   for j in [-1,1]:ell(f,X+3*j,Y-3,2,2+round(fast),'#d2edf1',U,1)
   ell(f,X,Y,3,3,'#ffdd5b','#95602b',1);dot(f,X,Y,1,W)
 if a==6:
  if s==0:
   Y=85
   for X in [28,96]:
    box(f,X-3,Y-6,7,24,'#de8c72',K);box(f,X-6,99,13,4,'#a3665e',K)
   box(f,28,Y,69,6,W,K)
   for X in range(32,94,12):line(f,[(X,Y+1),(X+3,Y+4)],'#de735c',4)
   lift=28*pulse(.15,.75)
   ground=78 if t<.16 else key(t,(.16,78),(.67,101),(.93,101),(1,78))
   if .48<=t<.98:
    layers[0],layers[2]=layers[2],layers[0];b,f=f,b
   duck=5*(pulse(.01,.24)+pulse(.64,.83));ears=-lift/26;happy=lift>15
  if s==1:
   lift=25*up;duck=4*(1-up);flap=up
   for X,Y,R in [(32,96,16),(55,94,19),(87,96,18),(103,98,12)]:
    ell(b,X,Y,R,9,'#eaf7fa','#92b4ce')
   for j in range(10):
    q=(t+j/10)%1;dot(f,12+j*11,95-27*sin(q*pi),1+j%2,'#b5d5e9')
  if s==2:
   x+=5*wave;ground+=3*sin(2*z);flap=.38+.24*fast
   ell(b,64,99,59,7,'#bce3ed','#7fb8d2',1)
   ell(b,x,ground-5,51,14,'#e78983',K)
   for w,c in [(14,K),(10,'#ef9088')]:
    line(f,[(x-46,ground-6),(x-32,ground),(x,ground+3),(x+32,ground),(x+46,ground-6)],c,w)
   for j in [-1,1]:line(f,[(x+23*j,ground-4),(x+21*j,ground+6)],W,9)
  if s==3:
   h=hold(.02,.98);ground+=round(h*30);ears=fast*.7
   shape(f,[(1,95),(28,79),(54,82),(75,75),(98,79),(126,93),(126,109),(1,109)],'#f3c486','#ac7244')
   line(f,[(6,96),(28,83),(54,86),(75,79),(99,83),(122,94)],'#ffe1aa',3)
   for j in range(9):dot(f,11+12*j,99+3*sin(j*3),1,'#c78b50')
 if a==7:
  if s==0:
   ground-=3;ell(b,x,94,51,13,'#c38593',K);ell(b,x,91,51,12,'#f5b3bc',K)
   line(b,[(24,94),(42,98),(82,98),(96,94)],'#ffe1d8',2)
   lift=14*pulse(.01,.43);tuck=hold(.32,.99);duck=12*tuck+4*pulse(.39,.6);close=tuck
   if tuck>.6:heart(f,98,47+fast*3)
  if s==1:
   x=46;look=2;flap=.5*up;happy=up>.5
   ell(b,99,96,26,6,'#d1e8ef','#8db2cb',1)
   ell(b,100,81,18,17,L,U);ell(b,100,56,14,13,L,U)
   for j in [-1,1]:dot(b,100+j*6,54,1,K)
   shape(b,[(100,57),(99,60),(92,59)],G,'#bc7543',1)
   box(b,85,65,31,5,'#ec8985',K);box(b,106,66,6,12,'#ec8985',K)
   for Y in [76,84]:dot(b,100,Y,2,U)
   box(b,88,39,25,8,'#a69bce',U);dot(b,100,37,4,'#e8daef',U)
   if happy:heart(f,80,30+fast*2)
  if s==2:
   x=50;look=2;incline=2;flap=up*.5;happy=up>.68
   X=105;Y=94-round(21*up)
   ell(f,X,Y,15,5+up*6,'#eeadba','#804f61')
   for j in [-1,0,1]:line(f,[(X,94),(X+j*8,Y-4)],'#bf7387',1)
   ell(f,X,91-10*up,7,7,W,'#78688f');dot(f,X-2,88-10*up,2,'#c8e6eb')
   ell(f,X,96,17,5,'#f5bac3','#804f61')
   if up>.6:spark(f,117,59,4,G)
  if s==3:
   x=49;look=2;ears=wave;happy=up>.7
   for q,r in [((106,90),(106,53)),((106,74),(94,65)),((106,77),(117,70))]:limb(b,q,r,6,'#82b895','#396959')
   box(b,93,82,26,18,'#dc906e',K);box(b,90,80,32,6,'#f7b18c',K)
   for j in range(5):
    v=j*tau/5;ell(b,106+6*up*cos(v),46+6*up*sin(v),1+3*up,1+3*up,'#ff9b9c','#b9536a',1)
   dot(b,106,46,3,G)
   if up>.6:spark(b,92,38,3,G)

 # Skeleton: lock the planted feet to the ground; squash from the top.
 X=round(x);Y=round(ground-lift);C=X+round(swing)
 H=round([55,56,46,46][s]-duck+wave)
 T=Y-H;F=round(T+H*[.48,.46,.49,.46][s]);A=fur[s];S=shade[s]
 def offset(pts):return [(C+u,T+v) for u,v in pts]
 def tailfox(front):
  if front:
   shape(d,[(X-29,Y-9),(X-35,Y-17),(X-37,Y-11),(X-35,Y-4),(X-25,Y),(X+18,Y),(X+32,Y-5),(X+34,Y-11),(X+26,Y-15),(X+7,Y-16),(X-9,Y-12)],A)
   shape(d,[(X+20,Y-15),(X+30,Y-12),(X+32,Y-8),(X+19,Y-2),(X+13,Y-2),(X+17,Y-6),(X+12,Y-10),(X+21,Y-11)],'#b57851',None)
  else:
   u=round(tail*5)
   shape(d,[(X+19,Y-10),(X+34,Y-16),(X+43,Y-23+u),(X+45,Y-20+u),(X+47,Y-11+u*.5),(X+43,Y-4),(X+36,Y-1),(X+19,Y-1)],A)
   shape(d,[(X+35,Y-14),(X+43,Y-20+u),(X+44,Y-19+u),(X+45,Y-12+u*.5),(X+42,Y-10+u*.5),(X+39,Y-13+u*.5),(X+36,Y-12+u*.5)],'#ae7150',None)
 if s==0:
  limb(d,(X+23,Y-6),(X+36,Y-9+6*tail),7,S)
  limb(d,(X+29,Y-7),(X+40,Y-13+7*tail),6,A)
  ell(d,C,(T+Y)//2,33,H//2,S);ell(d,C,(T+Y)//2-1,31,H//2-3,A,None)
  for j in [-1,1]:
   q=round(ears*3*j+incline*.6*j+2*fast*(a==1))
   pts=[(18,7),(25,8),(32,14),(38,23+q),(40,31+q),(37,36+q),(31,37+q),(26,34+q),(23,26+q),(21,16)]
   shape(d,offset([(j*u,v*.85*H/47) for u,v in pts]),S)
   shape(d,offset([(j*u,v*.85*H/47) for u,v in [(15,6),(24,10),(30,15),(35,22+q),(37,29+q),(34,32+q),(30,32+q),(25,27+q),(21,11)]]),A,None)
   line(d,offset([(j*u,v*.85*H/47) for u,v in [(19,9),(22,16),(24,26+q),(28,33+q)]]),'#bc9d99',1)
 if s==1:
  
  ell(d,C,(T+Y)//2-1,36,H//2-1,S)
  ell(d,C,(T+Y)//2-2,34,H//2-4,A,None)
  for j in [-1,1]:
   ell(d,C+j*12,F+6,15,14,W,None)
  ell(d,C,F+11,28,max(6,Y-F-16),W,None)
  for j in [-1,1]:
   u=flap if a!=1 else flap*j+.25
   limb(d,(C+j*29,F+9),(C+j*(32+10*u),F+19-23*u),6,S)
   line(d,[(C+j*29,F+9),(C+j*(32+10*u),F+17-22*u)],A,4)
   cx=X+12*j+j*move*2;cy=Y-2-max(0,j*move*4)
   shape(d,[(cx+u,cy+v) for u,v in [(-6,2),(-6,-1),(-4,-4),(-2,-4),(0,-6),(2,-6),(3,-3),(5,-3),(6,1),(5,3),(-5,3)]],G,K,1)
  line(d,offset([(-24,13),(-20,10)]),W,2);dot(d,C-17,T+8,1,W)
 if s==2:
  for j in [-1,1]:
   limb(d,(X+33,Y-10),(X+40+j*6+tail*2,Y-23+tail*5+j*4),5,A)
  ell(d,C,(T+Y)//2,37,H//2,S)
  ell(d,C,(T+Y)//2-1,35,H//2-3,A,None)
  line(d,offset([(-22,10),(-18,8)]),W,3)
  for j in [-1,1]:
   q=flap
   limb(d,(C+21*j,Y-7),(X+j*(16-11*q)-move*3,Y-5-10*q),6,'#f6eceb')
 if s==3:
  if tuck<.31:tailfox(False)
  for j in [-1,1]:
   rot=.17*j*ears+.25*tuck
   def ear(pts):
    return [(C+j*(21+u*cos(rot)-v*sin(rot)),T+9+u*sin(rot)+v*cos(rot)) for u,v in pts]
   shape(d,ear([(-16,0),(-7,-9),(12,-22),(20,-24),(24,-21),(24,-9),(21,0),(14,10),(4,17),(-10,18)]),'#ffe7c7')
   shape(d,ear([(-9,0),(1,-8),(18,-19),(20,-16),(18,-4),(12,6),(4,9)]),'#ffb49c','#d68b74',1)
   shape(d,ear([(-8,0),(2,-7),(7,-9),(5,-5),(10,-5),(7,-1),(10,1),(3,6)]),W,None)
  ell(d,C,(T+Y)//2,29,H//2,S)
  ell(d,C,(T+Y)//2,27,H//2-2,A,None)
  shape(d,[(C+u,F+v) for u,v in [(-27,0),(-33,4),(-30,9),(-25,12),(-15,15),(0,18),(16,15),(28,12),(33,5),(27,1),(0,-2)]],'#fff1dd',None)
  for j in [-1,1]:line(d,[(C+j*26,F+2),(C+j*33,F+4),(C+j*30,F+10),(C+j*23,F+14)],K,2)
  dot(d,C-5,T+8,2,'#fff0d4')
 # Only one pair of paws. Hide them under the tail in the sleeping fox.
 if s in [0,3]:
  for j in [-1,1]:
   p=paw[int(j>0)];px=round(X+j*(9+p*.29)+move*3);py=round(Y-4-max(0,j*move*5)-p)
   if p>6:limb(d,(X+j*12,Y-10),(px,py),6,A)
   ell(d,px,py,8,6,W if s==3 else A)
   for r in [-2,2]:line(d,[(px+r,py+1),(px+r,py+4)],S,1)
 if s==3 and tuck>.3:tailfox(True)
 # A-style eyes anchored to face. Blink by closing lids instead of translating pupils.
 for j in [-1,1]:
  ex=C+13*j+round(look*.6);ey=F+round(j*incline)
  ell(d,C+j*20,ey+6,4,1,P,None)
  if close>.5 or happy:
   q=-1 if happy else 1
   line(d,[(ex-6,ey+1),(ex-3,ey+q*2),(ex+3,ey+q*2),(ex+6,ey+1)],K,2)
  else:
   shape(d,[(ex+u,ey+v) for u,v in [(-8,-3),(8,-3),(7,1),(4,4),(-4,4),(-7,1)]],K,None)
   shape(d,[(ex+u,ey+v) for u,v in [(-6,-1),(6,-1),(5,1),(3,2),(-3,2),(-5,1)]],L,None)
   px=ex+round(look)
   line(d,[(px-3,ey-1),(px+3,ey-1)],K,2);line(d,[(px-2,ey+1),(px+2,ey+1)],K)
   line(d,[(ex-9,ey-3),(ex+9,ey-3)],K,2)
  if s==2:
   for r in [0,1]:line(d,[(C+j*22,ey+5+2*r),(C+j*28,ey+4+5*r)],K)
 cx=C+round(look);cy=F+3
 if s==1:
  ell(d,cx,cy+2,5,3+mouth*4,G,K,1)
  if mouth>.2:ell(d,cx,cy+3,4,3*mouth,'#943f46',K,1)
 else:
  ell(d,cx,cy,2,1,K,None)
  line(d,[(cx,cy),(cx,cy+3)],K)
  for j in [-1,1]:line(d,[(cx,cy+3),(cx+2*j,cy+5),(cx+4*j,cy+5),(cx+5*j,cy+4)],K)
  if happy and s==0:ell(d,cx,cy+7,2,3,P,K,1)
 if s==3 and a==6:
  d.rectangle((0,86,127,111),fill=(0,0,0,0))
 return layers

