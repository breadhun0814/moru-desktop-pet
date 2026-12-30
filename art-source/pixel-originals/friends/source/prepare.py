import ast
from pathlib import Path
root=Path(__file__).parent
s=(root/'maltese.py').read_text('utf-8-sig').split('def export():')[0]
s=s.replace('def pose(action,i):','def pose(action,i,**ctrl):')
s=s.replace(' # Anatomical',""" dx+=ctrl.get('lean',0)
 dy+=ctrl.get('squat',0)
 tilt+=ctrl.get('tilt',0)
 wag+=ctrl.get('wag',0)
 # Anatomical""")
s=s.replace('lift=(4*perk','lift=ctrl.get("bounce",0)+j*ctrl.get("ears",0)+(4*perk')
s=s.replace('range(22,59)','range(8,74)').replace(' # Eyes are',""" # Eyes are""")
s=s.replace(' anchorX,anchorY',""" style=ctrl.get('blink','open')
 if style=='happy':smile=1
 if style in ('blink','soft'):blink=1
 blink=max(blink,ctrl.get('shut',0))
 gaze=ctrl.get('gaze',gaze)
 smile=max(smile,ctrl.get('grin',0))
 anchorX,anchorY""")
s=s.replace('if amount>.64:',"if amount>.64 or (style=='wink' and j<0):").replace('upper=-3+','upper=-3-2*(style=="wide")+').replace('][v+3]','][max(0,v+3)]')
s=s.replace(' if smile>.55:',""" if ctrl.get('puff',0):
  for j in [-1,1]:
   spot(18*j,38,4+int(ctrl['puff']),4,P)
 if ctrl.get('mouth') in ('puff','o'):
  spot(0,38,2,2,K)
 if smile>.55 or ctrl.get('mouth')=='tongue':""")
s=s.replace(' if u>.15:',""" tucking=ctrl.get('tuck',(0,0))[int(j>0)]
  if tucking>.9:continue
  reach=ctrl.get('left' if j<0 else 'right')
  if reach:
   px,py=reach
   if abs(px-60-9*j)+abs(py-89)>3:
    for width,ink in [(12,K),(9,S)]:
     line(d,[(60+j*11,85),(px,py)],ink,width)
     oval(d,60+j*11,85,width//2,width//2,ink)
    oval(d,60+j*11,84,6,5,A)
  if u>.15:""")
s=s.replace('px+h,py+v','px+h*(1-.6*tucking),py+v*(1-.65*tucking)')
s=s.replace('px+q*2','px+q*2*(1-.6*tucking)')
(root/'dogrig.py').write_text(s,encoding='utf8')
names=ast.literal_eval(next(n.value for n in ast.parse((root.parents[1]/'Moru/moru/dialogue.py').read_text('utf-8-sig')).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='ACTIONS'))
(root/'names.py').write_text('labels='+repr(['기본 자세',*names,'강아지 집과 낮잠 종','흔들 해먹','어질리티 허들','당기기 로프','테니스공 놀이','터널 통과','폭신한 방석','간식 찾기 매트','안아 올리기와 착지','서류 검색','파일 배달','상자로 복사','랜덤 포털'])+'\n',encoding='utf8')
