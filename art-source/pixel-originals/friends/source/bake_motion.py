import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from motion_check import *
import studio as st
from pathlib import Path
import importlib
import shutil
import sys
orig=work/'original'
def sheet_for(seq):
 a=Image.new('RGBA',(512,112*len(seq)//4))
 for i,m in enumerate(seq):a.paste(m,(128*(i%4),i//4*112))
 return a
def bake(ch,ids,commit=False):
 if ch=='moru':
  dc.N=24
  render=lambda n,i,c:dc.render(n,i)
 elif ch=='maltese':render=st.render
 elif ch=='penguin':render=importlib.import_module('penguin_face').pengframe
 elif ch=='seal':render=importlib.import_module('seal').frame
 elif ch=='fennec':render=importlib.import_module('fennec_eyes').frame
 dest=work/ch;dest.mkdir(exist_ok=True)
 for n in ids:
  seq=read(ch,n);count=len(seq)
  layers=[render(n,i,count) for i in range(count)]
  new=[composite(a) for a in layers]
  assert all(m.getbbox() for m in new),(ch,n)
  a=sheet_for(new);name=f'{n:02}.png'
  a.save(dest/name)
  if n==79:print(ch,'feet',[(i,m.getbbox()[3]) for i,m in enumerate(new) if .73<i/count<.93])
  if n in (43,67,68):print(ch,n,round(delta(new[0],new[-1])),max(round(delta(x,y)) for x,y in zip(new,new[1:])))
  if commit:
   target=base/('actions' if ch=='moru' else ch)/name
   if ch=='moru':
    src=next((base.parents[1]/'art-source/classic-41-70').glob(f'{n} *.aseprite'))
    if not (orig/src.name).exists():shutil.copy2(src,orig/src.name)
    dc.duration=lambda i:150 if i==0 else 460 if i==23 else 72
    src.write_bytes(dc.aseprite(layers))
   shutil.copy2(dest/name,target)
   if n in range(71,79):
    bg,_,fg=layers[0]
    if n==77 and ch=='penguin':
     fg=blank();d=ImageDraw.Draw(fg)
     for j in range(12):
      angle=tau*j/22;disk(d,64+54*cos(angle),85+18*sin(angle),8,5,['#a499a3','#c7bcc5','#827785'][j%3],'#33455f')
    Image.alpha_composite(bg,fg).save(target.parent/'yard'/name)
def music(ch):
 src=Path(__file__).parent/('export_'+ch+'.py')
 code=src.read_text('utf-8-sig')
 code=code[:code.index('for folder')]+code[code.index('def atlas'):code.index('for n in range(71,79)')]+code[code.index('rig.motion=0'):]
 exec(compile(code,str(src),'exec'),{})
if __name__=='__main__':
 ch=sys.argv[1]
 ids=[43,67,68]
 if ch!='moru':ids+=[5,13,25,32,39,79]
 ids+=dict(maltese=[7],penguin=[71,72,75,77],seal=[72,75,76],fennec=[72,77]).get(ch,[])
 bake(ch,ids,'commit' in sys.argv)
 if ch in ('penguin','seal') and 'commit' in sys.argv:music(ch)

