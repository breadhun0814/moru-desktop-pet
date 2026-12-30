from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
import zlib
def build():
 data=json.loads((out/'index.json').read_text('utf8'))
 for item in data:
  stem=f"{item['id']:02}"
  raw=(out/'sheets'/f'{stem}.png').read_bytes()
  item['src']='data:image/png;base64,'+base64.b64encode(raw).decode()
 gallery=Path(__file__).with_name('gallery.html').read_text('utf-8-sig').replace('__DATA__',json.dumps(data,ensure_ascii=False))
 (out/'Maltese.html').write_text(gallery,'utf8')
 return gallery
def validate():
 for item in json.loads((out/'index.json').read_text('utf8')):
  stem=f"{item['id']:02}"
  sheet=Image.open(out/'sheets'/f'{stem}.png')
  buf=(out/'aseprite'/f'{stem}.aseprite').read_bytes()
  cursor=128
  for i in range(item['count']):
   size,magic,chunks,ms=struct.unpack_from('<I3H',buf,cursor)
   assert ms==item['ms'] and magic==0xf1fa
   pos=cursor+16;im=blank()
   for j in range(chunks):
    length,kind=struct.unpack_from('<IH',buf,pos)
    if kind==0x2005:
     index,x,y=struct.unpack_from('<Hhh',buf,pos+6)
     w,h=struct.unpack_from('<HH',buf,pos+22)
     cel=Image.frombytes('RGBA',(w,h),zlib.decompress(buf[pos+26:pos+length]))
     im.alpha_composite(cel,(x,y))
    pos+=length
   assert pos==cursor+size
   cursor=pos;xx=i%4*128;yy=i//4*112
   assert im.tobytes()==sheet.crop((xx,yy,xx+128,yy+112)).tobytes(),(stem,i)
  assert cursor==len(buf)
 print('PASS: every cel and frame duration')
def pack():
 path=O/'Maltese-Showcase.zip'
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  for name in ['studio.py','yard.py','dogrig.py','draw_classic.py','names.py','gallery.html','package.py']:
   z.write(Path(__file__).with_name(name),'source/'+name)
  for name in ['Maltese.html','index.json','actions.gif','play.gif']:z.write(out/name,name)
  for folder in ['sheets','aseprite']:
   for p in (out/folder).glob('*'):z.write(p,folder+'/'+p.name)
  z.writestr('README.txt','말티즈 A 미리보기\nMaltese.html을 열면 인터넷 없이 재생할 수 있습니다.\nindex.json에 동작별 번호와 이름, 프레임 수, 한 프레임의 밀리초가 기록됩니다.\nPNG는 128×112 픽셀씩 4열입니다. aseprite 폴더에는 레이어 편집 원본이 있습니다.\n재생성 방법 (Windows, Python + Pillow, 맑은 고딕)\npython source/studio.py\npython source/package.py\n재생성 결과는 Maltese-Showcase 폴더에 저장됩니다.\n')
 assert zipfile.ZipFile(path).testzip()==None
 print('ZIP',path.stat().st_size)
if __name__=='__main__':
 build();validate();pack()
