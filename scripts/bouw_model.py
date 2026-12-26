"""Mariahoek, Steenbergsestraat 1, Bergen op Zoom (1900, C.P. van Genk; rijksmonument 517146) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm, x = oost, y = noord, z = 0 = straat op de hoek (NAP +7,17 m). Gevelmaten in u (m, van buiten gezien van links naar rechts) en z (m).
Herkomst van de maten: [F] foto's uit 1996, 2010 en 2023 samen teruggerekend (enkele cm), [L] laserhoogte, [B] BAG-omtrek, [O] luchtfoto, [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Mariahoek'
for f_ in('gereedschap','bekleding','vrij','hulp'): exec(compile(open(ROOT+'/scripts/%s.py'%f_).read(),f_+'.py','exec'))
sys.path.insert(0,ROOT+'/scripts/lokaal'); import lok
from scipy import ndimage
uu=shapely.union_all; sbox=shapely.box; tl=shapely.affinity.translate; LS=shapely.LineString; R_=random.Random(1900)
G1,G2,G3,G4,G5,G6,G7,G9='1 Hoek en erker','2 Gevel Lievevrouwestraat','3 Gevel Steenbergsestraat','4 Inspringende hoek en deur','5 Dak en spits','6 Zijgevel met muurreclame','7 Achterkant','9 Straat'
STEEN['lei']=(218,218,3,8); LRIJ=[(i*115.,(i+1)*115.,'lei') for i in range(150)]; WIT='roomwit'; HOUT='bordeaux'
for n in('mgrond','mlicht','mblauw','mrood','mletter'):                                                             # geschilderde baksteen (muurreclame)
    TINT[n]=['zwt%s%d'%(n,i) for i in(0,1,2)]; STEEN[n]=(208,208,9,9); FASE[n]=0
for n in('mgrond','mlicht','mblauw','mrood','mletter'):                                                             # zelfde kruisverband als het metselwerk eronder
    for k,b in(('','bak'),('2','bk2'),('k','kop')): STEEN[n+k]=STEEN[b]; FASE[n+k]=FASE[b]; TINT[n+k]=TINT[n]
# ================================================================ verzamelaars
class Vak:
    """verzamelt onderdelen per naam en zet ze als een object op hun plaats"""
    def __init__(s,g,pre): s.g,s.d,s.t,s.p=g,{},{},pre
    def __call__(s,nm,kl,*q): s.d.setdefault((nm,kl),[]).extend(x for l in q for x in(l if isinstance(l,(list,tuple)) else [l]))
    def m(s,nm,kl,T): s.t.setdefault((nm,kl),[]).append(np.asarray(T,float).reshape(-1,3,3))
    def klaar(s):
        n_=lambda n,k:s.p+n if s.p+n not in OB else s.p+n+' ('+k+')'
        for (n,k),l in s.d.items(): zet(n_(n,k),comp(l),s.g,k)
        for (n,k),l in s.t.items(): mesh(n_(n,k),np.concatenate(l),s.g,k)
class Vlak:
    """een gevelvlak van A naar B (van buiten gezien van links naar rechts) of een vrije plaatsing; tekent lokaal: x rechts, -y naar buiten (mm)"""
    def __init__(s,S,A=None,B=None,M=None): s.S=S; s.M=M if M is not None else vlak(A,B)[0]; s.L=math.dist(A,B)*1000 if A else 0; s.N=nm4(s.M)
    def __call__(s,nm,kl,*q): s.S(nm,kl,*[_tr(x,s.M) for l in q for x in(l if isinstance(l,(list,tuple)) else [l])])
    def m(s,nm,kl,T): s.S.m(nm,kl,zetm(np.asarray(T,float).reshape(-1,3,3),s.N))
    def steen(s,P,g,d=0.,rij=None): bekleed(assen(s.M*schuif(0,d,0)),P.buffer(0),rij or RB('bak'),g)
    def plek(s,x,y,z): return s.M*schuif(x,y,z)
K1=Vak(G1,'Hoek - '); E1=Vak(G1,'Erker - '); S1=Vak(G2,'Lievevrouwestraat - '); O1=Vak(G3,'Steenbergsestraat - '); N1=Vak(G4,'Deurhoek - '); D1=Vak(G5,'Dak - '); P1=Vak(G5,'Spits - '); M1=Vak(G6,'Zijgevel - '); A1=Vak(G7,'Achterkant - ')
ring=lambda P,b:P.difference(P.buffer(-b,join_style=2)); B=lambda a,b,c,d:sbox(a*1000,b*1000,c*1000,d*1000)
def pm(polys,y0,y1):
    """veelhoeken (x,z) als plat blokje van y0 (voor) tot y1, als driehoeken"""
    t=[]
    for P in polys:
        for g in getattr(P,'geoms',[P]):
            if g.geom_type!='Polygon' or g.area<60: continue
            for d in shapely.constrained_delaunay_triangles(g).geoms: c=list(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; t.append([(x,y0,z) for x,z in c])
            for r in[g.exterior]+list(g.interiors):
                c=list((shapely.LinearRing(r.coords[::-1]) if r.is_ccw!=(r is g.exterior) else r).coords)
                for (a,b),(e,f) in zip(c,c[1:]): t+=[[(a,y0,b),(a,y1,b),(e,y1,f)],[(a,y0,b),(e,y1,f),(e,y0,f)]]
    return np.array(t,float).reshape(-1,3,3)
def glyf(t,fam='DejaVu Serif',gew='bold'):
    P=Polygon()
    for p in TextPath((0,0),t,size=100,prop=FontProperties(family=fam,weight=gew)).to_polygons():
        if len(p)>3: P=P.symmetric_difference(Polygon(p).buffer(0))
    return P
def letters(t,x,z,h,fam='DejaVu Serif',br=1.): P=glyf(t,fam); a=P.bounds; k=h/(a[3]-a[1]); P=shapely.affinity.scale(P,k*br,k,origin=(0,0)); a=P.bounds; return tl(P,x-(a[0]+a[2])/2,z-(a[1]+a[3])/2).simplify(.4)
def rev(p,pr,n=40): return lat(*[(max(r,.5),z) for r,z in pr],n=n,o=p)
rond=lambda P,r,n=8:veeg(np.array(P,float),ROND(r,n))
def bol(x,y,z,r,n=16): return rev((x,y,z),[(r*math.sin(t),-r*math.cos(t)) for t in np.linspace(0,math.pi,9)],n)
def pyramide(x0,x1,z0,z1,y0,h):
    """vierzijdige diamantkop op een vlak"""
    c=[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]; t=((x0+x1)/2,y0-h,(z0+z1)/2); return np.array([(c[i],c[(i+1)%4],t) for i in range(4)],float)
def naam_():
    """opschrift MARIA-HOEK, letter voor letter overgetrokken van de rechtgezette foto uit 2010 (900 beeldpunten per meter); slanke schreefloze kapitalen met uitlopende stammen"""
    def haal(x0,x1,y0,y1,x2=None,x3=None,uit=1.7):                                                                   # stam van (x0..x1,y0) naar (x2..x3,y1), in het midden iets smaller
        x2=x0 if x2 is None else x2; x3=x1 if x3 is None else x3; t=np.linspace(0,1,13); k=uit*(2*(2*t-1)**2-1); return Polygon([(x0+(x2-x0)*a-b,y0+(y1-y0)*a) for a,b in zip(t,k)]+[(x1+(x3-x1)*a+b,y0+(y1-y0)*a) for a,b in zip(t[::-1],k[::-1])]).buffer(0)
    ov=lambda x,y,a,b: shapely.affinity.scale(shapely.Point(x,y).buffer(1,48),a,b); T_,B_=48,183; v=Polygon
    A=[v([(304,B_),(355,T_),(371,T_),(319.5,B_)]),haal(355,376,T_,B_,395,429,.8),sbox(334,132.5,396,143)]
    L=[v([(119.5,B_),(136,T_),(152,T_),(134.5,B_)]),v([(136,T_),(161,T_),(211,B_-30),(203,B_),(185,B_)]),v([(193,B_),(202,B_),(269,T_),(255,T_)]),haal(256,270,T_,B_,262,290,.8)]+A+[tl(q,328,0) for q in A]
    L+=[haal(449,477,T_,B_),uu([ov(507,83,37,35).intersection(sbox(507,0,600,200)),sbox(470,48,507,118)]).difference(uu([ov(495,84.5,19,26.5).intersection(sbox(495,0,600,200)),sbox(476,58,495,111)])),haal(489,512,113,B_,522,552,.6)]
    L+=[haal(578,608,T_,B_),sbox(769,126,817,140),haal(847,877,T_,B_),haal(946,975,T_,B_),sbox(870,103.5,950,112.5),ov(1083,115.5,79,70).difference(ov(1083,115.5,49.5,62))]
    L+=[haal(1189,1218,T_,B_),v([(1210,48),(1262,48),(1262,58),(1210,56.5)]),v([(1210,104),(1259,103.5),(1259,113.5),(1210,112.5)]),v([(1210,174.5),(1264,173),(1264,183),(1210,183)]),haal(1297,1325,T_,B_),v([(1322,112),(1385,48),(1398,48),(1334,117),(1322,117)]),haal(1330,1349,104,B_,1372,1403,.6)]
    return shapely.affinity.affine_transform(uu([q.buffer(0) for q in L]).buffer(.5,8).buffer(-.5,8),[1/.9,0,0,-1/.9,500,15560])
# ================================================================ omtrek [B, F]: van de westhoek langs de straten tot de zijgevel met de muurreclame
D_,A_,B_,C_,N_,DE,GW=(-3.14,-7.79),(5.85,-6.05),(6.99,-3.69),(2.67,5.98),(.70,6.28),(-.41,8.46),(-6.12,6.76)
def punt_(a,b,u,uit=0.): t=np.subtract(b,a)/math.dist(a,b); return tuple(np.array(a)+t*u+np.array([t[1],-t[0]])*uit)
RIS,RU=.08,4.62                                                                                                         # het linkerdeel springt 8 cm naar voren
PT=[punt_(D_,A_,0,RIS),punt_(D_,A_,RU,RIS),punt_(D_,A_,RU),A_,B_,C_,N_,DE]; S_=[0.]
for a,b in zip(PT,PT[1:]): S_.append(S_[-1]+math.dist(a,b))
FR,_,FZ,FK,FO,FN,FV=range(7)
def gordel(nm,kl,prof,gaten=(),vk=None):
    """band langs de omtrek (profiel in m), onderbroken bij gaten (vlak, u0, u1 in m)"""
    g=sorted((S_[f]+a,S_[f]+b) for f,a,b in gaten); e=[0.]+sum([[a,b] for a,b in g],[])+[S_[-1]]; L=LS(PT)
    for a,b in zip(e[::2],e[1::2]):
        for S,c,d in VAKKEN:                                                                                          # elk deel in de map van zijn eigen gevel; verstek op de hoek blijft kloppen
            c,d=max(a,c),min(b,d)
            if d-c<.02: continue
            p=[tuple(L.interpolate(c).coords[0])]+[PT[i] for i,q in enumerate(S_) if c+1e-4<q<d-1e-4]+[tuple(L.interpolate(d).coords[0])]; S(nm,kl,omloop(prof,p))
VAKKEN=((S1,0.,S_[FK]+.16),(K1,S_[FK]+.16,S_[FO]-.16),(O1,S_[FO]-.16,S_[FN]+.28),(N1,S_[FN]+.28,S_[-1]))      # grenzen naast de hoeken, zodat de lijsten in verstek de hoek om lopen
R,Z,K,O,N,W=Vlak(S1,PT[0],PT[1]),Vlak(S1,PT[2],PT[3]),Vlak(K1,A_,B_),Vlak(O1,B_,C_),Vlak(N1,C_,N_),Vlak(N1,N_,DE)
# ================================================================ bouwstenen van de gevel
ROZ,KLOS,BAL,HEK=[],[],[],[]
def boogpad(xm,zc,r,zv,n=48):
    """halve cirkel met rechte stukken tot zv (rechts naar links)"""
    p=[(xm+r*math.cos(t),zc+r*math.sin(t)) for t in np.linspace(0,math.pi,n)] if zv<=zc else [(xm+r*math.cos(t),zc+r*math.sin(t)) for t in np.linspace(math.asin((zv-zc)/r),math.pi-math.asin((zv-zc)/r),n)]
    return ([(xm+r,zv)] if zv<zc-1 else [])+p+([(xm-r,zv)] if zv<zc-1 else [])
def boogvak(xm,zc,r,zv): return Polygon(boogpad(xm,zc,r,zv)).buffer(0)
def sector(xm,zc,r0,r1,a,b): t=np.radians(np.linspace(a,b,12)); return Polygon([(xm+r0*math.cos(x),zc+r0*math.sin(x)) for x in t]+[(xm+r1*math.cos(x),zc+r1*math.sin(x)) for x in t[::-1]])
def acanthus(F,x,z,b,h,y,uit=60.,nm='sluitstenen'):
    """gebeeldhouwd blad: een buigend blok met nerven en omkrullende punt"""
    F(nm,WIT,profiel([(y+30,z),(y-uit*.35,z+h*.04),(y-uit*.55,z+h*.3),(y-uit*.9,z+h*.62),(y-uit,z+h*.86),(y-uit*.8,z+h),(y+30,z+h)],x-b/2,x+b/2))
    for k in(-1,-.5,0,.5,1): F.m(nm+' - blad',WIT,rond([(x+k*b*.40,y-uit*.38,z+h*.08),(x+k*b*.38,y-uit*.62,z+h*.34),(x+k*b*.30,y-uit*.98,z+h*.66),(x+k*b*.42,y-uit*1.04,z+h*.84)],b*.085,6))
    F.m(nm+' - blad',WIT,rond([(x-b*.5,y-uit*.95,z+h*.93),(x+b*.5,y-uit*.95,z+h*.93)],h*.07,10))
def grote_boog(F,xm,zc,r,zv,wit,nm='boogramen',zk=None,kroon=.12,ringd=.24,straal=(),half=3.2,lijst=None):
    """rondboog: baksteenring met witte blokken, geprofileerde buitenlijst, wit geverfde dag, donkere pui met een groot raam; geeft (opening, alles bij elkaar)"""
    xm,zc,r,zv=[q*1000 for q in(xm,zc,r,zv)]; t,k=ringd*1000,kroon*1000; OPN=boogvak(xm,zc,r,zv); zr=zv if lijst is None else lijst*1000; RNG=boogvak(xm,zc,r+t,zr).difference(OPN)
    lo=math.degrees(math.asin(min(1,max(0,(zv-zc)/r)))) if zv>zc else 0; W_=[]
    for a in wit: W_+=[sector(xm,zc,r-4,r+t+4,a-half,a+half)]+([sector(xm,zc,r-4,r+t+4,180-a-half,180-a+half)] if abs(a-90)>1 else [])
    W_=uu(W_+[sector(xm,zc,r-4,r+t+4,90-half*2.6,90+half*2.6)]).intersection(RNG); F('bogen - witte blokken',WIT,pp(W_,-22,60)); b=[]
    L_=np.array(boogpad(xm,zc,r+t/2,zr,90)); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L_,axis=0),axis=1))]; n=max(9,int(s[-1]/68)); d=np.gradient(L_,axis=0); q=np.stack([d[:,1],-d[:,0]],1); q/=np.linalg.norm(q,axis=1)[:,None]
    for i in range(n):
        e=[s[-1]*i/n+4,s[-1]*(i+1)/n-4]; P=[np.array([np.interp(x,s,L_[:,j]) for j in(0,1)]) for x in e]; Q=[np.array([np.interp(x,s,q[:,j]) for j in(0,1)]) for x in e]
        for a_,b_ in(((-t/2,-6),(4,t/2)) if i%2 else ((-t/2,t/2),)): b.append(Polygon([P[0]+Q[0]*a_,P[1]+Q[1]*a_,P[1]+Q[1]*b_,P[0]+Q[0]*b_]).buffer(0).difference(W_.buffer(4)))
    for j in range(3): F.m('bogen - strekken %d'%(j+1),'kerk%d'%j,pm([x for i,x in enumerate(b) if (i*7+i//3)%3==j],-9,4))
    F('bogen - voeg','voeg',pp(RNG,-1,60)); p=np.array([(x,-20,z) for x,z in boogpad(xm,zc,r+t+k/2,zv if lijst is None else lijst*1000,60)])
    F.m('bogen - buitenlijst',WIT,veeg(p,[(-k/2,-30),(-k/2,16),(-k*.3,36),(-k*.05,40),(0,58),(k*.3,62),(k/2,48),(k/2,-30)],vn=(0,-1,0)))
    dg=300; F('bogen - witte dag',WIT,pp(OPN.buffer(6).intersection(sbox(-1e5,zv,1e5,1e5)).difference(boogvak(xm,zc,r-28,zv-1)),4,dg)); G=boogvak(xm,zc,r-26,zv); F(nm+' - kozijn',HOUT,pp(ring(G,62),dg-60,dg+40)); F(nm+' - glas','glas',pp(G.buffer(-58,join_style=2),dg-14,dg-6))
    F(nm+' - onderdorpel',HOUT,box(xm-r+20,xm+r-20,60,dg,zv-10,zv+55)); acanthus(F,xm,zc+r-12,175,t+k+70,-24,95); zt=min(zc+r+t+k+58,7095); F('sluitstenen - dekplaat',WIT,box(xm-118,xm+118,-150,40,zt,zt+44),box(xm-98,xm+98,-128,40,zt+44,7155))
    for a in straal:
        for a_ in(a,180-a): S=sector(xm,zc,r+t+k-10,r+t+k+1500,a_-2.3,a_+2.3).intersection(sbox(-1e5,0,1e5,7150)); F('banden - stralen boven de bogen',WIT,pp(S,-22,60)); weg.append((F,S))
    return OPN,OPN.union(boogvak(xm,zc,r+t+k-15,zr-1))
def schild(x0,x1,z0,z1,y0,h):
    """langgerekte diamantkop (schilddak op zijn kant)"""
    m,q=(z0+z1)/2,(z1-z0)*.62; a,b,c,d=(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1); e,f=(x0+q,y0-h,m),(x1-q,y0-h,m); return np.array([(a,b,f),(a,f,e),(b,c,f),(c,d,e),(c,e,f),(d,a,e)],float)
weg=[]
def dagkant(F,x,kant,za,zb,diep=130,y0=0):
    """metselwerk met banden op de zijkant van een opening; kant 1 = linkerzijde (kijkt naar rechts), -1 = rechterzijde"""
    M=F.M*schuif(x*1000,y0+diep,0)*App.Matrix(0,-1.*kant,0,0, 1.*kant,0,0,0, 0,0,1,0, 0,0,0,1); P=sbox(-diep,za*1000,-8,zb*1000) if kant>0 else sbox(8,za*1000,diep,zb*1000); b=uu([sbox(-1e4,a*1000,1e4,e*1000) for a,e in RIJ_G+RIJ_B+RIJ_1+RIJ_2]).intersection(P); bekleed(assen(M),P.difference(b),RB('bak'),F.S.g); F.S('banden - dagkanten',WIT,_tr(pp(b,-11,5),M)) if not b.is_empty else None
def diamant(F,x,z0,z1,b=.115): F.m('banden - diamantkoppen',WIT,pyramide(x*1000-b*500,x*1000+b*500,z0*1000+6,z1*1000-6,-24,46))
def raam(F,u0,u1,z0,z1,zk,sb=0.):
    """wit kozijn met bovenlicht en twee draaiende ramen; sb = hoogte van de segmentboog erboven (dicht wit vulstuk)"""
    x0,x1,a,b,k=[q*1000 for q in(u0,u1,z0,z1,zk)]; w='kozijnwit'; d=125; P=sbox(x0,a,x1,b); F('ramen - kozijn',w,pp(ring(P,58),d,d+90),box(x0+50,x1-50,d-8,d+90,k-38,k+38)); xm=(x0+x1)/2
    if sb: F('ramen - vulstuk onder de boog',w,pp(segment(xm,b-6,(x1-x0)/2,sb*1000+6),d+18,d+80))
    for c,e,f,g in((x0+58,x1-58,k+38,b-58),(x0+58,xm-3,a+58,k-38),(xm+3,x1-58,a+58,k-38)):
        q=sbox(c,f,e,g); s=20 if f>k else 66; F('ramen - vleugels' if s>30 else 'ramen - glaslat bovenlicht',w,pp(ring(q,s),d-16 if s>30 else d+22,d+70)); F('ramen - glas','glas',pp(q.buffer(-s+4,join_style=2),d+34,d+42)); F('ramen - rubber','rubber',pp(ring(q.buffer(-s+1,join_style=2),7),d+20,d+36))
def segment(xm,z,a,h):
    """cirkelsegment met halve breedte a en pijl h"""
    q=(a*a+h*h)/(2*h); t=math.asin(min(1,a/q)); return Polygon([(xm+q*math.sin(s),z+h-q+q*math.cos(s)) for s in np.linspace(-t,t,25)]).buffer(0)
def strek(F,xm,z,a,h,t,zc,sl=(170,320)):
    """segmentboog van donkere strekken met witte aanzetten en een witte sluitsteen met kopje; zc = onderkant van de lijst erboven"""
    q=(a*a+h*h)/(2*h); al=math.degrees(math.asin(a/q)); c=z+h-q; G=sector(xm,c,q,q+t,90-al-2,90+al+2); w=math.degrees(105/q); S=[sector(xm,c,q-3,q+t+22,90+s*al-w*.55+s*1.6,90+s*al+w*.55+s*1.6) for s in(-1,1)]; F('strekken - witte aanzetten',WIT,pp(uu(S),-24,60))
    n=max(6,int(2*al/math.degrees(66/q))); b=[sector(xm,c,q,q+t,90-al+2*al*i/n+math.degrees(4/q),90-al+2*al*(i+1)/n-math.degrees(4/q)).difference(uu(S).buffer(5)) for i in range(n)]
    for j in range(3): F.m('strekken - baksteen %d'%(j+1),'kerk%d'%j,pm([x for i,x in enumerate(b) if (i*5+i//2)%3==j],-9,4))
    F('strekken - voeg','voeg',pp(G,-1,60)); z0=z+h-10; b1,h1=sl; F('sluitstenen verdieping',WIT,pp(Polygon([(xm-b1*.42,z0),(xm+b1*.42,z0),(xm+b1*.62,z0+h1*.78),(xm-b1*.62,z0+h1*.78)]),-52,60),profiel([(40,z0+h1*.78),(-58,z0+h1*.78),(-78,z0+h1*.9),(-96,z0+h1),(40,z0+h1)],xm-b1*.72,xm+b1*.72),box(xm-b1*.45,xm+b1*.45,-70,40,z0+h1,max(z0+h1+20,zc)))
    F.m('sluitstenen verdieping - ornament',WIT,bol(xm,-56,z0+h1*.42,b1*.2,12)); F.m('sluitstenen verdieping - ornament',WIT,pyramide(xm-b1*.3,xm+b1*.3,z0+h1*.08,z0+h1*.25,-52,22)); return G.union(uu(S))
def paneel(F,u0,u1,z0=7.735,z1=8.02):
    """sierpaneel onder een raam op de eerste verdieping, met bollen in de ronde einden"""
    a,b,c,d=[q*1000 for q in(u0,u1,z0,z1)]; r=(d-c)/2; m=(c+d)/2; P=uu([sbox(a+r*.5,c,b-r*.5,d),shapely.Point(a+r*.6,m).buffer(r),shapely.Point(b-r*.6,m).buffer(r)]); F('panelen onder de ramen',WIT,pp(P,-42,40),pp(ring(sbox(a+r*2.1,c+42,b-r*2.1,d-42),22),-58,-40))
    for x in(a+r*.6,b-r*.6): F.m('panelen onder de ramen - bollen',WIT,bol(x,-48,m,r*.60)); F.m('panelen onder de ramen - bollen',WIT,veeg([(x+r*.8*math.cos(t),-44,m+r*.8*math.sin(t)) for t in np.linspace(0,2*math.pi,25)[:-1]],ROND(11,6),dicht=True))
    return P
def onderraam(F,u0,u1):
    """raamdorpel met omlijst veld op de tweede verdieping"""
    a,b=u0*1000,u1*1000; F('raamdorpels tweede verdieping',WIT,profiel([(-62,12045),(-92,12070),(-92,12150),(60,12180),(135,12200),(135,12045)],a-150,b+150)); P=sbox(a-105,11715,b+105,12050).difference(sbox(a+60,11690,b-60,11925)); F('panelen onder de ramen',WIT,pp(P,-44,40)); return uu([P,sbox(a-150,12045,b+150,12192)])
def lateilijst(F,u0,u1): F('lateilijsten',WIT,profiel([(60,14500),(-30,14500),(-34,14560),(-62,14590),(-62,14625),(-88,14650),(-88,14690),(60,14712)],u0*1000-95,u1*1000+95)); return sbox(u0*1000-95,14480,u1*1000+95,14712)
RIJ_G=[(z-.16,z) for z in(3.87,3.23,2.58,1.93,1.30,.757)]; RIJ_B=[(5.3,5.45),(5.85,6.0),(6.5,6.65)]; RIJ_1=[(8.215,8.37),(9.07,9.23),(9.95,10.1),(10.61,10.77)]; RIJ_2=[(12.0,12.15),(12.78,12.93),(13.6,13.74),(14.33,14.5)]
def vensters(F,l1,l2,bal1=False,bal2=False):
    for l,a,b in((l1,8.24,10.66),(l2,12.19,14.49)):
        for u in l: dagkant(F,u[0],1,a,b,126); dagkant(F,u[1],-1,a,b,126)
    """ramen van de eerste en tweede verdieping: geeft (openingen, bedekte vlakken)"""
    o,w=[],[]
    for u0,u1 in l1:
        xm=(u0+u1)*500; a=(u1-u0)*500; o.append(sbox(u0*1000,8240,u1*1000,10680).union(segment(xm,10675,a,125))); w.append(strek(F,xm,10700,a+25,125,215,11300,(175,290))); raam(F,u0,u1,8.24,10.68,9.9,.115)
        F('raamdorpels eerste verdieping',WIT,profiel([(-20,8190),(-20,8232),(135,8262),(135,8190)],u0*1000,u1*1000))
        if not bal1: w.append(paneel(F,u0-.10,u1+.10))
    for u0,u1 in l2:
        xm=(u0+u1)*500; a=(u1-u0)*500; o.append(sbox(u0*1000,12180,u1*1000,14510)); w+=[lateilijst(F,u0,u1),strek(F,xm,14715,a+20,95,215,15110,(180,290))]; raam(F,u0,u1,12.18,14.5,13.8)
        if not bal2: w.append(onderraam(F,u0,u1))
        else: F('raamdorpels tweede verdieping',WIT,profiel([(-20,12130),(-20,12168),(135,12200),(135,12130)],u0*1000,u1*1000))
    return o,w
def gevel(F,P,g,o,w,dam=(),dik=380,rijen=None):
    """muur met openingen, witte banden met diamantkoppen naast de openingen, en metselwerk"""
    w=w+[S for f,S in weg if f is F]; F('muur (voegkleur)','voeg',pp(P.difference(uu(o)),0,dik)); X=uu(o+w).buffer(24,join_style=2).buffer(-24,join_style=2); b=[]
    for z0,z1 in(rijen or RIJ_G+RIJ_B+RIJ_1+RIJ_2):
        q=sbox(-1e5,z0*1000,1e5,z1*1000).intersection(P).difference(X); q=uu([k for k in getattr(q,'geoms',[q]) if k.geom_type=='Polygon' and k.area>14000 and k.bounds[2]-k.bounds[0]>95] or [Polygon()]); b.append(q)
        for s in getattr(q,'geoms',[q]):
            if s.is_empty or s.area<2e3: continue
            x0,_,x1,_=s.bounds
            if F is K and (z0,z1) in RIJ_G and x1-x0>250: e=x1 if x0<1000 else x0; f=-1 if x0<1000 else 1; F.m('banden - langgerekte diamantkoppen',WIT,schild(*sorted((e+f*6,e+f*300)),z0*1000+4,z1*1000-4,-24,58))
            if (z0,z1) in RIJ_1:
                for x,bn in((x0,x0>P.bounds[0]+30),(x1,x1<P.bounds[2]-30)):
                    if bn and x1-x0>260: diamant(F,(x+(70 if x==x0 else -70))/1000,z0,z1)
    b=uu(b); F('banden',WIT,pp(b,-24,60)); F.steen(P.difference(uu([X,b,sbox(-1e5,4280,1e5,4990),sbox(-1e5,7160,1e5,7700),sbox(-1e5,8050,1e5,8215),sbox(-1e5,11310,1e5,11700),sbox(-1e5,15100,1e5,15285),sbox(-1e5,-1e4,1e5,560)])),g)
def rozet(F,u): ROZ.append(F.plek(u*1000,0,15460))
def klossen(F,u0,u1,pitch=.35):
    n=max(1,round((u1-u0)/pitch)); KLOS.extend(F.plek((u0+(u1-u0)*(i+.5)/n)*1000,0,15650) for i in range(n))
# ================================================================ doorlopende lijsten [F]
EE=(FK,-.02,2.64)                                                                                                       # daar zit de erker voor
def lijst(nm,prof,gaten=()):
    gordel(nm,WIT,prof,gaten)
lijst('kroonlijst boven de winkels',[(-.06,4.26),(.05,4.26),(.06,4.33),(.09,4.36),(.09,4.40),(.035,4.43),(.035,4.68),(.06,4.71),(.075,4.76),(.12,4.81),(.12,4.875),(.04,5.0),(-.06,5.0)],[(FV,.86,1.84)])
lijst('kroonlijst onder de eerste verdieping',[(-.06,7.15),(.04,7.15),(.04,7.36),(.07,7.40),(.10,7.43),(.17,7.46),(.17,7.60),(.02,7.715),(-.06,7.715)],[EE])
lijst('dorpellijst eerste verdieping',[(-.06,8.05),(.03,8.05),(.045,8.08),(.085,8.11),(.085,8.18),(.0,8.235),(-.06,8.235)],[EE])
lijst('kroonlijst onder de tweede verdieping',[(-.06,11.30),(.05,11.30),(.055,11.36),(.09,11.41),(.16,11.46),(.16,11.61),(.02,11.715),(-.06,11.715)],[EE])
lijst('band onder het fries',[(-.06,15.10),(.045,15.10),(.045,15.17),(.07,15.20),(.07,15.245),(.0,15.285),(-.06,15.285)],[EE])
lijst('kroonlijst - onderlijst',[(-.06,15.60),(.03,15.60),(.05,15.65),(.05,15.665),(-.06,15.665)],[EE])
lijst('kroonlijst - goot',[(-.30,15.84),(.37,15.84),(.385,15.88),(.385,15.97),(.42,16.01),(.47,16.05),(.50,16.10),(.52,16.13),(.52,16.21),(.485,16.21),(.485,16.17),(-.30,16.17)],[EE])
gordel('goot - zink','zink',[(-.30,16.171),(.484,16.171),(.484,16.19),(-.30,16.23)],[EE])
gordel('plint','hardsteen',[(-.06,-.9),(.075,-.9),(.075,.50),(.045,.545),(-.06,.545)],[(FK,.33,2.29),(FV,.86,1.84)])
def verkrop(F,u0,u1,prof,nm,kl=WIT,d=.055): F.S(nm,kl,omloop(prof,omtrekbalkon(F,u0,u1,d)))
# ================================================================ winkelpuien
def winkel(F,u0,u1,n,zk=3.36,z0=.76,rooster=()):
    a,b,c,k,t=u0*1000,u1*1000,z0*1000,zk*1000,4262; d=215; P=sbox(a,c,b,t); F('winkelpuien - kozijn',HOUT,pp(ring(P,72),d-40,d+80),box(a+60,b-60,d-62,d+80,k-46,k+46)); q=sbox(a+72,c+72,b-72,k-46); F('winkelpuien - glaslat',HOUT,pp(ring(q,26),d-10,d+40)); F('winkelpuien - winkelruit','glas',pp(q.buffer(-22,join_style=2),d+14,d+24)); w=(b-a-144)/n
    for i in range(n):
        q=sbox(a+72+i*w,k+46,a+72+(i+1)*w,t-72); F('winkelpuien - bovenlichten',HOUT,pp(ring(q,34),d-18,d+50)); F('winkelpuien - bovenlichten, glas','glas',pp(q.buffer(-30,join_style=2),d+10,d+18))
    F('winkelpuien - bovenlijst',HOUT,box(a,b,60,d,t-52,t)); F('winkeldorpels','hardsteen',profiel([(d+60,585),(-135,585),(-150,610),(-150,690),(-128,712),(d+60,770)],a-55,b+55)); F('winkeldorpels - onderbouw','hardsteen',box(a-5,b+5,-70,d+60,-900,590))
    for x in rooster: r=sbox(x*1000,110,x*1000+620,430); F('kelderroosters - nis','zwart',pp(r,-74,-71)); F('kelderroosters','ijzer',pp(ring(r,22),-88,-70),*[box(x*1000+k_,x*1000+k_+13,-84,-72,120,420) for k_ in range(52,600,44)],box(x*1000,x*1000+620,-86,-72,262,280))
    for x,e in((u0,1),(u1,-1)): dagkant(F,x,e,.77,4.27,176)
    return sbox(a,560,b,4300)
# ================================================================ consoles en balkons [F]
def draagsteen(F,u,z1=7.42,d=.98,b=.345):
    """grote gebeeldhouwde kraagsteen op een pilaster: paneel, blad en bol, cannelures, schelpvoluut"""
    x=u*1000; d*=1000; h=b*500; F('pilasters',WIT,box(x-h-14,x+h+14,-52,40,4990,5950),box(x-h-40,x+h+40,-92,40,4990,5085),profiel([(40,5905),(-60,5905),(-92,5945),(-92,5985),(40,6010)],x-h-32,x+h+32)); R1=sbox(x-h+38,5150,x+h-38,5850); F('pilasters - paneel',WIT,pp(ring(R1,26),-70,-50),pp(R1.buffer(-52,join_style=2),-64,-50))
    c=[(40,6005),(-70,6005),(-105,6100),(-120,6260),(-125,6640),(-150,6735),(-215,6800)]+[tuple(q) for q in bez((-215,6800),(-300,6880),(-420,6840),(-505,6905),n=8)[1:]]+[tuple(q) for q in bez((-505,6905),(-600,6960),(-640,7060),(-600,7130),n=8)[1:]]+[(-660,7150),(-660,7195),(-735,7205),(-735,7250),(-810,7262),(-810,7310),(-d+70,7325),(-d+70,z1*1000),(40,z1*1000)]
    F('kraagstenen',WIT,profiel([tuple(map(float,q)) for q in c],x-h,x+h)); k=-1.
    for e in(-1,1):                                                                                                    # schelp en ranken op de zijkanten
        X=x+e*(h+3); q=lambda P,r:F.m('kraagstenen - ranken',WIT,rond([(X,y,z) for y,z in P],r,6))
        q([(-300-250*(1-t/14)*math.cos(t*.62)*.9+20,7055+190*(1-t/14)*math.sin(t*.62)*.72) for t in np.linspace(0,12.4,46)],12)
        for r_ in(60,105,150,195): q([(-320+r_*1.45*math.cos(t),7070+r_*.72*math.sin(t)) for t in np.linspace(-.5,1.9,12)],10)
        for i in range(5): y0=-70-i*14; q(bez((y0-10,7090-i*18),(y0+10,6950-i*40),(y0-40,6830-i*52),(y0-22,6760-i*55),n=8),9)
        F('kraagstenen - dekplaat',WIT,box(X-6,X+6,-790,30,7345,z1*1000-10))
    F.m('kraagstenen - voluut',WIT,rond([(x-h-16,-560,7065),(x+h+16,-560,7065)],72,18)); F.m('kraagstenen - voluut',WIT,rond([(x-h-24,-560,7065),(x+h+24,-560,7065)],30,12))
    for i in(-1.5,-.5,.5,1.5): F('kraagstenen - cannelures',WIT,box(x+i*62-17,x+i*62+17,-140,-115,6330,6660))
    F.m('kraagstenen - cartouche',WIT,np.concatenate([rond([(x+46*math.cos(t),-640-12*math.sin(t),7035+92*math.sin(t)) for t in np.linspace(0,2*math.pi,25)],13,7)]+[bol(x,-640+k,z,r_,12) for z,r_,k in((7085,24,-4),(7035,30,-6),(6985,22,0),(6945,15,14))]+[rond([(x+e*(h-26),-560-74*math.sin(t),7065+74*math.cos(t)) for t in np.linspace(.2,2.9,14)],11,6) for e in(-1,1)]))
    F.m('kraagstenen - cannelures, knop',WIT,bol(x,-142,6705,30,12)); F.m('kraagstenen - bol en blad',WIT,bol(x,-172,6215,82,20))
    for k in range(-2,3): F.m('kraagstenen - bol en blad',WIT,rond([(x+k*26,-120,6165),(x+k*62,-165,6120),(x+k*74,-160,6065),(x+k*58,-122,6015-abs(k)*-14)],19-abs(k)*2,7))
    F.m('kraagstenen - bol en blad',WIT,rond([(x-h,-140,6735),(x+h,-140,6735)],20,10)); return sbox(x-h-10,4990,x+h+10,7160)
def draagkleinsteen(F,u,z1=11.46,d=.90,b=.255):
    """slankere kraagsteen onder het ijzeren balkon, met getande onderkant"""
    x=u*1000; h=b*500; d*=1000; z=z1*1000; c=[(40,10130),(-60,10130),(-88,10180),(-74,10250),(-118,10290),(-150,10370),(-138,10480),(-150,10600),(-205,10700),(-290,10755),(-352,10820),(-370,10910),(-372,10960)]
    y=-372.; zz=10960.
    for i in range(8): y-=(d-420)/8; c+=[(y+22,zz+14),(y,zz+20),(y,zz+38)]; zz+=(z-70-10960)/8
    c+=[(-d+30,z-70),(-d+30,z),(40,z)]; F('kraagstenen balkon',WIT,profiel([tuple(map(float,q)) for q in c],x-h,x+h))
    for e in(-1,1):
        X=x+e*(h+2); q=lambda P,r:F.m('kraagstenen balkon - ranken',WIT,rond([(X,a,b_) for a,b_ in P],r,6)); q([(-60,10700),(-60,z-60),(-d*.72,z-60),(-300,11010),(-60,10700)],9); q([(-190+80*(1-t/12)*math.cos(t),11050+80*(1-t/12)*math.sin(t)) for t in np.linspace(0,10,36)],9); q(bez((-110,10960),(-150,10860),(-90,10740),(-100,10600),n=9),9)
    F.m('kraagstenen balkon - ranken',WIT,rond([(x-h-12,-345,10880),(x+h+12,-345,10880)],38,14)); F.m('kraagstenen balkon - ranken',WIT,rond([(x-h-10,-118,10375),(x+h+10,-118,10375)],30,12))
    for k in(-1,0,1): F.m('kraagstenen balkon - ranken',WIT,rond([(x+k*24,-95,10265),(x+k*50,-112,10215),(x+k*44,-80,10135)],17,7))
    return sbox(x-h-6,10130,x+h+6,11310)
def omtrekbalkon(F,u0,u1,d): N=F.N; return [tuple((N@np.array([a*1000,b*1000,0,1]))[:2]/1000) for a,b in((u0,.0),(u0,-d),(u1,-d),(u1,.0))]
def steenbalkon(F,u0,u1,d,tussen):
    """balkon met stenen balusters, hoek- en middenpijlers, en de latere buisleuning"""
    p=omtrekbalkon(F,u0,u1,d); F('balkon eerste verdieping - plaat',WIT,box(u0*1000,u1*1000,-d*1000,10,7400,7660)); F.S('balkon eerste verdieping - lijsten',WIT,omloop([(-.05,7.40),(.0,7.40),(.02,7.45),(.08,7.50),(.12,7.54),(.12,7.62),(.0,7.68),(-.05,7.68)],p),omloop([(-.19,7.66),(.03,7.66),(.03,7.76),(.0,7.80),(-.19,7.80)],p),omloop([(-.20,8.13),(.01,8.13),(.03,8.17),(.055,8.19),(.055,8.26),(.02,8.30),(-.20,8.30)],p)); F.S('balkon eerste verdieping - loden rand','lood',omloop([(.0,7.622),(.125,7.622),(.125,7.64),(.0,7.695)],p))
    F('balkon eerste verdieping - vloer','hardsteen',box(u0*1000+170,u1*1000-170,-d*1000+170,0,7655,7700)); y=-(d-.08)
    def zuil(x,yy,b=.27): F('balkon eerste verdieping - pijlers',WIT,box((x-b/2)*1000,(x+b/2)*1000,(yy-.085)*1000,(yy+.085)*1000,7780,8150))
    zuil(u0+.135,y); zuil(u1-.135,y); xs=[u0+.135]+tussen+[u1-.135]
    for t in tussen: zuil(t,y,.24)
    for x in xs: F.m('balkon eerste verdieping - diamantkoppen',WIT,pyramide(x*1000-88,x*1000+88,7835,8100,-d*1000+5-10,42))
    def bogen(M_,L,vast=0.):                                                                                         # veld met boogjes en balusters; M_ = plaatsing, x langs het veld
        n=max(2,round((L-vast)/.232)); w=(L-vast)*1000/n; g=[]; P=sbox(0,7790,L*1000,8140)
        for i in range(n): xm=vast*1000+w*(i+.5); g.append(uu([sbox(xm-w*.40,7800,xm+w*.40,8010),shapely.Point(xm,8010).buffer(w*.40)])); BAL.append(M_*schuif(xm,0,7800))
        F.S('balkon eerste verdieping - boogjes',WIT,_tr(pp(P.difference(uu(g)),-55,55),M_))
        if vast: F.S.m('balkon eerste verdieping - diamantkoppen',WIT,zetm(pyramide(60,vast*1000-50,7835,8100,-55,40),nm4(M_)))
    for a,b in zip(xs,xs[1:]): bogen(F.M*schuif((a+.12)*1000,y*1000,0),b-a-.24)
    l=d-.17; ML=F.M*schuif((u0+.08)*1000,0,0)*App.Matrix(0,1,0,0, -1,0,0,0, 0,0,1,0, 0,0,0,1); MR_=F.M*schuif((u1-.08)*1000,-(d-.17)*1000,0)*App.Matrix(0,-1,0,0, 1,0,0,0, 0,0,1,0, 0,0,0,1)
    bogen(ML,l,l-.50); bogen(MR_*schuif(l*1000,0,0)*App.Matrix(-1,0,0,0, 0,-1,0,0, 0,0,1,0, 0,0,0,1),l,l-.50); leuning(F,u0,u1,d,8.64,8.30)
def leuning(F,u0,u1,d,z,zv):
    q=[(u0*1000+60,-10,z*1000),(u0*1000+60,-d*1000+90,z*1000),(u1*1000-60,-d*1000+90,z*1000),(u1*1000-60,-10,z*1000)]
    for a,b in zip(q,q[1:]): F('buisleuning balkons','deurgrijs',buis(a,b,20)); F('buisleuning balkons','deurgrijs',Part.makeSphere(20,V(*b)))
    for x in np.linspace(u0*1000+60,u1*1000-60,4): F('buisleuning balkons','deurgrijs',buis((x,-d*1000+90,zv*1000-30),(x,-d*1000+90,z*1000),14))
def ijzerbalkon(F,u0,u1,d):
    """houten/stenen plaat met gietijzeren hekwerk"""
    p=omtrekbalkon(F,u0,u1,d); F('balkon tweede verdieping - plaat',WIT,box(u0*1000,u1*1000,-d*1000,10,11440,11640)); F.S('balkon tweede verdieping - lijsten',WIT,omloop([(-.05,11.44),(.0,11.44),(.02,11.49),(.06,11.52),(.09,11.55),(.09,11.63),(-.05,11.66)],p)); F.S('balkon tweede verdieping - rand','staaldonker',omloop([(-.05,11.63),(.115,11.63),(.115,11.665),(-.05,11.685)],p)); F('balkon tweede verdieping - vloer','dakleer',box(u0*1000+20,u1*1000-20,-d*1000+20,0,11640,11675))
    y=-(d-.05)*1000; a,b=u0*1000+45,u1*1000-45; z0,z1=11720.,12430.; I='zwart'
    for z,h in((z0,14),(z1,20),(z1-70,9),(z0+62,9)):
        for q,r in(((a,y,z),(b,y,z)),((a,y,z),(a,0,z)),((b,y,z),(b,0,z))): F.m('balkon tweede verdieping - hek',I,veeg(np.array([q,r],float),PLAT(h,h if h<18 else 44)))
    for x in(a,b): F.m('balkon tweede verdieping - hek',I,rond([(x,y,11660),(x,y,z1)],15,8)); F.m('balkon tweede verdieping - hek',I,bol(x,y,z1+28,24))
    n=round((b-a)/330); w=(b-a)/n
    for i in range(n): HEK.append((F.plek(a+w*(i+.5),y,11720),(w/330,1,1)))
    m=max(1,round(-y/330)); w=-y/m
    for i in range(m): 
        for x,s in((a,1),(b,-1)): HEK.append((F.M*schuif(x,y+w*(i+.5),11720)*App.Matrix(0,-s,0,0, s,0,0,0, 0,0,1,0, 0,0,0,1),(w/330,1,1)))
    leuning(F,u0,u1,d,12.64,12.43)
# ================================================================ 2. Lievevrouwestraat [F]
LR,LZ=R.L/1000,Z.L/1000; TOP=16150.
o=[winkel(R,1.1,4.05,5,rooster=(1.6,2.7))]; q,w=vensters(R,[(1.05,2.13),(2.73,3.79)],[(1.05,2.13),(2.73,3.79)],True,True); a=grote_boog(R,2.36,5.1,1.50,5.0,(17,40,62)); o+=q+[a[0]]; w+=[a[1]]+[draagsteen(R,u) for u in(.215,4.405)]+[draagkleinsteen(R,u) for u in(.62,2.43,4.03)]
steenbalkon(R,.05,4.57,1.0,[2.31]); ijzerbalkon(R,.42,4.22,.98); gevel(R,sbox(0,-900,R.L,TOP),G2,o,w)
z_=lambda u:u-RU
o=[winkel(Z,z_(5.52),z_(8.50),5,rooster=(z_(6.05),z_(6.95)))]; q,w=vensters(Z,[(z_(5.60),z_(6.70)),(z_(7.41),z_(8.51))],[(z_(5.60),z_(6.70)),(z_(7.41),z_(8.51))]); a=grote_boog(Z,z_(7.0),5.1,1.52,5.0,(17,40,62),straal=(60,)); o+=q+[a[0]]; w+=[a[1]]; gevel(Z,sbox(0,-900,Z.L,TOP),G2,o,w)
for u in(.35,1.15,1.95,2.72,3.50,4.27): rozet(R,u)
for u in(5.20,6.05,6.93,7.80,8.68): rozet(Z,z_(u))
klossen(R,0,LR); klossen(Z,.15,LZ)
# ================================================================ 3. Steenbergsestraat [F]
LO=O.L/1000; V1=[(.71,1.91),(3.47,4.68),(5.88,7.04),(8.55,9.70)]
o=[winkel(O,.62,4.74,5,rooster=(1.15,3.75)),winkel(O,5.79,9.87,5,rooster=(6.35,8.95))]; q1,w1=vensters(O,V1[:1]+V1[3:],V1[:1]+V1[3:]); q2,w2=vensters(O,V1[1:3],V1[1:3],True,True)
w=w1+w2; o+=q1+q2
for xm in(2.62,7.78): a=grote_boog(O,xm,4.66,2.0,5.0,(20,35,53,70),half=2.5,straal=(62,)); o.append(a[0]); w.append(a[1])
w+=[draagsteen(O,5.20)]+[draagkleinsteen(O,u) for u in(3.0,5.30,7.62)]; steenbalkon(O,2.62,8.05,1.0,[5.33]); ijzerbalkon(O,2.75,7.98,.98); gevel(O,sbox(0,-900,O.L,TOP),G3,o,w)
for xm in(2.98,7.72): O('kraagstenen - klein, boven de bogen',WIT,profiel([(40.,7100.),(-150.,7110.),(-230.,7180.),(-360.,7230.),(-520.,7330.),(-520.,7410.),(40.,7410.)],xm*1000-95,xm*1000+95))
for i in range(14): rozet(O,.67+i*.7085)
klossen(O,.15,LO)
# ---- straatnaambord, lantaarn, regenpijp
O('straatnaambord','bordblauw',box(4960,5560,-22,-9,3930,4180)); O('straatnaambord - letters','kozijnwit',pp(letters('STEENBERGSE',5260,4110,68,'DejaVu Sans'),-24,-21),pp(letters('STRAAT',5260,4000,68,'DejaVu Sans'),-24,-21))
def pijp(F,x,z0,z1,y=-125.,r=48,nm='regenpijp'):
    F(nm,'zink',Part.makeCylinder(r,z1-z0,V(x,y,z0)),Part.makeCone(r,r+45,130,V(x,y,z1-10)),Part.makeCylinder(r+48,60,V(x,y,z1+118))); F(nm+' - beugels','zinkdonker',*[Part.makeCylinder(r+8,34,V(x,y,z)) for z in np.arange(z0+700,z1,1900)],*[box(x-12,x+12,y,10,z+4,z+30) for z in np.arange(z0+700,z1,1900)])
pijp(O,O.L-95,60,14780); O.m('regenpijp - bocht de muur in',WIT,rond([(O.L-95,-125,14740),(O.L-97,-125,14830),(O.L-112,-112,14905),(O.L-140,-70,14950),(O.L-165,-10,14965),(O.L-175,40,14968)],52,16)); O('spuier','zink',buis((5700,-60,15560),(6000,-330,15900),34))
def lantaarn(F,x,z,uit):
    """smeedijzeren gevellantaarn"""
    y=-uit; I='ijzer'; F.m('lantaarn - arm',I,np.concatenate([rond([(x,0,z),(x,y,z+40)],17,8),rond([(x,-10,z-330),(x,-uit*.45,z-140),(x,-uit*.72,z+20)],13,8)])); F('lantaarn - arm',I,box(x-45,x+45,-14,6,z-420,z+110))
    for a,b,h_,k in((-90,-30,-60,1),(-uit*.35,20,180,1),(-uit*.55,-10,-40,-1)): F.m('lantaarn - arm',I,veeg(np.array([(x,a+q[0],z+b+q[1]) for q in krul(0,0,h_,420,45,k)]),PLAT(14,10),vn=(1,0,0)))
    F.m('lantaarn - voet',I,rev((x,y,z),[(22,0),(30,60),(18,110),(40,150),(70,185),(120,205),(125,225),(0,230)],16)); h0,h1,b0,b1=z+230,z+700,118,205
    def krans(b,hh): return [V(x-b,y-b,hh),V(x+b,y-b,hh),V(x+b,y+b,hh),V(x-b,y+b,hh)]
    lo,hi=krans(b0,h0),krans(b1,h1); F('lantaarn - glas','matglas',Part.makeLoft([Part.makePolygon(krans(b0-14,h0)+krans(b0-14,h0)[:1]),Part.makePolygon(krans(b1-14,h1)+krans(b1-14,h1)[:1])],True,True))
    for i in range(4): F.m('lantaarn - kast',I,np.concatenate([rond([tuple(lo[i]),tuple(hi[i])],11,6),rond([tuple(lo[i]),tuple(lo[(i+1)%4])],11,6),rond([tuple(hi[i]),tuple(hi[(i+1)%4])],16,6)]))
    F('lantaarn - kap',I,Part.makeLoft([Part.makePolygon(krans(235,h1+12)+krans(235,h1+12)[:1]),Part.makePolygon(krans(80,h1+150)+krans(80,h1+150)[:1])],True,True)); F.m('lantaarn - kap',I,rev((x,y,h1),[(85,150),(62,170),(58,250),(95,262),(70,300),(24,330),(18,360),(34,385),(20,415),(0,440)],16))
lantaarn(O,210,3300,950); lantaarn(R,70,3300,900)
# ================================================================ 1. hoek met winkeldeur [F]
o=[B(.35,-.9,2.27,4.30)]; a=grote_boog(K,1.31,6.0,.72,5.0,(40,),kroon=.10,ringd=.235,half=6.5,lijst=6.0); o.append(a[0]); w=[a[1]]
w+=[draagsteen(K,u,d=1.12) for u in(.172,2.448)]; K('muur achter de erker','voeg',box(0,K.L,40,380,7100,TOP)); gevel(K,sbox(0,-900,K.L,7160),G1,o,w)
for u in(.62,1.08,1.54,2.0): K.m('fries boven de deur - rozetten',WIT,rev((0,0,0),[(0,0),(34,0),(34,14),(24,20),(14,16),(0,26)],16)@np.array([[1,0,0],[0,0,1],[0,-1,0]],float)+np.array([u*1000,-35,4555]))
for e in(-1,1): K('klossen naast de deuropening',WIT,pp(Polygon([(1310+e*a,z) for a,z in[(1085,4285),(1085,3960),(930,3960),(925,4010),(890,4035),(870,4080),(800,4120),(780,4175),(700,4215),(690,4285)]]).buffer(0),-58,70))
for F,l in((R,np.linspace(1.35,3.80,6)),(Z,np.linspace(z_(5.75),z_(8.25),6))):
    for u in l: F.m('fries boven de winkels - rozetten',WIT,rev((0,0,0),[(0,0),(30,0),(30,14),(20,20),(12,16),(0,24)],14)@np.array([[1,0,0],[0,0,1],[0,-1,0]],float)+np.array([u*1000,-35,4555]))
K('portiek - stoep','hardsteen',box(230,2390,-330,1100,-900,150),box(350,2270,-20,1100,150,330)); K('portiek - vloer','hardsteen',box(350,2270,60,1150,330,345)); K('portiek - plafond',WIT,box(350,2270,0,1150,3960,4010)); K('portiek - luifelkast',WIT,box(355,2265,-70,120,3660,3960),profiel([(-70.,3960.),(-150.,3930.),(-150.,3690.),(-70.,3660.)],380,2240)); K('portiek - dagkanten',WIT,box(350,400,-14,140,330,3700),box(2220,2270,-14,140,330,3700))
dagkant(K,.35,1,.05,.32,150); dx0,dx1,dy=820,1800,900
Q=Vlak(S1,PT[1],PT[2]); bn=uu([sbox(0,a*1000,Q.L,b*1000) for a,b in RIJ_G+RIJ_B+RIJ_1+RIJ_2]); Q('banden - sprong in de gevel',WIT,pp(bn,-22,4)); Q.steen(sbox(0,560,Q.L,15100).union(sbox(0,15290,Q.L,15600)).difference(uu([bn]+[sbox(-9,a,99,b) for a,b in((4270,4990),(7160,7700),(8050,8230),(11310,11700))])),G2)
def schuin(F,a,b,z0,z1,nm,rnd=62,zs=()):
    """pui tussen twee punten (x,y) in het grondvlak"""
    M=vlak((a[0]/1000,a[1]/1000),(b[0]/1000,b[1]/1000))[0]; L=math.dist(a,b); P=sbox(0,z0,L,z1); g=[z0+rnd]+[q for z in zs for q in(z-35,z+35)]+[z1-rnd]; O_=[sbox(rnd,c,L-rnd,d) for c,d in zip(g[::2],g[1::2])]; F(nm,HOUT,_tr(pp(P.difference(uu(O_)),-35,35),M)); F(nm+' - glas','glas',_tr(pp(uu(O_).buffer(5),-4,4),M))
schuin(K,(400,130),(dx0,dy),760,3960,'portiek - etalage links',60,(3360,)); schuin(K,(dx1,dy),(2220,130),760,3960,'portiek - etalage rechts',60,(3360,)); 
for a,b in(((400,130),(dx0,dy)),((dx1,dy),(2220,130))): M=vlak((a[0]/1000,a[1]/1000),(b[0]/1000,b[1]/1000))[0]; K('portiek - borstwering',HOUT,_tr(box(0,math.dist(a,b),-45,60,330,775),M))
schuin(K,(dx0,dy),(dx1,dy),330,3960,'winkeldeur - kozijn',55,(2720,)); q=sbox(dx0+60,350,dx1-60,2680); K('winkeldeur',HOUT,pp(q.difference(sbox(dx0+185,1010,dx1-185,2540)),dy-20,dy+35)); K('winkeldeur - paneel',HOUT,pp(ring(sbox(dx0+185,450,dx1-185,900),26),dy-34,dy-18)); K('winkeldeur - brievenbus','messing',box(1180,1440,dy-30,dy-18,905,960)); K.m('winkeldeur - knop','messing',np.concatenate([rond([(dx1-130,dy-60,1290),(dx1-130,dy-60,1520)],12,8),bol(dx1-130,dy-40,1290,16),bol(dx1-130,dy-40,1520,16)]))
KR0=[(-.045,4.255),(.05,4.255),(.06,4.33),(.09,4.36),(.09,4.40),(.035,4.43),(.035,4.68),(.06,4.71),(.075,4.76),(.12,4.81),(.12,4.88),(.04,5.005),(-.045,5.005)]
for F,l in((R,((.0,1.02),(4.13,4.60))),(Z,((.02,.82),(3.96,LZ-.02))),(K,((.02,.40),(2.22,2.60))),(O,((.02,.54),(4.82,5.71),(9.95,LO-.02)))):
    for a,b in l: verkrop(F,a,b,KR0,'kroonlijst boven de winkels - pijlers')
# ================================================================ 1. erker [F]
UE=1.05; ep=lambda u,d:tuple(punt_(A_,B_,u,d)); EP=[ep(-.02,-.05),ep(-.02,UE),ep(2.68,UE),ep(2.68,-.05)]; EF=Vlak(E1,EP[1],EP[2]); EL=Vlak(E1,EP[0],EP[1]); ER=Vlak(E1,EP[2],EP[3]); LE=EF.L; LZ_=EL.L
eo=lambda nm,kl,prof:E1(nm,kl,omloop(prof,EP))
E1('kern','nacht',prisma([mm(punt_(A_,B_,u,d)) for u,d in((.20,-.3),(2.46,-.3),(2.46,UE-.25),(.20,UE-.25))],7600,16100))
E1('vloer en onderkant',WIT,prisma([mm(p) for p in EP],7400,7640))
eo('lijst onder',WIT,[(-.10,7.40),(.0,7.40),(.02,7.45),(.05,7.48),(.13,7.52),(.17,7.55),(.17,7.63),(-.10,7.69)]); eo('zinken afdekking','zinkdonker',[(-.05,7.632),(.178,7.632),(.178,7.645),(-.05,7.72)])
eo('dorpellijsten',WIT,[(-.12,8.13),(.02,8.13),(.035,8.17),(.075,8.20),(.075,8.255),(.0,8.29),(-.12,8.29)]); eo('dorpellijsten',WIT,[(-.12,12.03),(.02,12.03),(.035,12.07),(.075,12.10),(.075,12.155),(.0,12.19),(-.12,12.19)])
eo('architraven',WIT,[(-.12,10.87),(.0,10.87),(.0,10.92),(.03,10.95),(.03,10.985),(-.12,10.99)]); eo('fries eerste verdieping',WIT,[(-.12,10.98),(-.03,10.98),(-.03,11.27),(-.12,11.27)])
eo('tussenlijst',WIT,[(-.12,11.24),(.10,11.24),(.12,11.28),(.17,11.33),(.21,11.40),(.25,11.44),(.27,11.52),(-.12,11.56)]); eo('zinken afdekking','zinkdonker',[(-.10,11.525),(.278,11.525),(.278,11.54),(-.05,11.66)])
eo('architraven',WIT,[(-.12,14.42),(.0,14.42),(.0,14.45),(.035,14.48),(.035,14.525),(-.12,14.535)]); eo('borstwering boven de ramen',WIT,[(-.12,14.50),(-.03,14.50),(-.03,15.10),(-.12,15.10)]); eo('lijst onder het fries',WIT,[(-.12,15.06),(.0,15.06),(.01,15.11),(.045,15.14),(.045,15.18),(-.12,15.20)]); eo('fries',WIT,[(-.12,15.17),(-.03,15.17),(-.03,15.91),(-.12,15.91)])
eo('kroonlijst',WIT,[(-.30,15.87),(.20,15.87),(.21,15.90),(.23,15.92),(.23,15.99),(.25,16.01),(.29,16.05),(.32,16.10),(.32,16.17),(.29,16.17),(.29,16.14),(-.30,16.14)]); E1('zinken dak','zink',prisma([mm(ep(u,d)) for u,d in((-.32,.4),(-.32,UE+.28),(2.98,UE+.28),(2.98,.4),(2.66,-.3),(0,-.3))],16142,16175)); eo('zinken afdekking','zinkdonker',[(.26,16.172),(.328,16.172),(.328,16.186),(.26,16.186)])
def stijl(F,x0,x1):
    """hoekstijl met basement, ingelegde panelen en gegroefd kapiteel, over twee verdiepingen"""
    F('stijlen',WIT,box(x0,x1,0,120,7690,15890)); m=(x0+x1)/2; h=(x1-x0)/2
    for z0,z1,zc in((8290,10870,11240),(12190,14420,0)):
        zt=z0+(z1-z0)*.30; F('stijlen - basement',WIT,box(x0-14,x1+14,-26,60,z0,z0+75),profiel([(60.,z0+75.),(-26.,z0+75.),(-12.,z0+110.),(60.,z0+110.)],x0-8,x1+8),box(x0-12,x1+12,-22,60,zt,zt+95),profiel([(60.,zt-22.),(-6.,zt-22.),(-22.,zt),(60.,zt)],x0-6,x1+6)); 
        for a,b in((z0+170,zt-60),(zt+150,zt+470),(zt+540,z1-250),(z1-190,z1-60)):
            if b-a>60: F('stijlen - panelen',WIT,pp(ring(sbox(x0+44,a,x1-44,b),14),-12,4))
        F.m('stijlen - diamantkoppen',WIT,pyramide(m-h*.45,m+h*.45,z0+130,z0+240,-2,24))
    for z0,z1 in((7725,8130),(11665,12030)): F('stijlen - voetstukken',WIT,box(x0-14,x1+14,-26,60,z0-25,z1)); F.m('stijlen - diamantkoppen',WIT,pyramide(x0+30,x1-30,z0+45,z0+260,-26,46))
    for z0,z1,d in((10990,11245,95),(15520,15870,190)):                                                                # gegroefde kapitelen
        F('stijlen - kapitelen',WIT,profiel([(60.,z0+0.),(-20.,z0+0.),(-20.,z0+50.),(-34.,z0+60.),(-34.,z1-90.),(-d*.75,z1-55.),(-float(d),z1-50.),(-float(d),z1+0.),(60.,z1+0.)],x0-6,x1+6)); F('stijlen - kapitelen',WIT,*[Part.makeCylinder(12,z1-z0-170,V(x,-34,z0+75)) for x in np.linspace(x0+26,x1-26,6)])
def licht(F,q,sp=34,rnd=0,d=42):
    """glasopening met schuine lat"""
    F('ramen - latten',WIT,pp(q.buffer(4,join_style=2).difference(q.buffer(-sp*.6,join_style=2)),d-22,d+30)); F('ramen - glas','glas',pp(q.buffer(-sp*.55,join_style=2),d+12,d+20))
def erkerpui(F,z0,z1,xs,zk,soort):
    """paneel in de borstwering plus ramen; xs = grenzen van de lichten; soort 1 = boogjes, 2 = groot halfrond licht"""
    a,b=xs[0][0]-50,xs[-1][1]+50; P=sbox(a,z0-90,b,z1); G=[]; top=[]
    for i,(c,e) in enumerate(xs):
        mid=len(xs)==3 and i==1; G.append(sbox(c,z0,e,zk-40)); w=e-c
        if soort==1:
            for c1,e1 in(((c,(c+e)/2-30),((c+e)/2+30,e)) if mid else ((c,e),)): r=(e1-c1)/2; top.append(sbox(c1,zk+60,e1,z1-45-r).union(shapely.Point((c1+e1)/2,z1-45-r).buffer(r)))
        elif mid: r=w/2-25; m=(c+e)/2; top.append(boogvak(m,zk+70,r,zk+70)); H=sbox(c,zk+70,e,z1-40).difference(shapely.Point(m,zk+70).buffer(r+75)); top+=[H.intersection(sbox(c,0,m-28,1e5)),H.intersection(sbox(m+28,0,e,1e5))]
        else: top.append(sbox(c,zk+60,e,z1-40))
    F('puien',WIT,pp(P.difference(uu(G+top)),20,75)); F('puien - tussendorpel',WIT,box(a,b,-8,40,zk-28,zk+30)); [licht(F,q) for q in top if q.area>500]
    for i,(q,(c,e)) in enumerate(zip(G,xs)):
        if len(xs)==3 and i==1:                                                                                       # draaikiepramen in het midden
            m=(c+e)/2; F('ramen - kozijn draaiende ramen','kozijnwit',pp(ring(q,46),-6,60),box(m-32,m+32,-10,60,z0+40,zk-80)); [(F('ramen - vleugels','kozijnwit',pp(ring(sbox(*s),46),6,58)),F('ramen - glas','glas',pp(sbox(*s).buffer(-42,join_style=2),28,36))) for s in((c+46,z0+46,m-32,zk-86),(m+32,z0+46,e-46,zk-86))]
        else: licht(F,q)
    for q in[xs[0][0]-25]+[(x[1]+y[0])/2 for x,y in zip(xs,xs[1:])]+[xs[-1][1]+25]: F('puien - stijltjes',WIT,box(q-20,q+20,2,40,z0-20,z1-30))
    if soort==1 and len(xs)==3: m=(xs[1][0]+xs[1][1])/2; F('puien - middenpilaster',WIT,box(m-26,m+26,-14,40,zk+60,z1),box(m-34,m+34,-26,40,z1-120,z1-20),box(m-34,m+34,-22,40,zk+30,zk+95))
    if soort==2 and len(xs)==3: m=(xs[1][0]+xs[1][1])/2; F('puien - sluitsteen',WIT,box(m-30,m+30,-8,40,z1-230,z1-30)); r=(xs[1][1]-xs[1][0])/2+12; F.m('puien - booglijst',WIT,veeg(np.array([(m+r*math.cos(t),4,zk+70+r*math.sin(t)) for t in np.linspace(0,math.pi,40)]),PLAT(62,30),vn=(0,-1,0)))
def borst(F,x0,x1,z0,z1,n):
    F('borstweringen',WIT,box(x0,x1,30,80,z0,z1)); w=(x1-x0)/n; F('borstweringen - panelen',WIT,*[pp(ring(sbox(x0+i*w+8,z0+30,x0+(i+1)*w-8,z1-26),26),16,34) for i in range(n)])
XM=[(330,790),(890,1810),(1910,2370)]
for z0,z1,zb0,zb1 in((8310,10870,7690,8135),(12210,14420,11640,12035)): so=1 if z0<9000 else 2; zk=10030 if so==1 else 13680; erkerpui(EF,z0,z1,XM,zk,so); borst(EF,270,LE-270,zb0,zb1,4)
stijl(EF,0,275); stijl(EF,LE-275,LE)
for F in(EL,ER):
    a,b=(60,LZ_-150) if F is EL else (150,LZ_-60); q=[(a+170,b-170)]
    for z0,z1,zb0,zb1 in((8310,10870,7690,8135),(12210,14420,11640,12035)): so=1 if z0<9000 else 2; erkerpui(F,z0,z1,q,10030 if so==1 else 13680,so); borst(F,a,b,zb0,zb1,1)
    stijl(F,0,190) if F is ER else stijl(F,LZ_-190,LZ_); stijl(F,LZ_-210,LZ_) if F is ER else stijl(F,0,210)
EF('naam MARIA-HOEK','zwart',pp(tl(naam_(),20,0),20,34))
for F,a,b,n in((EF,330,LE-330,7),(EL,260,LZ_-260,2),(ER,260,LZ_-260,2)):
    for i in range(n): x=a+(b-a)*(i+.5)/n; F('klossen onder de kroonlijst',WIT,profiel([(40.,15640.),(-20.,15640.),(-60.,15680.),(-160.,15730.),(-175.,15870.),(40.,15870.)],x-48,x+48))
for F,l in((EF,(840,1350,1860)),(EL,(LZ_/2,)),(ER,(LZ_/2,))): F('klossen onder de tussenlijst',WIT,*[profiel([(40.,11040.),(-6.,11040.),(-20.,11110.),(-85.,11180.),(-85.,11245.),(40.,11245.)],x-34,x+34) for x in l]); 
# ================================================================ 4. inspringende hoek met huisdeur [F]
o=[winkel(N,.42,1.84,2,3.42)]; q,w=vensters(N,[(.56,1.85)],[(.56,1.85)]); a=grote_boog(N,1.12,6.0,.72,5.0,(38,),half=5.5,lijst=6.0); o+=q+[a[0]]; w.append(a[1]); gevel(N,sbox(0,-900,N.L,TOP),G4,o,w)
q,w=vensters(W,[(1.02,1.88)],[(1.02,1.88)]); P_=boogvak(1350,6250,480,-900); RNG=boogvak(1350,6250,480+240+85,6000); a=grote_boog(W,1.35,6.25,.48,6.0,(38,),half=7.5,nm='portiek - bovenlicht',kroon=.10); gevel(W,sbox(0,-900,W.L,TOP),G4,q+[P_],w+[RNG])
for u in(.45,1.15,1.72): rozet(N,u)
for u in(.55,1.05,1.85,2.3): rozet(W,u)
for F,xm,h_ in((K,1.31,1.055),(N,1.12,1.08),(W,1.35,.82)):                                                                     # kleine neuten onder de boogeinden
    for e in(-1,1): x=(xm+e*(h_-.055))*1000; F('bogen - neuten',WIT,profiel([(40.,5985.),(-62.,5985.),(-62.,5955.),(-30.,5905.),(-24.,5850.),(40.,5850.)],x-62,x+62))
klossen(N,.2,N.L/1000); klossen(W,0,W.L/1000-.2)
W('portiek - zijwanden','voeg',box(790,868,380,1500,-900,6200),box(1832,1910,380,1500,-900,6200)); W('portiek - plafond',WIT,box(868,1832,380,1500,6010,6060)); W.S('portiek - achterwand',WIT,_tr(box(868,1832,1440,1500,3300,6010),W.M))
for x,e in((868,1),(1832,-1)):
    M=W.M*schuif(x,1440,0)*App.Matrix(0,-e*1.,0,0, e*1.,0,0,0, 0,0,1,0, 0,0,0,1)
    P2=sbox(-1432 if e>0 else 0,-200,0 if e>0 else 1432,6000); bekleed(assen(M),P2.difference(uu([sbox(-2e3,z0*1000,2e3,z1*1000) for z0,z1 in RIJ_G+RIJ_B[:2]])),RB('bak'),G4); W.S('portiek - banden',WIT,*[_tr(pp(P2.intersection(sbox(-2e3,z0*1000,2e3,z1*1000)),-20,10),M) for z0,z1 in RIJ_G+RIJ_B[:2]])
for i in range(6): W('stoep huisdeur','hardsteen',box(868,1832,-60+i*230,1500,-900,-320+i*172))
zd=560; W('huisdeur - kozijn',HOUT,pp(ring(sbox(880,zd-60,1820,3300),70),1330,1440),box(930,1770,1320,1440,2700,2790)); W('huisdeur - bovenlicht','glas',box(940,1760,1380,1390,2780,3240)); W('huisdeur',HOUT,box(945,1755,1385,1440,zd,2710))
for z0,z1 in((640,1050),(1160,1750),(1860,2620)):
    for c in(1000,1375): W('huisdeur - panelen',HOUT,pp(ring(sbox(c,z0,c+325,z1),26),1368,1388)); W.m('huisdeur - kussens',HOUT,pyramide(c+45,c+280,z0+45,z1-45,1385,22))
W.m('huisdeur - knop','messing',bol(1712,1345,1460,34)); W.m('huisdeur - leuning','ijzer',rond([(905,-40,640),(905,1180,1560)],17,8))
# ================================================================ 6. zijgevel met muurreclame [F: rechtgetrokken foto uit 2023]
GV=Vlak(M1,DE,GW); LG=GV.L; GP=Polygon([(0,-900),(LG,-900),(LG,16230),(5600,16280),(2200,19130),(0,16270)]); GV('muur (voegkleur)','voeg',pp(GP,0,330))
g_=lambda l:Polygon([((x/204.-.3)*1000,(19.5-y/204.)*1000) for x,y in l]).buffer(0)                                      # beeldpunten van de rechtgetrokken foto -> mm
def schrift(t,x,y,h,hoek=0.,br=None,fam='URW Gothic',dik=0.,gew='bold'):
    """tekst met de voet van de eerste letter op beeldpunt x,y; h = kapitaalhoogte (mm), br = lengte (mm)"""
    P=glyf(t,fam,gew); H=glyf('H',fam,gew).bounds; k=h/(H[3]-H[1]); a=P.bounds; P=shapely.affinity.scale(tl(P,-a[0],0),(br/(a[2]-a[0])) if br else k,k,origin=(0,0)).buffer(dik); return tl(shapely.affinity.rotate(P,hoek,origin=(0,0)),(x/204.-.3)*1000,(19.5-y/204.)*1000).simplify(.8)
s_=np.array([(268,1322),(246,1310),(216,1308),(180,1325),(154,1362),(152,1402),(174,1438),(216,1456),(262,1462),(296,1474),(311,1494),(300,1510),(276,1512),(256,1500)],float); t=np.linspace(0,len(s_)-1,90); from scipy.interpolate import CubicSpline
S_L=shapely.LineString(CubicSpline(np.arange(len(s_)),s_)(t)); SS=[np.array(x.coords) for x in(S_L,)][0]; LS_=uu([shapely.Point(p).buffer(33) for p in SS]); LS_=g_(LS_.exterior.coords)
BLW=uu([LS_,g_([(105,640),(160,628),(465,1345),(410,1362)]),g_([(80,828),(270,1272),(307,1357),(262,1330),(80,925)]),schrift('IMON',392,1506,520,20.5,1960,dik=14),schrift('de',792,1342,470,20.5,650,dik=16),schrift('W',918,1310,1130,20.5,1080,dik=6),schrift('IT',1070,1253,560,20.5,560,dik=16),schrift('GEEFT',434,1586,330,21.5,1500,dik=13),schrift('HONDERD',668,1584,335,21.,2400,dik=13),schrift('PROCENT',851,1598,340,19.6,2330,dik=13)])
# de W staat schuin naar links: breed boven, voeten dicht bijeen
W0=schrift('W',918,1310,1130,20.5,1080,dik=6); W1=g_([(800,1112),(862,1086),(948,1222),(938,1160),(950,1155),(985,1210),(962,1040),(1004,1022),(1006,1281),(938,1190),(957,1300),(945,1296)]); BLW=BLW.difference(W0).union(W1).union(uu([schrift('de',792,1342,470,20.5,650,dik=16),schrift('IT',1070,1253,560,20.5,560,dik=16)]))
ROO=uu([schrift('G',276,690,630,20.,440,dik=10),schrift('OUDBRON',384,645,420,19.5,2540,dik=14),schrift('H',337,828,610,21.,470,dik=12),schrift('UISVROUW',436,788,430,21.,2960,dik=14)]); KLN=schrift('VOOR',665,598,200,20.,960,gew='normal'); BLW=BLW.union(KLN)
GRO=uu([schrift('Alles',375,461,670,0,1690,'Nimbus Sans Narrow',12),schrift('wat U bij',240,650,680,0,3310,'Nimbus Sans Narrow',12),schrift('koopt',490,1140,670,0,1960,'Nimbus Sans Narrow',14)])
LIC=g_([(85,690),(215,600),(870,372),(1010,455),(1062,575),(1186,845),(1062,905),(1180,1190),(240,1568),(85,1180)]); BOV=sbox(-1e5,11400,1e5,1e5).intersection(GP); LIC=LIC.intersection(BOV); BLW,GRO,ROO=[q.intersection(BOV).buffer(0) for q in(BLW,GRO,ROO)]; GRO=GRO.difference(BLW); ROO=ROO.difference(uu([BLW,GRO])); LIC=LIC.difference(uu([BLW,GRO,ROO])); GRD=BOV.difference(uu([BLW,GRO,ROO,LIC]))
MR=lambda n:[(-1200+i*60.,-1200+(i+1)*60.,n+('k','','k','2')[i%4]) for i in range(360)]
for P,n,nm in((GRD,'mgrond','grijsgroene grond'),(LIC,'mlicht','lichte baan'),(BLW,'mblauw','donkerblauwe letters'),(ROO,'mrood','rode letters'),(GRO,'mletter','groene letters')): GV.steen(P,G6,0.,MR(n)); GV('muurreclame - verf op de voegen, '+nm,'verf'+n,pp(P.buffer(-1).buffer(.6),-3,4))
GV.steen(GP.difference(BOV),G6); kp=lambda a,b,d0,d1:Polygon([(a[0],a[1]-d0),(b[0],b[1]-d0),(b[0],b[1]+d1),(a[0],a[1]+d1)])
pijp(GV,60,8800,15950,-60,42,'regenpijp')
GV('deklijst van de topgevel',WIT,pp(uu([kp((-60,16180),(2200,19160),190,40),kp((2200,19160),(5560,16330),170,40),sbox(5520,16200,LG+30,16370)]),-60,360)); GV('deklijst - loodstrook','lood',pp(uu([kp((-60,16225),(2200,19205),6,14),kp((2200,19205),(5560,16375),6,14)]),-75,380))
# ================================================================ 5. dak [L, F]
zp=lambda p,x,y:p[0]*x+p[1]*y+p[2]
e4=np.array([-4.94,.96]); az=np.subtract(D_,e4)/math.dist(D_,e4); bz=np.array([-az[1],az[0]]); dn=lambda d,n:tuple(map(float,e4-az*n+bz*d))   # achterkant: d = het gebouw in, n = langs de achtermuur naar het noorden
NW=4.0
def helling(a,b,s,z0):
    """dakvlak dat bij de lijn a-b op hoogte z0 begint en naar binnen stijgt"""
    t=np.subtract(b,a)/math.dist(a,b); n=np.array([-t[1],t[0]])*s; return (n[0],n[1],z0-n[0]*a[0]-n[1]*a[1])
ZE,ZP=16.18,19.06; WB=[(-4.94,.96),(-4.94,.96)]; H1=[helling(D_,A_,1.25,ZE),helling(B_,C_,1.25,ZE),helling(C_,N_,1.25,ZE),helling((-4.94,.96),D_,1.17,15.62),(0.,0.,ZP)]
gm=punt_(D_,A_,2.31); nS=np.subtract(A_,D_)/math.dist(A_,D_); H2=[helling((-4.94,.96),D_,1.17,15.62),(-1.17*nS[0],-1.17*nS[1],18.32+1.17*(nS[0]*gm[0]+nS[1]*gm[1]))]                 # kap achter de topgevel
H3=[helling(N_,DE,1.32,ZE),helling(GW,dn(0,NW),.80,15.90),(0.,0.,ZP+.02)]
RDB=Polygon([D_,A_,B_,C_,N_,(-1.55,6.02),dn(3.7,NW),dn(3.7,0),(-4.94,.96)]); TOR=Polygon([punt_(A_,B_,u,d) for u,d in((.14,1.6),(2.48,1.6),(2.48,-1.45),(.14,-1.45))]); HOF=Polygon([dn(-.6,0),dn(3.7,0),dn(3.7,NW),dn(-.6,NW)])                 # inham met liftschacht [W, L]
V1_=RDB; V2_=RDB.intersection(Polygon([D_,punt_(D_,A_,RU),punt_(D_,A_,RU,-4.),punt_(D_,A_,-.4,-4.)])); V3_=Polygon([N_,DE,GW,dn(0,NW),dn(.1,3.),(1.95,3.45),C_])
def delen(P,vl,anderen):
    r=[]
    for p in vl:
        g=P
        for q in vl:
            if q is not p: g=g.intersection(hv(p,q))
        for A2,avl in anderen:
            b=A2
            for q in avl: b=b.intersection(hv(p,(q[0],q[1],q[2]-1e-4)))
            g=g.difference(b)
        r.append(g.difference(HOF).buffer(-.002,join_style=2).buffer(.002,join_style=2).simplify(.001))
    return r
al=[(V1_,H1),(V2_,H2),(V3_,H3)]; ALLE=[]
for i,((P,H),nm) in enumerate(zip(al,(('zuid','oost','noord','west','plat'),('west','kap'),('oost','west','plat')))): ALLE+=list(zip(nm,H,delen(P,H,al[:i]+al[i+1:])))
def lei(p,g,groep,d=8.):
    n=V(-p[0],-p[1],1); n.normalize(); u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); c=lambda x,y:V(x*1000,y*1000,zp(p,x,y)*1000)+n*d; q=[c(*a) for a in g.exterior.coords]; o=min(q,key=lambda a:a.z); bekleed((o,u,w,n),Polygon([((a-o).dot(u),(a-o).dot(w)) for a in q]).buffer(0),LRIJ,groep)
for nm,p,r in ALLE:
    for g in getattr(r,'geoms',[r]):
        if g.geom_type!='Polygon' or g.area<.02: continue
        plat=nm=='plat'; w_=[Part.makePolygon([V(x*1000,y*1000,zp(p,x,y)*1000) for x,y in c.coords]) for c in[g.exterior]+list(g.interiors)]; D1('plat dak' if plat else 'dakbeschot','dakleer' if plat else 'leidonker',Part.Face(w_).extrude(V(0,0,-140)))
        if not plat: lei(p,g,G5)
nd=[]
for i in range(len(ALLE)):
    for j in range(i):
        l=ALLE[i][2].boundary.intersection(ALLE[j][2].buffer(.004)); l=shapely.line_merge(l) if l.geom_type=='MultiLineString' else l
        for k in getattr(l,'geoms',[l]):
            if k.geom_type=='LineString' and k.length>.35: a,b=k.coords[0],k.coords[-1]; p,q=ALLE[i][1],ALLE[j][1]; nd.append([V(*mm((*e,max(zp(p,*e),zp(q,*e))+.012))) for e in(a,b)])
D1('loden naden','lood',*[Part.makeCylinder(32,(b-a).Length,a,b-a) for a,b in nd],*[Part.makeSphere(32,a) for a,b in nd])
PL=uu([r for n,_,r in ALLE if n=='plat']); q=PL.geoms if hasattr(PL,'geoms') else [PL]; q=max(q,key=lambda g:g.area)      # roeven op het zinken plat [O]
rv=[LS([punt_((4.6,-3.6),(.6,5.),k*.62,-9),punt_((4.6,-3.6),(.6,5.),k*.62,9)]).intersection(q.buffer(-.06)) for k in range(-3,16)]; D1('plat dak - naden','zinkdonker',*[staaf((*[c*1000 for c in l.coords[0]],19068),(*[c*1000 for c in l.coords[-1]],19068),26,26) for r in rv for l in getattr(r,'geoms',[r]) if l.geom_type=='LineString' and l.length>.3])
# ---- achterkant: inham met liftschacht, bordes en plat stukje dak [W = foto vanaf het westen, L]
MW=App.Matrix(bz[0],-az[0],0,e4[0]*1000, bz[1],-az[1],0,e4[1]*1000, 0,0,1,0, 0,0,0,1); W=lambda nm,kl,*q:A1(nm,kl,*[_tr(x,MW) for x in q]); zd=lambda p,d,n:zp(p,*dn(d,n))*1000
S0,S1_,SD,SZ=1210,2960,(1590,3520),18660                       # schacht: voorkant, achterkant, zuid- en noordzijde, bovenkant
W('inham - vloer op het platte stuk','dakleer',box(1210,3700,0,1590,14900,15050)); W('inham - dakrand','zink',box(1190,1250,0,1590,15050,15090))
W('inham - wanden','grijspleister',pp(Polygon([(1210,14950),(3700,14950),(3700,19040),(2900,19040),(1210,zd(H1[3],1.21,0))]),-60,0),box(3700,3760,0,1590,15050,19040)); W('inham - loden opstand tegen het hoge dak','lood',box(3690,3760,1590,4060,18400,19075),pp(Polygon([(1400,15000),(3700,15000),(3700,min(19040,zd(H3[1],3.7,4.))),(1400,zd(H3[1],1.4,4.))]),-4060,-4000))
W('liftschacht - binnenkern','geelb0',box(S0+36,S1_,SD[0]+36,SD[1],3000,SZ-20)); W('liftschacht - dichte strook naast de zijmuur','geelb1',box(1480,1520,SD[1],4000,3000,17300))
nw=int(round((SD[1]-SD[0])/214.)); pw=(SD[1]-SD[0])/nw; nz=8; pz=(S1_-S0)/nz; LU=(1940,2690,17380,18110)             # beplating: 9 banen west, 8 zuid; luik in de zuidzijde
W('liftschacht - beplating','geelb1',*[box(S0,S0+40,SD[0]+k*pw+8,SD[0]+(k+1)*pw-8,a,b) for k in range(nw) for a,b in((3000,14985),(14997,SZ-150))],*[x for k in range(nz) for x in [box(S0+k*pz+(0 if k==0 else 32),S0+(k+1)*pz-32,SD[0],SD[0]+40,a,b) for a,b in(((15050,LU[2]-70),(LU[3]+40,SZ-150)) if S0+(k+1)*pz>LU[0] and S0+k*pz<LU[1] else ((15050 if k else 3000,SZ-150),))]])
W('liftschacht - gleufjes onder de rand','nacht',*[box(S0+28,S0+37,SD[0]+k*pw-22,SD[0]+k*pw+22,SZ-215,SZ-150) for k in range(1,nw)])
W('liftschacht - dakrand','geelb2',box(S0-14,S1_+10,SD[0]-14,SD[1]+14,SZ-160,SZ).cut(box(S0+90,S1_-90,SD[0]+90,SD[1]-90,SZ-60,SZ+10)),box(S0-6,S0+44,SD[0]-6,SD[0]+40,3000,SZ-150)); W('liftschacht - dak','dakleer',box(S0+80,S1_-80,SD[0]+80,SD[1]-80,SZ-70,SZ-45))
W('liftschacht - luik','geelgrijs',box(LU[0],LU[1],SD[0]-25,SD[0]+38,LU[2],LU[3])); W('liftschacht - luik, lijst en klink','staaldonker',box(LU[0]-40,LU[1]+40,SD[0]-90,SD[0]+30,LU[3],LU[3]+22),box(LU[1]-130,LU[1]-100,SD[0]-55,SD[0]-20,17660,17800),*[box(LU[0]-20,LU[1]+20,SD[0]-32,SD[0]+30,z,z+16) for z in(LU[2]-16,)])
W('aansluiting liftschacht op het dak','lood',box(S1_,3700,SD[0],4000,15050,18500)); W('aansluiting liftschacht - rand','zink',box(S1_,3700,SD[0]-30,SD[0]+60,18470,18530))
W('bordes','cement',box(-20,S0,0,880,14000,14150)); W('bordes - rand','zink',box(-45,-20,0,905,13985,14215),box(-45,S0,880,905,13985,14215),box(-120,-45,700,860,14060,14260))
hk=[(20,20),(20,850),(450,850)]; W('bordes - hek','staaldonker',*[staaf((*a,z),(*b,z),34,34) for z in(14700,15200) for a,b in zip(hk,hk[1:])],*[staaf((450,850,14150),(450,850,15217),34,34),staaf((20,20,14150),(20,20,15217),34,34)],*[x for z in(14700,15200) for x in(box(3,37,833,867,z-17,z+17),)])
m_=dn(2.62,-.18); D1('mast op de nok',WIT,Part.makeCylinder(38,2050,V(m_[0]*1000,m_[1]*1000,18400))); D1('mast op de nok - voet','staaldonker',Part.makeCylinder(60,330,V(m_[0]*1000,m_[1]*1000,18350)))
# ---- schoorstenen
def schoorsteen(x0,x1,y0,y1,z0,zt,nm):
    for a,b in(((x0,y0),(x1,y0)),((x1,y0),(x1,y1)),((x1,y1),(x0,y1)),((x0,y1),(x0,y0))): bekleed(assen(vlak(a,b)[0]),sbox(0,z0*1000,math.dist(a,b)*1000,zt*1000-190),RB('bak'),G5)
    m=lambda e,a,b:box((x0-e)*1000,(x1+e)*1000,(y0-e)*1000,(y1+e)*1000,a*1000,b*1000); D1(nm,'voeg',m(0,z0,zt-.06)); D1(nm+' - kop','kerk1',m(.035,zt-.19,zt-.07)); D1(nm+' - afdekking','cement',m(.02,zt-.07,zt)); n=2 if max(x1-x0,y1-y0)>.7 else 1; D1(nm+' - potten','terracotta',*[Part.makeCylinder(95,190,V(((x0+x1)/2+(k-(n-1)/2)*.42*(x1-x0>y1-y0))*1000,((y0+y1)/2+(k-(n-1)/2)*.42*(x1-x0<=y1-y0))*1000,zt*1000-5)) for k in range(n)]); D1(nm+' - lood','lood',m(.02,z0,max(z0+.1,ZP+.16) if zt>ZP+.4 else z0+.1))
schoorsteen(-1.42,-.52,6.85,7.40,16.6,19.42,'schoorsteen bij de zijgevel'); schoorsteen(.35,1.22,-4.35,-3.62,19.0,20.2,'schoorsteen op het plat')
D1('ontluchtingen','zinkdonker',*[Part.makeCylinder(70,680,V(x,y,19050)) for x,y in((1600,1600),(1900,1650),(1550,2000))],*[Part.makeCone(115,60,70,V(x,y,19730)) for x,y in((1600,1600),(1900,1650),(1550,2000))])
def dakraam(p,u,v,b=.90,l=1.17,nm='dakramen'):
    n=V(-p[0],-p[1],1); n.normalize(); x=V(0,0,1).cross(n); x.normalize(); w=n.cross(x); c=V(u*1000,v*1000,zp(p,u,v)*1000); M=App.Matrix(x.x,w.x,n.x,c.x, x.y,w.y,n.y,c.y, x.z,w.z,n.z,c.z, 0,0,0,1); b,l=b*500,l*500; f=lambda *q:_tr(comp(list(q)),M); k=box(-b,b,-l,l,-60,105).cut(box(-b+58,b-58,-l+58,l-58,-80,200))
    D1(nm+' - kozijn','staaldonker',f(k)); D1(nm+' - gootstuk','lood',f(box(-b-110,b+110,-l-170,l+110,8,24))); D1(nm+' - glas','glaslicht',f(box(-b+50,b-50,-l+50,l-50,70,80)))
for u,d in((2.0,1.05),(7.35,1.05)): dakraam(H1[1],*punt_(B_,C_,u,-d),.95,1.4)
dakraam(H1[0],*punt_(D_,A_,6.1,-1.15),.95,1.4); dakraam(H1[0],*punt_(D_,A_,7.08,-1.15),.95,1.4); dakraam(H3[0],*punt_(N_,DE,.55,-1.0),.7,1.0)
# ================================================================ topgevel Lievevrouwestraat [F]
c=2420.; TG=Polygon([(c-1960,16150),(c+1960,16150),(c+610,18360),(c-610,18360)]); OT=[boogvak(c+s*345,17330,228,16500) for s in(-1,1)]; T=R; dp=400
T('topgevel - muur','voeg',pp(TG.union(sbox(c-430,18300,c+430,19640)).difference(uu(OT)),0,dp)); tb=[(16.70,16.85),(17.33,17.48)]; b=uu([sbox(-1e5,a*1000,1e5,e*1000) for a,e in tb]).intersection(TG).difference(uu(OT)); T('topgevel - banden',WIT,pp(b,-24,40)); bn=[]
for s in(-1,1):
    x=c+s*345; G=boogvak(x,17330,222,16480); T('topgevel - ramen','kozijnwit',pp(ring(G,46),130,200)); T('topgevel - glas','glas',pp(G.buffer(-42,join_style=2),160,168)); RG=boogvak(x,17330,410,17331).difference(boogvak(x,17330,228,17331)); bn.append(RG); q=[sector(x,17330,230,405,i*180/15+1.,(i+1)*180/15-1.) for i in range(15)]; [T.m('topgevel - strekken %d'%(j+1),'kerk%d'%j,pm(q[j::3],-9,4)) for j in range(3)]
    T('topgevel - sluitstenen',WIT,pp(Polygon([(x-48,17545),(x+48,17545),(x+78,17790),(x-78,17790)]),-60,30),box(x-92,x+92,-86,30,17790,17850)); T.m('topgevel - ornament',WIT,bol(x,-60,17670,34,12))
T.steen(TG.difference(uu(OT+bn+[b,sbox(-1e5,0,1e5,16210)])),G2)
for s in(-1,1): f=(lambda P:P) if s>0 else (lambda P:shapely.affinity.scale(P,-1,1,origin=(c,0))); q=f(Polygon([(c+1960+120,16250),(c+1960-150,16250),(c+545,18250),(c+590,18350),(c+700,18350)])); T('topgevel - dekstenen',WIT,pp(q,-70,dp+50),pp(f(sbox(c+1720,16170,c+2210,16330)),-95,dp+60)); x=c+s*2060; T('topgevel - schoudervoet',WIT,box(x-150,x+150,-60,290,16330,16800),box(x-175,x+175,-85,315,16800,16860),box(x-110,x+110,0,220,16860,16910)); T.m('topgevel - bollen',WIT,rev((x,110,16910),[(78,0),(60,30),(52,60),(95,95),(150,170),(165,240),(145,320),(90,380),(30,410),(0,415)],24)); T.m('topgevel - krul boven aan de dekstenen',WIT,rond([(c+s*620,-75,18270),(c+s*620,dp+40,18270)],85,16))
def blokl(z0,prof,b,y0=0.,y1=dp,nm='topgevel - lijsten'):
    """kroonlijst rondom een vrijstaand blok: profiel (uitsprong, z)"""
    b*=1000; N_=T.N; p=[tuple((N_@np.array([x,y,0,1]))[:2]/1000) for x,y in[((-b+c),(y0+y1)/2)]+[(c-b,y0),(c+b,y0),(c+b,y1),(c-b,y1)]+[(c-b,(y0+y1)/2)]]; T.S(nm,WIT,omloop([(d,z0+h) for d,h in prof],p),_tr(box(c-b+30,c+b-30,y0+30,y1-30,z0*1000+prof[0][1]*1000,z0*1000+prof[-1][1]*1000),T.M))
KL=[(-.06,0),(.02,0),(.03,.05),(.09,.10),(.13,.13),(.13,.19),(.0,.23),(-.06,.23)]
HB=430; blokl(18.33,KL,.72); blokl(18.55,[(-.06,-.01),(.13,-.01),(.13,.05),(.07,.10),(.03,.17),(.03,.22),(-.06,.22)],.46); T('topgevel - bekroning, banden',WIT,box(c-HB-15,c+HB+15,-15,dp+15,18890,18990),box(c-HB-15,c+HB+15,-15,dp+15,19110,19215),box(c-205,c+205,-34,20,18750,19300)); T('topgevel - bekroning, paneel',WIT,pp(ring(sbox(c-172,18800,c+172,19255),22),-48,-32)); blokl(19.28,[(-.06,0),(.02,0),(.05,.04),(.05,.08),(-.06,.10)],HB/1000)
for P in(sbox(c-HB,18765,c+HB,18890),sbox(c-HB,18990,c+HB,19110),sbox(c-HB,19215,c+HB,19285),sbox(c-HB,19375,c+HB,19600)): T.steen(P.difference(sbox(c-205,18700,c+205,19300)),G2)
for M,L_ in((T.M*schuif(c+HB,0,0)*App.Matrix(0,-1,0,0, 1,0,0,0, 0,0,1,0, 0,0,0,1),dp),(T.M*schuif(c-HB,dp,0)*App.Matrix(0,1,0,0, -1,0,0,0, 0,0,1,0, 0,0,0,1),dp),(T.M*schuif(c+HB,dp,0)*App.Matrix(-1,0,0,0, 0,-1,0,0, 0,0,1,0, 0,0,0,1),2*HB)): bekleed(assen(M),uu([sbox(0,a,L_,b) for a,b in((18765,18890),(18990,19110),(19215,19285),(19375,19600))]),RB('bak'),G2)
T('topgevel - kraagsteentjes',WIT,*[profiel([(20.,19350.),(-30.,19350.),(-60.,19430.),(-120.,19510.),(-130.,19590.),(20.,19590.)],x-50,x+50) for x in(c-378,c,c+378)]); blokl(19.57,[(-.06,0),(.08,0),(.10,.05),(.15,.08),(.15,.13),(-.06,.15)],HB/1000)
fr=Polygon([(c-610,19710),(c+610,19710),(c,20010)]); T('topgevel - fronton',WIT,pp(fr,-150,dp+150)); T('topgevel - fronton, lijst',WIT,pp(ring(fr,42),-180,-145)); T('topgevel - voet van de vaas',WIT,box(c-215,c+215,-10,dp+10,19850,20150),box(c-245,c+245,-40,dp+40,20150,20200))
def vierkant(m,ring_):
    """vierkante vaas: halve breedte en hoogte per laag"""
    x,y,z=m; P=[[(x+a*h,y+b*h,z+k) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))] for h,k in ring_]; f=[]
    for A,B in zip(P,P[1:]):
        for i in range(4): j=(i+1)%4; f+=[(A[i],A[j],B[j]),(A[i],B[j],B[i])]
    return np.array(f+[(P[-1][0],P[-1][1],P[-1][2]),(P[-1][0],P[-1][2],P[-1][3])],float)
T.m('topgevel - vaas',WIT,vierkant((c,dp/2,20200),[(155,0),(155,40),(100,70),(95,120),(165,190),(300,265),(312,325),(215,430),(110,490),(95,560),(112,600),(150,640),(150,680),(1,705)]))
T('topgevel - trekstang','ijzer',buis((c+425,dp-60,18990),(c+1750,2300,17500),17))
# ================================================================ dakkapel Steenbergsestraat [F]
c=5310.; F=O; DB=Polygon([(c-850,16170),(c+850,16170),(c+850,18060),(c+640,18130),(c,18990),(c-640,18130),(c-850,18060)]); q=boogvak(c,17560,375,16300); d0=0; dp=330
F('dakkapel - muur','voeg',pp(DB.difference(q),d0,d0+dp)); b=uu([sbox(-1e5,16760,1e5,16960),sbox(-1e5,17430,1e5,17620)]).intersection(DB).difference(q); F('dakkapel - banden',WIT,pp(b,d0-22,d0+40)); RG=boogvak(c,17560,590,17561).difference(boogvak(c,17560,378,17561)); s=[sector(c,17560,380,585,i*180/19+.7,(i+1)*180/19-.7) for i in range(19)]; [F.m('dakkapel - strekken %d'%(j+1),'kerk%d'%j,pm(s[j::3],d0-9,d0+4)) for j in range(3)]
F.steen(DB.difference(uu([q,RG,b])),G3,d0); G=boogvak(c,17560,368,16290); F('dakkapel - raam','kozijnwit',pp(ring(G,54),d0+110,d0+190),box(c-330,c+330,d0+105,d0+190,17530,17590),pp(boogvak(c,17600,300,17600),d0+140,d0+160)); F('dakkapel - glas','glas',pp(sbox(c-320,16330,c+320,17540),d0+146,d0+154)); F('dakkapel - sluitsteen',WIT,pp(Polygon([(c-72,17915),(c+72,17915),(c+118,18330),(c-118,18330)]),d0-60,d0+30),box(c-140,c+140,d0-90,d0+30,18330,18410))
kap_=Polygon([(c-985,18060),(c-640,18060),(c-540,18145),(c,18880),(c+540,18145),(c+640,18060),(c+985,18060),(c+985,18160),(c+700,18190),(c+110,19050),(c-110,19050),(c-700,18190),(c-985,18160)]); F('dakkapel - dekstenen',WIT,pp(kap_,d0-60,d0+dp+40),box(c-175,c+175,d0-20,d0+330,18980,19290),box(c-200,c+200,d0-45,d0+355,19290,19330)); F.m('dakkapel - vaas',WIT,rev((c,d0+160,19330),[(75,0),(55,30),(45,90),(100,150),(135,215),(115,270),(60,290),(95,315),(60,350),(65,400),(30,440),(0,450)],24))
for s,M in((1,F.M*schuif(c+850,d0,0)*App.Matrix(0,-1,0,0, 1,0,0,0, 0,0,1,0, 0,0,0,1)),(-1,F.M*schuif(c-850,d0+dp,0)*App.Matrix(0,1,0,0, -1,0,0,0, 0,0,1,0, 0,0,0,1))): w_=[sbox(0,a,dp,e) for a,e in((16760,16960),(17430,17620))]; bekleed(assen(M),sbox(0,16250,dp,18050).difference(uu(w_)),RB('bak'),G3); O1('dakkapel - banden',WIT,_tr(pp(uu(w_),-22,20),M))
D1('dakkapel - loden wangen','loodwang',_tr(box(c-840,c+840,d0+dp,2300,16100,18060),F.M)); kz=lambda s:helling(punt_(B_,C_,c/1000-s*.95),punt_(B_,C_,c/1000-s*.95,1.),.96*s if s>0 else .96,18.10)
for s in(-1,1):                                                                                                       # leien kapje van de dakkapel
    p0,p1,p2,p3=[tuple(F.N@np.array([x,y,z,1.]))[:3] for x,y,z in((c+s*960,d0+dp-20,18080),(c,d0+dp-20,18960),(c,2360,18960),(c+s*960,1640,18080))]; p0,p1,p2,p3=[V(*map(float,p)) for p in(p0,p1,p2,p3)]; n=(p1-p0).cross(p3-p0); n=n if n.z>0 else n*-1; n.normalize(); u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); D1('dakkapel - kapje','leidonker',Part.Face(Part.makePolygon([p0,p1,p2,p3,p0])).extrude(n*-60)); o_=min((p0,p1,p2,p3),key=lambda a:a.z)+n*2; bekleed((o_,u,w,n),Polygon([((a-o_).dot(u),(a-o_).dot(w)) for a in(p0,p1,p2,p3)]).buffer(0),LRIJ,G5)
D1('dakkapel - loden nok','lood',_tr(buis((c,d0+dp-20,18975),(c,2360,18975),34),F.M))
# ================================================================ torenspits op de erker [F]
def tq(u,d,z): p=punt_(A_,B_,u,d); return V(p[0]*1000,p[1]*1000,z*1000)
VB=[tq(u,d,16.15) for u,d in((.065,.89),(2.555,.89),(2.555,-1.56),(.065,-1.56))]; VT=[tq(u,d,20.06) for u,d in((.71,.24),(1.86,.24),(1.86,-.91),(.71,-.91))]
P1('kern','leidonker',Part.makeLoft([Part.makePolygon(VB+VB[:1]),Part.makePolygon(VT+VT[:1])],True,True)); R3=[(i*118.,(i+1)*118.,'lei') for i in range(60)]
for i in range(4):
    a,b,c_,d=VB[i],VB[(i+1)%4],VT[(i+1)%4],VT[i]; n=(b-a).cross(d-a); n.normalize(); m=(a+c_)*.5; ct=(VB[0]+VB[2])*.5; n=n if n.dot(m-ct)>0 else n*-1; u=V(0,0,1).cross(n); u.normalize(); w=n.cross(u); o_=a+n*4; bekleed((o_,u,w,n),Polygon([((q-o_).dot(u),(q-o_).dot(w)) for q in(a,b,c_,d)]).buffer(0),R3,G5); P1('loden hoekkepers','lood',Part.makeCylinder(24,(d-a).Length,a,d-a),Part.makeSphere(26,d))
P1('dakrand boven','lood',Part.makeLoft([Part.makePolygon([tq(u,d,z) for u,d in((.67,.28),(1.90,.28),(1.90,-.95),(.67,-.95),(.67,.28))]) for z in(20.04,20.13)],True,True)); P1('plat boven','zink',Part.makeLoft([Part.makePolygon([tq(u,d,z) for u,d in((.71,.24),(1.86,.24),(1.86,-.91),(.71,-.91),(.71,.24))]) for z in(20.12,20.16)],True,True))
TK=Vlak(P1,M=vlak(punt_(A_,B_,0,.93),punt_(A_,B_,2.62,.93))[0]); c=1310.; TK('dakkapel - wangen','lood',box(c-540,c+540,60,1000,16150,18210)); G=sbox(c-345,16420,c+345,17480)
TK('dakkapel - voorbord',WIT,pp(sbox(c-590,16150,c+590,17940).difference(uu([G,sbox(c-340,17520,c+340,17880)])),0,110)); H=boogvak(c,17530,330,17520); TK('dakkapel - boogveld',WIT,pp(sbox(c-345,17510,c+345,17890),58,90),pp(sbox(c-345,17510,c+345,17890).difference(H),30,70)); TK('dakkapel - raam','kozijnwit',pp(ring(G,70),20,95)); TK('dakkapel - glas','glas',pp(G.buffer(-66,join_style=2),52,60))
for s in(-1,1):
    x=c+s*480; TK('dakkapel - pilasters',WIT,box(x-110,x+110,-48,30,16150,17890),box(x-130,x+130,-72,30,16150,16480),box(x-128,x+128,-70,30,17680,17730),box(x-128,x+128,-80,30,17830,17900)); TK('dakkapel - pilasters, panelen',WIT,pp(ring(sbox(x-66,16720,x+66,17620),16),-62,-46)); TK.m('dakkapel - pilasters, diamantkop',WIT,pyramide(x-50,x+50,16540,16660,-48,34)); TK('dakkapel - pilasters, panelen',WIT,*[box(x+k*38-10,x+k*38+10,-60,-46,17742,17820) for k in(-1,0,1)])
TK('dakkapel - fries',WIT,box(c-590,c+590,-50,900,17850,17960)); pz=[tuple((TK.N@np.array([x,y,0,1]))[:2]/1000) for x,y in((c-590,900),(c-590,-50),(c+590,-50),(c+590,900))]; P1('dakkapel - kroonlijst',WIT,omloop([(-.05,17.94),(.03,17.94),(.05,17.99),(.10,18.03),(.14,18.07),(.14,18.14),(-.05,18.14)],pz)); fr=Polygon([(c-740,18130),(c+740,18130),(c+740,18180),(c,18570),(c-740,18180)]); TK('dakkapel - fronton',WIT,pp(fr,-160,60),pp(ring(fr,95),-200,-150)); TK('dakkapel - frontondak','lood',pp(Polygon([(c-760,18170),(c,18565),(c+760,18170),(c+760,18200),(c,18605),(c-760,18200)]),-215,1000)); TK('dakkapel - frontondak, vulling','lood',pp(fr.buffer(-12),60,980))
# ================================================================ 7. achterkant [L op hoogte, afwerking A]
AP=[GW,dn(0,NW),dn(1.5,NW),dn(1.21,1.59),dn(1.21,0),(-4.94,.96),D_]; A1('muren','voeg',*[omloop([(0,-.9),(0,14.9),(-.3,14.9),(-.3,-.9)],q) for q in(AP[:3],AP[3:])])
SU=(4.73,5.20,.28); g2=math.dist(AP[5],D_)*1000                                          # kleine schoorsteen tegen de achtermuur
for i,a,b,tp in((0,GW,AP[1],None),(1,AP[1],AP[2],'noord'),(3,AP[3],AP[4],15050),(4,AP[4],AP[5],'zuid'),(5,AP[5],D_,None)):
    F=Vlak(A1,a,b); L=F.L; zt={None:(15900,15900) if i==0 else (15620,15620),'noord':(15880,15880+.80*1500-30),'zuid':(15620+1.17*1210,15620)}.get(tp,(tp,tp)); P_=Polygon([(0,3000),(L,3000),(L,zt[1]),(0,zt[0])]); F.steen(P_,G7); P_=P_.intersection(sbox(0,14900,L,20000)); F('muren, bovenstuk','voeg',pp(P_,0,300 if i in(0,5) else 60))
    if i in(0,5):
        h=zt[0]
        for x0,x1 in(((0,L),) if i==0 else ((-60,SU[0]*1000),(SU[1]*1000,L))): F('goten','zink',Part.makeCylinder(70,x1-x0,V(x0,-60,h+20),V(1,0,0))); F('gootplank',WIT,box(x0,x1,-14,0,h-190,h+30))
    if tp=='noord': F('windveer',WIT,pp(Polygon([(-60,zt[0]-150),(L,zt[1]-160),(L,zt[1]+40),(-60,zt[0]+50)]),-30,0))
F=Vlak(A1,GW,AP[1]); x=F.L-330; F('regenpijpen',WIT,Part.makeCylinder(42,12780,V(x,-75,2960)),Part.makeCylinder(58,90,V(x,-75,15700))); F('regenpijpen - beugels','zinkdonker',*[box(x-50,x+50,-120,4,z,z+28) for z in range(4500,15400,2100)])
W('regenpijpen',WIT,*[buis(a,b,42) for a,b in(((-75,-40,15640),(-75,-40,15150)),((-75,-40,15150),(55,60,14900)),((55,60,14900),(55,60,3000)))],*[Part.makeSphere(43,V(*p)) for p in((-75,-40,15150),(55,60,14900))]); W('regenpijpen - beugels','zinkdonker',*[box(10,100,0,100,z,z+28) for z in range(4500,13900,2100)])
c_=[dn(0,-SU[0]),dn(-SU[2],-SU[0]),dn(-SU[2],-SU[1]),dn(0,-SU[1])]
for k,(a,b) in enumerate(zip(c_,c_[1:])): Vlak(A1,a,b).steen(sbox(0,3000,math.dist(a,b)*1000,15640).difference(sbox(130,10440,340,10760)) if k==1 else sbox(0,3000,math.dist(a,b)*1000,15640),G7)
W('kleine schoorsteen','voeg',box(-SU[2]*1000,0,-SU[1]*1000,-SU[0]*1000,3000,15640).cut(box(-300,-60,-SU[0]*1000-340,-SU[0]*1000-130,10440,10760))); W('kleine schoorsteen - roetgat','nacht',box(-64,-58,-SU[0]*1000-340,-SU[0]*1000-130,10440,10760)); W('kleine schoorsteen - pijpje',WIT,buis((-400,-SU[0]*1000-235,10440),(-200,-SU[0]*1000-235,10480),45))
W('kleine schoorsteen - afsmering','cement',_tr(profiel([(-SU[2]*1000,15640),(40,15640),(40,15760),(-SU[2]*1000+90,15715)],0,(SU[1]-SU[0])*1000),App.Matrix(0,1,0,0, 1,0,0,-SU[1]*1000, 0,0,1,0, 0,0,0,1)))
A1('donkere ruimte achter de ramen','nacht',prisma([mm(p) for p in Polygon([PT[0],A_,B_,C_,N_,DE,GW,(-4.94,.96)]).buffer(-.62,join_style=2).difference(uu([Polygon([dn(-1,-.35),dn(4.05,-.35),dn(4.05,NW+.35),dn(-1,NW+.35)]),Polygon([punt_(A_,B_,u,d) for u,d in((.2,.1),(2.4,.1),(2.4,-1.3),(.2,-1.3))]),Polygon([punt_(N_,DE,u,d) for u,d in((.7,.1),(2.,.1),(2.,-1.75),(.7,-1.75))])])).buffer(-.01).exterior.coords[:-1]],-200,15900))
D1('donkere ruimte achter de zolderramen','nacht',_tr(box(1500,3100,450,1200,16300,17800),R.M),_tr(box(5000,5960,420,1100,16250,17900),O.M))
# ================================================================ herhaalde onderdelen (1x getekend)
reeksm('Fries - rozetten',[van(box(-100,100,-22,20,-100,100)),van(pp(ring(sbox(-100,-100,100,100),20),-38,-20)),bol(0,-34,0,56,16)],ROZ,G3,WIT)
reeksm('Kroonlijst - klossen',[van(profiel([(20.,0.),(-40.,0.),(-70.,30.),(-110.,60.),(-250.,95.),(-330.,130.),(-340.,192.),(20.,192.)],-62,62)),van(box(-74,74,-352,20,160,192))],KLOS,G3,WIT)
reeksm('Balkon - balusters',[lat((0,0),(42,0),(42,22),(26,34),(20,60),(38,110),(44,150),(30,185),(18,200),(30,212),(18,226),(34,262),(40,285),(30,300),(0,300),n=14)],BAL,G3,WIT)
h=[]; f=lambda P,b=15,d=9:h.append(veeg(np.array(vlk(P,0)),PLAT(b,d),vn=(0,1,0)))
h.append(veeg([(54*math.cos(t),0,360+88*math.sin(t)) for t in np.linspace(0,2*math.pi,25)[:-1]],PLAT(16,10),vn=(0,1,0),dicht=True))
for s in(-1,1):
    f([(s*a,b) for a,b in bez((150,30),(70,170),(100,250),(100,360),n=14)]); f([(s*a,b) for a,b in bez((150,690),(70,550),(100,470),(100,360),n=14)])
    for z_c,k in((365,1),): f([(s*(165-58*math.cos(t)),z_c+175*math.sin(t)) for t in np.linspace(-1.5,1.5,20)])
    for x,z,h_,k in((100,560,100,1),(100,160,-100,-1),(20,690,-60,1),(20,25,60,-1)): f([(s*a,b) for a,b in krul(x,z,h_,210,24,k)],11,8)
    h+=[bol(s*150,0,365,15,8)]
h+=[bol(0,0,470,15,8),bol(0,0,250,15,8),rond([(-165,0,0),(-165,0,710)],8,6)]
mesh('Balkon - gietijzeren hekwerk',np.concatenate(h),G3,'zwart'); IN['Balkon - gietijzeren hekwerk']=([m for m,_ in HEK],[V(*s) for _,s in HEK])
for S in(K1,E1,S1,O1,N1,D1,P1,M1,A1): S.klaar()
# ================================================================ 9. straat [L, O]
OMT=Polygon(PT+[GW]).buffer(0); g=np.arange(-46,46.01,.5); X,Y=np.meshgrid(g,g); HM_=ndimage.gaussian_filter(ndimage.median_filter(lok.vol(np.where(shapely.contains_xy(OMT.buffer(1.),X,Y),np.nan,lok.HT(X,Y)))-lok.N,9),2.); st=.25; xs=np.arange(-32,32.01,st); u,v=np.meshgrid(xs,xs); Z_=ndimage.map_coordinates(HM_,[(v+46)*2,(u+46)*2],order=1,mode='nearest'); e=np.clip((32-np.maximum(abs(u),abs(v)))/5,0,1); Z_=Z_*e-.6*(1-e)
VL_=sbox(-32,-32,32,32); TR=OMT.buffer(2.4,join_style=2).simplify(.05); TR2=OMT.buffer(2.6,join_style=2).simplify(.05); ZON=[(TR,-8,'klinker','Straat - stoep'),(TR2.difference(TR),-10,'hardsteen','Straat - trottoirband'),(VL_.difference(TR2),-40,'keien','Straat - rijweg')]; gc=np.arange(-32,32,1.); cx,cy=[a.ravel() for a in np.meshgrid(gc,gc)]; CEL=shapely.box(cx,cy,cx+1,cy+1); uZ=lambda p:ndimage.map_coordinates(Z_,[(p[:,1]+32)/st,(p[:,0]+32)/st],order=1,mode='nearest')
for P,dz,kl,nm in ZON:
    P=P.intersection(VL_); t=[]
    for g in shapely.get_parts(shapely.intersection(CEL[shapely.intersects(P,CEL)],P)):
        if g.geom_type!='Polygon' or g.area<1e-4: continue
        for d in shapely.constrained_delaunay_triangles(g).geoms: t+=list(shapely.geometry.polygon.orient(d).exterior.coords)[:3]
    t=np.array(t)[:,:2]; mesh(nm,np.stack([t[:,0]*1000,t[:,1]*1000,uZ(t)*1000+dz],-1).reshape(-1,3,3),G9,kl)
# ================================================================ bekleding wegschrijven
NMN={'kerk':'baksteen','lei':'leien','zwtmgrond':'muurreclame, grond','zwtmlicht':'muurreclame, lichte baan','zwtmblauw':'muurreclame, blauw','zwtmrood':'muurreclame, rood','zwtmletter':'muurreclame, groen'}
for (g,kl),l in sorted(BUF.items()): t=np.concatenate([x for x in l if len(x)] or [np.zeros((0,3,3))]); mesh('%s - %s %d'%(g.split(' ',1)[1],NMN[kl[:-1]],int(kl[-1])+1),t,g,kl)
print('driehoeken',sum(len(t) for t in MES.values())); opslaan()
