from studio import *
import studio as st
out=O/'Fennec-A3'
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
  for name in ['fennec_eyes.py','studio.py','dogrig.py','draw_classic.py','names.py','gallery.html']:bundle.write(Path(__file__).parent/name,'source/'+name)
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
  im=Image.new('RGB',(4*268,2*270),'#e7daca');d=ImageDraw.Draw(im)
  for j,n in enumerate(ids):
   x=268*(j%4);y=270*(j//4);d.rounded_rectangle((x+4,y+4,x+263,y+265),16,'#fffaf2')
   pic=composite(frame(n,i,64)).resize((256,224),0)
   im.paste(pic,(x+6,y+5),pic)
   d.text((x+134,y+244),labels[n],font=font,fill=navy,anchor='mm')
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

# Each size is inked at final sprite resolution. A pair shares one baseline.
def face(d,cx,fy,size,t,gaze,shut,blink,grin,tilt,puff,mouth):
 x=round(cx*size);y=round((fy-1)*size)
 big=size>.9;small=size<.6
 span=13 if big else (7 if small else round(13*size))
 # Row = outside half width, white half width, iris half width.
 if big:
  rows=[(8,-1,-1),(8,-1,-1),(7,6,3),(7,6,3),(7,5,2),(6,4,-1),(5,2,-1),(3,-1,-1)]
 elif small:
  rows=[(4,-1,-1),(4,3,1),(3,2,1),(3,1,-1),(2,-1,-1)]
 else:
  rows=[(6,-1,-1),(6,4,2),(5,4,2),(5,3,1),(4,2,-1),(3,-1,-1)]
 height=len(rows)
 for j in (-1,1):
  ex=x+span*j;ey=y+round(tilt*span*.65)*j
  look,dy,q,mode,smile=eyes(t,gaze,shut,blink,grin,j)
  if mode=='wink' and j==-1:q=1
  if mode=='wide':
   radius=round(4.5*size);disk(d,ex,ey+height//2,radius,radius,K,None)
   dot(d,ex-1,ey+height//2-1,1 if big else 0,H)
  elif smile>.5 or mode=='happy' or q>=.68:
   happy=smile>.5 or mode=='happy'
   width=round(5.5*size)
   for k in range(-width,width+1):
    curve=round((k/width)**2*(2 if big else 1))
    yy=ey+(height//2-1+curve if happy else height-2-curve)
    line(d,[(ex+k,yy),(ex+k,yy+1)],K)
  else:
   lid=min(height-3,round(q*(height-2)))
   shift=max(-1,min(1,round(look*.65)))
   for r,(outer,white,iris) in enumerate(rows):
    if r<lid:continue
    def run(w,col,dx=0):line(d,[(ex-w+dx,ey+r),(ex+w+dx,ey+r)],col)
    run(outer,K)
    if r==lid or white<0:continue
    run(white,'#ffffff')
    if dy<0 and r==height-3 and not big:iris=-1
    if dy<0 and r==4 and big:iris=-1
    if dy>0 and big and r==5:iris=1
    if dy>0 and not big and r==1:iris=1
    if iris>=0:
     w=min(iris,white-1-abs(shift))
     if w>=1:run(w,K,shift)
     elif w==0:run(1,K)
  disk(d,x+round(21*size)*j,ey+height+2,round((3+puff*.3)*size),1,blush,None)
 ny=y+height-1
 disk(d,x,ny,2 if big else 1,1,K,None)
 if mouth in ('o','tongue') or grin>.55:disk(d,x,ny+round(5*size),round(3*size),round(3*size),blush,K)
 for j in (-1,1):
  a=2 if big else 1
  line(d,[(x,ny+1),(x,ny+2),(x+j*a,ny+2+a),(x+j*2*a,ny+2+a),(x+j*(2*a+1),ny+1+a)],K)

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
 side=sin(turn);front=cos(turn);back=front<-.18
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
   return (cx+j*(a-twitch*.48*f)*(1-.27*abs(side))-7*side,fy+b-67-twitch*f)
  def shape(pts,col):poly(d,[local(*p) for p in pts],col)
  shape([(4,55),(12,48),(22,42),(31,37),(38,34),(43,34),(46,36),(47,40),(47,53),(45,62),(41,69),(36,73),(26,76),(14,69)],cream)
  shape([(6,55),(17,46),(33,39),(44,37),(45,54),(41,65),(32,73),(16,71)],fur)
  if not back:
   shape([(13,56),(21,49),(30,44),(38,40),(42,40),(43,43),(42,56),(40,63),(35,69),(25,69)],ear)
   line(d,[local(*p) for p in [(13,56),(21,49),(30,44),(38,40),(42,40)]],honey)
   shape([(16,57),(21,52),(26,50),(28,50),(29,52),(27,56),(31,56),(33,58),(32,60),(29,61),(32,64),(31,66),(27,66),(25,69)],cream)
 bottom=95
 disk(d,cx,(fy-17+bottom)/2,28+round(puff*.4),(bottom-fy+17)/2,fur,None)
 if not back:
  for j in (-1,1):
   def cheek(pts,col):poly(d,[(cx+j*(a+puff*.35),fy+b+tilt*j*a*.5) for a,b in pts],col)
   cheek([(0,7),(7,3),(21,6),(28,7),(33,10),(34,12),(32,15),(26,17),(28,18),(24,20),(13,22),(0,23)],cream)
  disk(d,cx,fy+11,13,9,cream,None)
  disk(d,cx-6+12*side,fy-9,2,1,H,None)
 m.alpha_composite(edge(head))
 size=kw.get("size",1)
 dims=xy(128*size,112*size)
 if size!=1:m=m.resize(dims,0)
 if front>.72:
  face(ImageDraw.Draw(m),cx+round(8*side),fy,size,t,gaze+side,shut,blink,grin,tilt,puff,mouth)
 elif not back:
  d=ImageDraw.Draw(m);j=1 if side>0 else -1
  ex=cx+j*round(17-14*front)
  drawy=fy+1
  for h,r in enumerate((7,7,6,6,5,4,3)):
   line(d,[(ex-r,drawy+h),(ex+r,drawy+h)],K)
   if 1<h<6:
    line(d,[(ex-r+2,drawy+h),(ex+r-2,drawy+h)],H)
    if h<=4:line(d,[(ex-2+j,drawy+h),(ex+2+j,drawy+h)],K)
  disk(d,ex-j*5,fy+10,3,1,blush,None)
  disk(d,cx+round(29*side),fy+7,2,1,K,None)
 for j,to in [(-1,left),(1,right)]:
  bx=59+j*9+round(side*9);px=bx-j*tuck[(j+1)//2]*.5+3*step*j;py=93-max(0,j*step)*6+flap*2
  if motion==79 and to:
   px,py=to;to=None
  if to:
   xx,yy=to;amt=min(1,max(abs(xx-bx)/10,abs(yy-89)/12))
   px+=(xx-px)*amt;py+=(yy-py)*amt
  if motion in (8,14,15,16,17,20):py=max(py,62 if motion==16 else 66)
  p=blank();d=ImageDraw.Draw(p)
  if math.hypot(px-bx,py-93)>6:
   ax=bx+max(-8,min(8,(px-bx)*.53));ay=88-min(6,max(0,(88-py)*.35))
   for k in range(9):
    r=k/8;xx=ax+(px-ax)*r+2*j*sin(pi*r);yy=ay+(py-ay)*r
    disk(d,xx,yy,6-r,6-r,gold,None);disk(d,xx,yy-1,5-r,5-r,fur,None)
  disk(d,px,py+1,6,4,gold,None)
  disk(d,px,py,6 if abs(px-bx)<1 and tuck[(j+1)//2]>.5 else 7,4,cream,None)
  for r in [-2,2]:line(d,[(px+r,py+2),(px+r,py+4)],gold)
  m.alpha_composite(edge(p).resize(dims,0))
 if size!=1:return m
 l,a,r,b=m.getbbox()
 return place(m,max(1-l,min(127-r,x)),max(1-a,min(111-b,y)))
st.dog=fennec
st.turned=lambda a,t,x,y:fennec(t,x=x,y=y,turn=a,step=sin(2*a))
def frame(n,i,count):
 global motion
 motion=n;t=i/count;z=tau*t;s=sin(z);u=(1-cos(z))/2
 if 71<=n<=78:return dunes(n,t)
 if n in (1,2,27):
  a=(3 if n!=2 else 5)*z;r=sin(a)
  m=fennec(t,x=10*s*(1 if n!=27 else -1),y=-abs(r)*(5 if n==2 else 1),step=r,lean=4*r,tilt=.06*r,gaze=2*cos(z),wag=.6)
  if n!=27:return blank(),m,blank()
  b,_,f=st.render(n,i,count);return b,m,f
 if n==16:
  r=key(t,(0,0),(.1,0),(.28,1),(.74,1),(.94,0));w=sin(3*z-.7)
  return blank(),fennec(t,lean=4*r,tilt=.08*r,grin=r,left=(50-(13+6*w)*r,93-r*(24+3*cos(3*z))),wag=r,ears=r*w*2),blank()
 if n==3:
  jump=max(0,1-((t-.46)/.18)**2);squash=7*max(0,1-abs(t-.25)*12,1-abs(t-.68)*11)
  bg=blank();d=ImageDraw.Draw(bg);disk(d,61,100,29-13*jump,2,'#e4b991',None)
  return bg,fennec(t,y=-24*jump,squat=squash,ears=-2*jump,grin=jump,flap=jump,wag=.7),blank()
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
 if n==8:
  q=key(t,(0,0),(.17,.4),(.33,1),(.49,.44),(.62,.98),(.82,.33),(1,0))
  r=min(1,u*2.6)
  return blank(),fennec(t,shut=2*r,left=(50+r*(2-17*q),93-r*(10+17*q)),lean=-3*r,tilt=-.06*r,ears=-3*q),blank()
 if n in (9,10):
  b,m,f=st.render(n,i,count);return b,m,place(f,0,6)
 return st.render(n,i,count)
def dunes(n,t):
 z=tau*t;s=sin(z);v=sin(2*z);u=(1-cos(z))/2
 bg=blank();fg=blank();pet=blank();b=ImageDraw.Draw(bg);f=ImageDraw.Draw(fg)
 ink='#593744';red='#c45652';teal='#469e96';sand='#ffcc82';ochre='#c78150';plum='#695183';blue='#373354'
 def body(x,y,size,**opts):
  im=fennec(t,size=size,**opts);pet.alpha_composite(im,xy(x-59*size,y-100*size))
 def dune(d,x,y,w,h):
  disk(d,x,y,w,h,ochre,ink);disk(d,x,y-1,w-1,h-1,sand,None)
  disk(d,x-1,y-h*.25,w*.86,h*.66,'#ffdd9e',None)
  for k in range(11):
   xx=x-w*.72+1.4*w*((k*37)%11)/11;yy=y+(k%3-1)*h*.35
   line(d,[(xx,yy),(xx+2,yy)],cream if k%2 else honey)
 def cactus(d,x,y,h):
  for col,w in [(ink,9),(teal,6)]:
   line(d,[(x,y),(x,y-h)],col,w);dot(d,x,y-h,w//2,col)
   for j in (-1,1):
    yy=y-h*.4+2*j;line(d,[(x,yy),(x+j*8,yy-2),(x+j*8,yy-8)],col,w-2)
  line(d,[(x-1,y-h),(x-1,y-2)],'#bde3a1')
  for k in range(3):dot(d,x+2,y-h+4+6*k,1,'#2f796f')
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
 def ground(x,y,w=32):disk(b,x,y,w,3,'#db945f',None)
 def grass(d,x,y,j):
  for k in range(4):
   dx=j*(k*3-3);h=5+3*(k%3)
   poly(d,[(x-2,y),(x+dx,y-h),(x+2,y)],['#e58e41','#9fa35b','#dca747','#708354'][k])
  disk(d,x,y,4,1,ochre,None)
 def dust(d,x,y,r):
  for k in range(7):
   q=(t*2+k/7)%1
   disk(d,x+r*(4+q*15),y-7*sin(pi*q)-k%3,2-q,1,sand if k%2 else cream,None)
 def tassel(d,x,y):
  xx=x+round(2*s);line(d,[(x,y),(xx,y+4)],ink)
  poly(d,[(xx,y+3),(xx-3,y+10),(xx+3,y+10)],red,ink);dot(d,xx,y+4,1,G)
 if n==71:
  dune(b,64,98,61,10)
  poly(b,[(5,91),(19,32),(64,10),(110,32),(123,91)],red,ink)
  box(b,18,28,92,64,blue,ink,15)
  for k in range(14):spark(b,31+k*5,36+(k*11)%24,1+k%2,G if k%3 else cream)
  dot(b,65,42,7,sand);dot(b,68,39,6,blue)
  for j in (-1,1):
   def side(pts,c,edge=None):poly(b,[(64+j*x,y) for x,y in pts],c,edge)
   side([(11,27),(46,29),(58,92),(41,92),(30,66)],'#a44447',ink)
   side([(13,28),(41,30),(48,66),(35,64)],'#ee8663')
   side([(22,32),(31,33),(42,63),(38,64)],'#ffb470')
   side([(37,64),(45,65),(54,90),(45,90)],'#ff9661')
   line(b,[(64+j*49,64),(64+j*34,67)],gold,4)
   tassel(b,64+j*36,66)
   side([(0,8),(51,33),(0,31)],red,ink)
   side([(0,10),(39,30),(23,30)],'#ffac6b')
   side([(0,11),(12,30),(0,30)],'#ffdf9c')
  for k in range(10):
   x=14+10*k;y=30+round(3*sin(pi*k/9));poly(b,[(x,y),(x+10,y),(x+5,y+7)],teal if k%2 else G,ink)
  line(b,[(64,9),(64,1)],ink,2);poly(b,[(65,1),(80,4+s),(65,8)],teal,ink)
  disk(b,64,92,45,10,red,ink);disk(b,64,89,42,7,'#ffaf75',None)
  q=key(t,(0,0),(.19,1),(.8,1),(1,0))
  body(62,93,.72,squat=q*7,ears=-q*3,tuck=(q,q))
  for j in (13,114):lamp(f,j,80);grass(f,j,96,1 if j==13 else -1)
  for j in range(9):dot(f,32+j*8,97+round(3*sin(j*pi/8)),1,G)
  if .21<t<.76:
   for k in range(2):
    q=(2*t+k/2)%1;x=72+q*9;y=55-19*q;line(f,[(x,y),(x+4,y),(x,y+5),(x+4,y+5)],H,2)
 if n==72:
  dune(b,64,91,61,16);cactus(b,109,77,22);grass(b,13,93,1)
  x=62+13*s;y=80+3*v
  ground(x,91,35)
  for k in range(4):
   xx=13+((k*29-170*t)%95);yy=95+k%3*3;line(b,[(xx,yy),(xx+6,yy)],cream)
  dust(b,x-27,y+6,-1)
  poly(b,[(x-38,y-3),(x-30,y),(x+29,y),(x+40,y-7),(x+37,y+3),(x+25,y+9),(x-29,y+9),(x-36,y+6)],'#246269',ink)
  line(b,[(x-34,y+2),(x-28,y+5),(x+26,y+5),(x+36,y)],teal,4)
  line(b,[(x-30,y+3),(x+28,y+3)],cream)
  for k in (-25,0,25):gem(b,x+k,y+5,3,G)
  body(x-2,y+2,.69,lean=5*cos(z),tilt=.09*cos(z),gaze=2,ears=-3-v,squat=2+2*v,wag=.7)
 if n==73:
  dune(b,64,96,62,12)
  for x in (16,111):cactus(b,x,94,31);grass(b,x,98,1 if x==16 else -1)
  p=(t*2)%1
  q=min(1,max(0,(p-.15)/.66));h=4*q*(1-q)
  x=39+48*(u);y=96-39*h
  ground(x,96,22-10*h)
  rail=b if .25<t<.75 else f
  box(rail,17,74,94,6,cream,ink)
  for j in range(9):line(rail,[(21+j*10,75),(25+j*10,78)],red,3)
  for xx in (17,110):box(rail,xx-3,72,7,10,G,ink)
  squash=6*max(0,1-abs(p-.12)*11,1-abs(p-.86)*11)
  body(x,y,.62,grin=h,step=sin(6*z)*(1-h),flap=h,squat=squash,ears=-3*h,gaze=2*s)
  if .8<p<.97:
   for j in (-1,1):disk(f,x+j*(16+50*(p-.8)),94-4*sin((p-.8)*18),3,2,cream,None)
 if n==74:
  dune(b,64,94,62,15);cactus(b,16,82,24);grass(b,108,91,-1)
  dig=key(t,(0,0),(.1,1),(.51,1),(.63,0))
  r=key(t,(0,0),(.48,0),(.7,1),(.87,1),(1,0))
  disk(b,64,93,20,5,ochre,None)
  body(61,94,.78,squat=dig*(5+2*cos(8*z)),gaze=1,lean=3*v*dig,left=(50-6*dig,93-12*dig*max(0,sin(4*z))),right=(68+5*dig,93-12*dig*max(0,-sin(4*z))),grin=r,ears=-2*dig)
  for j in (-1,1):
   dune(f,64+31*j,96,19,6)
   if dig>.3:
    q=(4*t+.5*(j>0))%1
    for k in range(4):dot(f,64+j*(10+21*q+k),92-13*sin(pi*q)+k*2,1+k%2,sand,ochre)
  if r>.12:gem(f,64,98-16*r,8,teal)
  if r>.7:spark(f,76,74,3,G);spark(f,53,81,2,cream)
  dune(f,64,100,22,5)
 if n==75:
  sky();dune(b,64,95,57,11);grass(b,18,93,1);grass(b,108,96,-1)
  r=key(t,(0,0),(.24,0),(.38,1),(.47,1),(.61,0))
  x=key(t,(0,96),(.23,82),(.38,79),(.47,79),(.67,25),(.86,51),(1,96))
  y=key(t,(0,35),(.22,48),(.38,52),(.47,52),(.68,34),(.86,25),(1,35))
  ground(63,95,31-r*10)
  body(60+6*r,96-16*r,.78,gaze=(x-61)/16,lean=4*cos(z),right=(68+8*r,93-28*r),ears=3*s,grin=r,flap=r)
  for rad,col in [(6,'#ad7546'),(4,'#efb344'),(2,'#fff799')]:dot(f,x,y,rad,col)
  for j in (-1,1):disk(f,x+j*3,y-3,2,1+abs(v)*2,cream,ink)
  dot(f,x,y,2,G,ink);dot(f,x,y,1,H)
  if r>.9:
   for j in (-1,1):spark(f,x+j*8,y-4,2,G)
 if n==76:
  sky();x=63+9*s;y=78+8*v
  for j in range(4):
   xx=22+j*26;yy=94+4*cos(z+j)
   disk(b,xx,yy,17,6,'#b3a3d3',None);disk(b,xx,yy-3,16,5,'#e0d4f1',None)
  for k in range(-45,46):
   yy=y+round(4*sin(z*2+k*.1)*(abs(k)/45)**2)
   line(b,[(x+k,yy),(x+k,yy+12)],ink)
   line(b,[(x+k,yy+1),(x+k,yy+10)],red)
   for h in (2,9):b.point(xy(x+k,yy+h),sand)
   if abs(k)==45:tassel(b,x+k,yy+7)
   if k%9==0 and abs(k)<44:gem(f,x+k,yy+6,3,teal)
  body(x-2,y+1,.74,lean=4*s,tilt=.06*s,ears=3*v,grin=u)
 if n==77:
  dune(b,64,96,60,10)
  for j in (-1,1):palm(b,64+44*j,97,j);grass(b,64+47*j,97,-j)
  x=63+7*s;y=89-4*s*s
  for j in (-1,1):
   line(b,[(64+44*j,46),(x+34*j,y-11)],ink,3)
   line(b,[(64+44*j,46),(x+34*j,y-11)],sand)
  disk(b,x,y-4,35,10,'#236266',ink)
  body(x,y-1,.67,shut=1.8*u,squat=u*6,tilt=.05*s,ears=-3*u)
  for offset,w,c in [(0,11,ink),(0,9,teal),(-3,2,cream),(3,2,'#227c76')]:
   line(f,[(x+j*4,y-11+round(12*cos(j*pi/18))+offset) for j in range(-9,10)],c,w)
  for j in (-1,1):dot(f,x+36*j,y-11,3,G,ink);tassel(f,x+36*j,y-9)
 if n==78:
  dune(b,64,98,60,9);cactus(b,63,72,37)
  for j in (-1,1):
   x=64+30*j
   disk(b,x,76,29,25,ochre,ink);disk(b,x,76,26,22,honey,ink);disk(b,x,78,23,19,ink,blue)
   for k in range(7):
    a=pi*(1+k/6);xx=x+26*cos(a);yy=77+23*sin(a)
    disk(b,xx,yy,4,4,ochre,ink);disk(b,xx,yy-1,3,2,sand,None)
   q=max(0,s*j);q=q*q*(3-2*q)
   if q>.01:body(x,126-35*q,.49,gaze=2*v,ears=3*sin(4*z))
   dune(f,x,91,29,8);grass(f,x+j*20,94,-j)
  ImageDraw.Draw(pet).rectangle((0,87,127,111),fill=0)
  if abs(s)<.4:
   for k in range(3):dot(f,54+10*k,86+3*sin(5*z+k),2,brown)
 return bg,pet,fg

if __name__=='__main__':
 build();make_yard();gif([0,1,3,16,8,39,37,70],'actions');gif(range(71,79),'play')



