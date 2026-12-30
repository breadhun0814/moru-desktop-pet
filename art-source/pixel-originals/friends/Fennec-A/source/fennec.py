from studio import *
import studio as st
out=O/'Fennec-A'
out.mkdir(exist_ok=True)
gray='#a499a3'; shade='#827785';light='#c7bcc5';snow='#fff7f1';ice='#9bd9eb';navy='#33455f';deep='#5285aa';mint='#70c8bb';orange='#ffb560'
labels=labels[:]
motion=0
def eyes(t,gaze,shut,blink,grin,j):
 n=motion;z=t*tau;down=0
 def curve(*keys):return key(t,*keys)
 def pulse(at,w):return max(0,1-abs(t-at)/w)
 q=shut
 if n in (0,1,4,16,19,27,36,37,42,58,80,81):
  q=max(q,pulse({0:.84,1:.48,19:.5,58:.69}.get(n,.12+(n%7)*.11),.061))
 if n in (3,67,68,79):q=max(q,pulse({3:.65,67:.65,68:.55,79:.76}[n],.067))
 if n==3:down=curve((0,0),(.25,-1),(.5,0),(.61,1),(.85,0))
 if n in (9,10,21,28,29,31,33,34,35,48,49,50,51,59,60,61,62,63,68,70,80,81,82):down=1
 if n in (23,32,40,43,46,52,64,75):down=-1
 if n==24:gaze=-2;down=round(cos(z))
 if n==39:
  gaze=curve((0,0),(.09,-2),(.37,2),(.5,2),(.61,-2),(.88,2),(1,0))
  down=1;q=max(q,pulse(.554,.06))
 if n==53:
  blink='open'
  if j==-1:q=curve((0,0),(.21,0),(.31,1),(.59,1),(.71,0))
 if n==58:gaze=curve((0,0),(.19,-2),(.42,-2),(.57,2),(.85,2),(1,0))

 if n==71:q=max(q,curve((0,0),(.14,1),(.77,1),(.92,0)))
 if n in (74,78):down=1
 if n in (75,76):down=-1
 if blink in ('blink','soft'):q=1
 return gaze,round(down),q,blink,grin
def sheet(ids,cols,name,t=.45):
 im=Image.new('RGB',(128*cols,112*math.ceil(len(ids)/cols)),'#f3ece4')
 for j,n in enumerate(ids):
  a=composite(frame(n,round(t*60),60));im.paste(a,(128*(j%cols),112*(j//cols)),a)
 im.save(out/(name+'.png'))

def build():
 data=[];qa=[]
 dc.duration=lambda i:50
 with zipfile.ZipFile(out/'fennec-source.zip','w',8) as bundle:
  for name in ['fennec.py','studio.py','dogrig.py','draw_classic.py','names.py','gallery.html']:bundle.write(Path(__file__).parent/name,'source/'+name)
  for n,title in enumerate(labels):
   count=64;frames=[frame(n,i,count) for i in range(count)]
   a=Image.new('RGBA',(512,112*16));unique=set();touch=[]
   for i,ls in enumerate(frames):
    im=composite(ls);assert im.getbbox(),(n,i)
    unique.add(hash(im.tobytes()));a.paste(im,((i%4)*128,i//4*112))
    r=ls[1].getbbox()
    if r and (min(r[:2])==0 or r[2]==128 or r[3]==112):touch.append(i)
   if touch or len(unique)<6:print(n,len(unique),touch[:3])
   qa.append((n,len(unique),len(touch)))
   import io
   buf=io.BytesIO();a.save(buf,format='PNG');raw=buf.getvalue()
   bundle.writestr(f'sheets/{n:02}.png',raw)
   edit=dc.aseprite(frames);assert struct.unpack_from('<I4H',edit)==(len(edit),0xA5E0,count,128,112)
   bundle.writestr(f'aseprite/{n:02}.aseprite',edit)
   data.append(dict(id=n,title=title,count=count,ms=50,src='data:image/png;base64,'+base64.b64encode(raw).decode()))
  bundle.writestr('index.json',json.dumps(labels,ensure_ascii=False))
 (out/'qa.json').write_text(json.dumps(qa))
 html=Path(__file__).with_name('gallery.html').read_text(encoding='utf-8-sig').replace('말티즈','사막여우').replace('__DATA__',json.dumps(data,ensure_ascii=False))
 (out/'preview.html').write_text(html,encoding='utf-8')
def gif(ids,name):
 frames=[]
 font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',15)
 for i in range(64):
  im=Image.new('RGB',(4*248,2*250),'#e7daca');d=ImageDraw.Draw(im)
  for j,n in enumerate(ids):
   x=248*(j%4);y=250*(j//4);d.rounded_rectangle((x+4,y+4,x+243,y+245),16,'#fffaf2')
   pic=composite(frame(n,i,64)).resize((232,203),0)
   im.paste(pic,(x+8,y+5),pic)
   d.text((x+124,y+222),labels[n],font=font,fill=navy,anchor='mm')
  frames.append(im)
 frames[0].save(out/(name+'.gif'),save_all=True,append_images=frames[1:],duration=50,loop=0)
 frames[9].save(out/(name+'.png'))
def make_yard():
 import io
 global motion
 data=[]
 def pack(ims,title='',bounds=None):
  a=Image.new('RGBA',(512,112*math.ceil(len(ims)/4)))
  for i,m in enumerate(ims):a.paste(m,(128*(i%4),112*(i//4)))
  raw=io.BytesIO();a.save(raw,format='PNG')
  data.append(dict(title=title,src='data:image/png;base64,'+base64.b64encode(raw.getvalue()).decode(),bounds=bounds))
 for n in range(71,79):
  ls=[frame(n,i,64) for i in range(64)]
  pack([composite(v) for v in ls],labels[n],[v[1].getbbox() or [27,46,103,95] for v in ls])
 for n in range(71,79):
  b,m,f=frame(n,0,64)
  pack([Image.alpha_composite(b,f)])
 pack([composite(frame(0,i,64)) for i in range(64)])
 motion=79
 pack([fennec(i/64,flap=.6+.2*sin(i*pi/8),step=.5*sin(i*pi/8),blink='wide',lean=2*sin(i*pi/16)) for i in range(64)])
 pack([fennec(0,squat=q,shut=q/7) for q in [1,5,7,6,4,2,1,0]])
 html=Path(__file__).with_name('dunes.html').read_text('utf-8-sig').replace('__PACK__',json.dumps(data,ensure_ascii=False))
 (out/'playground.html').write_text(html,'utf8')
 with zipfile.ZipFile(out/'fennec-source.zip','a',8) as a:a.write(Path(__file__).with_name('dunes.html'),'source/dunes.html')

style=0
def draweye(d,x,y,look,dy,q,mode,smile):
 def stroke(row,w,color=K,off=0):line(d,[(x+off-w,y+row),(x+off+w,y+row)],color)
 shift=max(-1,min(1,round(look*.66)))
 if smile>.5 or mode=='happy':
  line(d,[(x-5,y+5),(x-3,y+3),(x+3,y+3),(x+5,y+5)],K,2);return
 if mode=='wide':q=0
 close=round(min(1,q)*4)
 if close==4:
  line(d,[(x-5,y+4),(x-3,y+5),(x+3,y+5),(x+5,y+4)],K,2);return
 if style==0 and mode!='wide':
  # Contiguous steps at both edges of the sclera.
  for r,(outer,inner) in enumerate([(8,-1),(8,-1),(7,6),(7,6),(7,5),(6,4),(5,3),(3,-1)]):
   if r<close:continue
   stroke(r,outer)
   if r<=close+1 or inner<0:continue
   stroke(r,inner,'#ffffff')
   if r<=4+dy:stroke(r,min(inner-abs(shift)-1,2 if r==4+dy else 3),K,shift)
 elif style==1 and mode!='wide':
  for r,w in enumerate([6,6,4,4,3,2],1):
   if r<1+close:continue
   stroke(r,w if r<=2+close else min(4,w),K,0 if r<=2+close else shift)
  if close<2:
   stroke(5,2,'#684b45',shift);d.point((x-2+shift,y+3),H)
 else:
  for r,w in enumerate([2,3,4,4,4,4,3,2]):
   if r<close or r>7-close//2:continue
   stroke(r,w,K,shift)
  if close<2:
   stroke(6,2,'#664b48',shift);box(d,x-2+shift,y+2+dy,2,2,H,radius=0)
from PIL import ImageFilter
def outlined(m):
 a=m.getchannel('A');v=Image.new('RGBA',m.size,K);v.putalpha(a.filter(ImageFilter.MaxFilter(3)))
 return Image.alpha_composite(v,m)

for i,title in {6:'앞발 쭉 기지개',8:'앞발로 세수',16:'앞발 인사',37:'큰 귀 쫑긋',42:'소리 따라 귀 기울이기',65:'앞발 포개기',71:'달빛 천막 낮잠',72:'모래언덕 보드',73:'선인장 뛰어넘기',74:'모래 속 보물 찾기',75:'반딧불 사냥',76:'별빛 양탄자',77:'야자수 그늘 해먹',78:'사막 굴 숨바꼭질'}.items():labels[i]=title
fur='#ffdaab'; cream='#fff0d9';gold='#efb67f';ear='#ffb89f';blush='#faa698';brown='#ad6746';honey='#d49262'
def edge(m):return outlined(outlined(m))
def fennec(t,action=0,x=0,y=0,lean=0,squat=0,tilt=0,shut=0,grin=0,gaze=0,blink='open',mouth='',bounce=0,left=None,right=None,tuck=(0,0),puff=0,flap=0,step=0,turn=0,ears=0,wag=0,tail=0,**kw):
 z=tau*t;s=sin(z);v=sin(2*z);u=(1-cos(z))/2
 if action==2:left=(32+5*sin(4*z),89-32*u);grin=1.3*u
 if action==1:lean=5*s;tilt=.14*s;gaze=1.6*s
 cx=round(59+lean*.67);fy=round(67+squat*.7-bounce*.55-s);top=fy-17
 back=turn>.45
 # Tufted tail curls up behind the flank.
 m=blank();d=ImageDraw.Draw(m)
 lift=round(3*sin(z-.3)+wag*6*v+tail*.5)
 def tuft(p):return [(a,b-lift*max(0,(94-b)/23)) for a,b in p]
 poly(d,tuft([(76,89),(87,82),(91,77),(98,76),(103,72),(105,68),(108,68),(112,74),(113,81),(111,86),(108,90),(103,94),(97,95),(78,95)]),gold)
 poly(d,tuft([(78,89),(90,80),(99,76),(106,70),(111,77),(109,85),(101,90),(96,90),(93,92),(87,91)]),cream)
 poly(d,tuft([(98,76),(103,72),(105,68),(108,68),(112,74),(113,81),(111,85),(108,82),(105,83),(104,79),(100,79)]),brown)
 m=edge(m)
 head=blank();d=ImageDraw.Draw(head)
 disk(d,59,87,26,8,gold,None);disk(d,59,85,26,8,fur,None)
 for j in (-1,1):
  twitch=ears*j*.55+flap*2+tilt*j*16
  if motion==37:twitch+=8*max(0,sin(2*z+j*.8))**3
  if motion==42:twitch+=6*max(0,s*j)
  if motion in (5,71,77):twitch-=6*u
  if motion in (1,2,3,73):twitch+=step*j*3
  def local(a,b):
   f=max(0,min(1,(71-b)/38))
   return (cx+j*(a-twitch*.48*f),fy+b-67-twitch*f)
  def shape(pts,col):poly(d,[local(*p) for p in pts],col)
  shape([(4,55),(12,48),(22,42),(31,37),(38,34),(43,34),(46,36),(47,40),(47,53),(45,62),(41,69),(36,73),(26,76),(14,69)],cream)
  shape([(6,55),(17,46),(33,39),(44,37),(45,54),(41,65),(32,73),(16,71)],fur)
  if not back:
   shape([(13,56),(21,49),(30,44),(38,40),(42,40),(43,43),(42,56),(40,63),(35,69),(25,69)],ear)
   line(d,[local(*p) for p in [(13,56),(21,49),(30,44),(38,40),(42,40)]],honey)
   shape([(16,57),(21,52),(26,50),(28,50),(29,52),(27,56),(31,56),(33,58),(32,60),(29,61),(32,64),(31,66),(27,66),(25,69)],cream)
 disk(d,cx,fy+6,28+round(puff*.4),23,fur,None)
 if not back:
  for j in (-1,1):
   def cheek(pts,col):poly(d,[(cx+j*(a+puff*.35),fy+b+tilt*j*a*.5) for a,b in pts],col)
   cheek([(0,7),(7,3),(21,6),(28,7),(33,10),(34,12),(32,15),(26,17),(28,18),(24,20),(13,22),(0,23)],cream)
  disk(d,cx,fy+11,13,9,cream,None)
  disk(d,cx-6,fy-9,2,1,H,None)
  for j in (-1,1):
   ey=fy+round(tilt*j*13)
   disk(d,cx+21*j,ey+9,3+round(puff*.3),1,blush,None)
   draweye(d,cx+13*j,ey,*eyes(t,gaze,shut,blink,grin,j))
  disk(d,cx,fy+6,2,1.5,K,None)
  if mouth in ('o','tongue') or grin>.55:disk(d,cx,fy+11,3,3,blush,K)
  for j in (-1,1):line(d,[(cx,fy+8),(cx+j*2,fy+10),(cx+j*4,fy+10),(cx+j*5,fy+9)],K,1)
 m.alpha_composite(edge(head))
 for j,to in [(-1,left),(1,right)]:
  bx=59+j*9;px=bx-j*tuck[(j+1)//2]*.5+3*step*j;py=93-max(0,j*step)*6+flap*2
  if to:
   xx,yy=to;amt=min(1,max(abs(xx-bx)/10,abs(yy-89)/12))
   px+=(xx-px)*amt;py+=(yy-py)*amt
  if motion in (8,14,15,16,17,20):py=max(py,62 if motion==16 else 66)
  p=blank();d=ImageDraw.Draw(p)
  if math.hypot(px-bx,py-93)>6:
   ax=bx+max(-9,min(9,(px-bx)*.6));ay=88-min(6,max(0,(88-py)*.35))
   disk(d,ax,ay,5,5,gold,None);line(d,[(ax,ay),(px,py)],gold,11);line(d,[(ax,ay-1),(px,py-1)],fur,9)
  disk(d,px,py,6 if abs(px-bx)<1 and tuck[(j+1)//2]>.5 else 7,4,cream,None)
  for r in [-2,2]:line(d,[(px+r,py+2),(px+r,py+4)],gold)
  m.alpha_composite(edge(p))
 l,a,r,b=m.getbbox()
 return place(m,max(1-l,min(127-r,x)),max(1-a,min(111-b,y)))
st.dog=fennec
st.turned=lambda a,t,x,y:fennec(t,x=x,y=y,turn=1-cos(a),step=sin(2*a))
def frame(n,i,count):
 global motion
 motion=n;t=i/count;z=tau*t;s=sin(z);u=(1-cos(z))/2
 if 71<=n<=78:return dunes(n,t)
 if n in (1,2,27):
  a=(3 if n!=2 else 5)*z;r=sin(a)
  m=fennec(t,x=10*s*(1 if n!=27 else -1),y=-abs(r)*(5 if n==2 else 1),step=r,lean=4*r,tilt=.06*r,gaze=2*cos(z),wag=.6)
  if n!=27:return blank(),m,blank()
  b,_,f=st.render(n,i,count);return b,m,f
 if n==3:
  jump=max(0,1-((t-.46)/.18)**2);squash=7*max(0,1-abs(t-.25)*12,1-abs(t-.68)*11)
  return blank(),fennec(t,y=-24*jump,squat=squash,ears=-2*jump,grin=jump,flap=jump,wag=.7),blank()
 if n==66:
  roll=key(t,(0,0),(.16,0),(.47,1),(.7,1),(.96,0))
  m=fennec(t,shut=roll,tuck=(roll,roll),squat=3*roll)
  p=m.crop(m.getbbox()).rotate(-82*roll,Image.Resampling.NEAREST,expand=True)
  p=p.crop(p.getbbox());scale=min(1,107/p.height,124/p.width)
  if scale<1:p=p.resize(xy(p.width*scale,p.height*scale),0)
  result=blank();result.alpha_composite(p,(min(127-p.width,round(63+8*roll-p.width/2)),max(2,99-p.height)))
  return blank(),result,blank()
 if n==5:return blank(),fennec(t,shut=u*1.6,squat=6*u,tuck=(u,u),ears=-2*u),blank()
 if n==7:
  m=fennec(t,shut=u*1.6);f=blank();d=ImageDraw.Draw(f)
  if u>.23:
   disk(d,59,79-s,2+3*u,1+5*u,'#713946',K);disk(d,59,81-s+u,3*u,1.8*u,blush,None)
  return blank(),m,f
 if n==8:return blank(),fennec(t,shut=u*2,left=(40,92-u*(20+7*sin(3*z))),lean=-3*u,tilt=-.06*u),blank()
 if n in (9,10):
  b,m,f=st.render(n,i,count);return b,m,place(f,0,6)
 return st.render(n,i,count)
def dunes(n,t):
 z=tau*t;s=sin(z);v=sin(2*z);u=(1-cos(z))/2
 bg=blank();fg=blank();pet=blank();b=ImageDraw.Draw(bg);f=ImageDraw.Draw(fg)
 ink='#593744';red='#c45652';teal='#469e96';sand='#ffcc82';ochre='#c78150';plum='#695183';blue='#373354'
 def body(x,y,size,**opts):
  im=fennec(t,**opts).resize(xy(128*size,112*size),0);pet.alpha_composite(im,xy(x-59*size,y-99*size))
 def dune(d,x,y,w,h):
  disk(d,x,y,w,h,ochre,ink);disk(d,x,y-1,w-1,h-1,sand,None)
  for k in range(11):
   xx=x-w*.72+1.4*w*((k*37)%11)/11;yy=y+(k%3-1)*h*.35
   line(d,[(xx,yy),(xx+2,yy)],cream if k%2 else honey)
 def cactus(d,x,y,h):
  for col,w in [(ink,9),(teal,6)]:
   line(d,[(x,y),(x,y-h)],col,w);dot(d,x,y-h,w//2,col)
   for j in (-1,1):
    yy=y-h*.4+2*j;line(d,[(x,yy),(x+j*8,yy-2),(x+j*8,yy-8)],col,w-2)
  line(d,[(x-1,y-h),(x-1,y-2)],'#bde3a1')
  for j in (-1,1):dot(d,x+2*j,y-h-4,2,blush)
  dot(d,x,y-h-5,1,G)
 def gem(d,x,y,r,c):
  poly(d,[(x,y-r),(x+r,y),(x,y+r),(x-r,y)],c,ink);line(d,[(x-r+2,y),(x,y-r+2),(x+1,y)],H)
 def palm(d,x,y,j):
  line(d,[(x,y),(x+4*j,y-30),(x,y-60)],ink,9);line(d,[(x,y),(x+4*j,y-30),(x,y-60)],honey,6)
  for k in range(7):line(d,[(x+4*j*sin(pi*k/7)-2,y-6-k*7),(x+4*j*sin(pi*k/7)+2,y-8-k*7)],brown)
  for k in (-1,1,0):
   xx=x+13*k;yy=y-60
   poly(d,[(x,yy),(x+5*k-4,yy-8),(xx,yy-12),(xx+3*k,yy-4),(xx+4*k,yy+3),(x+8*k,yy-3),(x,yy+2)],teal,ink)
   line(d,[(x,yy),(xx,yy-8)],'#9ecf84')
  for k in (-2,2):dot(d,x+k,y-58,3,brown,ink)
 def lamp(d,x,y):
  line(d,[(x,y-11),(x,y-6)],ink);box(d,x-4,y-6,9,13,G,ink,3);box(d,x-2,y-4,5,8,'#fff7b0')
  for k in (-5,5):line(d,[(x-4,y+k),(x+4,y+k)],ink,2)
 def sky():
  disk(b,64,54,54,50,blue,ink,2);dot(b,85,23,10,G);dot(b,89,19,9,blue)
  for j in range(16):
   a=2.4*j;xx=63+43*cos(a);yy=55+40*sin(a)
   if j%4:spark(b,xx,yy,round(1.6+sin(z+j)),cream)
   else:dot(b,xx,yy,1,G)
 if n==71:
  dune(b,64,98,61,10)
  poly(b,[(6,92),(18,36),(63,9),(110,36),(122,92)],red,ink)
  poly(b,[(20,92),(45,39),(83,39),(108,92)],blue,ink)
  for j in (-1,1):
   poly(b,[(64,11),(64+47*j,35),(64+55*j,95),(64+39*j,95),(64+28*j,63),(64+13*j,41)],'#f38a66',ink)
   line(b,[(64+41*j,91),(64+35*j,67),(64+18*j,39)],sand,3)
   line(b,[(64+51*j,62),(64+32*j,66)],ink,3)
  for k in range(9):
   x=19+10*k;y=36-4*sin(k*pi/8);poly(b,[(x,y),(x+10,y),(x+5,y+9)],teal if k%2 else G,ink)
  line(b,[(64,10),(64,1)],ink,2);poly(b,[(65,1),(80,5),(65,8)],teal,ink)
  disk(b,64,91,45,10,red,ink);disk(b,64,89,42,7,'#ffaf75',None)
  body(62,93,.72,squat=u*7,ears=-u*3,tuck=(u,u))
  for j in (13,114):lamp(f,j,78)
  if .21<t<.76:
   for k in range(2):
    q=(2*t+k/2)%1;x=70+q*8;y=57-17*q;line(f,[(x,y),(x+4,y),(x,y+5),(x+4,y+5)],H,2)
 if n==72:
  dune(b,65,91,60,15);cactus(b,110,79,24)
  x=58+17*s;y=79+7*v
  for j in range(8):
   q=(3*t+j*.125)%1;dot(b,x-23-13*q,y+3-10*sin(pi*q),1+j%2,ochre if j%2 else sand)
  poly(b,[(x-37,y-2),(x+30,y-2),(x+40,y-9),(x+36,y+4),(x+24,y+8),(x-30,y+8)],teal,ink)
  line(b,[(x-30,y+3),(x+29,y+3)],G,2)
  body(x,y,.68,lean=6*s,tilt=.13*s,gaze=2*cos(z),ears=-2+v,step=.5*v)
 if n==73:
  dune(b,64,97,61,10)
  for x in (16,111):cactus(b,x,94,28)
  box(b,21,76,85,6,cream,ink)
  for j in range(8):line(b,[(25+j*10,77),(29+j*10,80)],red,3)
  h=max(0,1-((t%0.5-.25)/.17)**2)
  body(39+50*u,94-40*h,.64,grin=h,step=sin(6*z),flap=h,squat=4*max(0,1-abs(t-.8)*15))
  if .41<t%0.5<.49:
   for j in (-1,1):spark(f,47+50*u+17*j,86+v*3,3,G)
 if n==74:
  dune(b,63,93,60,15);cactus(b,17,80,23)
  body(61,91,.79,squat=6*u,gaze=1,lean=3*v,left=(44,89+7*sin(6*z)),right=(74,89-7*sin(6*z)))
  for j in (-1,1):
   dune(f,64+32*j,94,20,7)
   if .13<t<.72:
    q=(6*t+.25*j)%1
    for k in range(4):dot(f,64+j*(11+29*q+k),90-15*sin(pi*q)+k*2,1+k%2,sand,ochre)
  r=key(t,(0,0),(.48,0),(.71,1),(.88,1),(1,0))
  if r>.12:gem(f,64,96-16*r,8,teal)
  if r>.7:spark(f,76,74,3,G);spark(f,53,81,2,cream)
  dune(f,64,99,22,5)
 if n==75:
  sky();dune(b,64,95,57,11)
  reach=max(0,s)**4;x=64+37*cos(z)+7*reach;y=34+13*v+12*reach
  body(61+5*cos(z),96-15*reach,.78,gaze=2*cos(z),lean=4*cos(z),right=(72,91-36*reach),ears=3*s)
  for k in range(6):
   a=z-.12*k;dot(f,64+37*cos(a)+7*max(0,sin(a))**4,34+13*sin(2*a)+12*max(0,sin(a))**4,1,'#efad52')
  for j in (-1,1):disk(f,x+j*3,y-3,2,3,cream,ink)
  dot(f,x,y,3,G,ink);dot(f,x,y,1,H);spark(f,x+6,y-5,2,G)
 if n==76:
  sky();x=63+9*s;y=79+9*v
  for j in range(4):disk(b,23+j*26,95+5*cos(z+j),17,7,'#dfd5ed',None)
  for j in range(-4,5):
   xx=x+j*10;yy=y+3*sin(z+j*.6)
   line(b,[(xx-4,yy),(xx+4,yy)],G,2)
   if j in (-4,4):line(b,[(xx,yy),(xx+j,yy+13)],G,3)
  box(b,x-44,y-1,89,13,plum,ink,4);box(b,x-42,y+1,85,9,red,G,2)
  for j in range(-4,5):gem(b,x+j*9,y+5,3,teal)
  body(x-2,y,.74,lean=4*s,tilt=.08*s,ears=3*v,grin=u)
 if n==77:
  dune(b,64,96,60,10)
  for j in (-1,1):palm(b,64+46*j,97,j)
  x=63+8*s;y=87-5*s*s
  for j in (-1,1):line(b,[(64+46*j,46),(x+34*j,y-8)],ink,3)
  body(x,y,.67,shut=1.8*u,squat=u*6,tilt=.05*s)
  for a,c in [(9,ink),(7,teal),(2,cream)]:
   line(f,[(x+j*4,y-9+round(10*cos(j*pi/18))) for j in range(-9,10)],c,a)
  for j in (-1,1):dot(f,x+36*j,y-9,3,G,ink)
 if n==78:
  dune(b,64,98,60,9);cactus(b,63,72,37)
  for j in (-1,1):
   x=64+30*j
   disk(b,x,76,29,23,ochre,ink);disk(b,x,78,24,16,ink,blue)
   q=max(0,s*j)**.65
   if q:body(x,111-28*q,.51,gaze=2*v,ears=3*sin(4*z))
   dune(f,x,91,29,8)
  ImageDraw.Draw(pet).rectangle((0,88,127,111),fill=0)
  if abs(s)<.4:
   for k in range(3):dot(f,54+10*k,86+3*sin(5*z+k),2,brown)
 return bg,pet,fg
if __name__=='__main__':
 build();make_yard();gif([0,1,3,16,8,39,37,70],'actions');gif(range(71,79),'play')

