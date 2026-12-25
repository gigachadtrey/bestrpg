"""Hand-written tiling textures for the house, the town and the trail. python3 source/tex.py outdir"""
import numpy as np,sys,os
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as ndi
C=lambda *a:np.array(a,float)
def pn(n,c,seed,order=3):
    g=np.random.default_rng(seed).random((c,c)); k=np.arange(n)*c/n; return ndi.map_coordinates(g,np.meshgrid(k,k,indexing='ij'),order=order,mode='grid-wrap')
def fb(n,c,seed): return (pn(n,c,seed)+.5*pn(n,c*2,seed+1)+.25*pn(n,c*4,seed+2)+.125*pn(n,min(c*8,n),seed+3))/1.875-.5
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def relief(h,k=1.): return (np.roll(h,2,0)-np.roll(h,-2,0))*-k+(np.roll(h,2,1)-np.roll(h,-2,1))*-k*.6      # lit from upper left
def cells(n,pts,jit=None):   # periodic voronoi: nearest, second nearest, id
    from scipy.spatial import cKDTree
    P=np.concatenate([pts+np.array([a,b]) for a in(-1,0,1) for b in(-1,0,1)]); y,x=np.mgrid[0:n,0:n]/n; d,i=cKDTree(P).query(np.stack([y,x],-1).reshape(-1,2),k=2); return d[:,0].reshape(n,n),d[:,1].reshape(n,n),(i[:,0]%len(pts)).reshape(n,n)
N=512; Y,X=np.mgrid[0:N,0:N]/N; T={}
def out(name,c,q=86): T[name]=np.clip(c,0,255)
# lime plaster: trowel marks, stains, hairline cracks, a few patches fallen to brick
h=fb(N,5,1); c=mix(np.ones((N,N,3))*C(222,204,170),C(238,226,200),h*2+.5); c=mix(c,C(178,152,122),ss(.10,.32,fb(N,3,9))*.45); c=c*(1+relief(fb(N,14,5),2.2)+.05*(pn(N,170,4)-.5))[...,None]
cr=np.abs(fb(N,4,30)); c=mix(c,C(134,108,86),ss(.0035,.0,cr)*ss(.02,.16,fb(N,3,31))*.8); out('plaster',c)
# rubble stone wall
def stones(n,rows,seed,a,b,mor,gap=.012,wob=.012):
    r=np.random.default_rng(seed); c=np.ones((n,n,3))*mor; H=np.zeros((n,n)); wx=(fb(n,8,seed+5))*wob*2; wy=(fb(n,8,seed+6))*wob*2; y=(Y+wy)%1; x0=(X+wx)
    ys=np.cumsum(r.uniform(.8,1.25,rows)); ys=np.r_[0,ys/ys[-1]]
    for i in range(rows):
        m=int(r.integers(3,6)); xs=np.cumsum(r.uniform(.6,1.4,m)); xs=np.r_[0,xs/xs[-1]]+r.random()
        for j in range(m):
            w=xs[j+1]-xs[j]; u=((x0-xs[j])%1); inx=u<w; e=np.minimum(np.minimum(u,w-u),np.minimum(y-ys[i],ys[i+1]-y)*.9); q=ss(gap*.6,gap*1.9,e)*inx*(y>=ys[i])*(y<ys[i+1]); t=r.random(); col=a*(1-t)+b*t; col=col*r.uniform(.88,1.12); c=mix(c,col,q); H=np.maximum(H,q*(.7+.3*ss(0,.05,e)))
    return c,H
c,H=stones(N,6,3,C(146,136,126),C(184,170,150),C(96,86,80)); f=fb(N,16,8); c=c*(1+relief(H,.22)+f*.5)[...,None]; c=mix(c,C(108,122,74),ss(.12,.30,fb(N,4,12))*.40); out('stone',c)
# cobbles
r=np.random.default_rng(4); G=11; pts=np.array([((i+.5+r.uniform(-.24,.24))/G,(j+.5*(i%2)+.25+r.uniform(-.22,.22))/G%1) for i in range(G) for j in range(G)]); d1,d2,ii=cells(N,pts); e=d2-d1; H=ss(.004,.040,e); tn=r.random(len(pts))[ii]; c=mix(np.ones((N,N,3))*C(148,136,126),C(190,176,156),tn); c=mix(c,C(136,142,150),(r.random(len(pts))[ii]>.76)*.7); c=c*(1+relief(H,.20)+fb(N,24,3)*.4)[...,None]; c=mix(C(88,80,66)*np.ones_like(c),c,ss(.004,.018,e)); c=mix(c,C(104,122,66),ss(.05,.25,fb(N,5,17))*(1-H)*.9); out('cobble',c)
# roof: overlapping rounded clay tiles, neutral so each roof takes its own colour
R_,K_=8,10; c=np.zeros((N,N,3)); H=np.zeros((N,N)); r=np.random.default_rng(6); v=Y*R_; row=np.floor(v).astype(int); fv=v-row; uu=X*K_+.5*(row%2); col=np.floor(uu).astype(int)%K_; fu=uu-np.floor(uu); tone=r.uniform(.78,1.12,(R_,K_))[row%R_,col]; hue=r.random((R_,K_))[row%R_,col]
edge=1-.16*(1-np.sqrt(np.clip(1-(2*fu-1)**2,0,1))); lit=.80+.34*np.sin(np.pi*np.clip(fu,0,1))**.6; sh=ss(0,.22,fv); c=np.ones((N,N,3))*C(196,190,188); c=mix(c,C(224,206,190),hue*.8); c=c*(tone*lit*(.60+.40*sh)*(1-.10*fv))[...,None]; c=c*(1-.55*(fv>edge)*1.)[...,None]; c=c*(1-.45*np.exp(-(np.minimum(fu,1-fu)/.035)**2))[...,None]; c=c*(1+fb(N,20,3)*.5)[...,None]; c=mix(c,C(120,134,96),ss(.14,.30,fb(N,4,21))*.5); out('roof',c)
def wood(n,boards,seed,a,b,gapc,vert=True,knots=True):
    r=np.random.default_rng(seed); U,W=(X,Y) if vert else (Y,X); k=np.floor(U*boards).astype(int)%boards; f=U*boards-np.floor(U*boards); off=r.random(boards)[k]
    g=ndi.map_coordinates(r.random((8,96)),[((W+off)*8)%8,(U*96)],order=1,mode='grid-wrap'); g2=ndi.map_coordinates(r.random((4,240)),[((W+off)*4)%4,(U*240)],order=1,mode='grid-wrap')
    t=.55*g+.45*g2; c=mix(np.ones((n,n,3))*a,b,t); c=c*r.uniform(.82,1.14,boards)[k][...,None]
    if knots:
        for _ in range(boards):
            kx=(r.integers(boards)+.5+r.uniform(-.2,.2))/boards; ky=r.random(); du=(U-kx+.5)%1-.5; dw=((W-ky+.5)%1-.5)*.45; d=np.hypot(du,dw); c=mix(c,a*.45,ss(.016,.006,d)*.9); c=mix(c,a*.65,(np.sin(d*420)>.2)*ss(.045,.012,d)*.5)
    e=np.minimum(f,1-f); c=c*(.80+.20*ss(.0,.10,e))[...,None]; c=mix(c,gapc,ss(.030,.012,e)); c=mix(c,np.minimum(b*1.12,255),np.exp(-((f-.07)/.02)**2)*.35); return c
out('plank',wood(N,6,11,C(126,86,56),C(178,130,88),C(48,30,24))); out('floor',wood(N,7,12,C(118,72,44),C(172,114,70),C(42,24,18),vert=False)); out('beam',wood(N,1,13,C(82,54,40),C(126,88,62),C(52,34,28),vert=True,knots=False)*(1+fb(N,10,3)[...,None]*.4))
# ground
g=fb(N,6,40); c=mix(np.ones((N,N,3))*C(84,116,50),C(122,152,66),g*1.6+.5); r=np.random.default_rng(9); im=Image.new('RGB',(N,N)); im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); d=ImageDraw.Draw(im)
for i in range(7000):
    x,y=r.random(2)*N; l=r.uniform(6,17); a=r.uniform(-.7,.7); q=r.random(); co=tuple(int(v) for v in (C(60,92,40)*(1-q)+C(158,184,84)*q)); 
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if -20<x+ox<N+20 and -20<y+oy<N+20: d.line([(x+ox,y+oy),(x+ox+np.sin(a)*l,y+oy-np.cos(a)*l)],fill=co,width=2 if q>.6 else 1)
c=np.asarray(im,float); out('grass',ndi.gaussian_filter(c,(.5,.5,0),mode='wrap')*.97)
g=fb(N,5,50); c=mix(np.ones((N,N,3))*C(142,112,80),C(182,150,110),g*1.6+.5); c=c*(1+relief(fb(N,18,52),1.4)+.10*(pn(N,200,3)-.5))[...,None]; pts=r.random((150,2)); d1,d2,ii=cells(N,pts); sz=r.uniform(.002,.016,150)[ii]; st=ss(sz,sz*.6,d1); c=mix(c,C(176,164,146)*np.ones_like(c)*(.8+.4*r.random(150)[ii])[...,None],st*.9); c=c*(1+relief(st,.18))[...,None]; out('dirt',c)
g=fb(N,4,60); g2=np.abs(fb(N,6,63)); st=pn(N,3,66)+np.sin((Y*7+fb(N,3,67)*2.2)*2*np.pi)*.18; c=mix(np.ones((N,N,3))*C(112,102,104),C(168,154,146),st*.9+g*.8); c=mix(c,C(70,62,70),ss(.03,.0,g2)*.7); c=c*(1+relief(g+.6*st+g2,1.0)+fb(N,30,68)*.35)[...,None]; out('rock',c)
g=fb(N,4,70); c=mix(np.ones((N,N,3))*C(206,206,230),C(250,246,250),g*1.5+.6); c=c*(1+relief(fb(N,8,71),.9))[...,None]; c[r.random((N,N))>.9985]=255; out('snow',c)
c=mix(np.ones((N,N,3))*C(84,62,50),C(142,112,88),ndi.map_coordinates(np.random.default_rng(3).random((10,46)),[(Y*10)%10,(X*46+fb(N,5,80)*5)%46],order=1,mode='grid-wrap')); c=c*(1+relief(pn(N,40,81),.4))[...,None]; out('bark',c)
def sand(a,b,dots):
    g=fb(N,4,90); rp=np.sin((Y*11+fb(N,4,91)*3.0+fb(N,9,92)*.7)*2*np.pi); c=mix(np.ones((N,N,3))*C(*a),C(*b),g*1.3+.5+.10*rp); c=c*(1+relief(fb(N,16,93)+.10*rp,.55)+.07*(pn(N,240,94)-.5))[...,None]; q=np.random.default_rng(95).random((N,N)); c[q>1-dots]*=.80; c[q<dots]=np.minimum(c[q<dots]*1.10,255); return c
out('sand',sand((214,190,148),(240,222,184),.004)); out('wetsand',sand((150,124,94),(176,150,114),.002))
# leaf masses: many small leaves, dark gaps
def leaves(seed,n,cols,bg,l0,l1,alpha=False):
    r=np.random.default_rng(seed); im=Image.new('RGBA',(N,N),(*bg,0 if alpha else 255)); d=ImageDraw.Draw(im)
    for i in range(n):
        q=i/n; x,y=r.random(2)*N
        if alpha:
            a=r.random()*6.283; rr=np.sqrt(r.random())*N*.40*(1-.25*np.sin(a*3+1)**2); x,y=N/2+rr*np.cos(a),N/2+rr*np.sin(a)
        l=r.uniform(l0,l1); a=r.random()*6.283; b=l*r.uniform(.42,.6); k=np.clip(q*.9+r.uniform(-.15,.2),0,1); co=tuple(int(v) for v in (C(*cols[0])*(1-k)+C(*cols[1])*k))+(255,)
        p=[(l*np.cos(t)*(1 if np.cos(t)<0 else 1.25),b*np.sin(t)) for t in np.linspace(0,6.283,9)[:-1]]; p=[(x+u*np.cos(a)-v*np.sin(a),y+u*np.sin(a)+v*np.cos(a)) for u,v in p]
        for ox in((0,) if alpha else (-N,0,N)):
            for oy in((0,) if alpha else (-N,0,N)):
                if -30<x+ox<N+30 and -30<y+oy<N+30: d.polygon([(u+ox,v+oy) for u,v in p],fill=co)
    return np.asarray(im,float)
out('leaf',leaves(5,2600,((40,66,36),(150,176,74)),(28,48,30),9,17)[...,:3]); T['leafc']=leaves(6,150,((58,88,42),(162,186,82)),(70,100,48),15,25,True)
im=Image.new('RGBA',(N,N),(80,120,50,0)); d=ImageDraw.Draw(im); r=np.random.default_rng(12)      # tuft of grass with a few flowers, for cards
for i in range(90):
    x=r.uniform(40,N-40); l=r.uniform(150,400)*(1-abs(x/N-.5)*1.1); b=r.uniform(-90,90); q=r.random(); co=tuple(int(v) for v in (C(66,100,42)*(1-q)+C(164,190,88)*q))+(255,); w=r.uniform(5,10); d.polygon([(x-w,N),(x+w,N),(x+b*.45+w*.7,N-l*.6),(x+b,N-l),(x+b*.45-w*.7,N-l*.6)],fill=co)
for i in range(9):
    x=r.uniform(90,N-90); y=r.uniform(130,300); s_=r.uniform(15,22)
    for k in range(5): a=k*1.2566; d.ellipse([x+np.cos(a)*s_*.8-s_*.62,y+np.sin(a)*s_*.8-s_*.62,x+np.cos(a)*s_*.8+s_*.62,y+np.sin(a)*s_*.8+s_*.62],fill=(248,240,230,255))
    d.ellipse([x-s_*.42,y-s_*.42,x+s_*.42,y+s_*.42],fill=(240,186,70,255))
T['tuft']=np.asarray(im,float)
# metal, cloth, hay, water, blossom
c=mix(np.ones((N,N,3))*C(142,92,60),C(206,146,96),fb(N,4,90)*1.4+.5); c=mix(c,C(98,156,138),ss(.10,.28,fb(N,5,91))*.75); c=c*(1+.05*(pn(N,120,92)-.5)+relief(fb(N,10,93),.6))[...,None]
for q in(0,.5): c=mix(c,C(84,54,42),np.exp(-((Y-q-.02)/.008)**2)*.8); 
rv=np.hypot(((X*8)%1-.5)/8,((Y*2)%1-.10)/2); c=mix(c,C(232,184,132),ss(.010,.007,rv)); out('copper',c)
c=mix(np.ones((N,N,3))*C(62,60,68),C(104,102,110),fb(N,6,95)*1.3+.4); c=mix(c,C(120,76,54),ss(.16,.34,fb(N,5,96))*.5); out('iron',c)
c=np.ones((N,N,3))*C(232,222,204); c=c*(1+.05*np.sin(X*N*.8)+.05*np.sin(Y*N*.8)+relief(fb(N,5,97),.9))[...,None]; out('cloth',c)
c=np.where((np.floor(X*8)%2>0)[...,None],C(232,220,196),C(178,66,52)*np.ones((N,N,3))); c=c*(1+.05*np.sin(Y*N*.8)+relief(fb(N,5,98),.8))[...,None]; out('stripe',c)
im=Image.new('RGB',(N,N),(150,112,56)); d=ImageDraw.Draw(im)
for i in range(3800):
    x,y=r.random(2)*N; a=r.normal(0,.5); l=r.uniform(20,60); q=r.random(); co=tuple(int(v) for v in (C(146,106,50)*(1-q)+C(236,204,120)*q))
    for ox in(-N,0,N): d.line([(x+ox,y),(x+ox+l*np.cos(a),y+l*np.sin(a))],fill=co,width=2)
out('hay',np.asarray(im,float))
d1,d2,ii=cells(N,np.random.default_rng(14).random((46,2))); e=d2-d1; c=mix(np.ones((N,N,3))*C(48,112,126),C(86,156,160),fb(N,4,15)*1.4+.5); c=mix(c,C(200,236,228),np.exp(-(e/.010)**2)*.55); out('water',c)
im=Image.new('RGB',(N,N),(58,92,44)); d=ImageDraw.Draw(im)
for i in range(520):
    x,y=r.random(2)*N; s_=r.uniform(9,15); q=r.random(); co=[(236,96,92),(248,206,96),(244,236,226),(206,120,186)][int(q*4)]
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            for k in range(5): a=k*1.2566+q*6; d.ellipse([x+ox+np.cos(a)*s_*.8-s_*.6,y+oy+np.sin(a)*s_*.8-s_*.6,x+ox+np.cos(a)*s_*.8+s_*.6,y+oy+np.sin(a)*s_*.8+s_*.6],fill=co)
            d.ellipse([x+ox-4,y+oy-4,x+ox+4,y+oy+4],fill=(250,220,120))
out('bloom',np.asarray(im,float))
c=np.ones((N,N,3))*C(98,122,116); q=np.minimum(np.abs(((X*4)%1)-.5),np.abs(((Y*4)%1)-.5)); c=c*(1+relief(fb(N,5,99),.5))[...,None]
dx=((X*4)%1-.5); dy=((Y*4+.5*(np.floor(X*4)%2))%1-.5); a=np.arctan2(dy,dx); rr=np.hypot(dx,dy); c=mix(c,C(206,190,140),ss(.02,-.01,rr-(.16+.08*np.cos(4*a)))*.75); c=mix(c,C(176,96,70),ss(.05,.03,rr)*.9); c=mix(c,C(134,152,140),np.exp(-(((X*4)%1-.0)/.02)**2)*.9+np.exp(-(((X*4)%1-1)/.02)**2)*.9); out('paper',c)
# ---------------------------------------------------------------- one-off pictures share an atlas (8 x 8 cells of 128)
A=Image.new('RGB',(1024,1024),(90,70,60)); ART={}
def art(name,cx,cy,w,h,f):
    W,H_=w*128,h*128; im=Image.new('RGB',(W*2,H_*2)); f(ImageDraw.Draw(im),W*2,H_*2,im); im=im.resize((W,H_),Image.LANCZOS); a=np.asarray(im,float); a=a*(1+.10*(ndi.zoom(np.random.default_rng(cx+9*cy).random((H_//16+1,W//16+1)),16,order=1)[:H_,:W]-.5))[...,None]; A.paste(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),(cx*128,cy*128)); ART[name]=((cx*128+1.5)/1024,(cy*128+1.5)/1024,(cx*128+W-1.5)/1024,(cy*128+H_-1.5)/1024)
def boards(d,W,H,n,a,b):
    r=np.random.default_rng(W+n)
    for i in range(n):
        q=r.random(); c=tuple(int(x) for x in (C(*a)*(1-q)+C(*b)*q)); d.rectangle([i*W/n,0,(i+1)*W/n,H],fill=c)
        for _ in range(16): x=(i+r.random())*W/n; d.line([(x,r.random()*H),(x+r.uniform(-3,3),r.random()*H)],fill=tuple(int(v*.86) for v in c),width=2)
        d.line([(i*W/n,0),(i*W/n,H)],fill=(40,24,20),width=5)
def door(d,W,H,im,a=(126,70,44),b=(158,94,58)):
    boards(d,W,H,5,a,b)
    for y in(.12,.52,.86): d.rectangle([0,H*y,W,H*(y+.055)],fill=(70,62,66)); [d.ellipse([W*x-6,H*(y+.0275)-6,W*x+6,H*(y+.0275)+6],fill=(172,166,160)) for x in(.08,.3,.5,.7,.92)]
    d.rectangle([W*.30,H*.20,W*.70,H*.42],fill=(48,32,28)); d.rectangle([W*.34,H*.215,W*.66,H*.405],fill=(246,196,112)); d.line([(W*.5,H*.2),(W*.5,H*.42)],fill=(48,32,28),width=9); d.line([(W*.3,H*.31),(W*.7,H*.31)],fill=(48,32,28),width=9)
    d.ellipse([W*.80,H*.60,W*.90,H*.65],fill=(222,178,96)); d.ellipse([W*.82,H*.608,W*.86,H*.628],fill=(255,240,200)); d.rectangle([0,0,W-1,H-1],outline=(46,28,24),width=8)
art('door',0,0,1,2,door); art('doorblue',1,0,1,2,lambda d,W,H,im:door(d,W,H,im,(56,86,104),(80,114,130))); art('doorgreen',2,0,1,2,lambda d,W,H,im:door(d,W,H,im,(66,92,62),(92,120,80)))
def window(d,W,H,im,lit=True):
    for y in range(H): t=y/H; d.line([(0,y),(W,y)],fill=tuple(int(v) for v in ((C(255,226,150)*(1-t)+C(236,150,78)*t) if lit else (C(150,186,204)*(1-t)+C(84,112,134)*t))))
    if lit: d.polygon([(0,0),(W*.34,0),(W*.10,H*.8),(0,H)],fill=(214,120,84)); d.polygon([(W,0),(W*.66,0),(W*.90,H*.8),(W,H)],fill=(214,120,84))
    else: d.polygon([(W*.1,0),(W*.4,0),(0,H*.7),(0,H*.25)],fill=(196,220,228)); d.polygon([(W*.75,H*.2),(W*.9,H*.2),(W*.45,H*.9),(W*.3,H*.9)],fill=(172,204,216))
    for x in(0,.5,1): d.rectangle([W*x-9,0,W*x+9,H],fill=(92,62,46))
    for y in(0,.36,.68,1): d.rectangle([0,H*y-7,W,H*y+7],fill=(92,62,46))
art('winlit',3,0,1,1,window); art('win',3,1,1,1,lambda d,W,H,im:window(d,W,H,im,False))
def bookrow(d,W,H,im):
    r=np.random.default_rng(7); d.rectangle([0,0,W,H],fill=(38,24,20))
    for s in range(3):
        x=6; y0=H*s/3; y1=H*(s+1)/3
        while x<W-14:
            w=r.integers(12,30); hh=r.uniform(.62,.9)*(y1-y0); c=[(140,56,48),(58,86,104),(176,140,78),(82,104,74),(106,66,92),(196,182,152)][r.integers(6)]; d.rectangle([x,y1-hh-10,x+w,y1-10],fill=c); d.line([(x+3,y1-hh-8),(x+3,y1-12)],fill=tuple(min(255,int(v*1.3)) for v in c),width=3); d.rectangle([x,y1-hh*.75-10,x+w,y1-hh*.68-10],fill=(226,190,110)); x+=w+2+(r.random()>.85)*24
        d.rectangle([0,y1-10,W,y1],fill=(124,84,56))
art('books',4,0,2,2,bookrow)
def rug(d,W,H,im):
    d.rectangle([0,0,W,H],fill=(148,54,46))
    for i,c in((14,(226,186,112)),(24,(58,72,92)),(56,(226,186,112)),(64,(166,66,52))): d.rectangle([i,i,W-i,H-i],fill=c)
    for k in range(5):
        x=W*(k+.5)/5; s=52
        for q,c in((1,(58,72,92)),(.72,(226,186,112)),(.42,(148,54,46))): d.polygon([(x-s*q,H/2),(x,H/2-s*1.7*q),(x+s*q,H/2),(x,H/2+s*1.7*q)],fill=c)
    for x in range(30,W-20,24): d.ellipse([x-5,34,x+5,44],fill=(226,186,112)); d.ellipse([x-5,H-44,x+5,H-34],fill=(226,186,112))
art('rug',0,2,3,2,rug)
def quilt(d,W,H,im):
    r=np.random.default_rng(3); P=[(66,96,116),(196,176,138),(150,70,56),(92,122,110),(214,196,164),(178,120,70)]
    for i in range(6):
        for j in range(6): x,y=W*i/6,H*j/6; a,b=P[r.integers(6)],P[r.integers(6)]; d.rectangle([x,y,x+W/6,y+H/6],fill=a); d.polygon([(x,y),(x+W/6,y),(x+W/12,y+H/12)],fill=b); d.polygon([(x,y+H/6),(x+W/6,y+H/6),(x+W/12,y+H/12)],fill=b); d.rectangle([x,y,x+W/6,y+H/6],outline=(236,226,200),width=3)
art('quilt',3,2,2,2,quilt)
def portrait(d,W,H,im):
    d.rectangle([0,0,W,H],fill=(120,82,44)); d.rectangle([14,14,W-14,H-14],fill=(206,162,88)); d.rectangle([26,26,W-26,H-26],fill=(96,112,120)); d.polygon([(26,H-60),(W*.4,H*.38),(W*.6,H*.6),(W*.75,H*.45),(W-26,H-60)],fill=(150,164,174)); d.polygon([(W*.33,H*.46),(W*.4,H*.38),(W*.47,H*.46)],fill=(244,244,248))
    for x,c,h in((.40,(50,66,86),1),(.62,(124,60,74),.92)): d.ellipse([W*x-20,H*(1-.52*h)-22,W*x+20,H*(1-.52*h)+22],fill=(222,176,146)); d.pieslice([W*x-24,H*(1-.52*h)-30,W*x+24,H*(1-.52*h)+20],180,360,fill=(34,42,54)); d.polygon([(W*x-34,H-26),(W*x-24,H*(1-.38*h)),(W*x+24,H*(1-.38*h)),(W*x+34,H-26)],fill=c)
art('portrait',5,2,1,1,portrait)
def maprect(d,W,H,im):
    d.rectangle([0,0,W,H],fill=(222,200,152)); d.polygon([(W*.1,H*.7),(W*.3,H*.25),(W*.42,H*.45),(W*.6,H*.15),(W*.9,H*.7)],fill=(178,152,112)); d.line([(W*.2,H*.9),(W*.4,H*.75),(W*.5,H*.8),(W*.6,H*.5),(W*.6,H*.2)],fill=(168,50,42),width=7); d.line([(0,H*.82),(W*.4,H*.86),(W,H*.74)],fill=(82,124,140),width=9); d.rectangle([4,4,W-4,H-4],outline=(132,96,60),width=6)
    for x,y in((.18,.9),(.24,.86),(.3,.92)): d.rectangle([W*x,H*y-14,W*x+14,H*y],fill=(120,62,48))
art('map',6,0,2,1,maprect)
def sign(ch):
    def f(d,W,H,im):
        boards(d,W,H,3,(150,104,64),(176,126,80)); d.rectangle([4,4,W-4,H-4],outline=(70,44,34),width=10); k=(250,230,186)
        if ch=='inn': d.ellipse([W*.56,H*.22,W*.84,H*.72],fill=k); d.ellipse([W*.50,H*.16,W*.76,H*.62],fill=(158,110,68)); d.rectangle([W*.16,H*.56,W*.62,H*.70],fill=k); d.rectangle([W*.16,H*.40,W*.22,H*.80],fill=k)
        if ch=='shop': d.rectangle([W*.42,H*.18,W*.58,H*.34],fill=k); d.polygon([(W*.42,H*.34),(W*.58,H*.34),(W*.76,H*.76),(W*.70,H*.84),(W*.30,H*.84),(W*.24,H*.76)],fill=k); d.rectangle([W*.32,H*.60,W*.68,H*.66],fill=(170,60,50))
        if ch=='smith': d.polygon([(W*.14,H*.40),(W*.78,H*.40),(W*.86,H*.34),(W*.80,H*.54),(W*.60,H*.58),(W*.60,H*.68),(W*.74,H*.80),(W*.28,H*.80),(W*.42,H*.68),(W*.42,H*.56),(W*.24,H*.52)],fill=k)
        if ch=='mount': d.polygon([(W*.10,H*.82),(W*.44,H*.22),(W*.60,H*.50),(W*.70,H*.38),(W*.92,H*.82)],fill=k); d.polygon([(W*.36,H*.36),(W*.44,H*.22),(W*.52,H*.36),(W*.44,H*.42)],fill=(140,176,190))
    return f
for i,n in enumerate(('inn','shop','smith','mount')): art(n,6+i%2,1+i//2,1,1,sign(n))
def clock(d,W,H,im):
    d.rectangle([0,0,W,H],fill=(104,66,44)); d.ellipse([18,18,W-18,H-18],fill=(208,166,96)); d.ellipse([32,32,W-32,H-32],fill=(244,234,206))
    for k in range(12): a=k*np.pi/6; d.line([(W/2+np.sin(a)*76,H/2-np.cos(a)*76),(W/2+np.sin(a)*90,H/2-np.cos(a)*90)],fill=(60,40,34),width=6)
    d.line([(W/2,H/2),(W/2-40,H/2-24)],fill=(40,28,26),width=9); d.line([(W/2,H/2),(W/2+4,H/2-74)],fill=(40,28,26),width=6)
art('clock',5,3,1,1,clock)
def stove(d,W,H,im):
    d.rectangle([0,0,W,H],fill=(58,56,64)); d.rectangle([22,40,W-22,H-70],fill=(40,38,44),outline=(110,108,116),width=6)
    for y in range(H-150,60,-1): t=(y-60)/(H-210); d.line([(40,y),(W-40,y)],fill=tuple(int(v) for v in (C(255,214,110)*t+C(206,66,34)*(1-t))))
    for x in range(56,W-40,28): d.rectangle([x,52,x+9,H-140],fill=(44,42,48))
    d.ellipse([W*.44,H-54,W*.56,H-28],fill=(206,162,92))
art('stove',6,3,1,1,stove)
art('drawer',7,3,1,1,lambda d,W,H,im:[boards(d,W,H,1,(140,94,60),(152,104,66))]+[(d.rectangle([12,H*k/3+10,W-12,H*(k+1)/3-10],fill=(166,116,74),outline=(84,54,40),width=6),d.ellipse([W/2-11,H*(k+.5)/3-11,W/2+11,H*(k+.5)/3+11],fill=(222,180,104))) for k in range(3)])
art('wardrobe',0,4,1,2,lambda d,W,H,im:(boards(d,W,H,1,(112,70,48),(120,76,52)),[d.rectangle([24,H*a,W-24,H*b],fill=(142,92,60),outline=(66,40,32),width=8) for a,b in((.04,.46),(.52,.96))],[d.arc([44,H*a,W-44,H*b],0,360,fill=(196,146,90),width=6) for a,b in((.12,.38),(.62,.88))]))
def food(c1,c2):
    def f(d,W,H,im):
        r=np.random.default_rng(c1[0]); d.rectangle([0,0,W,H],fill=(84,54,38))
        for i in range(150): x,y=r.random(2)*W; q=r.random(); c=tuple(int(v) for v in (C(*c1)*(1-q)+C(*c2)*q)); d.ellipse([x-22,y-22,x+22,y+22],fill=tuple(int(v*.7) for v in c)); d.ellipse([x-20,y-22,x+16,y+14],fill=c); d.ellipse([x-12,y-14,x-4,y-6],fill=tuple(min(255,int(v*1.25+20)) for v in c))
    return f
for i,(n,a,b) in enumerate((('apple',(186,50,42),(214,96,52)),('green',(96,140,62),(140,176,84)),('gold',(224,160,60),(240,196,98)),('bread',(182,120,66),(214,158,94)))): art(n,1+i,4,1,1,food(a,b))
# ---- snowy pines. 'bough': one branch seen from above, base at the bottom edge, tip at the top; left half with snow on it, right half bare (its underside). 'pine': dense dark needles for the core of the tree
def bough():
    K=3; W,H=256*K,512*K; r=np.random.default_rng(77); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im); tw=[]
    hw=lambda q:W*.45*np.clip(np.sin(np.pi*np.clip(q*.86+.10,0,1))**.75,0,1)*(1-.25*q)        # half width along the branch, q=0 base, 1 tip
    y=lambda q:H*(.985-.955*q)
    for q in np.linspace(.02,.97,25):
        for s in(-1,1):
            L=hw(q)*r.uniform(.80,1.08); a=np.radians(r.uniform(38,52)); tw.append((W/2,y(q),W/2+s*L*np.cos(a*.75),y(q)-L*np.sin(a)*.75,q))
    r.shuffle(tw); tw=sorted(tw,key=lambda t:t[4]+r.uniform(-.06,.06))
    def needles(x0,y0,x1,y1,n,ln,lo):
        a=np.arctan2(y1-y0,x1-x0)
        for i in range(n):
            t=(i+r.random())/n; x=x0+(x1-x0)*t; y_=y0+(y1-y0)*t; s=1 if i%2 else -1; b=a+s*np.radians(r.uniform(28,58)); l=ln*r.uniform(.7,1.15)*(1-.35*t); k=np.clip(lo+r.uniform(0,.75),0,1); c=C(22,44,38)*(1-k)+C(92,128,92)*k; d.line([(x,y_),(x+l*np.cos(b),y_+l*np.sin(b))],fill=(*[int(v) for v in c],255),width=int(2.3*K))
    for x0,y0,x1,y1,q in tw:
        d.line([(x0,y0),(x1,y1)],fill=(58,48,40,255),width=int(2.2*K)); n=int(np.hypot(x1-x0,y1-y0)/(1.35*K)); needles(x0,y0,x1,y1,n,17*K,0); needles(x0,y0,x1,y1,n//2,14*K,.25)
    d.line([(W/2,H),(W/2,y(.95))],fill=(70,56,44,255),width=int(4*K)); needles(W/2,y(0),W/2,y(1),420,17*K,.15)
    bare=np.asarray(im.resize((256,512),Image.LANCZOS),float)
    # snow lies along the twigs in soft lumps, thicker toward the middle of the branch, needles stick out at the edge
    sn=Image.new('L',(W,H),0); e=ImageDraw.Draw(sn)
    for x0,y0,x1,y1,q in tw:
        for t in np.arange(.04,.80,.075):
            if r.random()<.20+.35*t: continue
            w=K*r.uniform(5.5,11)*(1-.45*t)*(1-.35*q); x=x0+(x1-x0)*t+r.normal(0,2*K); y_=y0+(y1-y0)*t+r.normal(0,2*K); e.ellipse([x-w*1.15,y_-w*.8,x+w*1.15,y_+w*.8],fill=255)
    for q in np.linspace(.0,.95,34): w=K*r.uniform(5,10)*(1-.45*q); e.ellipse([W/2-w,y(q)-w,W/2+w,y(q)+w],fill=255)
    m=np.asarray(sn.resize((256,512),Image.LANCZOS),float)/255; hgt=ndi.gaussian_filter(m,3.2); m=np.clip(m*1.1-.05,0,1); li=np.clip(.80+(np.roll(hgt,3,0)-np.roll(hgt,-3,0))*-.55+(np.roll(hgt,3,1)-np.roll(hgt,-3,1))*-.30+.16*hgt,.55,1.05)[...,None]
    snow=C(168,184,222)*(1-li)+C(250,251,255)*li; sh=np.clip(ndi.gaussian_filter(np.roll(m,5,0),3)*1.2,0,1)[...,None]; a=bare[...,3:]; low=bare[...,:3]*(1-.45*sh)
    top=np.concatenate([low*(1-m[...,None])+snow*m[...,None],np.maximum(a,m[...,None]*255)],-1); bare=np.concatenate([bare[...,:3]*.62,a],-1); o=np.concatenate([top,bare],1)
    # colour under the holes, so no dark or white rim appears from afar
    al=o[...,3]>128; ix=ndi.distance_transform_edt(~al,return_distances=False,return_indices=True); o[...,:3]=o[...,:3][ix[0],ix[1]]; return np.clip(o,0,255)
T['bough']=bough()
im=Image.new('RGB',(N,N),(20,34,32)); d=ImageDraw.Draw(im); r=np.random.default_rng(78)
for i in range(7000):
    x,y=r.random(2)*N; a=r.normal(1.35,.55)*(1 if r.random()<.5 else 1)+(0 if r.random()<.5 else .5); l=r.uniform(16,34); q=i/7000*.8+r.uniform(0,.2); co=tuple(int(v) for v in C(20,36,34)*(1-q)+C(66,96,76)*q)
    for ox in(-N,0,N):
        for oy in(-N,0,N): d.line([(x+ox,y+oy),(x+ox+l*np.cos(a),y+oy+l*np.sin(a))],fill=co,width=2)
out('pine',np.asarray(im,float))
T['art']=np.asarray(A,float); MEAN={k:v[...,:3][v[...,3]>10].mean(0) if v.shape[2]==4 else v.reshape(-1,3).mean(0) for k,v in T.items()}
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True); W=Image.new('RGB',(256*8,256*4),(120,60,160))
    for i,(k,v) in enumerate(T.items()):
        im=Image.fromarray(v.astype(np.uint8)); im.save(f'{o}/{k}.png') if v.shape[2]==4 else im.save(f'{o}/{k}.jpg',quality=84); t=im.resize((254,254)); W.paste(t,(256*(i%8),256*(i//8)),t if v.shape[2]==4 else None)
    W.save(o+'/sheet.png'); print(sum(os.path.getsize(f'{o}/{f}') for f in os.listdir(o) if f!='sheet.png')//1024,'KB',len(T))
