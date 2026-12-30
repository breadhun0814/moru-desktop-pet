from seal import *
import seal as rig
import io
dest=O.parent/'Moru/moru/assets/seal'
for folder in ('yard','music'):(dest/folder).mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(out/'seal-source.zip') as z:
 for n in range(84):(dest/f'{n:02}.png').write_bytes(z.read(f'sheets/{n:02}.png'))
(dest/'index.json').write_text(json.dumps([dict(id=n,title=name,count=64,ms=50) for n,name in enumerate(labels)],ensure_ascii=False),encoding='utf8')
def atlas(frames,path):
 a=Image.new('RGBA',(512,112*(len(frames)//4)))
 for i,m in enumerate(frames):a.paste(m,(128*(i%4),112*(i//4)))
 a.convert('P',palette=Image.Palette.ADAPTIVE,colors=128).save(path)
for n in range(71,79):
 b,m,f=frame(n,0,64)
 Image.alpha_composite(b,f).save(dest/'yard'/f'{n}.png')
rig.motion=1
def walk(i):
 a=tau*i/32;v=sin(a)
 return seal(i/32,step=v,lean=5*v-2,tilt=.04*v,squat=3*cos(a),gaze=-1,bounce=abs(v))
atlas([walk(i) for i in range(32)],dest/'walk.png')
rig.motion=0
for n in range(71,95):
 frames=[];notes=[]
 for i in range(32):
  t=i/32;z=tau*t;beat=sin(z*(1+n%3));s=sin(z)
  lean=(3+n%5)*s if n not in (71,72,82) else 0
  jump=round((9 if n==79 else 3)*abs(beat)) if n in (77,78,79,83,85,91,92,94) else 0
  squat=round(3*beat) if n in (74,84,89,93) else 0
  im=seal(t,lean=lean,squat=squat,tilt=.1*s,flap=.5+.52*beat if n not in (73,74,75) else 0,step=beat if n in (77,85) else 0,shut=int(n==73),grin=int(n in (78,79,87,91,92)),gaze=s)
  d=ImageDraw.Draw(im);x=56+round(.7*lean);y=round(43+squat-1.3*s)
  # Keep the cups on screen. Fold the headband and move it to one side before it disappears.
  q=i/31
  r=(1-q if n==82 else (q+(n==72))/2 if n in (71,72) else 1)
  r=r*r*(3-2*r)
  if n in (71,82) and r<.003:
   frames.append(im);notes.append(blank());continue
  x+=round((1-r)*29)
  y+=round((69-y)*(1-r))
  w=round(10+28*r)
  cup=round(10+10*r)
  height=round(23+32*r)
  for col,width in [(K,6),('#8970c4',4)]:
   d.arc((x-w,y-4,x+w,y+height),180,360,col,width)
  for j in (-1,1):
   xx=x+j*w;yy=y+round(height*.37)
   box(d,xx-5,yy,11,cup,'#54456f',K,4)
   box(d,xx-3,yy+2,7,cup-4,'#8970c4',radius=3)
   box(d,xx-2,yy+3,3,max(2,cup//3),'#d4bfff')
  frames.append(place(im,0,-jump))
  m=blank();d=ImageDraw.Draw(m)
  for j in (-1,1):
   a=(t+.5*(j>0))%1;xx=62+45*j;yy=52-32*a;dot(d,xx,yy,3,U);line(d,[(xx+2,yy),(xx+2,yy-9),(xx+6,yy-7)],U,2)
  notes.append(m)
 atlas(frames,dest/'music'/f'{n}.png')
 if n not in (71,72,82):atlas(notes,dest/'music'/f'{n}-notes.png')

