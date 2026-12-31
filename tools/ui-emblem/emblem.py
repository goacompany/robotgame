# The signs on the screen buttons (V456): machine parts. Each sign is armour plates (bright) screwed together over a frame (half tone): joints, rods, sleeves.
# Every line is a real seam, joint or vent; corners are chamfered; no colour, no shine, see-through.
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
def ch(x,y,X,Y,c=3,k='abcd'):# a box with cut corners: a top left, b top right, c lower right, d lower left
    f=lambda q:c if q in k else 0
    return P((x+f('a'),y),(X-f('b'),y),(X,y+f('b')),(X,Y-f('c')),(X-f('c'),Y),(x+f('d'),Y),(x,Y-f('d')),(x,y+f('a')))
def under(a,r=2.6):# the frame that shows in the seams between the plates
    return a.buffer(r,join_style=2).buffer(-r-.4,join_style=2)
S=3.4 # seam
def fist():
    A=[];B=[]
    for i,(t,x) in enumerate(((13,5),(7,28),(7,51),(12,74))):
        A+=[ch(x,t,x+20,t+17,4,'ab'),ch(x,t+17+S,x+20,51,2.5,'cd')];B+=[box(x+3,t+10,x+17,48)]
    A+=[ch(5,55.5,33,73,3,'ad'),P((36.5,55.5),(57,55.5),(66,64),(66,68),(58,77),(47,77),(43,73),(36.5,73))]# thumb, two links
    A+=[P((63,54.5),(94,54.5),(94,73),(84,85),(66,85),(62,80.5),(70,71.5),(70,61)),P((13,76.5),(41,76.5),(45,80.5),(57,80.5),(62,85),(24,85))]
    B+=[box(30,60,40,69),box(28,84,38,92),box(46,84,56,92),box(64,84,74,92)]
    A+=[ch(20,91,82,103,4,'cd').difference(U([box(42,91,45.4,103),box(57,91,60.4,103)]))]
    return U(A),U(B)
def blade():
    e=P((52,62),(52,-24),(66,-6),(66,62));sp=P((34,62),(34,4),(48.6,-19),(48.6,62)).difference(U([P((34,y),(43,y-7),(43,y),(34,y+7)) for y in(16,30,44)]))
    g=U([ch(12,65.5,36,81,5,'ad'),ch(64,65.5,88,81,5,'bc'),ch(39.4,65.5,60.6,84,3,'cd')]);h=U([ch(42,87.5+i*9.4,58,93.5+i*9.4,1.5) for i in range(3)]+[ch(39,115.5,61,123,3)])
    return rot(U([e,sp,g,h]),45),rot(U([box(46,60,54,118),box(30,69,70,77),P((38,60),(38,10),(48,-6),(52,-10),(52,60))]),45)
def gun():
    rail=U([box(20+i*8.4,14,25.4+i*8.4,19) for i in range(6)]+[box(17,18.9,71,22.5)])
    top=P((3,30),(8,25.5),(63,25.5),(63,46),(3,46)).difference(U([P((34+i*8,30),(38+i*8,30),(35+i*8,41),(31+i*8,41)) for i in range(3)]))
    sh=ch(66.4,27,90,44,3,'bc').difference(U([box(71,33.6,84,37.4)]));A=[rail,top,sh,ch(92.5,24.5,99,46.5,1.5)]
    A+=[P((8,49.4),(33,49.4),(26,82),(20,88),(4,88),(1,83)).difference(U([P((8,60),(24,60),(23.2,63.4),(7.2,63.4)),P((6,69),(22,69),(21.2,72.4),(5.2,72.4))])),P((46,49.4),(62,49.4),(60,74),(47,74)),P((66,49.4),(84,49.4),(80,58),(66,58))]
    B=[box(60,31,95,40),P((33,49),(48,49),(48,62),(30.5,62),(31.4,58),(44,58),(44,53),(32.4,53)),box(8,44,80,51)]
    return U(A),U(B)
def cannon():# a gun on its carriage: breech, recoil cylinder, barrel, muzzle brake
    T=lambda g:rotate(g,-24,origin=(36,46))
    A=[T(ch(4,32,22,60,5,'ad')),T(ch(25.4,35,48,57,2)),T(box(51.4,39,80,53)),T(ch(83,33.5,102,58.5,3).difference(U([box(88,37,91,55),box(94,37,97,55)])))]
    A+=[T(ch(51.4,29,70,35.5,1.5)),P((22,68),(30,62),(48,62),(62,84),(12,84)).difference(Point(37,74).buffer(4.6,quad_segs=8)),ch(4,87.4,74,97,4,'cd')]
    return U(A),U([T(box(18,41,90,51)),T(box(46,30.5,76,34)),P((28,50),(46,50),(48,66),(28,66)),box(16,80,58,90)])
def jump():# a ram that throws the arrow up: head, sleeve, rod, foot
    A=[P((50,2),(94,46),(6,46)).difference(P((50,19),(69,38),(31,38)).difference(P((50,25.8),(58,33.8),(42,33.8)))),box(33,49.4,67,60),ch(33,63.4,67,72,3,'cd')]
    A+=[ch(37,75,63,81,1.5),ch(29,84.4,71,98,4,'ab'),ch(5,87,25.6,98,4,'ad'),ch(74.4,87,95,98,4,'bc')]
    return U(A),U([box(40,60,60,90),box(20,89,80,96)])
def tocar():
    A=[P((29,12),(71,12),(76,20),(24,20)),P((22.5,23),(28,23),(20,42),(11,42)),mir(P((22.5,23),(28,23),(20,42),(11,42)))]# roof, pillars
    hood=P((33,45.4),(67,45.4),(64,57),(36,57));wing=P((8,45.4),(29.4,45.4),(32.6,57),(3,57),(3,50));A+=[hood,wing,mir(wing)]
    lamp=P((3,60.4),(26,60.4),(29,68),(8,68));A+=[lamp,mir(lamp),*[box(33,60.4+i*4.6,67,62.8+i*4.6) for i in range(2)]]
    bump=P((3,71.4),(97,71.4),(97,76),(91,82),(9,82),(3,76)).difference(U([box(34,75,66,78.4)]));A+=[bump,ch(8,85.4,27,97,3,'cd'),ch(73,85.4,92,97,3,'cd')]
    return U(A),U([P((31,23),(69,23),(77,42),(23,42)),box(5,56,95,72),box(12,80,24,90),box(76,80,88,90)])
def tobot():
    A=[P((42,2),(48.4,2),(48.4,14),(36,14),(36,8)),P((36,17.4),(44,17.4),(48.4,21),(48.4,28),(41,28),(36,24))]
    A+=[P((33,33),(48.4,37),(48.4,58),(37,54),(30,45),(30,36))];A+=[P((37.5,58.6),(48.4,62.4),(48.4,69),(40,69)),box(41,72.4,48.4,78),P((34,81.4),(48.4,81.4),(48.4,97),(42,97))]
    A+=[P((3,36),(10,28),(26.4,30),(26.4,46),(20,50),(3,50)),ch(6,53.4,22,69,2.5),ch(4,72.4,23,92,4,'cd')]
    A=U(A);A=A.difference(U([box(9,38,20,41.4)]));return U([A,mir(A)]),U([box(46,10,54,90),box(20,36,80,44),box(10,48,18,76),box(82,48,90,76),box(38,20,62,26)])
def nitro():# a thruster: ribbed bell, the jet below it in facets round a hot core
    o=P((24,42),(76,42),(84,58),(76,78),(68,70),(60,88),(51,106),(42,88),(33,71),(24,80),(16,60));i=P((37,42),(63,42),(66,58),(58,72),(50,90),(42,72),(34,58))
    A=[o.difference(i.buffer(2.2,join_style=2)),P((42.5,45),(57.5,45),(59,57),(50,76),(41,57)),P((26,23),(74,23),(84,38.4),(16,38.4)).difference(U([P((36,23),(39.4,23),(35,38.4),(31.6,38.4)),mir(P((36,23),(39.4,23),(35,38.4),(31.6,38.4)))])),ch(30,12.4,70,19.6,2),ch(37,0,63,9,3,'ab')]
    return U(A),U([i,box(40,6,60,26)])
def left():# plated arrow, its shaft a chain of links along the bend
    from math import radians as r,cos,sin
    q=Point(52,64);ring=q.buffer(39,quad_segs=16).difference(q.buffer(15,quad_segs=16))
    def w(a,b):return ring.intersection(P((52,64),*[(52+90*cos(r(t)),64-90*sin(r(t))) for t in(a,(a+b)/2,b)]))
    A=[P((2,37),(35,4),(35,70)).difference(P((16,37),(29.5,23.5),(29.5,50.5)).difference(P((20.8,37),(26.1,31.7),(26.1,42.3)))),box(38.4,25,50.4,49),w(5,43),w(48,86),box(67,65.5,91,77),ch(67,80.4,91,95,4,'cd')]
    return U(A),U([box(30,31,53,43),q.buffer(33,quad_segs=16).difference(q.buffer(21,quad_segs=16)).intersection(box(52,0,99,64)),box(73,63,85,84)])
SIGN=dict(fist=fist,blade=blade,gun=gun,cannon=cannon,jump=jump,turn=tocar,bot=tobot,nitro=nitro)
def d(g):
    g=g.buffer(0);gs=g.geoms if hasattr(g,'geoms') else[g];o=''
    for q in gs:
        if q.geom_type!='Polygon' or q.area<1.2:continue
        for r in[q.exterior,*q.interiors]:o+='M'+'L'.join('%g %g'%(round(x,1),round(y,1)) for x,y in list(r.simplify(.06).coords)[:-1])+'Z'
    return o
HI,LO=.7,.32
def svg(plate,a=None,b=None,w=100,h=100,pa=.34,ring=None,hi=HI):
    f=lambda g,c,o:f"<path d='{d(g)}' fill='{c}' fill-opacity='{o}' fill-rule='evenodd'/>" if g is not None else ''
    if b is not None and a is not None:b=b.difference(a)
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}'>{f(plate,'#0a0c0f',pa)}{f(ring,'#fff',.3)}{f(b,'#fff',LO)}{f(a,'#fff',hi)}</svg>"
def onto(g,al,R=None,m=0,w=100,h=100):# scale and move g as the whole sign al needs
    if R:
        from shapely import minimum_bounding_circle as M
        c=M(al);q=c.centroid;k=R/(c.area/3.14159)**.5;cx,cy=q.x,q.y
    else:
        x,y,X,Y=al.bounds;k=min((w-2*m)/(X-x),(h-2*m)/(Y-y));cx,cy=(x+X)/2,(y+Y)/2
    return translate(scale(g,k,k,origin=(cx,cy)),w/2-cx,h/2-cy)
def sign(ab,**o):
    a,b=ab;b=U([under(a),b]);al=U([a,b]);return onto(a,al,**o),onto(b,al,**o)
C=lambda r,q=16:Point(50,50).buffer(r,quad_segs=q)
# the housing: a thin seat ring held by four lugs
PL=C(49.5);lug=lambda R,r,n,wd,o=0:U([C(R).difference(C(r)).intersection(rot(box(50-wd/2,-10,50+wd/2,50),o+i*360/n)) for i in range(n)])
RING=U([C(49.5).difference(C(47.8)),lug(49.5,45.4,4,20,45)])
OUT={'i_'+k:svg(PL,*sign(f(),R=42.5),ring=RING) for k,f in SIGN.items()}
OUT['a']=svg(PL,ring=RING)
KP=ch(0,0,80,86,13);KR=U([KP.difference(KP.buffer(-1.6,join_style=2))]);a,b=sign(left(),m=9,w=80,h=86)
OUT['kl']=svg(KP,a,b,80,86,ring=KR);OUT['kr']=svg(KP,mir(a,40),mir(b,40),80,86,ring=KR)
# pedals: frame, treads on it, and what holds them. gas (66 x 111) stands on its hinge, brake (88 x 88) hangs from its arm
gf=P((14,0),(52,0),(57,6),(63,92),(3,92),(9,6));fr=gf.difference(gf.buffer(-5,join_style=2));tr=U([box(0,11+i*13.6,66,19.6+i*13.6) for i in range(6)]).intersection(gf.buffer(-8,join_style=2))
OUT['gas']=svg(gf,U([fr,tr,ch(0,96,20,111,4,'ad'),ch(46,96,66,111,4,'bc'),box(23.4,99,42.6,108)]),U([box(10,90,56,104)]),66,111,hi=.6)
bf=ch(0,30,88,88,9);t2=U([box(12+i*11.4,40,18.4+i*11.4,78) for i in range(6)]);arm=U([ch(33,0,55,9,3,'ab'),box(36,12.4,42.4,27),box(45.6,12.4,52,27)])
OUT['brk']=svg(bf,U([bf.difference(bf.buffer(-5.5,join_style=2)),t2,arm]),box(38,6,50,31),88,88,hi=.6)
OUT['joy']=svg(C(49),ring=U([C(49).difference(C(47.2)),lug(49,43.5,4,16),lug(45.6,43.5,24,1.6,7.5)]),pa=.2)
OUT['knob']=svg(C(46),U([U([C(46),lug(49.5,40,16,9.5)]).difference(C(35)),C(17,8)]),C(30).difference(C(21)))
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
