from studio import *
from PIL import ImageChops
import io
work=O/'Motion-QA'
work.mkdir(exist_ok=True)
base=O.parent/'Moru/moru/assets'
who=['moru','maltese','penguin','seal','fennec']
def read(ch,n):
 if ch=='fennec':
  with zipfile.ZipFile(O/'Fennec-A3/fennec-source.zip') as z:im=Image.open(io.BytesIO(z.read(f'sheets/{n:02}.png')))
 elif ch=='moru':im=Image.open(base/(f'actions/{n:02}.png' if n<=70 else f'music/{n-29}.png'))
 else:im=Image.open(base/ch/(f'{n:02}.png' if n<100 else f'music/{n-29}.png'))
 return frames(im)
def frames(im):
 im=im.convert('RGBA');assert im.width==512
 return [im.crop((i%4*128,i//4*112,i%4*128+128,i//4*112+112)) for i in range(im.height//112*4)]
def delta(a,b):
 h=ImageChops.difference(a,b).histogram()
 return sum((i%256)*v for i,v in enumerate(h))/255/4
def check(label):
 report={}
 for ch in who:
  report[ch]={}
  for n in list(range(1,71) if ch=='moru' else range(84))+([] if ch=='fennec' else list(range(100,124))):
   seq=read(ch,n)
   changes=[round(delta(a,b)) for a,b in zip(seq,seq[1:]+seq[:1])]
   box=[m.getbbox() for m in seq];clip=[i for i,r in enumerate(box) if r and (min(r[:2])<1 or r[2]>=128 or r[3]>=112)]
   report[ch][n]=dict(count=len(seq),unique=len(set(m.tobytes() for m in seq)),edge=len(clip),empty=box.count(None),peak=max(changes[:-1]),at=changes.index(max(changes[:-1])),loop=changes[-1])
  a=report[ch]
  print(ch,'edge',[(n,r['edge']) for n,r in a.items() if r['edge']],'static',[(n,r['unique']) for n,r in a.items() if r['unique']<4],'empty',[n for n,r in a.items() if r['empty']])
  for k in ['peak','loop']:print(k,sorted(((a[n][k],n,a[n]['at']) for n in a),reverse=True)[:7])
 (work/(label+'.json')).write_text(json.dumps(report))
def grid(ids,name,chars=who,points=(.2,.5,.8),w=96):
 h=round(w*.875);page=Image.new('RGB',(len(chars)*w*len(points),len(ids)*h),'#f3e7de')
 for row,n in enumerate(ids):
  for j,ch in enumerate(chars):
   seq=read(ch,n)
   for k,p in enumerate(points):
    m=seq[round(p*(len(seq)-1))].resize((w,h),0);page.paste(m,((j*len(points)+k)*w,row*h),m)
 page.save(work/(name+'.png'))
