"""Build Moru music sprites from the original pixel contours. Requires Pillow."""
import argparse
from pathlib import Path
from math import sin, cos, pi
from PIL import Image, ImageDraw

W, H, N = 128, 112, 32
INK, DARK, SHADE, FUR, LIGHT = "#3a2934", "#604954", "#876b77", "#aa929b", "#c8afb2"
CREAM, PAW, EAR, NOSE = "#f7e5d9", "#d8bdb6", "#cb899b", "#dd94a1"
PURPLE, LILAC, GOLD, BLUE, MINT, CORAL = "#876bb3", "#c3ade7", "#edba68", "#78b6c9", "#83bdab", "#d68490"

def mix(a, b, t):
    return a + (b - a) * t


def key(t, *points):
    for (a, x), (b, y) in zip(points, points[1:]):
        if t <= b:
            u = max(0, (t - a) / (b - a))
            return mix(x, y, u * u * (3 - 2 * u))
    return points[-1][1]


def xy(x, y):
    return round(x), round(y)


def poly(d, points, fill, outline=None):
    d.polygon([xy(*p) for p in points], fill=fill, outline=outline)


def line(d, points, fill, width=1):
    d.line([xy(*p) for p in points], fill=fill, width=width)


def box(d, x, y, w, h, fill, outline=None, radius=2):
    d.rounded_rectangle((round(x), round(y), round(x+w-1), round(y+h-1)), radius=radius, fill=fill, outline=outline)


def dot(d, x, y, r, fill, outline=None):
    d.ellipse((round(x-r), round(y-r), round(x+r), round(y+r)), fill=fill, outline=outline)


def spark(d, x, y, radius=3, color=GOLD):
    poly(d, [(x,y-radius),(x+1,y-1),(x+radius,y),(x+1,y+1),
             (x,y+radius),(x-1,y+1),(x-radius,y),(x-1,y-1)], color)


def strokes(d, x, y, count=3, color=LILAC):
    for index in range(count):
        line(d, [(x+3*index, y+3*index), (x+5+4*index, y+3*index-3)], color)


K='#292124'
A='#a08f8f'
S='#78686b'
P='#c5b3af'
C='#f4e5db'
R='#db9e9d'
def cat(x=0,y=0,*,gaze=0,blink='open',mouth='smile',lean=0,ears=0,squat=0,left=None,right=None,tuck=(0,0),tail=0,puff=0,turn=False):
    im=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(im)
    X=17+round(x);Y=13+round(y)
    def pt(a,b):
        q=min(1,max(0,(78-b)/12))
        return xy(X+a+lean*q+puff*max(0,1-abs(b-65)/17)*(1 if a>46 else -1),Y+b+squat*q)
    def shape(points,c,outline=0):
        p=[pt(*v) for v in points]
        d.polygon(p,c)
        if outline: d.line(p+[p[0]],K,outline,joint='curve')
    def path(points,c,w=1):
        d.line([pt(*v) for v in points],c,w)
    for a,side in [(18,-1),(53,1)]:
        h=ears*side
        outline=[(a,41),(a,29+h/2),(a+3,23+h),(a+6,20+h),(a+11,20+h),(a+15,22+h),(a+22,30),(a+22,42)]
        if side==1: outline=[(128-u,v) for u,v in outline]
        shape(outline,'#ac9695' if side<0 else '#655456',3)
        if side<0: shape([(20,36),(21,29+h/2),(26,22+h),(29,23+h),(34,30),(29,30)],R)
        else: shape([(66,35),(70,30+h/2),(72,36),(72,38)],R)
    shape([(5,59),(7,51),(10,46),(16,40),(23,35),(32,31),(40,29),(43,28),(51,28),(53,30),(58,32),(65,35),(73,39),(80,46),(84,54),(85,64),(84,74),(79,82),(71,87),(61,89),(20,89),(14,86),(9,81),(5,72)],S,3)
    shape([(7,59),(9,51),(12,46),(20,39),(28,34),(42,30),(50,29),(54,31),(58,32),(65,35),(73,39),(79,46),(83,54),(84,64),(82,70),(76,73),(66,76),(59,82),(42,84),(25,81),(15,78),(7,71)],A)
    path([(9,59),(10,53),(15,46),(24,38),(32,34),(42,31),(51,30)],C,2)
    path([(38,27),(40,25),(42,28),(43,28),(46,27),(51,28),(52,31),(55,28)],S,2)
    path([(43,28),(50,28),(53,30),(56,27)],K,2)
    path([(52,31),(51,34)],S,2)
    # Curled tail stays below the cheek.
    h=tail
    shape([(65,86),(66,81),(69,78),(73,76),(80,76),(84,71+h),(86+max(0,-h//3),68+h),(90+max(0,-h//3),72+h),(91,77+h),(90,82),(86,86),(80,89),(70,89)],S,3)
    shape([(67,84),(68,81),(73,78),(81,78),(86+max(0,-h//3),71+h),(89+max(0,-h//3),74+h),(89,78+h),(85,82),(80,85),(70,85)],'#ab9998')
    # Features on a common baseline, eyelids mask the moving pupils.
    fx,fy=pt(46,57)
    fx+=round(gaze*.65)
    def face(points,c,w=1):
        line(d,[(fx+a,fy+b) for a,b in points],c,w)
    for sign in (-1,1):
        ex=fx+15*sign; ey=fy-4
        if blink in ('soft','blink','happy') or (blink=='wink' and sign<0):
            dy=-3 if blink in ('happy','wink') else 2
            line(d,[(ex-8,ey+3),(ex-5,ey+3+dy),(ex+4,ey+3+dy),(ex+8,ey+3)],K,2)
        else:
            ey-=int(blink=='wide')*2
            d.rectangle((ex-10,ey-1,ex+9,ey),K)
            for i,span in enumerate([9,9,8,7,6,5,4] if blink!='wide' else [9,9,9,8,8,7,6,5,4]):
                yy=ey+1+i
                d.line((ex-span,yy,ex+span-1,yy),K)
                if yy<fy+2:
                    d.line((ex-span+1,yy,ex+span-2,yy),'#fff8ef')
                    center=ex+max(-4,min(5,round(3.5+gaze*3)))
                    r=[4,4,3,2,0,0,0,0,0][i]
                    l=max(ex-span+1,center-r);u=min(ex+span-2,center+r)
                    if r and l<=u:d.line((l,yy,u,yy),K)
        for j in range(2):
            face([((24-j*2)*sign,3+j*4),((31-j*2)*sign,3+j*5)],C,2)
    face([(-3,0),(2,0)],R,2)
    face([(-2,2),(1,2)],R,2)
    if mouth=='tongue':
        box(d,fx-3,fy+5,7,7,R,K,3)
        face([(0,6),(0,8)],'#b77380')
    if mouth in ('o','puff'):
        dot(d,fx,fy+6,2 if mouth=='o' else 1,K)
    else:
        face([(0,4),(0,5),(-2,7),(-4,7),(-6,5)],K)
        face([(0,5),(2,7),(4,7),(6,5)],K)
    torso=im
    im=Image.new("RGBA",(W,H))
    d=ImageDraw.Draw(im)
    for idx,(a,end) in enumerate([(35,left),(54,right)]):
        amount=tuck[idx]
        if amount>.89 and end is None:continue
        ax,ay=X+a,Y+83
        if end:
            bx,by=xy(*end)
            ax+=round((bx-ax)*.52) if (bx-ax)*(idx*2-1)>0 else 0
            base=Y+81-round(max(0,ay-by)*.35)
            # Round wrist, continuous foreleg, one movable paw per shoulder.
            for width,c in [(13,K),(9,'#b09f9e')]:
                line(d,[(ax,base),(bx,by)],c,width)
                dot(d,ax,base,width//2,c)
            ax,ay=bx,by
        w=round((7 if not end else 6)*(1-amount*.76))
        height=round(5*(1-amount*.7))
        pts=[(-w-1,1),(-w+1,-height+1),(-w+4,-height-1),(w-4,-height-1),(w-1,-height+1),(w+1,1),(w,height-1),(w-3,height+1),(-w+3,height+1),(-w,height-1)]
        pts=[(ax+i,ay+j) for i,j in pts]
        d.polygon(pts,P)
        d.line(pts+[pts[0]],K,2,joint='curve')
        if w>=5:
            for j in (-3,3):
                line(d,[(ax+j,ay+1),(ax+j,ay+height-1)],'#998686',2)
    return torso,im

V='#8970c4';M='#54456f';L='#d4bfff';G='#ffcf76';I='#30283f'
def phones(d,x,y,r,high,beat,tilt=0):
    if r<3:return
    pts=[(x+r*u,y-high*v+u*tilt) for u,v in [(-1,0),(-.97,.42),(-.83,.70),(-.6,.92),(-.33,1),(0,1.03),(.33,1),(.6,.92),(.83,.7),(.97,.42),(1,0)]]
    for col,w in [(I,7),(V,5),(L,2)]:
        line(d,pts,col,w)
    for s in [-1,1]:
        a,b=xy(x+s*r,y+s*tilt)
        box(d,a-4,b-15,9,10,M,I,2)
        line(d,[(a-2,b-13),(a+2,b-13)],G,2)
        box(d,a-8,b-10,17,23,I,I,6)
        box(d,a-6,b-9,13,20,V,I,5)
        box(d,a-5,b-8,11,16,L,None,4)
        box(d,a-5,b-6,11,15,V,None,4)
        box(d,a-4,b-5,9,12,M,None,3)
        for j in (-2,0,2):
            h=round((3 if j else 5)*beat)
            line(d,[(a+j,b+3),(a+j,b+2-h)],G if j==0 else '#fce8bb')
def note(d,x,y,c):
    line(d,[(x,y),(x,y-8),(x+5,y-6),(x+5,y-4),(x,y-5)],c,2)
    box(d,x-4,y-1,5,4,c,None,1)
def render(n,i,with_notes=True):
    t=i/N; a=t*2*pi; b=4*a; s=sin(a); h=sin(2*a); q=cos(b); down=(1+q)/2
    up=1-down; l=max(0,h);r=max(0,-h)
    pulse=lambda u: max(0,sin(u))**2
    x=y=lean=ears=tilt=gaze=0
    z=1.5*cos(a);tail=2*sin(2*a-.7);blink='open';mouth='smile'
    hands=[None,None];rad=40;high=39;px=63;py=64;auto=True
    back,fore=[Image.new('RGBA',(W,H)) for _ in range(2)]
    f=ImageDraw.Draw(fore)
    def arm(j,u,v,amount=1):
        if amount>.02:
            hands[j]=(mix(52+19*j+x,u,amount),mix(96+y,v,amount))
    if n in (71,72,82):
        auto=False;tail=0;down=1
        u=i/31
        p=(u if n==71 else 1+u if n==72 else (1-u)*2)
        k=lambda *v:key(p,*v)
        px=k((0,101),(.3,98),(.85,63),(2,63))
        py=k((0,96),(.32,92),(1,93),(1.62,60),(1.8,64),(2,64))
        rad=k((0,0),(.12,0),(.33,10),(1,23),(1.34,42),(1.64,43),(2,40))
        high=k((0,0),(.33,16),(1,12),(1.28,27),(1.6,40),(2,39))
        z=k((0,0),(.25,4),(.92,0),(1.45,3),(1.7,0),(2,0))
        gaze=k((0,0),(.2,1),(.75,0),(2,0))
        if 1.28<p<1.64: blink='soft'
        for j,sign in enumerate([-1,1]):
            amt=k((0,0),(.06+j*-.05,0),(.54-j*.31,1),(1.76,1),(2,0))
            arm(j,px+sign*(rad-5),min(py+10,96),amt)
    elif n==73: blink='soft';lean=3*s;z=2*cos(a);tail=3*h
    elif n==74: z=4*q;ears=-h*2;tail=2*sin(b-.4)
    elif n==75: lean=8*s;z=2*cos(2*a);blink='happy';ears=3*s
    elif n==76: tail=2-17*up;gaze=1;z=cos(2*a)
    elif n==77: arm(0,46,81,l);arm(1,77,81,r);z=2*q
    elif n==78:
        blink='happy';lean=3*h;z=3*q
        for j in (0,1):arm(j,36+54*j,79,.3+.7*up)
    elif n==79:
        y=-round(12*max(0,(up-.18)/.82)**.65);z=3*max(0,q);blink='happy' if y<-4 else 'open'
        for j in (0,1):arm(j,48+j*27,90+y,up)
    elif n==80:
        u=key(i/31,(0,0),(.32,1),(.68,1),(1,0))
        rad-=3*u;z=3*sin(2*a)*u;blink='soft' if u>.8 else 'open'
        for j in (0,1):arm(j,30+66*j,73+z,u)
    elif n==81:
        lean=6*max(0,s);gaze=1 if i<18 else -1;ears=4*s;z=0;tail=0
        if 5<i<24:
            line(f,[(106,28),(106,26),(108,24),(112,24),(114,26),(114,29),(110,32),(110,34)],V,2)
            dot(f,110,38,1,V)
    elif n==83: lean=5*h;z=2*q;ears=-4*h;arm(0,45,86,l);arm(1,78,86,r)
    elif n==84:
        u=pulse(b+pi/4);arm(1,81,78,u);arm(0,46,88,pulse(2*a-pi/4));z=2*sin(b)
    elif n==85:
        x=round(8*s);z=3*cos(2*a);lean=3*cos(a)
        arm(0,43+x,87,max(0,-cos(a)));arm(1,80+x,87,max(0,cos(a)))
    elif n==86:
        z=3*q;blink='soft';arm(0,75,87,up);arm(1,50,83,up)
    elif n==87:
        lean=-4;arm(0,26,74,1);arm(1,80+8*sin(b),92+3*cos(b))
        box(f,61,95,43,14,M,I,3);box(f,64,97,37,9,V,I)
        f.ellipse((69,97,94,105),I);dot(f,81,101,2,G);dot(f,97,101,1,MINT)
    elif n==88:
        blink='happy';z=2*q
        for j in (0,1):arm(j,62+(-1+2*j)*(7+12*up),84+5*up)
        if q>.6:
            for j in (0,1):spark(f,39+46*j,82,2,G)
    elif n==89:
        lean=7*s;z=4*sin(2*a);tail=5*cos(a)-3;blink='soft'
        for j in (0,1):arm(j,41+41*j,81,(1+sin(a+j*pi/2))/2)
    elif n==90:
        lean=-4+3*h;z=3*q;arm(1,98+lean,74+z);blink='wink';rad=41
    elif n==91:
        z=2*q;lean=3*h
        arm(0,42,77,max(0,sin(b)));arm(1,82,77,max(0,-sin(b)))
        for j in (0,1):
            box(f,33+31*j,94,28,14,'#cc788e',I,3)
            box(f,32+31*j,92,30,6,'#ffe0a5',I,3)
            line(f,[(37+31*j,99),(45+31*j,105),(54+31*j,99)],G,2)
    elif n==92:
        lean=-4*h;z=3*q;blink='happy'
        arm(0,23,62,l);arm(1,103,62,r)
        if abs(h)>.75:spark(f,15 if h>0 else 111,51,4,G)
    elif n==93:
        lean=7*h;z=4*cos(2*a);ears=3*h;blink='soft';tail=4*s
    elif n==94:
        u=(1-cos(2*a))/2;z=-8*u;blink='happy';tail=-7*u
        for j in (0,1):arm(j,31+64*j,70,u)
    if auto:px+=x+lean;py+=y+z
    if with_notes and n not in (71,72,80,81,82):
        for j in (0,1):
            v=(t*2+j*.5)%1
            if .05<v<.9:note(f,13+98*j+3*sin(a*2),45-27*v,V if j else CORAL)
    torso,paws=cat(x=x,y=y,lean=lean,squat=z,ears=ears,tail=tail,blink=blink,gaze=gaze,left=hands[0],right=hands[1])
    phones(f,px,py,rad,high,down,tilt)
    fore.alpha_composite(paws)
    return torso,fore

def indexed(sheet):
    colors = sorted(c for _, c in sheet.getcolors())
    assert colors[0] == (0,0,0,0) and all(c[3] == 255 for c in colors[1:])
    palette = {color: i for i, color in enumerate(colors)}
    out = Image.frombytes("P", sheet.size, bytes(palette[c] for c in sheet.get_flattened_data()))
    out.putpalette(bytes(v for color in colors for v in color[:3]))
    out.info["transparency"] = 0
    return out


def export(directory, check):
    if not check:
        directory.mkdir(exist_ok=True, parents=True)
    expected = set()
    for n in range(71,95):
        layers = [Image.new("RGBA", (512,896)) for _ in range(2)]
        for frame in range(N):
            offset = (frame % 4 * W, frame // 4 * H)
            for layer, notes in zip(layers, (False, True)):
                layer.paste(Image.alpha_composite(*render(n, frame, notes)), offset)
        base, complete = layers
        overlay = Image.new("RGBA", base.size)
        for j,(a,b) in enumerate(zip(base.get_flattened_data(), complete.get_flattened_data())):
            if a != b:
                overlay.putpixel((j%512,j//512), b)
        assert Image.alpha_composite(base, overlay).tobytes() == complete.tobytes()
        for suffix, image in [("", indexed(base)), ("-notes", overlay)]:
            if not image.getbbox():
                continue
            path = directory / f"{n}{suffix}.png"
            expected.add(path.name)
            if check:
                with Image.open(path) as old:
                    if old.mode != image.mode or old.size != image.size or old.convert("RGBA").tobytes() != image.convert("RGBA").tobytes():
                        raise ValueError(f"Different sprite: {path}")
            else:
                image.save(path, optimize=True)
    if check and expected != {p.name for p in directory.glob("*.png")}:
        raise ValueError("Unexpected music sprites")
    print(f"24 motions, {len(expected)} sheets, 768 frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="Compare against app assets without writing")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[2] / "moru/assets/music")
    args = parser.parse_args()
    export(args.output, args.check)
