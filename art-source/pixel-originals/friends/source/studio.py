"""Maltese animation stage. No app code, network or external artwork needed."""
from pathlib import Path
import sys,json,base64,math,struct,zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dogrig import *
from names import labels
from draw_classic import box,poly,dot,spark
from PIL import ImageFont
from math import sin,cos,pi,tau
out=O/'Maltese-Showcase'
G='#fac364';U='#635484';V='#bfaae9';L='#8ecabb';C='#f68b7f';B='#78bbdf';T='#a15e4c';Y='#ffe3ac'
def blank():return Image.new('RGBA',(128,112))
def disk(d,x,y,w,h,color,edge=K,b=1):
 x,y=xy(x,y);w,h=xy(w,h);d.ellipse((x-w,y-h,x+w,y+h),color,edge,width=b)
def heart(d,x,y,s=1):
 poly(d,[(x+s*u,y+s*v) for u,v in [(-6,-1),(-5,-4),(-2,-5),(0,-3),(2,-5),(5,-4),(6,-1),(5,1),(0,6),(-5,1)]],C,'#994359')
 dot(d,x-3*s,y-2*s,1,H)
def file(d,x,y,c=B):
 box(d,x-7,y-9,15,19,H,K,2);box(d,x-5,y-6,11,4,c)
 for w,h in [(9,0),(7,3),(5,6)]:line(d,[(x-4,y+h),(x-4+w,y+h)],U)
def orb(d,x,y,a,r=8):
 disk(d,x,y,r,r,G,K,2)
 line(d,[(x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)) for u,v in [(-6,-2),(-2,-2),(2,2),(6,2)]],H,2)
 dot(d,x-3,y-3,1,H)
def dog(t,action=0,x=0,y=0,**opt):
 layers=pose(action,round(t*128)%128,**opt)
 im=blank()
 for layer in layers:im.alpha_composite(layer)
 return place(im,x,y)
def place(im,x=0,y=0):
 out=blank();out.alpha_composite(im,xy(x,y));return out
def classic(t,**opt):
 x=opt.pop('x',0)+1;y=opt.pop('y',0)+7
 for side in ['left','right']:
  if opt.get(side):
   a,h=opt[side];opt[side]=(a-x,h-y)
 if opt.get('ears'):opt['ears']*=1.45
 opt['wag']=.3
 return dog(t,x=x,y=y,**opt)
def render(n,i,count):
 t=i/count;z=t*tau;sw=sin(z);u=(1-cos(z))/2;fast=sin(3*z)
 if 41<=n<=70:
  def stepping(**opts):
   if n not in (67,68):return classic(t,**opts)
   # The cat uses canvas coordinates, the other rigs use local paw targets.
   for j,name in [(-1,'left'),(1,'right')]:
    pt=opts.pop(name,None)
    if pt is None:continue
    offset=pt[0]-opts['x']-(52 if j<0 else 71)
    height=96+opts.get('y',0)-pt[1]
    if dog.__name__=='peng':
     opts['step']=j*height/8
     opts['flap']=height/15
    elif dog.__name__=='seal':
     opts['step']=j*height/9
    elif dog.__name__=='fennec':
     opts[name]=(59+j*9+offset,93-height)
    else:
     opts[name]=(60+j*9+offset,89-height)
   return dog(t,**opts)
  dc.cat=stepping
  dc.N=count
  layers=dc.render(n,i)
  if n==68:
   floor={'peng':98,'seal':99,'fennec':101}.get(dog.__name__,95)
   return place(layers[0],0,floor-104),layers[1],place(layers[2],0,floor-104)
  return layers
 back,front=blank(),blank();b=ImageDraw.Draw(back);f=ImageDraw.Draw(front)
 def k(*points):return key(t,*points)
 def h(a=.06,b=.26,c=.7,d=.95):return k((0,0),(a,0),(b,1),(c,1),(d,0))
 def p(a,b,c):return k((0,0),(a,0),(b,1),(c,0))
 def arc(a,b):
  q=max(0,min(1,(t-a)/(b-a)));return 4*q*(1-q)
 def paw(j,x,y,r=1):
  return (60+j*9+(x-60-j*9)*r,89+(y-89)*r)
 def shine(x,y):
  for j in range(3):
   a=(t*2+j/3)%1
   if a<.72:spark(f,x+j*9,y-a*22,round(1+2*sin(a*pi)),[G,C,V][j])
 def boxfront(y=85):
  box(f,21,y,79,107-y,'#d59a67',K)
  box(f,18,y-2,85,7,'#f1bd84',K)
  box(f,54,y,12,106-y,'#ffe1ac')
  line(f,[(26,y+8),(26,103),(47,103)],'#b57853')
 def nap():
  if .26<t<(.57 if n==71 else .82):
   for j in range(2):
    a=(t*2+j/2)%1;X=77+7*a;Q=51-14*a
    line(f,[(X,Q),(X+5,Q),(X,Q+5),(X+5,Q+5)],U,2)
 def stride(cycles,step):
  phase=sin(z*cycles)
  for j,name in [(-1,'left'),(1,'right')]:
   opts[name]=(60+j*9+j*step*cos(z*cycles)*.65,89-step*max(0,j*phase))
  opts.update(lean=2*phase,tilt=.038*phase,bounce=step*.45*abs(phase),wag=.55)
 X=Y=action=0;opts={};H1=h(); g=H1;post=None
 if n in (1,2,27):
  cycles=3 if n!=2 else 5
  stride(cycles,5 if n!=2 else 8)
  X=(11 if n!=27 else -12)*sw;Y=-abs(sin(z*cycles))*(1 if n!=2 else 5)
  opts.update(gaze=1.6*cos(z),squat=2*cos(2*cycles*z))
  if n==27:
   for j in range(4):
    v=(t*3+j/4)%1;line(b,[(15+90*v,97+j),(22+90*v,97+j)],V,1)
   shine(88,39)
 if n in (3,73):
  jump=arc(.29,.63);Y=-(23 if n==73 else 26)*jump
  q=6*p(.16,.265,.33)+7*p(.62,.68,.82)
  opts.update(squat=q,bounce=6*jump-2*p(.64,.67,.78),wag=.7,left=paw(-1,47,84,jump),right=paw(1,73,84,jump),grin=.8*jump)
  if n==73:
   Y+=k((0,-12),(.29,-12),(.63,6),(.85,6),(1,-12))
   
  if .63<t<.76:
   for j in [-1,1]:disk(f,60+j*(27+75*(t-.63)),95+Y-4*p(.63,.7,.76),3,2,YELLOW,U)
 if n==4:
  opts.update(squat=-8*(1-g)+4*p(.12,.28,.39),tuck=(.4*(1-g),)*2,wag=g)
 if n==5:
  opts.update(squat=7*g,shut=g,tuck=(.78*g,.78*g),tilt=-.045*g);nap()
 if n==6:
  opts.update(squat=8*g,bounce=-2*g,shut=g,left=paw(-1,38,97,g),right=paw(1,82,97,g),wag=.8*g)
 if n==7:
  r=p(.14,.48,.86);opts.update(shut=1.5*r,squat=-4*r+4*p(.67,.79,.95),bounce=-r*2)
  if r>.06:
   disk(f,60,75-4*r+4*p(.67,.79,.95),2+4*r,1+5*r,'#613643')
   if r>.4:disk(f,60,72,4*r,2*r,'#e08f91',None)
 if n==8:
  q=k((0,0),(.23,0),(.42,1),(.57,.36),(.71,.9),(.86,.3),(1,0))
  opts.update(left=paw(-1,53-15*q,75-16*q,h(.05,.21,.84,.98)),tilt=-.074*g,shut=g,lean=-2*g)
  if .12<t<.27:disk(f,56,73,2,3,C)
 if n in (9,10):
  bite=g*(.5-.5*cos(3*z));opts.update(squat=4*g+6*bite,shut=bite,wag=g,bounce=-bite)
  poly(f,[(39,89),(43,80),(77,80),(81,89),(80,96),(40,96)],C if n==9 else B,K)
  disk(f,60,81,17,4,YELLOW if n==9 else '#91d9ec')
  if n==9:
   for j in range(7-round(4*g)):disk(f,48+j*4,79-j%2*2,3,2,'#af7350',T)
  else:
   line(f,[(46,81),(54,82),(60,81)],H)
   if bite>.18:disk(f,60,77+3*bite,2,3,C)
  heart(f,60,90,.57)
 if n==11:opts.update(grin=g,wag=g,squat=fast*2*g,bounce=2*g);shine(92,46)
 if n==12:
  r=p(.15,.31,.68);Y=-7*r;opts.update(blink='wide' if r>.25 else 'open',mouth='o' if r>.25 else '',bounce=r*7,squat=-3*r)
  if r>.2:line(f,[(101,20),(99,31)],C,3);dot(f,98,36,2,C)
 if n==13:
  g=h(.04,.36,.64,.97)
  X=-4*g;opts.update(lean=-6*g,gaze=-2*g,ears=3*g)
  if g>.01:
   angle=-pi*g;post="turn"
  if g>.87:
   for j in range(3):dot(f,92+7*j,34,1,U)
 if n in (14,15,17,20,28,29):
  l=r=g;ax=47;bx=73;ay=by=62
  if n==14:opts.update(shut=g,squat=3*g)
  if n==15:
   r=0;ax=42+6*fast;ay=68;opts.update(shut=g,tilt=-.06*g)
   if .18<t<.8:disk(f,77,69+10*((t*3)%1),2,3,B,U)
  if n==17:
   r=0;ax=32;ay=53;opts.update(grin=g,lean=3*g)
   if g>.95:shine(12,54)
  if n==20:
   ax=33;bx=87;ay=72+7*fast;by=72-7*fast;opts.update(grin=g,tilt=fast*.05*g,wag=g);shine(22,41);shine(84,42)
  if n==28:
   ax=47+6*abs(fast);bx=73-6*abs(fast);ay=by=79-3*abs(fast)
   opts.update(grin=g,lean=2*fast); 
   if g>.8 and abs(fast)>.88:spark(f,60,69,3,G)
  if n==29:
   ax=48;bx=72;ay=75+6*fast;by=75-6*fast
   box(f,39,87,43,17,C,K);disk(f,60,87,21,4,Y);line(f,[(41,97),(78,97)],G,2)
   for xx,yy in [(ax,ay),(bx,by)]:line(f,[(xx,89+(yy-89)*g),(xx,yy+6)],T,2)
  opts.update(left=paw(-1,ax,ay,l),right=paw(1,bx,by,r))
 if n==16:action=2
 if n==18:opts.update(squat=g*(4-5*cos(2*z)),shut=g*(1-cos(2*z))*.45,bounce=g*sin(2*z))
 if n==19:action=1
 if n==75:action=3
 if n==21:
  reach=p(.1,.32,.57)
  opts.update(right=paw(1,85,84,reach),lean=4*reach,gaze=2,wag=g)
  xx=88+28*p(.27,.66,.99)
  orb(f,xx,87,(xx-88)/8)
 if n==22:
  box(b,22,55,78,48,T,K);boxfront(61)
  Y=-21+53*g;opts.update(ears=3*fast,shut=g)
  post='hide'
 if n in (23,24):
  xx=64+43*cos(z);yy=31+14*sin(2*z);X=9*cos(z);opts.update(gaze=2*cos(z),lean=3*cos(z),tilt=.078*cos(z),wag=.6)
  if n==23:
   for j in [-1,1]:disk(f,xx+j*(4+2*fast),yy,3+2*fast,5,V if j==-1 else C,U)
   line(f,[(xx,yy-4),(xx,yy+4)],K,2)
  else:
   xx=26+10*sw;yy=86-78*t;X=-5*g
   opts.update(left=paw(-1,34,62,p(.1,.28,.54)))
   if t<.3:disk(f,xx,yy,7,7,'#c2eaed',B);dot(f,xx-2,yy-3,2,H)
   elif t<.55:
    for j in range(6):dot(f,xx+(t-.3)*60*cos(j),63+(t-.3)*60*sin(j),1,B)

 if n==25:
  a=tau*k((0,0),(.06,0),(.94,1),(1,1));X=5*sin(a);Y=2*(cos(a)-1)
  opts.update(lean=5*sin(a),gaze=2*sin(a),wag=1,tilt=.08*sin(a))
  if cos(a)<.999:angle=a;post='turn'
 if n==26:
  X=6*fast*g;opts.update(lean=-7*fast*g,tilt=-.08*fast*g,grin=g,wag=1,bounce=3*abs(fast)*g)
 if n==30:
  opts.update(squat=g*11,shut=g,lean=-2*g,bounce=-3*g,tuck=(.35*g,)*2)
  if .28<t<.75:heart(f,93,40-9*g)
 if 31<=n<=35:
  xx=22;yy=87
  if n==31:
   q=p(.14,.39,.65);xx=24-13*p(.34,.65,.98);opts.update(left=paw(-1,32,84,q),lean=-4*q,gaze=-2)
  if n==32:
   xx=60;yy={'peng':29,'seal':31,'fennec':40}.get(dog.__name__,25)+4*g-1.3*sw;opts.update(squat=4*g,tilt=.04*fast)
  if n==33:
   Y=-13*g;xx=60;yy=91;opts.update(tuck=(.3*g,)*2)
  if n==34:
   xx=15+44*g;yy=90-8*g;opts.update(gaze=-2,lean=3*g)
  if n==35:
   xx=100-77*g;yy=92-15*sin(pi*g);opts.update(left=paw(-1,34,78,p(.5,.7,.89)),gaze=2-4*g)
  file(b if n in (33,34) else f,xx,yy)
 if n==36:
  opts.update(mouth='o' if fast>.2 else '',wag=g)
  box(f,69,7,44,24,H,K,6);poly(f,[(78,29),(78,35),(86,29)],H)
  for j in range(3):dot(f,81+j*10,19-2*sin(3*z-j),2,U)
 if n==37:opts.update(bounce=8*p(.1,.25,.45)+6*p(.41,.55,.88),ears=2*fast,tilt=.04*sw,gaze=sw)
 if n==38:
  opts.update(grin=g,lean=2*sw, left=paw(-1,51,82,g),right=paw(1,69,82,g))
  heart(f,60,85-66*u,.8+.55*u)
 if n==39:
  opts.update(gaze=1.65*key(t,(0,0),(.13,-1),(.41,1),(.59,-1),(.88,1),(1,0)),squat=-2*g)
  for j in [-1,1]:
   poly(f,[(60,83),(60+24*j,76),(60+24*j,98),(60,105)],V,K)
   poly(f,[(60,83),(60+22*j,75),(60+22*j,95),(60,102)],H,K)
   for m in range(3):line(f,[(60+4*j,86+m*4),(60+18*j,81+m*4)],U)
  q=p(.39,.55,.73)
  if q:poly(f,[(60,83),(60+19*cos(pi*q),78-2*q),(60+19*cos(pi*q),91),(60,102)],YELLOW,U)
 if n==40:
  opts.update(grin=g,wag=1,bounce=3*g)
  for j in range(26):
   a=tau*j/26;r=35+24*((t+j*.3)%1);dot(f,63+r*cos(a),56+43*sin(a)*r/59,1+j%2,[G,C,V,L][j%4])
 if n==71:
  nap();opts.update(squat=7*g,shut=h(.08,.26,.58,.7),bounce=6*p(.61,.7,.81),ears=fast)
 if n==72:
  X=9*sw;Y=-6-4*sw**2
  opts.update(shut=g,tilt=.07*sw,tuck=(.9,.9),bounce=1.5*sw)
 if n==74:
  q=g*fast
  opts.update(lean=-6*q,tilt=-.08*q,squat=g*4,ears=2*fast,shut=max(0,-q),wag=g)
 if n==76:
  X=k((0,-28),(.34,-28),(.40,33),(.84,33),(.90,-28),(1,-28));Y=1
  opts.update(squat=5+3*fast,gaze=2*cos(z),bounce=fast*2,lean=3*sw)
  post='tunnel'
 if n==77:
  Y=-3-13*arc(.16,.42)+3*p(.41,.47,.59)
  q=h(.41,.57,.8,.98);opts.update(shut=q,squat=9*q,tuck=(q,q),bounce=-2*q)
  if q>.6:heart(f,89,41+fast*3)
 if n==78:
  opts.update(gaze=1.8*sw,lean=7*sw,tilt=.05*sw,squat=(9+2*fast)*g,shut=p(.33,.46,.65),wag=g)
 if 71<=n<=78:
  from yard import scene
  scene(n,t,b,f,60+X,Y)
 if n==79:
  lift=h(.015,.135,.61,.75)
  dangling=h(.03,.14,.61,.73)
  Y=-17*lift
  opts.update(squat=-4*lift+5*p(.745,.80,.95),bounce=3*lift,tilt=.026*fast*lift)
  if dangling:
   opts.update(left=paw(-1,47,96,dangling),right=paw(1,73,96,dangling))
 if n in (80,81,82):
  opts.update(gaze=1.5*fast,lean=3*sw,wag=g)
  if n==80:
   file(f,55,87);file(f,67,87,V);xx=60+11*fast
   disk(f,xx,84,8,8,'#d3e9ef',U,2);line(f,[(xx+6,90),(xx+12,97)],T,3)
  if n==81:
   stride(3,5);file(f,60+3*fast,79+abs(fast)*2)
  if n==82:
   file(f,58,77+20*g);boxfront(88)
 if n==83:
  disk(b,61,97,46,10,U);disk(b,61,97,41,8,V);disk(b,61,97,36,6,'#3b334f')
  Y=74*h(.08,.4,.59,.88);post='portal';opts.update(shut=g,bounce=3*fast)
 body=dog(t,action,0 if n==76 else X,Y,**opts)
 if post=='hide':ImageDraw.Draw(body).rectangle((0,59,127,111),fill=0)
 if post=='portal':
  ImageDraw.Draw(body).rectangle((0,99,127,111),fill=0)
  line(f,[(20,98),(35,104),(89,104),(101,98)],V,3);shine(23,51)
 if post=='turn':body=turned(angle,t,X,Y)
 if post=='tunnel':
  from PIL import ImageChops
  mask=Image.new('L',(128,112));md=ImageDraw.Draw(mask)
  for cx,q in [(33,1-h(.14,.34,.90,.99)),(94,h(.40,.57,.72,.84))]:
   if q>0:
    # Expand the front aperture as the ears clear the lip.
    peek=max(0,(q-.67)/.33)
    disk(md,cx,63,24,34,255,None)
    if peek:
     disk(md,cx,62,24+9*peek,24,255,None)
    scale=.53+.15*peek
    small=body.resize(xy(128*scale,112*scale),Image.Resampling.NEAREST)
    body=blank()
    body.alpha_composite(small,xy(cx-60*scale,94-94*scale))
    if q<1:body=place(body,0,56*(1-q))
  if .34<t<.4 or .84<t<.9:
   for j in range(3):dot(f,53+10*j,8+3*sin(4*z+j),2,U)
  if not mask.getbbox():body=blank()
  body.putalpha(ImageChops.multiply(body.getchannel('A'),mask))

 return back,body,front
YELLOW='#f7d8a3'

def turned(angle,t,X,Y):
 # Custom rear and profile cels. Feet stay under the trunk as the hips swing.
 im=blank();d=ImageDraw.Draw(im)
 j=1 if sin(angle)>=0 else -1
 profile=abs(sin(angle))
 face=cos(angle)
 if face>.78:
  return dog(t,x=X,y=Y,lean=sin(angle)*9,gaze=j*profile*3,ears=-2*sin(angle),tilt=.05*sin(angle))
 x=61+X;y=Y
 rump=x-j*13*profile
 disk(d,rump,74+y,23,18,S,K,2)
 for sign in [-1,1]:
  px=rump+sign*10;py=90+y-4*max(0,sign*sin(angle*2))
  disk(d,px,py-1,7,5,A,K,2)
 head=x+j*7*profile
 disk(d,head,62+y,32,27,S,K,2);disk(d,head,61+y,30,24,A,None)
 for side in [-1,1]:
  if side==j and -.36<face<.52:continue
  earX=head+side*(32-12*profile**3)
  disk(d,earX,61+y,10,16,S,K,2);disk(d,earX,59+y,8,12,A,None)
 if face>-.36:
  q=min(1,max(0,(.78-face)/.88))
  nose=head+j*(10+25*q)
  if face<.42:disk(d,nose-8*j,69+y,10,7,A,None)
  disk(d,nose,66+y,3,2,K,None)
  for offset in (-1,1):
   if offset==1 and face<.57:continue
   ex=head+j*(7+offset*10+q*21)
   disk(d,ex,62+y,6,4,H,K,2);disk(d,ex+j,61+y,3,3,K,None)
   line(d,[(ex-7,59+y),(ex+7,59+y)],K,2)
   disk(d,ex-3*j,69+y,3,1,P,None)
  if face>.22:line(d,[(nose-4,70+y),(nose-2,71+y),(nose,70+y),(nose+2,71+y),(nose+4,70+y)],K)
  disk(d,head+12*j,88+y,7,6,A,K,2)
 # Curled tail is attached to the rump, never drawn on the face.
 tx=rump-j*16*profile;ty=y+80+2*sin(t*tau*4)
 for width,c in [(14,K),(10,A)]:
  line(d,[(rump,84+y),(tx,ty),(tx-j*3*profile,ty-4)],c,width)
  for px,py in [(rump,84+y),(tx-j*3*profile,ty-4),(tx,ty)]:dot(d,px,py,width//2,c)
 return im


def composite(layers):
 b,m,f=layers
 return Image.alpha_composite(Image.alpha_composite(b,m),f)
def export_all():
 out.mkdir(exist_ok=True)
 assets=out/'sheets';assets.mkdir(exist_ok=True)
 edits=out/'aseprite';edits.mkdir(exist_ok=True)
 meta=[];qa=[]
 for n,name in enumerate(labels):
  count=128 if n in (0,16,19,75) else 72
  ms=40 if count==128 else 50
  dc.duration=lambda i:ms
  frames=[render(n,i,count) for i in range(count)]
  sheet=Image.new('RGBA',(512,112*(count//4)))
  unique=set();touch=[]
  for i,layers in enumerate(frames):
   im=composite(layers)
   assert im.getbbox()
   unique.add(hash(im.tobytes()))
   bounds=layers[1].getbbox()
   if bounds and (min(bounds[:2])<=0 or bounds[2]>=128 or bounds[3]>=112):touch.append(i)
   sheet.paste(im,(128*(i%4),112*(i//4)))
  assert len(unique)>5,(n,name)
  tag=f'{n:02}'
  path=assets/(tag+'.png')
  sheet.save(path)
  raw=dc.aseprite(frames)
  assert struct.unpack_from('<I4H',raw)==(len(raw),0xA5E0,count,128,112)
  (edits/(tag+'.aseprite')).write_bytes(raw)
  meta.append(dict(id=n,title=name,count=count,ms=ms,src='data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()))
  qa.append([n,name,count,len(unique),len(touch)])
  if touch:print('Edge',n,len(touch),flush=True)
  if n%15==0:print('Export',n,flush=True)
 (out/'index.json').write_text(json.dumps([{k:v for k,v in a.items() if k!='src'} for a in meta],ensure_ascii=False,indent=1),encoding='utf8')
 (out/'qa.json').write_text(json.dumps(qa,ensure_ascii=False),encoding='utf8')
 print('Frames',sum(a['count'] for a in meta),flush=True)
def movie(ids,title):
 sheets=[Image.open(out/'sheets'/f'{n:02}.png').convert('RGBA') for n in ids]
 font=ImageFont.truetype('malgunbd.ttf',16)
 cols=4 if len(ids)==8 else 3
 frames=[]
 for j in range(72):
  im=Image.new('RGB',(284*cols,258*((len(ids)+cols-1)//cols)),'#f5ece0')
  d=ImageDraw.Draw(im)
  for i,(n,m) in enumerate(zip(ids,sheets)):
   q=j*(m.height//112*4)//72;X=i%cols*284;Y=i//cols*258
   box(d,X+5,Y+5,274,248,'#fffaf3',None,19)
   c=m.crop((q%4*128,q//4*112,q%4*128+128,q//4*112+112)).resize((256,224),0)
   im.paste(c,(X+14,Y-3),c)
   d.text((X+142,Y+228),labels[n],fill=K,font=font,anchor='mm')
  frames.append(im)
 frames[0].save(out/(title+'.gif'),save_all=True,append_images=frames[1:],duration=50,loop=0,disposal=2)
 frames[27].save(out/(title+'.png'))
if __name__=='__main__':
 export_all()
 movie([3,16,19,41,60,70],'actions')
 movie(list(range(71,79)),'play')

