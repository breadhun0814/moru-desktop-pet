from studio import *
import studio as st
out=O/'Penguin-face'
out.mkdir(exist_ok=True)
gray='#a499a3'; shade='#827785';light='#c7bcc5';snow='#fff7f1';ice='#9bd9eb';navy='#33455f';deep='#5285aa';mint='#70c8bb';orange='#ffb560'
labels=labels[:]
for i,name in {6:'날개 쭉 펴기',8:'날개로 볼 닦기',13:'삐쳐서 등 돌리기',16:'날개 흔들기',25:'빙글빙글 돌기',37:'날개 파닥이기',42:'소리 쪽으로 갸웃',65:'날개 접고 쉬기',69:'발끝으로 서기',71:'이글루 낮잠 종',72:'빙산 미끄럼틀',73:'빙판 스케이트',74:'빙어 낚시',75:'물개처럼 공 튕기기',76:'얼음 동굴 빼꼼',77:'온천 목욕',78:'유빙 징검다리'}.items():labels[i]=name
def wing(d,a,b):
 x,y=a;dx,dy=b[0]-x,b[1]-y
 theta=math.atan2(dy,dx);r=math.hypot(dx,dy)/2
 for pad,col in [(2,K),(0,gray)]:
  pts=[]
  for j in range(36):
   h=tau*j/36;u=(r+5+pad)*cos(h);v=(6+pad)*sin(h)*(1-.13*cos(h))
   pts.append((x+dx/2+u*cos(theta)-v*sin(theta),y+dy/2+v*cos(theta)+u*sin(theta)))
  poly(d,pts,col)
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
 if n==71:down=0;gaze=2*pulse(.81,.14)
 if n==72:gaze=2*sin(z);down=cos(z);q=pulse(.58,.065)
 if n==73:down=.55;gaze=2*cos(z+.32)
 if n==74:
  gaze=2;down=curve((0,1),(.36,1),(.58,-1),(.77,-1),(.95,1))
  q=pulse(.31,.05);grin=1 if .67<t<.76 else 0
 if n==75:down=-1;gaze=0;q=max(pulse(.5,.048),pulse(.04,.05))
 if n==76:gaze=2*sin(z*2)
 if n==78:gaze=2*cos(z);down=1;q=pulse(.5,.048)
 if blink in ('blink','soft'):q=1
 return gaze,round(down),q,blink,grin
def peng(t,action=0,x=0,y=0,lean=0,squat=0,tilt=0,shut=0,grin=0,gaze=0,blink='open',mouth='',bounce=0,left=None,right=None,tuck=(0,0),puff=0,flap=0,step=0,turn=0,**kw):
 z=t*tau;im=blank();d=ImageDraw.Draw(im)
 if action==2:left=(27-5*sin(4*z),72-16*(1-cos(z))/2+4*sin(4*z));grin=1-cos(z)
 if action==1:tilt=.18*sin(z);lean=6*sin(z);gaze=2*sin(z)
 cx=round(60+lean*.68);bottom=94;top=round(39+squat-bounce-1.3*sin(z));w=37+round(squat*.22+puff*.45)
 mid=round(top+(bottom-top)*.59)
 disk(d,cx,mid,w,mid-top,shade,K,2)
 disk(d,cx,mid,w-2,mid-top-2,gray,None)
 d.rectangle((0,81,127,111),fill=0)
 disk(d,60,84,w-1,12,shade,K,2)
 disk(d,60,81,w-3,12,gray,None)
 disk(d,cx,mid,w-2,min(89-mid,mid-top-3),gray,None)
 fx=round(cx+lean*.27+gaze*.55);fy=round(top+(94-top)*.47)
 side=sin(turn);front=cos(turn)
 if front>.92:
  disk(d,fx,min(79,fy+13),31,13,snow,None)
  disk(d,60,84,29,10,snow,None)
  for j in (-1,1):disk(d,fx+13*j,min(80,fy+8)+round(j*tilt*13),15,14,snow,None)
  disk(d,fx,min(80,fy+13),16,10,snow,None)
  for j in (-1,1):
   ex=fx+j*13;ey=fy+round(tilt*j*13);disk(d,ex+j*6,ey+9,4+round(puff*.4),2,'#ffc7bc',None)
   ey-=2
   look,dy,q,mode,smile=eyes(t,gaze,shut,blink,grin,j)
   if mode=='wink' and j==-1:q=1
   draweye(d,ex,ey,look,dy,q,mode,smile)
  if mouth in ('o','tongue') or grin>.5:disk(d,fx,fy+10,4,4,C,K,2)
  disk(d,fx,fy+7,5,3,orange,K,2)
 elif front>-.6:
  j=1 if side>0 else -1
  width=round(29*((front+.6)/1.52)**.7)
  x0=cx+j*(33-width)
  disk(d,x0,fy+12,width,14,snow,None)
  disk(d,x0,fy+6,max(2,width-4),11,snow,None)
  if front>.51:draweye(d,x0+11*j,fy-2,j,0,0,'open',0)
  if front>-.34:
   ex=x0-j*round(12*max(0,front))
   draweye(d,ex,fy-2,j,0,.82 if front<-.1 else 0,'open',0)
   disk(d,ex-4*j,fy+9,3,2,'#ffc7bc',None)
   disk(d,cx+round(36*side),fy+7,5,3,orange,K,2)
 else:
  disk(d,60-round(18*side),86,8,5,shade,None)
 disk(d,cx-18,top+10,2,1,H,None);dot(d,cx-14,top+7,1,H)
 for j,to in [(-1,left),(1,right)]:
  if j*side>.42:continue
  tx=60+j*29+round(21*side) if j*side<0 else 60+j*29;ty=81
  if to:
   a,h=to;r=min(1,max(abs(a-60-j*9)/12,abs(h-89)/11));to=(tx+j*3+(a-tx-j*3)*r,86+(h-86)*r)
  else:to=(tx+j*(3+10*flap-13*tuck[(j+1)//2]),86-16*flap)
  wing(d,(tx,ty-3),to)
 for j in (-1,1):
  px=60+j*round(12-4*abs(side))+round(2*j*step+side*6);py=94-round(max(0,j*step)*5)
  box(d,px-7,py-3,15,7,K,radius=3)
  for k in (-1,0,1):dot(d,px+4*k,py-2+abs(k),3,K)
  box(d,px-5,py-2,11,5,orange)
  for k in (-1,0,1):dot(d,px+4*k,py-2+abs(k),1,orange)
 return place(im,x,y)
st.dog=peng
st.turned=lambda a,t,x,y:peng(t,x=x,y=y,turn=a,step=sin(2*a))

def floe(d,x,y,w):
 disk(d,x,y+4,w,6,deep,navy)
 for a in range(-w+5,w-2,7):line(d,[(x+a,y+3),(x+a,y+7)],ice,2)
 disk(d,x,y,w,6,'#ddf6fe',navy);disk(d,x,y-1,w-3,4,H,None)
def fish(d,x,y):
 poly(d,[(x+4,y),(x+12,y-5),(x+12,y+5)],mint,navy)
 disk(d,x,y,8,5,mint,navy);line(d,[(x-5,y+2),(x+5,y+2)],H,2);dot(d,x-4,y-1,1,K)
def pengframe(n,i,count):
 global motion
 motion=n
 t=i/count;z=t*tau;s=sin(z);u=(1-cos(z))/2;fast=sin(3*z)
 if n not in (1,2,3,6,7,27,37) and not 71<=n<=78:return st.render(n,i,count)
 bdy=blank();bg=blank();fg=blank();b=ImageDraw.Draw(bg);f=ImageDraw.Draw(fg)
 def k(*points):return key(t,*points)
 def body(x=64,y=97,scale=1,**args):
  nonlocal bdy
  im=peng(t,**args);sz=xy(scale*128,scale*112)
  bdy.alpha_composite(im.resize(sz,0),xy(x-60*sz[0]/128,y-97*sz[1]/112))
 def pool():
  box(b,3,74,122,37,'#9bd9eb',radius=12)
  for j in range(10):
   x=10+(j*29+12*s)%100;y=79+j*7%29
   line(b,[(x,y),(x+6,y)],H,1)
 def stars(x,y):
  for j in range(3):spark(f,x+j*8,y+4*sin(2*z+j),2+j%2,G if j!=1 else H)
 if n in (1,2,27):
  a=(5 if n==2 else 3)*z;v=sin(a);r=abs(v)
  body(64+(1 if n!=27 else -1)*17*s+2*v,97-(5 if n==2 else 1)*r,step=v,lean=5*v,tilt=v*.08,flap=.3+.27*cos(a),gaze=1.8*cos(z),grin=.8 if n==2 else 0)
  if n==27:stars(92,42)
 if n==3:
  r=max(0,1-((t-.46)/.19)**2)
  body(y=97-27*r,flap=r,squat=6*max(0,1-abs(t-.24)*11,1-abs(t-.69)*11),grin=r)
 if n==6:body(flap=1.35*u,shut=u,squat=-6*u)
 if n==7:
  body(shut=u*1.4,squat=-4*u)
  if u>.2:disk(f,64,74-3*u,1+4*u,1+5*u,'#723b4f',K);disk(f,64,74+u,3*u,2*u,C,None)
 if n==37:body(flap=.7-.7*cos(5*z),bounce=5*u,lean=4*s)
 if n==71:
  disk(b,64,68,59,54,'#caedff',navy,2);b.rectangle((0,99,127,111),fill=0)
  for j in range(5):
   y=25+13*j;dx=int(58*math.sqrt(1-((y-68)/54)**2))-1
   line(b,[(64-dx,y),(64+dx,y)],'#85bddf',2)
   for x in range(64-dx+13,64+dx-8,23):line(b,[(x,y),(x,y+12)],'#85bddf',2)
  box(b,16,26,96,79,deep,navy,40);box(b,20,30,88,74,navy,deep,38)
  floe(b,64,100,60)
  disk(b,64,94,42,8,C,navy);disk(b,64,92,39,6,'#ffceaa',None)
  q=k((0,0),(.18,1),(.7,1),(.8,0),(1,0))
  body(64,94,.86,shut=q,squat=q*(8+2*fast),tuck=(q,q),blink='wide' if .75<t<.91 else 'open')
  x=102+round(3*sin(8*z) if .68<t<.86 else 0)
  line(f,[(102,29),(x,42)],navy,2);dot(f,x,50,2,orange,navy);disk(f,x,45,5,5,G,navy);box(f,x-7,47,15,4,orange,navy)
  if q>.8:
   for j in range(2):
    v=(t*2+j*.5)%1;xx=39+12*v;yy=48-18*v;line(f,[(xx,yy),(xx+5,yy),(xx,yy+5),(xx+5,yy+5)],H,2)
 if n==72:
  for x in (15,28,41,54,67):
   y=50+(x-15)*.7;box(b,x,y,14,104-y,ice,deep,3);line(b,[(x+3,y+4),(x+3,98)],H,2)
  for c,w in [(navy,10),(ice,8),(H,4)]:line(b,[(3,51),(26,51),(77,96),(121,96)],c,w)
  r=k((0,0),(.10,0),(.56,1),(.68,1),(.98,0));h=max(0,min(1,r*68/51))
  hop=sin(pi*r) if t>.68 else 0
  body(26+68*r,48+45*h-23*hop,.6,flap=u+.45*hop,grin=u,lean=4*s,step=fast*hop)
  if .48<t<.73:stars(93,85)
 if n==73:
  floe(b,64,98,61);x=64+24*s
  for j in range(3):line(b,[(x-13-6*j,94+j),(x+2,94+j)],ice)
  body(x,94,.76,flap=.88+.16*fast,tilt=.16*s,lean=8*s,step=fast,gaze=2*cos(z))
  for j in (-1,1):
   y=95-max(0,j*fast)*4;box(f,x+9*j-6,y-2,13,4,C,navy);line(f,[(x+9*j-7,y+3),(x+9*j+7,y+3)],navy,2)
 if n==74:
  pool();floe(b,42,95,39);disk(b,101,94,18,6,navy,deep)
  q=k((0,0),(.34,0),(.56,1),(.76,1),(.95,0));x=102-5*q;y=93-44*q
  body(40,93,.83,gaze=2,right=(89,79-10*q),lean=4-8*q,grin=0)
  line(f,[(61,80),(83,39-17*q),(x,45-16*q)],navy,4);line(f,[(61,80),(83,39-17*q),(x,45-16*q)],orange,2)
  line(f,[(x,45-16*q),(x,y)],navy);disk(f,x,y-5,3,4,C,navy)
  if q>.06:fish(f,x,y)
  if .2<q<.8:stars(91,81)
 if n==75:
  floe(b,64,98,55);v=abs(sin(z));x=64+10*s
  body(x,96,.81,flap=.38+.5*v,squat=5*(1-v),gaze=s)
  y=41+3*(1-v)-27*v
  disk(f,x,y,11,11,'#fff9de',navy,2)
  for j,col in enumerate([C,ice,G]):
   a=j*tau/3+z;poly(f,[(x,y)]+[(x+9*cos(a+r*.1),y+9*sin(a+r*.1)) for r in range(11)],col)
  dot(f,x,y,2,H);dot(f,x-4,y-5,1,H)
 if n==76:
  pool()
  for x,j in [(33,0),(95,1)]:
   floe(b,x,97,29);disk(b,x,66,30,38,ice,navy,2);disk(b,x,68,25,32,navy,deep,2)
   for m in range(-2,3):
    xx=x+m*10;yy=32+2*m*m;box(f,xx-6,yy-3,13,9,H,ice,4);poly(f,[(xx-3,yy+4),(xx,yy+11+m),(xx+2,yy+4)],'#c6ebfb')
   q=(max(0,cos(z-j*pi))**.68)
   if q:body(x,92+39*(1-q),.55,gaze=2*fast,lean=4*fast,blink='wide' if j else 'open')
   box(f,x-28,91,57,14,ice,deep,6);box(f,x-27,91,55,6,H,radius=3)
  ImageDraw.Draw(bdy).rectangle((0,94,127,111),fill=0)
 if n==77:
  disk(b,64,84,62,25,navy,None);disk(b,64,84,59,22,mint,None)
  for j in range(22):
   a=tau*j/22;disk(f if j<12 else b,64+54*cos(a),85+18*sin(a),8,5,[gray,light,shade][j%3],navy)
  body(64,96+2*s,.86,shut=u*2,tuck=(1,1))
  ImageDraw.Draw(bdy).rectangle((0,84,127,111),fill=0)
  box(f,19,83,90,14,mint,radius=6)
  for j in range(6):
   x=29+13*j;y=86+2*sin(z+j);line(f,[(x,y),(x+7,y)],H)
   v=(t+j/6)%1;disk(f,17+94*(j%2)+4*sin(z+j),75-52*v,2+j%3,2+j%3,None,H)
  towel=round(44+2*s);box(f,49,towel,31,7,H,deep);line(f,[(53,towel+4),(75,towel+4)],ice)
 if n==78:
  pool();a=4*t;m=int(a);r=a-m;j=[0,1,2,1,0];h=4*r*(1-r)
  for l in range(3):floe(b,23+41*l,95-7*(l%2),20)
  body(23+41*(j[m]*(1-r)+j[m+1]*r),94-7*((m%2)*(1-r)+(1-m%2)*r)-26*h,.55,flap=h,grin=max(0,h-.35),squat=5*(1-h))
 return bg,bdy,fg
def sheet(ids,cols,name,t=.45):
 im=Image.new('RGB',(128*cols,112*math.ceil(len(ids)/cols)),'#f3ece4')
 for j,n in enumerate(ids):
  a=composite(pengframe(n,round(t*60),60));im.paste(a,(128*(j%cols),112*(j//cols)),a)
 im.save(out/(name+'.png'))

def build():
 data=[];qa=[]
 dc.duration=lambda i:50
 with zipfile.ZipFile(out/'penguin-source.zip','w',8) as bundle:
  for name in ['penguin_face.py','studio.py','dogrig.py','draw_classic.py','names.py','gallery.html']:bundle.write(Path(__file__).parent/name,'source/'+name)
  for n,title in enumerate(labels):
   count=64;frames=[pengframe(n,i,count) for i in range(count)]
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
 html=Path(__file__).with_name('gallery.html').read_text(encoding='utf-8-sig').replace('말티즈','아기 펭귄').replace('__DATA__',json.dumps(data,ensure_ascii=False))
 (out/'preview.html').write_text(html,encoding='utf-8')
def gif(ids,name):
 frames=[]
 font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',15)
 for i in range(64):
  im=Image.new('RGB',(4*248,2*250),'#dce8ef');d=ImageDraw.Draw(im)
  for j,n in enumerate(ids):
   x=248*(j%4);y=250*(j//4);d.rounded_rectangle((x+4,y+4,x+243,y+245),16,'#fffaf4')
   pic=composite(pengframe(n,i,64)).resize((232,203),0)
   im.paste(pic,(x+8,y+5),pic)
   d.text((x+124,y+222),labels[n],font=font,fill=navy,anchor='mm')
  frames.append(im)
 frames[0].save(out/(name+'.gif'),save_all=True,append_images=frames[1:],duration=50,loop=0)
 frames[9].save(out/(name+'.png'))
def comparison():
 import penguin as old
 frames=[]
 for i in range(64):
  a=Image.new('RGB',(692,260),'#e0e8ed');d=ImageDraw.Draw(a)
  for j,fn in enumerate([old.peng,peng]):
   x=346*j
   d.rounded_rectangle((x+4,4,x+341,255),16,'#fff8f0')
   m=fn(i/64,gaze=1.6*sin(tau*i/64)).crop((18,33,102,101)).resize((252,204),0)
   a.paste(m,(x+47,12),m)
   d.text((x+173,232),['기존','수정'][j],anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',17),fill=navy)
  frames.append(a)
 frames[0].save(out/'compare.gif',save_all=True,append_images=frames[1:],duration=50,loop=0)
 frames[0].save(out/'compare.png')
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
  ls=[pengframe(n,i,64) for i in range(64)]
  pack([composite(v) for v in ls],labels[n],[v[1].getbbox() or [27,46,103,95] for v in ls])
 for n in range(71,79):
  b,m,f=pengframe(n,0,64)
  if n==77:f=blank();disk=ImageDraw.Draw(f);box(disk,19,83,90,14,mint,radius=6)
  if n==73:f=blank()
  pack([Image.alpha_composite(b,f)])
 pack([composite(pengframe(0,i,64)) for i in range(64)])
 motion=79
 pack([peng(i/64,flap=.6+.2*sin(i*pi/8),step=.5*sin(i*pi/8),blink='wide',lean=2*sin(i*pi/16)) for i in range(64)])
 pack([peng(0,squat=q,shut=q/7) for q in [1,5,7,6,4,2,1,0]])
 html=Path(__file__).with_name('snow.html').read_text('utf-8-sig').replace('__PACK__',json.dumps(data,ensure_ascii=False))
 (out/'playground.html').write_text(html,'utf8')
 with zipfile.ZipFile(out/'penguin-source.zip','a',8) as a:a.write(Path(__file__).with_name('snow.html'),'source/snow.html')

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
def samples():
 global style
 font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',16)
 for name,n in [('face',0),('reading',39)]:
  seq=[]
  for i in range(64):
   a=Image.new('RGB',(918,262),'#e4ecf1');d=ImageDraw.Draw(a)
   for style in range(3):
    x=306*style;d.rounded_rectangle((x+4,4,x+301,257),17,'#fff9f1')
    m=composite(pengframe(n,i,64)).crop((13,35,107,106)).resize((282,213),0)
    a.paste(m,(x+12,7),m)
    d.text((x+153,232),['A   반달 눈','B   나른한 눈','C   동그란 눈'][style],font=font,fill=navy,anchor='mm')
   seq.append(a)
  seq[0].save(out/(name+'.gif'),save_all=True,append_images=seq[1:],duration=50,loop=0)
  seq[6].save(out/(name+'.png'))
 style=0
if __name__=='__main__':
 build()
 make_yard()
 gif([0,1,39,53,71,73,74,77],'selected-A')
