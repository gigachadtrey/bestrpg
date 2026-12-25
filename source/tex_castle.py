"""High resolution textures for the castle only. python3 source/tex_castle.py outdir   (stone and flags cover 4 m)"""
import numpy as np,sys
from PIL import Image
from scipy import ndimage as ndi
C=lambda *a:np.array(a,np.float32)
def pn(n,c,seed,cy=None):
    g=np.random.default_rng(seed).random((cy or c,c)).astype(np.float32); return ndi.map_coordinates(g,np.meshgrid(np.arange(n)*g.shape[0]/n,np.arange(n)*c/n,indexing='ij'),order=3 if c<n/3 else 1,mode='grid-wrap')
def fb(n,c,seed,o=5,g=.55):
    s=0;t=0;a=1.
    for i in range(o):
        if c*2**i>n: break
        s=s+a*(pn(n,c*2**i,seed+i)-.5); t+=a; a*=g
    return s/t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): t=np.clip(t,0,1)[...,None]; return a*(1-t)+b*t
def blur(h,s): return ndi.gaussian_filter(h,s,mode='wrap')
def light(H,px,k):          # H in metres, px metres per pixel: light from upper left, plus shade in the hollows
    dx=(np.roll(H,-1,1)-np.roll(H,1,1))/(2*px); dy=(np.roll(H,-1,0)-np.roll(H,1,0))/(2*px); n=1/np.sqrt(1+dx*dx+dy*dy); L=C(-.42,-.62,.66); d=(-dx*L[0]-dy*L[1]+L[2])*n/L[2]
    ao=sum(np.clip(blur(H,s)-H,0,None)*w for s,w in((4,26),(12,20),(30,12))); return np.clip(1+(d-1)*k,.25,1.9)*np.clip(1-ao,.35,1)
def blocks(n,size,rows,wide,seed,gap,rnd,wob):
    r=np.random.default_rng(seed); px=size/n; Y,X=np.meshgrid(np.arange(n)*px,np.arange(n)*px,indexing='ij'); w1,w2=[fb(n,10,seed+q,6,.6)*wob for q in(50,70)]; X=(X+w1)%size; Y=(Y+w2)%size
    ys=np.cumsum(r.uniform(.82,1.2,rows)); ys=np.r_[0,ys/ys[-1]]*size; D=np.full((n,n),-1.,np.float32); I=np.zeros((n,n),int); k=0; U=np.zeros((n,n),np.float32); W=np.zeros((n,n),np.float32)
    for i in range(rows):
        h=ys[i+1]-ys[i]; m=max(3,int(round(size/(h*wide)))); xs=np.cumsum(r.uniform(.65,1.4,m)); xs=np.r_[0,xs/xs[-1]]*size; o=r.random()*size; row=(Y>=ys[i])&(Y<ys[i+1])
        for j in range(m):
            w=xs[j+1]-xs[j]; u=(X-xs[j]-o)%size; q=row&(u<w); a=np.abs(u[q]-w/2)-(w/2-gap-rnd); b=np.abs(Y[q]-ys[i]-h/2)-(h/2-gap-rnd)
            D[q]=rnd-(np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)); I[q]=k; U[q]=(u[q]-w/2)/w; W[q]=(Y[q]-ys[i]-h/2)/h; k+=1
    return D,I,U,W,k,r          # D: metres inside the edge of the block
def masonry(n,size,rows,wide,seed,tones,mor,gap,rnd,wob,bev,rough,tilt,moss,cracks):
    px=size/n; D,I,U,W,k,r=blocks(n,size,rows,wide,seed,gap,rnd,wob); f1=fb(n,12,seed+1,7,.62); f2=fb(n,60,seed+11,5,.7); f3=fb(n,256,seed+21,3,.8); D=D+f2*.010+np.minimum(f1,0)*.030
    inn=ss(0,bev,D); tx,ty,lv=[r.uniform(-1,1,k)[I] for _ in range(3)]
    pit=ss(.26,.36,fb(n,90,seed+31,3,.6)); ch=ss(.18,.26,fb(n,26,seed+41,4,.6))*ss(.10,.02,D)
    H=inn*(.020+.006*lv+tilt*(tx*U+ty*W))+rough*(f1*1.0+f2*.45+f3*.16)*(.35+.65*inn)-pit*.0045*inn-ch*.010*inn
    cr=np.zeros((n,n),np.float32)
    if cracks:
        a=np.abs(fb(n,5,seed+61,6,.42)); pick=(r.random(k)<cracks)[I]; cr=ss(.0032,.0004,a)*pick*inn; H=H-cr*.007
    T=np.array(tones,np.float32); c=T[r.integers(len(T),size=k)][I]*(r.uniform(.84,1.13,k)[I])[...,None]; c=c*(1+f1*.42+f2*.34+f3*.36)[...,None]; c=mix(c,c*C(1.14,1.0,.80),ss(.05,.30,fb(n,9,seed+81,5))*.7)
    c=mix(c,c*.62,pit*.7); c=mix(c,c*1.16,ss(.045,.012,D)*inn*(.4+f2)); m=mor*(1+f2*.7+f3*.8)[...,None]; c=mix(m,c,ss(0,.007,D)); c=mix(c,c*.35,cr)
    if moss: g=ss(.10,.30,fb(n,5,seed+91,7,.62))*(1-.72*inn)+ss(.26,.40,fb(n,8,seed+95,7,.66))*.6; c=mix(c,C(84,98,58)*(1+f3*1.1+f2*.5)[...,None],g*moss)
    return c*light(H,px,1.05)[...,None]
def wood(n,boards,seed,a,b,gapc,vert,knots=1):
    r=np.random.default_rng(seed); Y,X=np.mgrid[0:n,0:n].astype(np.float32)/n; U,V=(X,Y) if vert else (Y,X); warp=fb(n,4,seed+3,4)*.030; k=np.floor(U*boards).astype(int)%boards; f=U*boards-np.floor(U*boards); off=r.random(boards)[k]; kn=np.zeros((n,n),np.float32); bend=0
    for _ in range(int(boards*knots)):
        kx=(r.integers(boards)+.5+r.uniform(-.22,.22))/boards; ky=r.random(); du=(U-kx+.5)%1-.5; dv=(V-ky+.5)%1-.5; same=k==int(kx*boards); d=np.hypot(du*boards*1.6,dv*boards*.62); bend=bend+same*np.exp(-(d/.34)**2)*np.sign(du)*.018; kn=np.maximum(kn,same*ss(.17,.08,d))
    q=U-bend+warp*(.4+off); g=lambda c,l,s:ndi.map_coordinates(np.random.default_rng(seed+s).random((l,c)).astype(np.float32),[((V+off)*l)%l,(q*c)%c],order=1,mode='grid-wrap')-.5
    t=g(48,5,1)*.8+g(150,7,2)*.7+g(420,14,4)*.55; pore=ss(.30,.44,g(500,34,5)); c=mix(np.ones((n,n,3),np.float32)*a,b,.5+t*.95)*(r.uniform(.78,1.16,boards)[k])[...,None]; c=mix(c,c*.60,pore*.7); c=mix(c,a*.42*(1+g(300,30,6))[...,None],kn*.92)
    e=np.minimum(f,1-f)/boards; gap=.004+.0025*fb(n,20,seed+9,4); inn=ss(gap*.6,gap*2.2,e) if boards>1 else 1.; H=(inn*.010+t*.0012-pore*.0016-kn*.0008+fb(n,5,seed+7,4)*.004)
    if boards>1:
        for s in(.06,.56):
            for o in(.22,.78): d=np.hypot(((V-s-off*.0+.5)%1-.5),(f-o)/boards); c=mix(c,C(46,42,44),ss(.0062,.0045,d)); H=H+ss(.006,.002,d)*.002
    return mix(gapc*np.ones_like(c),c,inn*np.ones((n,n)))*light(H,1.6/n,.9)[...,None]
O=sys.argv[1]
def out(name,c,q=88): Image.fromarray(np.clip(c,0,255).astype(np.uint8)).save(f'{O}/{name}.jpg',quality=q,subsampling=0 if c.shape[0]<2000 else 2,optimize=True); print(name,c.shape[0],c.mean((0,1)).round())
out('castle_stone',masonry(2048,4.,9,1.75,5,[(158,150,140),(146,142,138),(172,160,144),(136,134,136),(164,150,130)],C(104,96,88),.008,.016,.020,.020,.0085,.008,.55,.22),84)
out('castle_flag',masonry(2048,4.,6,1.25,17,[(146,140,134),(132,130,130),(158,148,134),(122,122,126)],C(74,68,62),.006,.022,.016,.013,.0040,.0035,.32,.36),84)
out('castle_plank',wood(1024,6,11,C(98,66,42),C(172,124,82),C(26,17,12),True,.7)); out('castle_floor',wood(1024,7,12,C(92,56,34),C(166,110,68),C(24,15,10),False,.6)); out('castle_beam',wood(1024,1,13,C(66,44,30),C(134,94,64),C(30,20,14),True,0))
n=1024; f=fb(n,8,3,7,.6); g=fb(n,200,9,3,.8); H=f*.006+g*.0012-ss(.2,.3,fb(n,60,5,3))*.002; c=C(108,108,116)*(1+f*.55+g*.35)[...,None]*np.ones((n,n,3)); c=mix(c,C(120,76,50)*(1+g)[...,None],ss(.10,.30,fb(n,5,31,7,.62))*.6); out('castle_iron',c*light(H,1./n,1.)[...,None])
Y,X=np.mgrid[0:n,0:n]/n; q=128; u,v=X*q,Y*q; chk=(np.floor(u)+np.floor(v))%2; a=np.sin(np.pi*(u%1)),np.sin(np.pi*(v%1)); th=np.where(chk>0,a[0]**.6*(.72+.28*a[1]),a[1]**.6*(.72+.28*a[0])); f=fb(n,6,41,6,.6); fr=fb(n,256,43,2); c=np.ones((n,n,3))*C(206,204,200)*(.60+.46*th+f*.42+fr*.30)[...,None]; out('castle_cloth',c)
# the bridge: one grey weathered board (laid by position, 0.4 x 3.2 m) and rough posts
def aged(seed,a,b): c=wood(1024,1,seed,a,b,C(30,26,22),True,0); f=fb(1024,5,seed+70,6,.6); c=mix(c,c*C(.70,.80,.62),ss(.06,.30,f)*.8); g=c.mean(-1,keepdims=True); return c*.62+g*C(1.03,1.0,.95)*.38
out('bridge_plank',aged(31,C(78,62,48),C(168,146,118))); out('bridge_beam',aged(47,C(64,50,40),C(138,114,90)))
