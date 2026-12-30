from studio import *
import studio as st
out=O/'Seal-A'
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

 if n==71:q=max(q,curve((0,0),(.19,1),(.77,1),(.92,0)))
 if n in (74,78):down=1
 if n==75:down=-1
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
 with zipfile.ZipFile(out/'seal-source.zip','w',8) as bundle:
  for name in ['seal.py','studio.py','dogrig.py','draw_classic.py','names.py','gallery.html']:bundle.write(Path(__file__).parent/name,'source/'+name)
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
 html=Path(__file__).with_name('gallery.html').read_text(encoding='utf-8-sig').replace('말티즈','아기 물범').replace('__DATA__',json.dumps(data,ensure_ascii=False))
 (out/'preview.html').write_text(html,encoding='utf-8')
def gif(ids,name):
 frames=[]
 font=ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',15)
 for i in range(64):
  im=Image.new('RGB',(4*248,2*250),'#dce8ef');d=ImageDraw.Draw(im)
  for j,n in enumerate(ids):
   x=248*(j%4);y=250*(j//4);d.rounded_rectangle((x+4,y+4,x+243,y+245),16,'#e1f3f5')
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
 pack([seal(i/64,flap=.6+.2*sin(i*pi/8),step=.5*sin(i*pi/8),blink='wide',lean=2*sin(i*pi/16)) for i in range(64)])
 pack([seal(0,squat=q,shut=q/7) for q in [1,5,7,6,4,2,1,0]])
 html=Path(__file__).with_name('lagoon.html').read_text('utf-8-sig').replace('__PACK__',json.dumps(data,ensure_ascii=False))
 (out/'playground.html').write_text(html,'utf8')
 with zipfile.ZipFile(out/'seal-source.zip','a',8) as a:a.write(Path(__file__).with_name('lagoon.html'),'source/lagoon.html')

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
for i,title in {1:'배밀이',2:'빠른 배밀이',6:'지느러미 기지개',8:'볼 문지르기',16:'지느러미 인사',25:'빙글 돌기',37:'수염 씰룩',42:'소리 따라 갸웃',65:'지느러미 접기',69:'몸 세우기',71:'진주조개 낮잠',72:'파도 서핑',73:'튜브 통과',74:'보물 상자 열기',75:'코끝 공놀이',76:'해초 술래잡기',77:'오리와 거품 목욕',78:'물고기 쫓기'}.items():labels[i]=title
milk='#fff6f1';warm='#efdeda';rose='#ffb9b0';rim='#d5bfbf'
def outlined(m):
 a=m.getchannel('A');v=Image.new('RGBA',m.size,K);v.putalpha(a.filter(ImageFilter.MaxFilter(3)))
 return Image.alpha_composite(v,m)
def fin(d,x,y,a,b,r,c):
 theta=math.atan2(b-y,a-x);l=math.hypot(b-y,a-x)/2
 poly(d,[((x+a)/2+(l+r*.69)*cos(h)*cos(theta)-r*sin(h)*sin(theta),(y+b)/2+(l+r*.69)*cos(h)*sin(theta)+r*sin(h)*cos(theta)) for h in [i*tau/32 for i in range(32)]],c)
def seal(t,action=0,x=0,y=0,lean=0,squat=0,tilt=0,shut=0,grin=0,gaze=0,blink='open',mouth='',bounce=0,left=None,right=None,tuck=(0,0),puff=0,flap=0,step=0,turn=0,**kw):
 z=t*tau
 if action==2:left=(25+4*sin(4*z),89-35*sin(t*pi)**2);grin=sin(pi*t)
 if action==1:lean=5*sin(z);tilt=.16*sin(z);gaze=1.6*sin(z)
 cx=56+round(lean*.7);top=round(43+squat-bounce-1.35*sin(z));w=39+round(.2*squat+.35*puff)
 m=blank();d=ImageDraw.Draw(m);mid=round(top+(94-top)*.72)
 wag=round(3*sin(2*z-.7)+step*4+kw.get('wag',0)*sin(3*z)*3)
 tx=98+round(2*cos(2*z))-round(21*max(0,sin(turn)));ty=80+wag
 fin(d,80,87,tx,ty+3,7,warm)
 fin(d,tx,ty+1,tx-2,ty-14,4.5,milk);fin(d,tx+1,ty+1,tx+10,ty-8,4.5,milk)
 line(d,[(tx+1,ty-8),(tx,ty-3)],rim,2)
 disk(d,cx,mid,w,mid-top,warm,None)
 d.rectangle((0,85,98,111),fill=0)
 disk(d,56,83,w-1,11,warm,None)
 disk(d,cx,mid-1,w,mid-top-1,milk,None)
 for yy in range(81,90):
  span=w-[1,1,2,2,3,4,5,6,7][yy-81]
  d.rectangle((0,yy,96,yy),fill=0);line(d,[(56-span,yy),(56+span,yy)],warm)
 fin(d,83,84,tx,ty+2,5,warm)
 d.rectangle((0,95,127,111),fill=0)
 disk(d,56,81,w-2,10,milk,None)
 for row in range(90,95):
  span=[31,29,27,24,20][row-90]
  d.rectangle((0,row,127,row),fill=0);line(d,[(56-span,row),(56+span,row)],warm)
 # Softly rounded belly, continuous contour.
 disk(d,56,83,w-4,7,milk,None)
 fx=cx+round(.4*lean+.4*gaze);fy=round(top+.47*(94-top))
 line(d,[(cx-20,top+10),(cx-16,top+7),(cx-14,top+7)],'#ffffff',3)
 side=sin(turn);front=cos(turn)
 if front>.8:
  fx+=round(side*12)
  for j in (-1,1):
   ex=fx+14*j;ey=fy+round(j*tilt*14)
   # Anchor both whiskers to the cheek rather than the eye or pupil.
   cheek=cx+round(.4*lean+12*side)+j*20
   level=fy+11+round(j*tilt*16)
   radius=3+round(puff*.35)
   disk(d,cheek,level,radius,1.7,rose,None)
   root=cheek+j*radius
   twitch=round(sin(3*z)) if motion==37 else 0
   for side in (-1,1):
    start=level+2*side
    tip=start+(1 if side==1 else 0)+twitch
    line(d,[(root,start),(root+j*2,start),(root+j*3,tip),(root+j*5,tip)],K,1)
   draweye(d,ex,ey,*eyes(t,gaze,shut,blink,grin,j))
  disk(d,fx,fy+7,2,1.5,K,None)
  if grin>.55 or mouth in ('tongue','o'):disk(d,fx,fy+12,3,3,rose,K)
  for j in (-1,1):
   line(d,[(fx,fy+8),(fx,fy+10),(fx+j*2,fy+12),(fx+j*4,fy+12),(fx+j*5,fy+11)],K,1)
 elif front>-.45:
  j=1 if side>0 else -1
  nose=cx+j*round(36*abs(side))
  disk(d,nose,fy+8,7,6,milk,None)
  disk(d,nose+4*j,fy+6,2,2,K,None)
  ex=cx+j*round(19-13*front)
  draweye(d,ex,fy,j,0,.9 if front<0 else 0,'open',0)
  disk(d,ex-7*j,fy+10,3,2,rose,None)
  for a in (-1,1):line(d,[(ex-10*j,fy+10+a*2),(ex-15*j,fy+10+a*3)],K)
 else:
  disk(d,57,84,10,5,warm,None)
 m=outlined(outlined(m))
 for j,target in [(-1,left),(1,right)]:
  a=56+j*18+round(7*side);b=92
  u=tuck[(j+1)//2]
  endx=a+j*(2+5*flap-6*u)+step*4*j;endy=b-12*flap-5*max(j*step,0)
  if target:
   xx,yy=target;factor=min(1,max(abs(xx-60-j*9)/12,abs(yy-89)/12))
   endx+=(xx-endx)*factor;endy+=(yy-endy)*factor
  palm=blank();d=ImageDraw.Draw(palm)
  r=min(1,math.hypot(endx-a,endy-b)/14)
  endy=max(61,endy)
  if r>.3:
   fin(d,a,88,endx,endy,7,warm);fin(d,a,87,endx,endy-1,6,milk)
  if r<.94:
   disk(d,endx,endy,9-5*r,5,warm,None);disk(d,endx,endy-1,9-5*r,4,milk,None)
  m.alpha_composite(outlined(palm))
 return place(m,x,y)
st.dog=seal
def swivel(a,t,x,y):
 return seal(t,x=x,y=y,turn=math.atan2(sin(a),cos(a)),step=sin(2*a)*.6)
st.turned=swivel
def frame(n,i,count):
 global motion
 motion=n;t=i/count;z=tau*t;s=sin(z);u=(1-cos(z))*.5;fast=sin(3*z)
 if 71<=n<=78:return lagoon(n,t)
 if n in (1,2,27):
  a=(3 if n!=2 else 5)*z
  im=seal(t,x=0+(10 if n!=27 else -10)*s,lean=5*sin(a),squat=3*cos(a),step=sin(a),gaze=2*cos(z),y=-abs(sin(a))*(4 if n==2 else 1))
  return blank(),im,blank()
 if n in (9,10):
  b,m,f=st.render(n,i,count);return b,m,place(f,-4,7)
 if n==7:
  m=seal(t,shut=1.45*u);f=blank();d=ImageDraw.Draw(f)
  if u>.23:
   disk(d,56,81-s,2+3*u,1+5*u,'#713946',K);disk(d,56,82-s+2*u,3*u,1.8*u,rose,None)
  return blank(),m,f
 if n==8:
  r=sin(pi*t)**2;return blank(),seal(t,shut=r*2,left=(38,92-r*(18+6*sin(3*z))),lean=-3*r,tilt=-.06*r),blank()
 if n==37:return blank(),seal(t,lean=s*3,tilt=.06*fast),blank()
 if n==6:return blank(),seal(t,flap=u,squat=-6*u,shut=u),blank()
 return st.render(n,i,count)
def lagoon(n,t):
 z=t*tau;s=sin(z);u=(1-cos(z))*.5;v=sin(2*z)
 bg=blank();fg=blank();pet=blank();b=ImageDraw.Draw(bg);f=ImageDraw.Draw(fg)
 sea='#48b4c5';foam='#ddfbfa';berry='#a74f65';pink='#f191a4';sand='#ffe0a1';choc='#905437'
 def body(x,y,size,**opts):
  im=seal(t,**opts);im=im.resize(xy(128*size,112*size),0);pet.alpha_composite(im,xy(x-56*size,y-98*size))
 def pool(h):
  box(b,3,h,122,108-h,deep,radius=10);box(b,3,h,122,105-h,sea,radius=10)
  for k in range(12):
   x=10+(k*39+6*s)%100;y=h+3+k*13%(101-h)
   line(b,[(x,y),(x+6,y)],ice,2)
 def bubbles(d,x,y):
  for j in range(3):
   p=(t+j/3)%1
   disk(d,x+4*sin(tau*p),y-38*p,2+j,2+j,None,deep);dot(d,x-1+4*sin(tau*p),y-38*p-1,1,H)
 def star(d,x,y,r):
  poly(d,[(x+cos(k*pi/5-1.57)*r*(.5 if k%2 else 1),y+sin(k*pi/5-1.57)*r*(.5 if k%2 else 1)) for k in range(10)],G,choc)
  dot(d,x-1,y-1,1,H)
 def coral(d,x,y,size,color):
  for j in (-1,0,1):
   h=size*(1-.3*abs(j));xx=x+8*j
   path=[(x,y),(xx,y-h*.45),(xx+2*s,y-h)]
   line(d,path,navy,6);line(d,path,color,4);dot(d,xx+2*s,y-h,2,color)
 if n==71:
  for k in range(-3,4):
   a=.36*k;x=62+45*sin(a);y=70-45*cos(a)
   fin(b,62,85,x,y,16,berry);fin(b,62,84,x,y,14,pink);fin(b,62,82,x,y,11,'#ffc7be')
  disk(b,62,86,57,18,pink,berry,2);disk(b,62,84,52,14,sand,berry)
  body(58,88,.85,squat=8*u,tuck=(u,u))
  for j in range(9):
   x=14+j*12;y=91+8*sin(j*pi/8);disk(f,x,y,9,7,pink,berry);disk(f,x,y-2,7,4,'#ffd4bf',None)
  disk(f,62,98,7,7,H,berry);dot(f,60,96,2,'#afe5f4')
  if .2<t<.78:
   for j in range(2):
    q=(t*2+j*.5)%1;x=77+q*10;y=45-q*23;line(f,[(x,y),(x+5,y),(x,y+6),(x+5,y+6)],navy,2)
 if n==72:
  pool(80)
  for k in range(7):
   x=12+17*k;y=82+6*sin(z+k)
   disk(b,x,y,11,8,foam,None);disk(b,x,y+4,11,7,sea,None)
  x=61+10*s;y=79+4*v
  disk(b,x,y+5,47,8,choc,navy);disk(b,x,y+2,47,8,orange,navy)
  line(b,[(x-42,y+3),(x+41,y+3)],H,3)
  body(x-3,y+1,.78,lean=5*s,tilt=.08*s,flap=.25+.18*v,step=.32*v,gaze=2*cos(z))
  for j in (-1,1):star(f,x+j*38,y+3,5)
  bubbles(f,113,82)
 if n==73:
  pool(87)
  disk(b,64,55,45,44,C,navy,2);disk(b,64,55,40,39,'#ffad86',None);disk(b,64,55,33,32,foam,navy,2)
  for j in range(4):
   a=pi/4+j*pi/2;line(b,[(64+34*cos(a),55+34*sin(a)),(64+43*cos(a),55+43*sin(a))],H,9)
  r=sin(t*pi)**2
  body(63-6*r,87-15*r,.43+.49*r,flap=r,grin=r)
  if r<.58:
   f.arc((23,15,105,95),12,168,C,9)
  bubbles(f,12,95);bubbles(f,115,94)
 if n==74:
  box(b,4,89,120,17,sand,radius=8);coral(b,15,94,25,pink);star(b,25,98,6)
  body(47,94,.68,gaze=2,lean=6*u,right=(91,88-16*u))
  h=round(23*u);box(f,75,66-h,43,20,choc,navy,6);box(f,78,69-h,37,14,T,navy)
  for j in (80,108):box(f,j,66-h,5,20,G,choc)
  for j in range(5):dot(f,82+j*7,79-3*(j%2),4,G,choc)
  if u>.24:
   disk(f,96,79-48*u,7,7,H,deep);dot(f,94,77-48*u,2,ice);spark(f,106,75-49*u,4,G)
  box(f,75,79,43,20,choc,navy);box(f,76,80,41,5,G,choc);box(f,91,80,10,11,G,navy);dot(f,96,85,2,K)
 if n==75:
  disk(b,64,96,51,11,deep,navy);disk(b,64,93,50,10,ice,navy)
  h=abs(s);x=61+7*s;y=91-4*h
  body(x,y,.78,bounce=3*h,flap=.55*h)
  lift=max(0,1-h*2.5)
  if lift:
   snout=ImageDraw.Draw(pet);disk(snout,x,y-20-lift*3,5,4,milk,None);disk(snout,x,y-18-lift*4,2,1,K,None)
  yy=y-34-32*h
  disk(f,x,yy,12,12,H,navy,2)
  for j,col in enumerate([C,ice,G]):
   a=j*tau/3+z;poly(f,[(x,yy)]+[(x+10*cos(a+k*.1),yy+10*sin(a+k*.1)) for k in range(11)],col)
  dot(f,x,yy,2,H);dot(f,x-5,yy-5,1,H)
 if n==76:
  pool(70);coral(b,108,78,42,pink);coral(b,18,83,34,orange)
  body(61+14*s,65+39*(1-u),.77,gaze=2*s,lean=5*s,blink='wide' if u>.91 else 'open')
  ImageDraw.Draw(pet).rectangle((0,86,127,111),fill=0)
  for j in range(11):
   x=14+j*10;y=55+16*cos(j*.6-3)+4*sin(z+j)
   fin(f,x,93,x+6*s,y,7,navy);fin(f,x,93,x+6*s,y,6,mint if j%2 else '#459f91')
   line(f,[(x,92),(x+6*s,y)],foam)
  box(f,4,91,120,14,sand,radius=6);star(f,94,96,8);bubbles(f,21,68)
 if n==77:
  box(b,8,64,112,41,deep,navy,16)
  disk(b,64,66,57,15,ice,navy,2);disk(b,64,66,51,11,sea,None)
  body(58,76+2*s,.83,shut=u*1.6,lean=3*s)
  box(f,10,73,108,30,ice,navy,10);line(f,[(15,86),(112,86)],foam,3)
  for j in range(14):disk(f,11+j*8,74+2*sin(j+z),6+j%3,5+j%3,foam,H)
  x=99+5*s;y=63+2*v;disk(f,x,y,9,5,G,choc);dot(f,x-4,y-6,5,G,choc);dot(f,x-6,y-7,1,K);disk(f,x-10,y-5,3,1,C,choc)
  bubbles(f,15,64);bubbles(f,111,51)
 if n==78:
  pool(37);coral(b,108,96,27,pink);coral(b,16,95,20,mint)
  body(57+21*s,81+7*v,.63,lean=6*cos(z),gaze=2*cos(z),step=fastwave(t),flap=.35)
  x=64+45*sin(z+.85);y=79+11*cos(z*2);j=1 if cos(z+.85)>0 else -1
  poly(f,[(x-5*j,y),(x-14*j,y-5),(x-14*j,y+5)],G,choc);disk(f,x,y,9,6,orange,choc)
  line(f,[(x-2,y-4),(x-2,y+4)],H,3);dot(f,x+5*j,y-1,1,K);bubbles(f,17,60)
 return bg,pet,fg
def fastwave(t):return sin(6*tau*t)
if __name__=='__main__':
 build();make_yard();gif([0,1,3,16,8,39,37,70],'actions');gif(range(71,79),'play')

