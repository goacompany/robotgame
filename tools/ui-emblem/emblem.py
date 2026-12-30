# The signs on the screen buttons (V455): one bold flat sign on a smoked plate. No rim, no shine, no colour.
# Rules for all: solids at least 11 wide, one gap width (7), angles 0/45/90 or true arcs, outer corners rounded by 3.5, few pieces.
# <blender python> emblem.py   (needs shapely, which comes with it)   writes them into src/00-page-head.html between the "ui-plates" marks; "sheet x.html" only shows them
import os,sys
from shapely.geometry import Polygon,Point,box
from shapely.ops import unary_union as U
from shapely.affinity import rotate,translate,scale
P=lambda *p:Polygon(p)
G=7
mir=lambda g,c=50:scale(g,-1,1,origin=(c,50))
rnd=lambda g,r=3.5:g.buffer(-r,join_style=2).buffer(r,quad_segs=5)
def rr(x,y,X,Y,r):return box(x+r,y+r,X-r,Y-r).buffer(r,quad_segs=8)
rot=lambda g,a:rotate(g,a,origin=(50,50))
def fit(g,m=15,w=100,h=100):# the sign spans the plate, centred by its outline
    a,b,c,d=g.bounds;k=min((w-2*m)/(c-a),(h-2*m)/(d-b));return translate(scale(g,k,k,origin=((a+c)/2,(b+d)/2)),w/2-(a+c)/2,h/2-(b+d)/2)
def fitc(g,R=40.5):# the same on a round plate: centred in its smallest circle
    from shapely import minimum_bounding_circle as M
    c=M(g);q=c.centroid;k=R/(c.area/3.14159)**.5;return translate(scale(g,k,k,origin=(q.x,q.y)),50-q.x,50-q.y)
def cur(*seg):# cubic curves, point after point
    o=[];p=seg[0]
    for a,b,c in seg[1:]:
        o+=[tuple((1-t)**3*p[i]+3*(1-t)**2*t*a[i]+3*(1-t)*t*t*b[i]+t**3*c[i] for i in(0,1)) for t in[n/10 for n in range(10)]];p=c
    return Polygon(o)
def fist():# clenched, thumb laid across the fingers
    f=[rr(6+i*22.5,(15,8,8,14)[i],23.5+i*22.5,52,6) for i in range(4)]
    th=rnd(P((6,58),(57,58),(66,66),(66,73),(58,80),(40,80),(40,73),(6,73)),4)
    pa=rnd(P((64,58),(91,58),(91,74),(78,92),(78,104),(26,104),(26,94),(8,80),(33,80),(33,87),(61,87),(73,76),(73,63)),2)
    return U([*f,th,pa])
def blade():
    b=P((36,62),(36,14),(64,-14),(64,62));return rot(U([b,rnd(box(16,69,84,84)),rnd(box(40.5,91,59.5,114))]),45)
def gun():
    return U([rnd(box(4,20,96,44)),rnd(P((12,51),(70,51),(70,64),(43,64),(36,92),(8,92),(15,64),(12,64)),3)])
def cannon():# the shell he fires, heavy and blunt
    n=P((34,26),(58,26),(58,74),(34,74));o=Point(50,50).buffer(1,quad_segs=16);o=translate(scale(o,40,24),8,0).intersection(box(57.9,0,120,100));return rot(U([rnd(box(4,20,27,80)),n,o]),-45)
def jump():
    return U([rnd(P((50,4),(88,42),(64,42),(64,70),(36,70),(36,42),(12,42)),2.5),rnd(box(12,79,42,92)),rnd(box(58,79,88,92))])
def tocar():# what he becomes, seen from the front
    c=U([P((27,14),(73,14),(84,46),(16,46)),rnd(box(4,44,96,76),7),box(11,70,33,90),box(67,70,89,90)]);return rnd(c.difference(U([P((34,23.5),(66,23.5),(72,42),(28,42)),box(15,55,33,63),box(67,55,85,63)])),2)
def tobot():# head, shoulders with arms, chest
    a=rnd(P((4,40),(12,32),(24,32),(24,82),(4,82)));return U([rnd(P((37,2),(63,2),(67,10),(67,25),(33,25),(33,10)),2.5),rnd(P((31,32),(69,32),(69,66),(60,94),(40,94),(31,66)),3).difference(P((40,43),(60,43),(55,53),(45,53))),a,mir(a)])
def nitro():# one solid flame with a single opening
    o=cur((56,0),((58,20),(86,34),(86,64)),((86,84),(70,98),(50,98)),((30,98),(14,84),(14,63)),((14,48),(22,38),(28,28)),((30,37),(33,41),(38,43)),((36,26),(43,10),(56,0)))
    i=cur((52,52),((54,62),(66,66),(66,77)),((66,86),(59,91),(50,91)),((41,91),(34,86),(34,77)),((34,67),(47,63),(52,52)));return o.difference(i)
def left():# the road bends away
    q=Point(52,64);a=q.buffer(38,quad_segs=16).difference(q.buffer(16,quad_segs=16)).intersection(box(52,0,100,64));return U([P((4,37),(38,6),(38,68)),box(37,26,52.1,48),a,box(68,63.9,90,94)])
SIGN=dict(fist=fist,blade=blade,gun=gun,cannon=cannon,jump=jump,turn=tocar,bot=tobot,nitro=nitro)
def d(g):
    g=g.buffer(0);gs=g.geoms if hasattr(g,'geoms') else[g];o=''
    for q in gs:
        if q.geom_type!='Polygon' or q.area<1.2:continue
        for r in[q.exterior,*q.interiors]:o+='M'+'L'.join('%g %g'%(round(x,1),round(y,1)) for x,y in list(r.simplify(.06).coords)[:-1])+'Z'
    return o
def svg(plate,sign,w=100,h=100,pa=.3,sa=.66):
    f=lambda g,c,a:f"<path d='{d(g)}' fill='{c}' fill-opacity='{a}' fill-rule='evenodd'/>" if g is not None else ''
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}'>{f(plate,'#0a0c0f',pa)}{f(sign,'#fff',sa)}</svg>"
PL=Point(50,50).buffer(49.5,quad_segs=16)
OUT={'i_'+k:svg(PL,fitc(f())) for k,f in SIGN.items()}
OUT['a']=svg(PL,None)
KP=rr(0,0,80,86,26);L=fit(left(),11,80,86);OUT['kl']=svg(KP,L,80,86);OUT['kr']=svg(KP,mir(L,40),80,86)
# pedals: the pad itself is the button; gas stands on the floor (66 x 111), brake hangs from its arm (88 x 88)
gas=rnd(P((12,1),(54,1),(65,110),(1,110)),10).difference(U([rr(17-i*1.6,20+i*19,49+i*1.6,27+i*19,3) for i in range(4)]))
brk=U([rr(1,24,87,87,15),box(35,1,53,30)]).difference(U([rr(x,38,x+7,73,3) for x in(22.5,40.5,58.5)]))
OUT['gas']=svg(None,gas,66,111,sa=.5);OUT['brk']=svg(None,brk,88,88,sa=.5)
C=lambda r:Point(50,50).buffer(r,quad_segs=16)
OUT['joy']=svg(C(49),C(49).difference(C(46.6)),pa=.2,sa=.35);OUT['knob']=svg(None,C(48),sa=.6)
def uri(s):
    for a,b in(('%','%25'),('#','%23'),('<','%3C'),('>','%3E')):s=s.replace(a,b)
    return 'url("data:image/svg+xml,'+s+'")'
if __name__=='__main__':
    if len(sys.argv)>1:
        SZ={'kl':(80,86),'kr':(80,86),'gas':(66,111),'brk':(88,88)};h="<body style='margin:0;background:linear-gradient(100deg,#0c0f14,#5b4632 60%,#a89a86)'>"
        for m in(3,.8):h+='<div style="padding:14px">'+''.join(f'<span style="display:inline-block;margin:8px;width:{SZ.get(k,(60,60))[0]*m}px;height:{SZ.get(k,(60,60))[1]*m}px;background:{uri(s).replace(chr(34),"&quot;")} center/100% 100%"></span>' for k,s in OUT.items())+'</div>'
        open(sys.argv[2],'w').write('<!DOCTYPE html>'+h)
    else:
        css=':root{'+''.join(f'--p-{k}:{uri(s)};' for k,s in OUT.items())+'}';p=os.path.dirname(os.path.abspath(__file__))+'/../../src/00-page-head.html';s=open(p,encoding='utf8').read();a,b='/*ui-plates*/','/*ui-plates end*/'
        i=s.index(a)+len(a);s=s[:i]+css+s[s.index(b):];open(p,'w',encoding='utf8').write(s);print(len(css))
