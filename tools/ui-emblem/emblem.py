# The signs on the screen buttons (V452): flat badges. A see-through dark plate with cut corners, a rim, and a sign that is cut from the same
# pale sheet as the rim: it runs into the rim, or breaks through it. No colours. All shapes are the game's own.
# <blender python> emblem.py   (needs shapely, which comes with it)   writes them as svg into src/00-page-head.html, between the "ui-plates" marks; "sheet x.html" only shows them
import os,sys
from shapely.geometry import Polygon,MultiPolygon,box,LineString
from shapely.ops import unary_union as U
from shapely.affinity import rotate,translate,scale
P=lambda *p:Polygon(p)
mir=lambda g,c=50:scale(g,-1,1,origin=(c,50))
GAP=3.4
def octo(r,c=.56,o=(50,50)):x,y=o;k=r*(1-c);return P((x-k,y-r),(x+k,y-r),(x+r,y-k),(x+r,y+k),(x+k,y+r),(x-k,y+r),(x-r,y+k),(x-r,y-k))
grow=lambda g,d:g.buffer(d,join_style=2,mitre_limit=3)
PLATE=octo(49);RIM=octo(46.5).difference(octo(39.5));IN=octo(40.5)
# the mark all rims share: two slanting cuts, lower left and upper right
CUT=U([rotate(box(-20,48.2,120,51.8),-45,origin=(50,50))]);RIM=RIM.difference(CUT)
def through(sign,rim=RIM,plate=PLATE,g=GAP):# the sign breaks through the rim
    s=sign.intersection(plate);return U([rim.difference(grow(sign,g)),s])
def bars(gs):return U(gs)
# --- fist: a robot's forearm driving in from the lower left, four knuckles through the rim
def fist():
    arm=P((-20,35),(27,37),(27,65),(-20,67));vent=U([box(4,44.5,20,48),box(4,54,20,57.5)]);cuff=P((30.5,30),(38,28),(38,74),(30.5,72))
    hand=P((41.5,25),(79,25),(84,30),(84,71),(78,77),(41.5,77));ln=lambda *q:LineString(q).buffer(1.5,cap_style=2,join_style=2)
    hand=hand.difference(U([ln((64,37.5),(90,37.5)),ln((64,50),(90,50)),ln((71,62.5),(90,62.5)),ln((38,56.5),(60,56.5),(69,66),(69,90))]))
    g=U([arm.difference(vent),cuff,hand]);g=translate(g,1,-1);return through(rotate(g,-38,origin=(50,50)))
# --- blade: it cuts the plate in two; what lies under the cut is solid
def blade():
    b=U([P((40.5,58),(40.5,8),(48.8,-5),(48.8,58)),P((51.2,58),(51.2,-5),(59.5,8),(59.5,58))]);hilt=U([P((28,61.4),(72,61.4),(66,70),(34,70)),P((45,73.4),(55,73.4),(55,87),(50,92),(45,87))])
    s=rotate(U([b,hilt]),45,origin=(50,50));half=rotate(box(50,-40,140,140),45,origin=(50,50)).intersection(IN).difference(grow(s,GAP+.8));return U([RIM.difference(grow(s,GAP)),half,s.intersection(PLATE)])
# --- gun: the whole width of the plate, muzzle through the rim
def gun():
    rec=P((0,33),(57,33),(63,39),(63,56),(0,56));slot=U([box(20,40.5,38,44),box(20,47.5,38,51)]);barrel=U([P((66.4,36.5),(120,36.5),(120,42.5),(66.4,42.5)),P((66.4,45.9),(120,45.9),(120,51.9),(66.4,51.9))])
    sight=P((27,20),(52,20),(57,29.6),(22,29.6));grip=P((15,59.4),(33,59.4),(26,100),(8,100));mag=P((37,59.4),(53,59.4),(48.5,78),(32.5,78));fore=P((57,59.4),(63,59.4),(66,55.4),(79,55.4),(79,60),(74,65),(56,65))
    g=U([rec.difference(slot),barrel,sight,mag,fore,grip]);return U([RIM.difference(grow(barrel,GAP)),g.intersection(PLATE).intersection(U([IN,barrel]))])
# --- cannon: looking down the muzzle
def cannon():
    r=octo(34).difference(octo(22.5));c=octo(13);sp=U([rotate(box(47.8,0,52.2,40),a,origin=(50,50)) for a in range(0,360,90)]);return U([RIM,r.difference(sp),c])
# --- jump: a spearhead through the top of the rim, on two jets
def jump():
    head=P((50,-2),(80,37),(62.5,37),(62.5,52),(50,60),(37.5,52),(37.5,37),(20,37));gro=P((48.3,24),(51.7,24),(51.7,70),(48.3,70));jet=P((33,56),(47,65),(47,100),(37,100),(33,80));jl=box(0,75,100,78.4)
    return through(U([head.difference(gro),U([jet,mir(jet)]).difference(jl)]).difference(box(0,95.6,100,120)))
# --- transform: the rim itself turns into two arrows; between them what he turns into: a car (on foot) or a robot (at the wheel). No face on it.
def turned(g):
    h=rotate(P((50,-1),(50,23),(65,11)),45,origin=(50,50));h=U([h,rotate(h,180,origin=(50,50))]);bite=U([rotate(box(50,-5,66.5,30),45,origin=(50,50)),rotate(rotate(box(50,-5,66.5,30),45,origin=(50,50)),180,origin=(50,50))])
    r=octo(46.5).difference(octo(39.5)).difference(bite);return U([r,h.intersection(PLATE),g.difference(grow(h,GAP))])
def tocar():
    c=P((50,29),(63,29),(70,43),(77,46),(79,64),(75,64),(75,74),(63,74),(63,66.5),(50,66.5));c=U([c,mir(c)]);w=P((50,34.5),(60,34.5),(64.5,43.5),(50,43.5));lamp=P((62,50.5),(73.5,49.5),(73,55.5),(63.5,56.5));gr=box(50,51,58,53.6);g2=box(50,57,58,59.6)
    return turned(translate(scale(c.difference(U([w,mir(w),lamp,mir(lamp),gr,mir(gr),g2,mir(g2)])),.95,.95,origin=(50,50)),0,-2.5))
def tobot():
    head=P((44,20.5),(56,20.5),(59,25),(57,33),(43,33),(41,25));ch=P((50,36.4),(64,36.4),(64,50),(58,60.5),(50,60.5));arm=P((67.2,36.4),(76,36.4),(80,42),(79,60),(70,60),(70,50),(67.2,48));leg=P((52,63.8),(60,63.8),(66,78),(54,78));v=P((50,41),(58.5,41),(56.5,47.5),(50,47.5))
    return turned(U([head,ch.difference(v),mir(ch.difference(v)),arm,mir(arm),leg,mir(leg)]))
# --- nitro: a flame standing on the rim, its tongue through the top
def nitro():
    f=P((52,-2),(57,17),(70,33),(79,52),(77,72),(66,100),(34,100),(23,74),(22,54),(30,38),(37,47),(43,33));c=P((50,40),(58,54),(63,68),(60,80),(52,100),(48,100),(40,80),(37,68),(42,55))
    i=grow(c,-5.6);return through(U([f.difference(c),i]).difference(box(0,95.6,100,120)))
SIGN=dict(fist=fist,blade=blade,gun=gun,cannon=cannon,jump=jump,turn=tocar,bot=tobot,nitro=nitro)
def d(g):
    g=g.buffer(0);gs=g.geoms if hasattr(g,'geoms') else[g];o=''
    for q in gs:
        if q.geom_type!='Polygon' or q.area<1.2:continue
        for r in[q.exterior,*q.interiors]:o+='M'+'L'.join('%g %g'%(round(x,1),round(y,1)) for x,y in list(r.coords)[:-1])+'Z'
    return o
def svg(plate,sign,w=100,h=100):
    return f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}'><defs><linearGradient id='g' x1='0' y1='0' x2='.35' y2='1'><stop stop-color='#fff'/><stop offset='1' stop-color='#b4babf'/></linearGradient></defs><path d='{d(plate)}' fill='#090b0e' fill-opacity='.5'/><path d='{d(sign)}' fill='url(#g)' fill-opacity='.9' fill-rule='evenodd'/></svg>"
OUT={'i_'+k:svg(PLATE,f()) for k,f in SIGN.items()}
OUT['a']=svg(PLATE,RIM)
def outline(pl,sign,w,h,t=5.6,cut=None):# any other plate: its own rim, the sign up to it
    rim=grow(pl,-2).difference(grow(pl,-2-t));inn=grow(pl,-2-t+.3)
    if cut:rim=rim.difference(cut)
    return svg(pl,U([rim,sign.intersection(inn)]),w,h)
# the two halves of the wheel (80 x 86): an arrowhead, its shaft three strips that run out of the straight rim
K=P((0,43),(21,0),(73,0),(80,7),(80,79),(73,86),(21,86));AR=U([P((9,43),(36.5,12),(36.5,74)),*[P((40+abs(1-i)*3.5,26.4+i*11.6),(90,26.4+i*11.6),(90,36.4+i*11.6),(40+abs(1-i)*3.5,36.4+i*11.6)) for i in range(3)]])
kc=U([box(46,-1,49.2,12),box(46,74,49.2,87)])
OUT['kl']=outline(K,AR,80,86,cut=kc);OUT['kr']=outline(mir(K,40),mir(AR,40),80,86,cut=mir(kc,40))
# the pedals: gas (66 x 111) with slanting treads, brake (88 x 88) with upright ones, hanging from its arm
G=P((17,0),(49,0),(57,9),(66,100),(56,111),(10,111),(0,100),(9,9));tr=U([P((-5,24+i*17.5),(71,10+i*17.5),(71,21+i*17.5),(-5,35+i*17.5)) for i in range(-1,7)])
OUT['gas']=outline(G,tr,66,111)
B=P((10,26),(78,26),(88,36),(88,78),(78,88),(10,88),(0,78),(0,36));t2=box(0,0,88,88).difference(U([box(14+i*14,40,18+i*14,74) for i in range(5)]))
bs=outline(B,t2,88,88);arm=P((36,0),(52,0),(54,23),(34,23));OUT['brk']=bs.replace("<path d='","<path d='"+d(arm),1).replace("' fill='url","" .join([d(P((40,3),(48,3),(49.2,20.5),(38.8,20.5))),"' fill='url"]))
# the stick
C=lambda r:P(*[(50+r*__import__('math').cos(i*.0872665),50+r*__import__('math').sin(i*.0872665)) for i in range(72)])
OUT['joy']=svg(C(49),U([C(48).difference(C(44.6)).difference(U([rotate(box(48,-5,52,20),a,origin=(50,50)) for a in(45,135,225,315)])),*[rotate(P((45.5,12),(54.5,12),(50,7.6)),a,origin=(50,50)) for a in(0,90,180,270)]])).replace("fill-opacity='.5'","fill-opacity='.22'")
OUT['knob']=svg(PLATE,U([RIM,octo(26).difference(octo(16))]))
def uri(s):
    for a,b in(('%','%25'),('#','%23'),('<','%3C'),('>','%3E')):s=s.replace(a,b)
    return 'url("data:image/svg+xml,'+s+'")'
if __name__=='__main__':
    if len(sys.argv)>1:
        SZ={'kl':(80,86),'kr':(80,86),'gas':(66,111),'brk':(88,88)};h="<body style='margin:0;background:linear-gradient(100deg,#0c0f14,#5b4632 60%,#a89a86)'>"
        for m in(3,1):h+='<div style="padding:14px">'+''.join(f'<span style="display:inline-block;margin:8px;width:{SZ.get(k,(60,60))[0]*m}px;height:{SZ.get(k,(60,60))[1]*m}px;background:{uri(s).replace(chr(34),"&quot;")} center/100% 100%"></span>' for k,s in OUT.items())+'</div>'
        open(sys.argv[2],'w').write('<!DOCTYPE html>'+h)
    else:
        css=':root{'+''.join(f'--p-{k}:{uri(s)};' for k,s in OUT.items())+'}';p=os.path.dirname(os.path.abspath(__file__))+'/../../src/00-page-head.html';s=open(p,encoding='utf8').read();a,b='/*ui-plates*/','/*ui-plates end*/'
        i=s.index(a)+len(a);s=s[:i]+css+s[s.index(b):];open(p,'w',encoding='utf8').write(s);print(len(css))
