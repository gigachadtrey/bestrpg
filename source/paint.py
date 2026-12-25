"""Texture painting: rasterise the atlas to 3D positions, then paint each material by hand-written rules."""
import os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as ndi
import sculpt as K
M=K.M; SZ=int(os.environ.get('SZ','1024')); MOUTH=[0]; BLINK=[0]; ONLY=set()      # portraits.py repaints the face with other mouths and closed eyes
def pack(pad=3):
    P=M.parts; lo,hi=100,3000
    def tryp(sc):
        it=[]
        for i,p in enumerate(P):
            w,h=p['W']*sc,p['H']*sc; r=h>w
            if r:w,h=h,w
            it.append((max(4,int(w))+pad*2,max(4,int(h))+pad*2,i,r))
        it.sort(key=lambda t:(-t[1],-t[0])); sh=[];y=0;out={}
        for w,h,i,r in it:
            if w>SZ: return None
            for s in sh:
                if s[1]+w<=SZ: out[i]=(s[1]+pad,s[0]+pad,w-2*pad,h-2*pad,r); s[1]+=w; break
            else:
                if y+h>SZ: return None
                sh.append([y,w]); out[i]=(pad,y+pad,w-2*pad,h-2*pad,r); y+=h
        return out
    for _ in range(24):
        m=(lo+hi)/2; o=tryp(m)
        if o: best,lo=o,m
        else: hi=m
    print('texels/m',round(lo)); return best
PK=pack()
def atlas(pid,u,v):
    x,y,w,h,r=PK[pid]
    if r:u,v=v,u
    return ((x+.5+u*(w-1))/SZ, 1-(y+.5+v*(h-1))/SZ)
UV=[[atlas(p,*q) for q in uv] for p,uv in zip(M.part,M.uv)]
VP=np.array(M.v)
def normals():
    N=np.zeros_like(VP)
    for f in M.f:
        n=np.cross(VP[f[1]]-VP[f[0]],VP[f[2]]-VP[f[0]])
        if len(f)>3:n=n+np.cross(VP[f[2]]-VP[f[0]],VP[f[3]]-VP[f[0]])
        N[f]+=n
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
VN=normals()
def raster():
    pos=np.zeros((SZ,SZ,3));nor=np.zeros((SZ,SZ,3));luv=np.zeros((SZ,SZ,2));pid=np.full((SZ,SZ),-1)
    for f,uv,l,p in zip(M.f,UV,M.uv,M.part):
        for a in range(1,len(f)-1):
            ix=[0,a,a+1]; q=np.array([[uv[i][0]*SZ-.5,(1-uv[i][1])*SZ-.5] for i in ix])
            A,B,C=q; den=(B[0]-A[0])*(C[1]-A[1])-(C[0]-A[0])*(B[1]-A[1])
            if abs(den)<1e-9: continue
            x0,y0=np.floor(q.min(0)).astype(int);x1,y1=np.ceil(q.max(0)).astype(int)
            x0=max(x0,0);y0=max(y0,0);x1=min(x1,SZ-1);y1=min(y1,SZ-1)
            gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
            b=((gx-A[0])*(C[1]-A[1])-(C[0]-A[0])*(gy-A[1]))/den; c=((B[0]-A[0])*(gy-A[1])-(gx-A[0])*(B[1]-A[1]))/den
            m=(b>=-1e-3)&(c>=-1e-3)&(b+c<=1.001)
            if not m.any(): continue
            w=np.stack([1-b-c,b,c],-1)[m]; yy,xx=gy[m],gx[m]
            pos[yy,xx]=w@VP[[f[i] for i in ix]]; nor[yy,xx]=w@VN[[f[i] for i in ix]]; luv[yy,xx]=w@np.array([l[i] for i in ix]); pid[yy,xx]=p
    return pos,nor,luv,pid
rng=np.random.default_rng(8); NG=rng.random((48,48,48))
def noise(P,s): return ndi.map_coordinates(NG,(np.asarray(P)*s+300).reshape(-1,3).T%47,order=1,mode='wrap').reshape(np.shape(P)[:-1])
def fbm(P,s): return (noise(P,s)+.5*noise(P*1.0+3,s*2.1)+.25*noise(P+7,s*4.3))/1.75
C=lambda *a:np.array(a,float)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)

# ---- palettes: one per outfit, so the same model can also dress a villager
def pal(**k): return {**dict(shirt=((28,70,48),(48,98,68),(12,36,26)),pants=(34,33,38),seam=(66,64,72),shoe=(40,26,24),hair=((30,38,50),(84,104,120)),pale=((150,160,168),(232,234,230)),brow=(34,38,46),eye=((22,30,38),(44,104,112),(86,160,158)),skin=(1,1,1),vest=((58,78,98),(86,106,124)),vlin=(150,66,42),skirt=((112,58,72),(150,86,92)),apron=(226,214,190),trim=(176,96,60)),**k}
PALS={'dax':[pal(hair=((16,66,38),(104,196,96)),brow=(26,58,38),eye=((38,24,18),(150,86,30),(222,150,60)))],'hero':[pal()],
 'casual':[pal(shirt=((206,192,164),(232,222,198),(142,122,98)),pants=(82,74,66),seam=(118,106,92),shoe=(120,78,48)),
  pal(shirt=((150,70,52),(182,98,70),(92,38,32)),pants=(62,66,84),seam=(94,98,116),shoe=(74,52,40),hair=((92,46,24),(196,120,62)),brow=(84,44,26),eye=((30,24,18),(96,74,40),(150,120,70)),vest=((92,78,52),(126,108,74)),vlin=(74,58,42),skin=(1.03,.98,.95)),
  pal(shirt=((120,140,116),(150,168,140),(70,86,72)),pants=(74,60,52),seam=(110,92,78),shoe=(52,40,36),hair=((26,22,24),(74,62,60)),brow=(28,22,22),eye=((20,14,12),(74,46,28),(112,74,44)),vest=((120,64,48),(150,88,64)),vlin=(206,164,84),skin=(.70,.64,.60)),
  pal(shirt=((92,104,140),(122,134,168),(52,60,88)),pants=(92,84,74),seam=(128,118,104),shoe=(80,58,42),hair=((150,146,144),(222,220,214)),pale=((170,166,162),(236,234,230)),brow=(140,136,132),vest=((78,70,66),(108,98,90)),vlin=(120,96,66),skin=(.98,.94,.92))],
 'mom':[pal(pale=((70,82,96),(158,170,178)),shirt=((214,200,176),(238,228,206),(150,128,108)),shoe=(84,52,42),skin=(1.03,1.0,.99)),
  pal(shirt=((92,128,120),(124,160,148),(52,78,76)),skirt=((74,82,112),(108,116,144)),apron=(214,186,140),trim=(96,60,52),shoe=(60,42,38),hair=((116,52,22),(224,138,66)),pale=((150,74,32),(236,158,84)),brow=(110,56,30),eye=((22,40,26),(60,112,64),(110,160,96)),skin=(1.05,1.0,.98)),
  pal(shirt=((196,120,60),(222,150,84),(130,70,40)),skirt=((66,92,74),(96,124,98)),apron=(198,206,206),trim=(62,104,112),shoe=(50,36,34),hair=((22,18,20),(66,54,54)),pale=((40,32,34),(92,76,72)),brow=(24,18,18),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.66,.60,.56))]}
_sk=lambda k,**o:pal(skin=k,**o)
PALS['kid']=[pal(shirt=((214,196,150),(238,224,186),(150,120,84)),pants=(74,88,116),seam=(110,122,150),shoe=(110,70,44),hair=((172,112,40),(252,210,112)),brow=(150,100,44),eye=((20,40,60),(50,110,160),(110,170,210)),skin=(1.06,1.0,.97)),
 pal(shirt=((110,150,170),(150,186,200),(66,96,114)),pants=(92,74,58),seam=(126,104,84),shoe=(70,48,38),hair=((30,22,22),(86,62,58)),brow=(30,22,22),eye=((20,14,12),(74,46,28),(112,74,44)),skin=(.80,.72,.66))]
PALS['elder']=[pal(shirt=((170,164,150),(200,194,180),(110,102,92)),pants=(84,74,66),seam=(112,100,88),shoe=(66,48,38),hair=((176,174,172),(240,240,236)),brow=(196,192,188),vest=((70,84,70),(98,114,94)),vlin=(110,90,64),skin=(1.0,.95,.93)),
 pal(shirt=((150,120,96),(180,150,122),(96,72,56)),pants=(60,62,72),seam=(90,92,102),shoe=(48,38,34),hair=((120,116,116),(200,198,196)),brow=(120,116,114),vest=((104,62,52),(136,86,70)),vlin=(70,56,48),skin=(.70,.64,.60))]
PALS['vendor']=[pal(shirt=((182,84,56),(212,116,80),(116,48,34)),pants=(78,72,66),seam=(108,100,90),shoe=(70,48,36),apron=(222,204,160),trim=(150,92,52),hair=((74,40,24),(150,92,56)),brow=(70,40,26),eye=((26,22,14),(90,70,36),(140,112,64)),skin=(1.02,.95,.91)),
 pal(shirt=((86,116,96),(118,150,126),(48,70,56)),pants=(66,58,54),seam=(98,88,82),shoe=(50,38,32),apron=(206,188,150),trim=(84,70,56),hair=((26,22,22),(80,66,62)),brow=(26,20,20),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.72,.65,.60))]
PALS['gal']=[pal(shirt=((226,214,196),(244,236,222),(160,140,120)),skirt=((60,104,116),(90,140,150)),trim=(214,150,70),shoe=(84,54,42),hair=((104,56,30),(206,136,82)),brow=(98,58,34),eye=((24,44,26),(64,116,68),(116,168,104)),skin=(1.05,1.0,.98)),
 pal(shirt=((196,120,130),(222,156,164),(130,72,84)),skirt=((88,70,104),(122,100,140)),trim=(226,196,140),shoe=(60,42,44),hair=((24,20,24),(78,66,78)),brow=(26,20,22),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.76,.69,.65)),
 pal(shirt=((150,166,110),(182,198,142),(92,104,64)),skirt=((132,82,54),(168,112,78)),trim=(240,220,170),shoe=(70,48,38),hair=((190,140,62),(254,226,142)),brow=(160,116,58),eye=((20,40,60),(50,110,160),(110,170,210)),skin=(1.07,1.02,1.0))]
# the people of Sunwell, in the desert
PALS['elder'].append(pal(shirt=((222,206,170),(244,232,204),(160,138,102)),pants=(150,122,86),seam=(178,150,112),shoe=(96,64,40),hair=((206,202,196),(250,248,244)),brow=(214,210,204),vest=((38,98,122),(62,132,156)),vlin=(214,164,74),skin=(.62,.55,.50)))
PALS_IDRIS=pal(shirt=((92,148,150),(140,196,196),(48,92,98)),pants=(206,190,160),seam=(170,150,118),shoe=(96,60,38),apron=(126,84,52),trim=(210,170,96),hair=((96,92,92),(186,182,178)),brow=(72,68,68),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.66,.58,.52))
PALS['vendor'].append(pal(shirt=((222,170,74),(244,200,110),(158,112,44)),pants=(120,92,64),seam=(150,120,88),shoe=(84,56,36),apron=(150,56,44),trim=(236,206,140),hair=((22,18,20),(72,58,56)),brow=(22,18,18),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.60,.53,.48)))
PALS['vendor'].append(PALS_IDRIS)
PALS['kid'].append(pal(shirt=((232,120,64),(250,156,96),(170,76,36)),pants=(196,170,126),seam=(220,196,154),shoe=(110,72,46),hair=((20,16,18),(68,54,52)),brow=(20,16,16),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.64,.57,.52)))
PALS['gal'].append(pal(shirt=((60,150,150),(98,186,182),(34,98,102)),skirt=((224,196,142),(246,224,178)),trim=(196,74,52),shoe=(104,70,44),hair=((26,20,20),(84,64,58)),brow=(26,20,20),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.66,.59,.54)))
PALS['gal'].append(pal(shirt=((196,72,58),(226,112,86),(132,40,36)),skirt=((66,76,140),(102,114,184)),trim=(246,206,96),shoe=(96,64,42),hair=((74,34,22),(150,84,54)),brow=(60,30,22),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.70,.62,.56)))
PALS['casual'].append(pal(shirt=((226,214,188),(246,236,214),(168,150,120)),pants=(140,96,62),seam=(172,128,90),shoe=(80,52,36),hair=((24,20,20),(80,64,58)),brow=(24,18,18),eye=((18,12,10),(70,42,24),(110,70,40)),vest=((176,66,44),(206,96,68)),vlin=(232,190,96),skin=(.62,.55,.50)))
PALS['casual'].append(pal(shirt=((92,62,48),(128,92,70),(58,38,30)),pants=(66,58,62),seam=(96,86,88),shoe=(52,38,32),hair=((58,50,48),(138,126,118)),brow=(40,34,34),eye=((18,12,10),(70,42,24),(110,70,40)),vest=((70,52,44),(108,84,68)),vlin=(150,60,34),skin=(.56,.48,.43)))
PALS['mom'].append(pal(shirt=((232,214,176),(248,236,206),(170,146,108)),skirt=((44,100,128),(74,136,164)),apron=(206,120,70),trim=(232,190,96),shoe=(96,64,42),hair=((60,54,56),(136,128,128)),pale=((90,84,84),(176,168,168)),brow=(60,54,54),eye=((18,12,10),(70,42,24),(110,70,40)),skin=(.60,.53,.48)))
PALS['mage']=[pal(shirt=((30,27,40),(50,45,64),(14,12,20)),skirt=((27,24,36),(46,41,59)),trim=(118,76,176),shoe=(34,26,34),hair=((112,104,146),(226,220,242)),pale=((168,130,214),(238,214,255)),brow=(104,92,128),eye=((34,20,58),(104,66,170),(178,136,236)),skin=(1.03,1.0,1.0))]
PALS['knight']=PALS['giant']=[pal()]
PALS['king']=[pal(shirt=((120,24,28),(150,40,40),(60,10,14)),pants=(84,30,34),seam=(110,60,50),shoe=(70,30,28),hair=((186,184,182),(248,246,242)),brow=(206,202,198),eye=((20,36,56),(60,104,150),(120,166,204)),skin=(1.04,.97,.94))]
PAL=[PALS[K.WHO][0]]
# ------------------------------------------------------------- face, drawn flat then projected
FS=2400; FW=.20; FZ=K.CH-.03
def face_img():
    im=Image.new('RGB',(FS,int(FS*1.4)),(206,158,130)); px=lambda x,t:((x+FW/2)/FW*FS,(int(FS*1.4)-(K.CH+K.HT*t-FZ)/FW*FS))
    def layer(shapes,blur,col,alpha):
        nonlocal im
        m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
        for s in shapes: d.polygon([px(*p) for p in s],fill=255)
        if blur: m=m.filter(ImageFilter.GaussianBlur(blur))
        m=m.point(lambda v:int(v*alpha)); im=Image.composite(Image.new('RGB',im.size,col),im,m)
    both=lambda s:[s,[(-x,t) for x,t in s]]
    ov=lambda cx,ct,rx,rt,n=28,:[(cx+rx*np.cos(a),ct+rt*np.sin(a)) for a in np.linspace(0,2*np.pi,n)]
    sh=(134,84,72); dk=(98,56,50); DX=K.DAX; MO=K.MOM or K.KID; PL=PAL[0]; bc=PL['brow']
    layer(both(ov(.031,.50,.021,.055)),45,sh,.42 if MO else .80)                     # sockets
    layer(both([(.050,.36),(.072,.45),(.074,.22),(.05,.08),(.034,.10),(.046,.24)]),75,sh,.30 if DX else .16 if MO else .62)  # cheek hollows / jaw
    layer(both(ov(.040,.37,.015,.035)),50,(236,150,132) if MO else (228,164,140),.6)
    layer([ov(0,-.02,.045,.045)],30,dk,.7)
    layer([[(-.05,.68),(.05,.68),(.04,.80),(-.04,.80)]],70,(230,186,156),.7)
    layer([[(.004,.56),(.0075,.44),(.012,.33),(.016,.285),(.010,.27),(.006,.32),(.003,.44)]],16,sh,.75)  # nose shadow side
    layer([[(-.003,.54),(.002,.54),(.0025,.33),(-.004,.33)]],13,(244,204,176),.85)
    layer([[(-.011,.279),(0,.262),(.012,.279),(.008,.268),(0,.250),(-.008,.268)]],10,dk,.75)
    layer(both([(.0035,.279),(.0085,.284),(.0085,.274),(.004,.270)]),5,(74,36,34),.85)
    # mouth
    if not MOUTH[0]:
        layer([[(-.0165,.196),(-.006,.212),(0,.207),(.006,.212),(.0165,.196),(.008,.194),(0,.192),(-.008,.194)]],5,(186,84,82) if MO else (168,96,86),.9)
        layer([[(-.0145,.190),(0,.186),(.0145,.190),(.009,.170),(0,.165),(-.009,.170)]],7,(206,104,98) if MO else (190,118,104),.85)
        layer([[(-.006,.180),(.006,.180),(.004,.174),(-.004,.174)]],7,(222,158,140),.7)
        layer([[(-.0185,.197),(-.006,.1955),(0,.1925),(.006,.1955),(.0185,.197),(.006,.1885),(0,.187),(-.006,.1885)]],3,(82,38,38),.95)
    else:
        w,b,z=((.0125,.176,.010),(.0140,.150,.013),(.0085,.158,.010))[MOUTH[0]-1]; up,lo=((186,84,82),(206,104,98)) if MO else ((168,96,86),(190,118,104)); O=MOUTH[0]==3; T0=.200 if O else .1945
        arc=[(w*np.cos(a),T0-(T0-b)*np.sin(a)**.8) for a in np.linspace(0,np.pi,24)]; hole=arc+[(-w*.5,T0+.002),(0,T0-.001),(w*.5,T0+.002)]
        layer([[((w+.003)*np.cos(a),T0-(T0-b+.017)*np.sin(a)**.9) for a in np.linspace(0,np.pi,24)]],7,lo,.9)
        layer([[(-w*1.18,T0),(-w*.4,T0+.017),(0,T0+.012),(w*.4,T0+.017),(w*1.18,T0),(0,T0-.004)]],5,up,.92)
        layer([hole],3,(62,24,28),1)
        if MOUTH[0]==2: layer([ov(0,b+.009,w*.62,.010)],9,(178,84,86),.85)
        if not O: layer([[(-w*.80,T0-.0005),(0,T0-.002),(w*.80,T0-.0005),(w*.68,T0-z*.75),(0,T0-z),(-w*.68,T0-z*.75)]],3,(228,220,210),.95)
        layer([[(-w*1.2,T0+.001),(-w*.5,T0+.004),(0,T0+.0005),(w*.5,T0+.004),(w*1.2,T0+.001),(w*.5,T0+.001),(0,T0-.003),(-w*.5,T0+.001)]],3,(82,38,38),.9)
    layer([ov(0,.142,.013,.012)],16,sh,.65)
    # eyes: tilted almonds, heavy upper lid
    eye=[(.0175,.476),(.021,.488),(.027,.4995),(.034,.5015),(.040,.498),(.0455,.489),(.039,.475),(.031,.468),(.023,.470)]
    if BLINK[0]:
        layer(both([(.0165,.474),(.022,.494),(.031,.504),(.041,.499),(.0475,.487),(.039,.470),(.030,.464),(.022,.467)]),7,(186,128,106),.85); layer(both([(.0165,.476),(.022,.4695),(.031,.465),(.040,.470),(.0495,.487),(.0505,.482),(.041,.4625),(.031,.457),(.022,.462)]),3,(38,24,28),1); layer(both([(.020,.505),(.028,.517),(.037,.519),(.046,.508),(.037,.514),(.028,.512)]),6,(132,82,70),.7)
    else:
        layer(both(eye),3,(226,222,216),1)
        layer(both([(.0175,.480),(.022,.500),(.028,.512),(.035,.513),(.041,.506),(.0455,.489),(.040,.497),(.034,.499),(.028,.497),(.022,.488)]),6,(120,104,112),.75)
        # iris clipped to the eye opening
        m=Image.new('L',im.size,0);d=ImageDraw.Draw(m)
        for s in both(eye): d.polygon([px(*p) for p in s],fill=255)
        ir=im.copy();d=ImageDraw.Draw(ir)
        for sx in(1,-1):
            cx,cy=px(.0312*sx,.4905); 
            for r,c in((66,PL['eye'][0]),(58,PL['eye'][1]),(44,PL['eye'][2]),(27,(16,14,16))): d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c)
            d.ellipse([cx-34,cy-30,cx-14,cy-10],fill=(245,250,250))
        im=Image.composite(ir,im,m.filter(ImageFilter.GaussianBlur(2)))
        lid=[(.0160,.473),(.0205,.490),(.027,.5015),(.034,.5035),(.041,.500),(.0485,.490),(.0505,.496),(.043,.511),(.035,.516),(.026,.513),(.0185,.499)]
        layer(both(lid),3,(38,24,28),1)
        layer(both([(.022,.469),(.031,.4645),(.040,.471),(.0465,.487),(.041,.4745),(.031,.4695)]),4,(92,54,50),.9)
        layer(both([(.020,.514),(.028,.528),(.037,.530),(.046,.518),(.037,.524),(.028,.522)]),6,(132,82,70),.8)
    # brows: straight, low, serious
    layer(both([(.0115,.538),(.0120,.564),(.025,.578),(.041,.592),(.054,.572),(.041,.572),(.025,.555)] if not(DX or MO) else [(.0125,.556),(.0125,.570),(.027,.592),(.042,.606),(.055,.586),(.042,.594),(.027,.580)] if MO else [(.0125,.530),(.0125,.562),(.027,.590),(.044,.618),(.058,.592),(.044,.588),(.027,.560)]),7,bc,.97)
    # thin scar over the right cheekbone
    if MO:
        layer(both([(.0445,.500),(.0530,.516),(.0545,.513),(.0480,.494)]),2,(38,24,28),1); layer(both([(.052,.40),(.060,.36),(.054,.30)]),18,sh,.20); layer([[(-.0185,.197),(-.0220,.206),(-.0232,.205),(-.0190,.194)],[(.0185,.197),(.0220,.206),(.0232,.205),(.0190,.194)]],3,(96,46,42),.8); return np.asarray(im,float)
    if DX:      # half grin instead of the scar
        layer([[(.0160,.196),(.0215,.212),(.0235,.211),(.0185,.193)]],4,(96,46,42),.9);  return np.asarray(im,float)
    if K.FOLK: return np.asarray(im,float)      # the scar belongs to the hero
    layer([[(-.047,.41),(-.0455,.412),(-.036,.335),(-.0375,.333)]],4,(236,190,170),.9)
    layer([[(-.0485,.41),(-.047,.41),(-.0375,.333),(-.0385,.333)]],3,(150,88,76),.7)
    return np.asarray(im,float)
def skin(P,N):
    c=np.ones(P.shape)*C(200,150,122); return mix(c,C(160,104,86),ss(.0,-.9,N[...,2])*.6)

def paint():
    P,N,U,ID=raster(); ok=ID>=0; col=np.zeros((SZ,SZ,3)); FI=face_img()
    L=K.nz([-.35,-.65,.70])
    names=[p['name'] for p in M.parts]; mats=[p['mat'] for p in M.parts]
    for pid in range(len(names)):
        m=ID==pid
        if not m.any() or ONLY and mats[pid] not in ONLY: continue
        p,n,uv,nm,mt=P[m],N[m],U[m],names[pid],mats[pid]; u,v=uv.T; x,y,z=p.T
        n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-9)
        f1=fbm(p,60)-.5; f2=noise(p,420)-.5; one=np.ones(p.shape)
        def folds(sc,amp):   # fake cloth relief lit from above
            e=.006; h=lambda q:fbm(q*C(1,1,.55),sc); return np.clip((h(p)-h(p+K.nz([-.4,-.3,.85])*e))*amp,-.32,.32)
        light=.74+.36*np.clip(n@L,-.7,1)
        if mt=='face':
            t=(z-K.CH)/K.HT; ix=np.clip((x+FW/2)/FW*FS,0,FS-1); iy=np.clip(FS*1.4-(z-FZ)/FW*FS,0,FS*1.4-1)
            fc=np.stack([ndi.map_coordinates(FI[...,k],[iy,ix],order=1) for k in range(3)],-1)
            c=mix(fc,skin(p,n),np.maximum(ss(-.036,-.012,y),0)); light=.90+.14*np.clip(n@L,-.6,1)
            hl=np.interp(abs(x),[0,.022,.034,.075],[.80,.83,.80,.60] if K.MOM else [.93,.88,.735,.66]); c=mix(c,C(30,66,40) if K.DAX else C(*PAL[0]['hair'][0])*1.1,ss(hl-.012,hl+.012,t))
        elif mt=='skin':
            c=skin(p,n); light=.86+.16*np.clip(n@L,-.6,1)
            if nm=='neck': c=mix(c,C(120,72,62),ss(1.50,1.56,z)*.75)
            if K.ALT and nm.startswith('finger'): c=mix(c,C(134,82,68),np.exp(-((v-.28)/.035)**2)*.6+np.exp(-((v-.6)/.035)**2)*.6)
            if K.ALT and not K.MOM and nm.startswith('darm'): c=mix(c,C(150,98,80),np.exp(-((u-.30)/.05)**2)*.25*ss(.3,.5,v)); c=c*(1+.10*f1)[:,None]
            if nm=='ear': c=mix(c,C(158,88,76),np.exp(-((z-(K.CH+K.HT*.44))/.012)**2)*ss(.074,.084,abs(x))*.7)
        elif mt in('hair','pale'):
            a,b=(C(*q) for q in PAL[0]['hair' if mt=='hair' or K.DAX else 'pale'])
            r=np.random.default_rng(pid); st=np.interp(u*46%46,np.arange(47),r.random(47)); st2=np.interp(u*17%17,np.arange(18),r.random(18))
            hi=np.exp(-((v-.42-.08*st2)/.17)**2)
            c=mix(one*a,b,.10+.42*st*st2+.50*hi*(.35+.65*st)); c=mix(c,a*.45,ss(.16,0,v)*.7+ss(.8,1,v)*.15)
            if nm=='spike': c=mix(one*C(15,50,36),C(34,104,66),ss(.0,.55,v)); c=mix(c,C(112,196,122),ss(.50,1,v+.10*(noise(p,120)-.5))*.80); c=mix(c,C(12,40,30),ss(.70,.95,st)*.30*ss(.7,.3,v)); light=.62+.50*np.clip(n@L,-.6,1)
            if nm=='scalp': c=mix(one*a*.75,b,.35*np.sin(np.arctan2(x,-y)*70)**2*noise(p,90))
        elif mt=='dshirt':
            A_,B_,dk=(C(*q) for q in PAL[0]['shirt']); c=mix(one*A_,B_,f1*1.1+.15); c=c*(1+folds(12,4.4 if K.DAX else 3.0)+.10*f2)[:,None]
            if K.KID and (nm=='dshirt' or nm.startswith(('dsleeve','dcuff'))): c=mix(c,C(178,66,54) if PAL[0] is PALS['kid'][0] else C(236,226,200),ss(-.15,.15,np.sin((z if nm=='dshirt' else v*.12)*150))*.9)
            if nm=='dshirt' and K.CAS:
                pk=y<.0; c=mix(c,dk,np.exp(-((np.abs(x)-.015)/.0016)**2)*pk*(z>1.33)*.8+np.exp(-((z-1.33)/.0016)**2)*(abs(x)<.015)*pk*.8)
                for zb in(1.355,1.392,1.429): d=np.hypot(x,z-zb); c=mix(c,C(96,66,46),ss(.0062,.0048,d)*pk)
                c=c*(1+.05*np.sin(x*900))[:,None]
            elif nm=='dshirt' and K.MOM: c=c*(1+.05*np.sin(z*700))[:,None]; c=mix(c,dk,np.exp(-(x/.0016)**2)*(y<0)*.5)
            elif nm=='dshirt':
                pk=(y<.0); c=mix(c,dk,np.exp(-((x-.016)/.0018)**2)*pk*.9); c=mix(c,dk,np.exp(-((x+.016)/.0018)**2)*pk*.45)
                for zb in():      # no buttons on Dax's shirt
                    d=np.hypot(x,z-zb); c=mix(c,C(206,214,196),ss(.0068,.0052,d)*pk); c=mix(c,dk,(ss(.0085,.007,d)-ss(.0068,.0055,d))*pk*.8); c=mix(c,dk,ss(.0016,.001,d)*pk)
                c=mix(c,dk,np.exp(-((np.abs(np.abs(x)-.075)-.030)/.0016)**2)*(z>1.285)*(z<1.345)*(x>0)*pk*.8+np.exp(-((z-1.345)/.0018)**2)*(x>.045)*(x<.105)*pk*.8)
                vv=ss(0,.004,(z-1.398)*.62-np.abs(x))*pk; c=mix(c,C(196,146,118),vv); c=mix(c,dk,np.exp(-(((z-1.398)*.62-np.abs(x)+.002)/.0022)**2)*pk*(z>1.396)*.9)
                c=mix(c,dk,np.exp(-((z-1.352-.012*np.cos(x*22))/.0022)**2)*(y>.0)*.8)
            elif nm.startswith('dcuff'): c=mix(c*.94,dk,np.exp(-((v-.5)/.05)**2)*.35)
            elif nm.startswith('dcollar'): c=mix(c,B_,.25*one[:,0])
        elif mt=='dpants':
            c=one*C(*PAL[0]['pants']); c=c*(1+folds(13,3.6)+.10*f2)[:,None]; sx=np.where(x>0,x-.105,x+.105)
            if nm.startswith('dleg'): c=mix(c,C(*PAL[0]['seam']),np.exp(-(sx/.0035)**2)*(y<0)*(.75 if K.DAX else .0)); c=mix(c,C(*PAL[0]['pants'])*.42,np.exp(-((y-.012)/.003)**2)*(abs(sx)>.02)*.6)
        elif mt in('vest','vlining'):
            if mt=='vest':
                A_,B_=(C(*q) for q in PAL[0]['vest']); c=mix(one*A_,B_,f1*1.2+.2); c=c*(1+folds(12,3.6)+.12*f2)[:,None]; e=np.minimum(u,1-u); c=mix(c,C(206,160,96),np.exp(-((e-.035)/.006)**2)*.9+np.exp(-((v-.06)/.008)**2)*.9); c=mix(c,A_*.45,np.exp(-((np.abs(np.abs(x)-.118)-.034)/.0018)**2)*(z<1.14)*(z>1.045)*(y<.0)*.8+np.exp(-((z-1.14)/.002)**2)*(abs(x)>.084)*(abs(x)<.152)*(y<0)*.8); c=mix(c,A_*.5,np.exp(-((z-1.352)/.0025)**2)*(y>0)*.8)
            else: c=one*C(*PAL[0]['vlin']); c=c*(1+folds(15,3.0)+.1*f2)[:,None]
        elif mt in('mskirt','mhem'):
            A_,B_=(C(*q) for q in PAL[0]['skirt']); c=mix(one*A_,B_,f1*1.1+.2); c=c*(1+.17*np.sin(u*2*np.pi*9)+folds(10,3.0)+.08*f2)[:,None]; zz=z-.125
            if mt=='mskirt': c=mix(c,C(*PAL[0]['trim']),np.exp(-((zz-.075)/.010)**2)*.85+np.exp(-((zz-.105)/.0035)**2)*.8); c=mix(c,C(236,206,150),np.exp(-((zz-.075)/.004)**2)*(np.sin(u*2*np.pi*46)>.1)*.8)
            else: c=c*.6
        elif mt=='apron':
            c=one*C(*PAL[0]['apron']); c=c*(1+folds(13,2.2)+.05*f2)[:,None]; e=np.minimum(u,1-u); tr=C(*PAL[0]['trim'])
            if nm=='apron': c=mix(c,tr,np.exp(-((v-.10)/.012)**2)*.85+np.exp(-((e-.05)/.007)**2)*.75); c=mix(c,tr*.8,np.exp(-((np.abs(x)-.085)/.002)**2)*(z<.90)*(z>.76)*.7+np.exp(-((z-.90)/.0028)**2)*(np.abs(x)<.085)*.8+np.exp(-((z-.76)/.002)**2)*(np.abs(x)<.085)*.7)
            if nm=='bib':
                c=mix(c,tr,np.exp(-((v-.93)/.022)**2)*.8); fl=np.abs(np.hypot(x,z-1.20)-(.012+.008*np.abs(np.cos(3*np.arctan2(z-1.20,x))))); c=mix(c,tr,ss(.0035,.0015,fl)*.85); c=mix(c,C(222,170,70),ss(.0065,.005,np.hypot(x,z-1.20)))
        elif mt=='sash': c=one*C(124,82,186); c=c*(1+folds(30,2.0)+.12*np.sin(v*260))[:,None]
        elif mt=='shade': c=one*C(9,7,15); light=one[:,0]
        elif mt=='glow2': c=one*C(110,206,196)
        elif mt=='dbelt': c=one*C(52,38,34); e=np.minimum(v,1-v); c=mix(c,C(24,18,18),ss(.16,.05,e)); c=c*(1+.3*f1)[:,None]
        elif mt=='band':
            c=one*C(188,30,34); c=c*(1+folds(26,2.6)+.10*f2)[:,None]; e=np.minimum(u,1-u) if nm.startswith('htail') else np.minimum(v,1-v); c=mix(c,C(120,14,22),ss(.10,.03,np.minimum(v,1-v))*.6)
        elif mt=='dshoe':
            SH_=C(*PAL[0]['shoe']); c=one*SH_; c=c*(1+.25*f1)[:,None]; c=mix(c,C(178,150,136),ss(.80,1.,n@K.nz([-.2,-.5,.85]))*(.55 if K.DAX else .22)); c=mix(c,np.minimum(SH_*2.3,255) if K.DAX else SH_*1.35,ss(.35,.9,n@K.nz([.5,-.3,.6]))*.35)
            c=mix(c,C(14,10,12),ss(.016,.012,z)); c=mix(c,C(16,10,12),np.exp(-((y+.128)/.0025)**2)*(z>.018)*.95); c=mix(c,C(112,78,62),np.exp(-((y+.1335)/.0014)**2)*(z>.018)*.7)
            xc=np.abs(np.abs(x)-.110); c=mix(c,C(18,12,14),(np.exp(-((xc-.016)/.0018)**2)+np.exp(-(xc/.0022)**2)*.8)*(y<-.030)*(y>-.092)*(z>.04)*.9)
            c=mix(c,C(128,108,96),(np.sin(y*520)>.55)*(xc<.015)*(y<-.034)*(y>-.090)*(z>.045)*.8)
        elif mt=='shirt':
            c=one*C(52,50,56); c=c*(1+folds(16,3.0))[:,None]; c=c*(1-.16*(np.sin(z*620)>.72)*(z<1.36))[:,None]
            c=mix(c,C(150,142,130),np.exp(-(x/.0028)**2)*(y<0)*.8); c=mix(c,C(30,28,32),ss(1.36,1.365,z)*.5)
        elif mt=='trouser':
            c=one*C(78,71,66); c=c*(1+folds(13,3.4)+.12*f2)[:,None]
            sx=np.where(x>0,x-.1,x+.1); c=mix(c,C(48,42,40),np.exp(-((y-.012)/.0032)**2)*(abs(sx)>.02)*.75)
            c=mix(c,C(126,113,98),np.exp(-((y-.019)/.002)**2)*(abs(sx)>.02)*.6)
            c=mix(c,C(56,48,46),(ss(.66,.665,z)-ss(.75,.755,z))*(y<.0)*.45)
            for zz in(.665,.75): c=mix(c,C(38,33,32),np.exp(-((z-zz)/.003)**2)*(y<0)*.8)
        elif mt=='coat':
            c=one*C(47,60,76); c=mix(c,C(70,85,97),f1*1.2+.2); c=c*(1+folds(11,4.6)+.14*f2)[:,None]
            tr=C(172,136,82); dkc=C(24,30,40)
            if nm.startswith('skirt'):
                front=1-u if 'L' not in nm else u; front=u if 'L' in nm else 1-u
                c=c*(.80+.20*ss(0,.5,v))[:,None]
                c=mix(c,dkc,ss(.072,.066,v)); c=mix(c,tr,np.exp(-((v-.078)/.0075)**2)*.95); c=mix(c,tr*.75,np.exp(-((v-.052)/.003)**2)*(np.sin(u*170)>0)*.7)
                c=mix(c,dkc,ss(.060,.055,front)); c=mix(c,tr,np.exp(-((front-.066)/.007)**2)*.9)
                c=mix(c,dkc,np.exp(-((front-.52)/.007)**2)*.8)
                c=mix(c,C(120,104,84),ss(.30,.0,v)*np.clip(f1*2.2+.1,0,1)*.6)
            elif nm=='jacket':
                ph=np.arctan2(x,-y); c=mix(c,dkc,np.exp(-(ph-np.pi)**2/.0009)*.8+np.exp(-(ph+np.pi)**2/.0009)*.8)
                yk=1.345+.02*np.cos(ph*2); c=mix(c,dkc,np.exp(-((z-yk)/.0032)**2)*.9); c=mix(c,tr,np.exp(-((z-yk-.0075)/.0022)**2)*.65)
                for s in(1,-1): c=mix(c,dkc,np.exp(-((abs(ph-s*1.15))/.018)**2)*(z<1.34)*.7)
                # sound-wave insignia across the back
                wv=1.262+.040*np.sin(x*110)*np.exp(-(x/.05)**2); c=mix(c,C(206,176,116),np.exp(-((z-wv)/(.0050+.006*np.exp(-(x/.05)**2)))**2)*(y>0)*(abs(x)<.11)*.95)
                c=mix(c,C(206,176,116),np.exp(-((abs(np.hypot(x,(z-1.265)))-.105)/.004)**2)*(y>0)*(z<1.335)*.0)
            elif nm.startswith('collar'):
                c=mix(c,dkc,ss(.80,.83,v)); c=mix(c,tr,np.exp(-((v-.79)/.03)**2)*.95)
            elif nm.startswith('sleeve'):
                c=mix(c,dkc,np.exp(-((v-.80)/.012)**2)*.6)
                c=c*(1+.20*np.sin(v*95+3*np.sin(u*6.28))*np.exp(-((v-.66)/.08)**2))[:,None]
        elif mt=='lining':
            c=one*C(136,56,38); c=c*(1+folds(15,3.2)+.10*f2)[:,None]; c=mix(c,C(96,36,28),ss(.1,0,v)*.4)
            if nm.startswith('lapel'): c=mix(c,C(206,156,92),ss(.86,.90,np.where(nm[-1]=='L',u,u))*.9); 
            if nm.startswith('cuff'): c=mix(c,C(206,156,92),np.exp(-((v-.70)/.05)**2)*.8)
        elif mt=='trim': c=one*C(38,48,58)
        elif mt in('leather','grip'):
            c=one*(C(96,62,42) if mt=='leather' else C(60,44,42)); c=c*(1+.5*f1+.35*f2)[:,None]
            if mt=='grip': c=c*(.70+.45*(np.sin(((p-K.GRIP)@K.f0)*300+u*6.28)>-.3))[:,None]
            else:
                e=np.minimum(v,1-v); c=mix(c,C(48,28,22),ss(.10,.03,e)*.8); c=mix(c,C(176,134,92),np.exp(-((e-.20)/.04)**2)*(np.sin(u*260)>.1)*.65)
        elif mt=='boot':
            c=one*C(66,48,42); c=c*(1+folds(20,3.0)+.4*f1+.2*f2)[:,None]
            c=mix(c,C(128,98,76),ss(.4,1,n@K.nz([0,-.6,.8]))*.35*(1+f1)); c=mix(c,C(26,22,22),ss(.020,.016,z)); c=mix(c,C(108,84,64),np.exp(-((z-.0225)/.0022)**2)*.8)
            c=mix(c,C(28,20,20),np.exp(-((y+.098)/.003)**2)*(z>.03)*.8)
            c=mix(c,C(128,110,86),ss(.10,.0,z)*np.clip(f1*2,0,1)*.6)
        elif mt=='glove':
            c=one*C(70,56,50); c=c*(1+.7*f1+.3*f2)[:,None]
            if 'palm' in nm: c=mix(c,C(150,108,66),ss(.62,.68,v)*ss(.92,.88,v)*.8)
            if 'finger' in nm: c=mix(c,C(34,26,24),np.exp(-((v-.28)/.03)**2)*.7+np.exp(-((v-.6)/.03)**2)*.7)
            if 'gaunt' in nm: c=mix(c,C(36,28,26),np.exp(-((np.sin(u*6.28*4))/.18)**2)*.5)
        elif mt in('metal','plate'):
            c=one*C(98,106,114); c=mix(c,C(196,204,206),ss(.1,.95,n@L)*.75+f1*.4); c=mix(c,C(50,56,66),ss(.0,-.7,n@L)*.7)
            sc=np.exp(-((np.sin(p@K.nz([1,.4,.8])*420+6*noise(p,40)))/.05)**2)*(noise(p,55)>.72); c=mix(c,C(224,228,226),sc*.6)
            e=np.minimum(np.minimum(v,1-v)*(1 if mt=='metal' else 1),np.minimum(u,1-u)*1.6)
            c=mix(c,C(184,142,80),ss(.105,.085,e)); c=mix(c,C(48,36,30),np.exp(-((e-.11)/.013)**2)*.85)
        elif mt=='armor':      # old plate: cold steel, pitted, bright worn edges, dark in the seams
            k_=.62 if K.BIG else 1.; c=one*C(96,108,126)*k_; c=mix(c,C(188,204,220)*k_,ss(.0,.95,n@L)*.70+f1*.5); c=mix(c,C(40,48,64)*k_,ss(.1,-.7,n@L)*.75); pit=noise(p,150); c=mix(c,C(58,56,62)*k_,ss(.66,.80,fbm(p,22))*.55); c=c*(1-.18*(pit>.74))[:,None]
            sc=np.exp(-((np.sin(p@K.nz([1,.3,.7])*380+6*noise(p,40)))/.05)**2)*(noise(p,55)>.70); c=mix(c,C(220,232,240)*k_,sc*.6)
            e=np.minimum(np.minimum(v,1-v),np.minimum(u,1-u)*1.6) if not nm.startswith(('gleg','garm','gbody','ghelm')) else np.minimum(v,1-v); c=mix(c,C(206,220,232)*k_,np.exp(-((e-.03)/.03)**2)*.55); c=mix(c,C(30,34,46),np.exp(-((e-.105)/.018)**2)*.70)
            if nm=='gbody' or nm=='gplack': c=mix(c,C(30,34,46),np.exp(-(x/.0022)**2)*(y<0)*.6); c=mix(c,C(150,122,74)*k_,np.exp(-((np.hypot(x*1.0,(z-1.315))-.052)/.0045)**2)*(y<0)*.9+(np.exp(-(x/.005)**2)+np.exp(-((z-1.315)/.005)**2)*(np.abs(x)<.045))*(np.abs(z-1.315)<.045)*(y<0)*(nm=='gbody')*.9)
            if nm=='gvis': c=mix(c,C(16,18,26),((np.abs((np.abs(x)*150)%1.7-.85)<.32)*(np.abs(x)>.016)*(np.abs(x)<.072)*(np.abs(((z-1.565)*62)%1-.5)<.26)*(z>1.565)*(z<1.630)).astype(float)*.95)
            if nm.startswith('gfauld') or nm.startswith('gpaul'): d_=np.abs((u*9)%1-.5); c=mix(c,C(150,122,74)*k_,ss(.12,.08,np.hypot(d_,(v-.72)*3.0))*.8)
        elif mt=='gsteel':
            q=p-K.GRIP; l,e=q@K.f0,q@K.h0; c=mix(one*C(128,142,160),C(236,244,250),ss(.35,.95,np.abs(e)/(.066 if K.BIG else .046))); c=mix(c,C(70,80,98),ss(.012,.006,np.abs(e))*(l<.86)*.8); c=mix(c,C(120,230,226),ss(.0035,.0015,np.abs(e))*(np.sin(l*60)>-.2)*(l<.80)*(l>.2)*.9); c=mix(c,C(84,74,70),ss(.60,.74,fbm(p,16))*.45); light=.92+.12*(n@L)
        elif mt=='horn': c=mix(one*C(46,40,48),C(150,138,132),ss(.1,1,v)); c=c*(1+.14*np.sin(v*70)+.2*f1)[:,None]
        elif mt=='tatter':
            c=mix(one*C(28,36,58),C(52,66,96),f1*1.2+.25); c=c*(1+folds(9,4.0)+.12*np.sin(u*40)+.10*f2)[:,None]; c=mix(c,C(90,112,140),ss(.22,.0,v if nm.startswith('gcape') else 1-v)*.55)
        elif mt=='robe':
            c=mix(one*C(146,18,26),C(190,40,40),f1*1.2+.2); c=c*(1+folds(9,4.6)+(.14*np.sin(u*2*np.pi*9)*(nm=='kskirt'))+.06*f2)[:,None]
            if nm=='kskirt': a_=np.sin(u*2*np.pi*11)*np.sin((z)*34); c=mix(c,C(220,168,84),ss(.86,.93,a_)*.55); c=mix(c,C(224,176,92),np.exp(-((z-.175)/.007)**2)*.9+np.exp(-((z-.200)/.003)**2)*.7)
            if nm.startswith('ksleeve'): c=mix(c,C(224,176,92),np.exp(-((v-.66)/.012)**2)*.8)
        elif mt=='ermine':
            c=mix(one*C(232,226,216),C(255,252,246),f1*1.6+.5); c=c*(.90+.16*noise(p,300)+folds(24,2.4))[:,None]
            q=p*C(1,1,1.0)*21; cell=np.floor(q); fr=q-cell-.5; h_=np.sin(cell@C(12.98,78.23,37.7))*43758.5; h_=h_-np.floor(h_); c=mix(c,C(34,28,32),ss(.20,.10,np.hypot(fr[:,0],np.hypot(fr[:,1],fr[:,2]*.55)))*(h_>.52)*.95)
        elif mt=='gem': c=mix(one*C(150,10,30),C(255,120,130),ss(.3,.95,n@L)); light=.95+.1*(n@L)
        elif mt=='drop': c=mix(one*C(40,110,210),C(200,240,255),ss(-.1,.9,n@L)); light=np.ones(len(p))
        elif mt=='wood': l=(p-K.GRIP)@K.f0; c=mix(one*C(92,58,36),C(158,110,70),.5+.5*np.sin(u*2*np.pi*3+l*30+4*noise(p,20))); c=c*(1+.4*f1+.15*f2)[:,None]; c=mix(c,C(50,30,22),ss(.70,.85,noise(p,34))*.6)
        elif mt=='brass':
            c=one*C(162,120,62); c=mix(c,C(246,214,146),ss(.2,.95,n@L)); c=mix(c,C(82,54,34),ss(.1,-.8,n@L)*.8); c=c*(1+.5*f1)[:,None]
        elif mt in('blade','steel'):
            q=p-K.GRIP; l,e,t=q@K.f0,q@K.h0,q@K.n0
            c=one*C(112,122,132)
            if mt=='blade':
                A=nm=='prongA'; cen=np.interp(l,[.2,.95,1.225],[.036,.030,.019]) if A else np.interp(l,[.2,.6,.925],[-.020,-.018,-.004])
                out=(e-cen)*(1 if A else -1); wd=np.interp(l,[.2,.32,.95,1.225],[.022,.030,.024,.004]) if A else np.interp(l,[.2,.32,.8,.925],[.026,.030,.020,.004])
                c=np.where((out>0)[:,None],mix(C(176,188,196)*one,C(240,246,246),ss(.35,1,out/wd)),mix(C(116,126,138)*one,C(74,84,98),ss(0,-.03,out)))
                gr=.5+.5*np.sin(l*7.5+(1.2 if A else 2.6)); c=c*(.74+.34*gr)[:,None]
                c=c*(1+.09*np.sin(e*2600+6*noise(p,30)))[:,None]
                c=mix(c,C(98,214,206),np.exp(-((out+.013)/.0016)**2)*(l<(.80 if A else .70))*(l>.24)*(np.sin(l*95)>-.55)*.9)
            else: c=c*(.8+.6*noise(p,50))[:,None]; c=mix(c,C(56,64,76),np.exp(-((l-.178)/.004)**2)*.8+np.exp(-((l-.126)/.004)**2)*.8)
            light=.90+.14*(n@L)
        elif mt=='glow':
            q=p-K.G(.152,.008,0); r=np.hypot(q@K.f0,q@K.h0); c=mix(one*C(222,255,246),C(40,168,170),ss(.0,.017,r)); c=mix(c,C(96,68,40),ss(.0185,.0195,r)); light=np.ones(len(p))
        if mt=='skin' or (mt=='face'): sk=C(*PAL[0]['skin']); c=c*(sk if mt=='skin' else 1+(sk-1)*np.clip((c.mean(1)-60)/50,0,1)[:,None])
        col[m]=np.clip(c*light[:,None],0,255)
    return col,ok,ID
def bleed(img,ok,n=6):
    idx=ndi.distance_transform_edt(~ok,return_distances=False,return_indices=True); return img[tuple(idx)]
