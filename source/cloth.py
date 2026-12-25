"""Coat cloth: a small position-based simulation that collides with both legs, baked onto the coat bones."""
import numpy as np
from math import radians,sin,cos
import sculpt as K
N,L=K.CH_N,4; SD=('L','R'); B=K.BONES
REST=np.array([[[B[f'coat{c}{k}.{s}'][0] for k in range(3)]+[B[f'coat{c}2.{s}'][1]] for c in range(N)] for s in SD])   # [side,chain,level,3]
HIP0=B['hips'][0]; LEN=np.linalg.norm(np.diff(REST,axis=2),axis=3); WID=np.linalg.norm(np.diff(REST,axis=1),axis=3)
# collision samples: bilinear points over every cloth quad
SW=[]
for s in range(2):
    for c in range(N-1):
        for k in range(3):
            for a in((0,.25,.5,.75) if c<N-2 else (0,.25,.5,.75,1)):
                for b in(.2,.4,.6,.8,1.):
                    w=np.zeros((2,N,L)); w[s,c,k]+=(1-a)*(1-b); w[s,c+1,k]+=a*(1-b); w[s,c+1,k+1]+=a*b; w[s,c,k+1]+=(1-a)*b; SW.append(w)
SW=np.array(SW).reshape(len(SW),-1); FREE=np.ones((2,N,L)); FREE[:,:,0]=0; FREE=FREE.reshape(-1)
SWF=SW*FREE; SWN=SWF/np.maximum((SWF**2).sum(1,keepdims=True),.25); COUNT=np.maximum((SWF>1e-6).sum(0),1)[:,None]
GAP=.013                                         # lining thickness plus clearance
TH=lambda t:np.interp(t,[0,.2,.5,.8,1],[.096,.096,.084,.073,.078])+GAP
SN=lambda t:np.interp(t,[0,.2,.35,.6,1],[.078,.074,.079,.068,.056])+GAP
def segs(H): return [(H[f'thigh.{s}'],H[f'shin.{s}'],TH) for s in SD]+[(H[f'shin.{s}'],H[f'foot.{s}'],SN) for s in SD]
def near(S,a,b,rad):
    ab=b-a; t=np.clip((S-a)@ab/(ab@ab),0,1); d=S-(a+t[:,None]*ab); return d,np.linalg.norm(d,axis=1),rad(t)
S0=SW@REST.reshape(-1,3); OUT=S0-np.array([0,.014,0]); OUT[:,2]=0; OUT/=np.linalg.norm(OUT,axis=1,keepdims=True)
def push(X,sg,out,k=1.):
    """move cloth out of the legs; ties are broken toward the outside of the coat"""
    S=SW@X; D=np.zeros_like(S)
    for a,b,rad in sg:
        d,l,r=near(S,a,b,rad); m=l<r
        if m.any():
            n=d/(l[:,None]+1e-9); u=n+.45*out; u/=np.linalg.norm(u,axis=1,keepdims=True)+1e-9
            mv=u*((r-l)/np.clip((n*u).sum(1),.35,1))[:,None]*m[:,None]; g=np.linalg.norm(mv,axis=1)>np.linalg.norm(D,axis=1); D[g]=mv[g]
    if not D.any(): return X
    # each node follows its most-penetrating samples
    mag=np.linalg.norm(D,axis=1)[:,None]*SWF; w=mag/(mag.sum(0,keepdims=True)+1e-12); return X+k*FREE[:,None]*(w.T@D)*1.25
FLOOR=None                                       # height of the ground, for clips that sit or lie on it
def lengths(X):
    X=X.reshape(2,N,L,3)
    for k in range(L-1):
        d=X[:,:,k+1]-X[:,:,k]; d=d/np.linalg.norm(d,axis=2,keepdims=True)*LEN[:,:,k,None]
        if FLOOR is not None:                    # cloth that would go under is laid out along the ground at its full length
            lo=np.minimum(FLOOR-X[:,:,k,2],0); lo=np.maximum(lo,-LEN[:,:,k]); m=d[...,2]<lo; h=np.sqrt(np.maximum(LEN[:,:,k]**2-lo**2,0)); u=d[...,:2]+np.array([0,.004]); u=u/(np.linalg.norm(u,axis=2,keepdims=True)+1e-9)
            d=np.where(m[...,None],np.concatenate([u*h[...,None],lo[...,None]],-1),d)
        X[:,:,k+1]=X[:,:,k]+d
    return X.reshape(-1,3)
SEAM=REST[0,N-1]-REST[1,N-1]; OPEN_=np.array([0,.004,.022,.075])     # the tails are held together at the back; only the hem may part
def widths(X):
    X=X.reshape(2,N,L,3)
    d=X[0,N-1]-X[1,N-1]-SEAM; l=np.linalg.norm(d,axis=1,keepdims=True); e=np.maximum(l-OPEN_[:,None],0)*.5*d/(l+1e-9); e[0]=0; X[0,N-1]-=e; X[1,N-1]+=e
    for c in range(N-1):
        d=X[:,c+1,1:]-X[:,c,1:]; l=np.linalg.norm(d,axis=2,keepdims=True); w=WID[:,c,1:,None]
        e=(l-np.clip(l,w*.75,w*1.12))*.5*d/(l+1e-9); X[:,c,1:]+=e*.8; X[:,c+1,1:]-=e*.8
    return X.reshape(-1,3)
def goal(Rh,Hh,swing):
    """where the coat would hang with no legs in the way: rest shape plus the clip's wind swing"""
    P=REST.copy(); a=[radians(swing[0]*.9),radians(swing[0]+swing[1]*.5),radians(swing[0]+swing[1])]; up=Rh@np.array([0,0,1.]); 
    hang=np.array([0,0,1.])
    for k in range(3):
        d=REST[:,:,k+1]-REST[:,:,k]; c,s=cos(a[k]),sin(a[k]); r=np.stack([d[...,0],c*d[...,1]-s*d[...,2],s*d[...,1]+c*d[...,2]],-1)
        P[:,:,k+1]=P[:,:,k]+r
    W=(P-HIP0)@Rh.T+Hh
    # cloth hangs with gravity, so undo most of the hip tilt further down
    ax=np.cross(up,hang)
    for k in range(1,4): W[:,:,k]+=np.cross(ax,W[:,:,k]-W[:,:,0])*(.25*k)
    return W.reshape(-1,3)
def simulate(poses,qs,loop):
    global FLOOR; FLOOR=.016 if 'floor' in qs[0] else None
    F=len(poses)-1; order=(list(range(F))*4+[F]) if loop else [0]*30+list(range(F+1)); sub=4; rec=[]
    P=lambda i:(poses[i][0]['hips'],poses[i][1]['hips'],goal(poses[i][0]['hips'],poses[i][1]['hips'],np.array(qs[i].get('coat',(0,0)),float)),segs(poses[i][1]))
    pre=P(order[0]); X=pre[2].copy(); V=np.zeros_like(X)
    for i in order:
        cur=P(i)
        for j in range(1,sub+1):
            t=j/sub; G=pre[2]*(1-t)+cur[2]*t; sg=[(a0*(1-t)+a1*t,b0*(1-t)+b1*t,r) for(a0,b0,r),(a1,b1,_) in zip(pre[3],cur[3])]
            out=OUT@(cur[0]).T; X0=X.copy(); V[:,2]-=.0004; X=X+V*.90; X=X+(G-X)*.16; X[FREE==0]=G[FREE==0]
            for _ in range(7): X=widths(X); X=push(X,sg,out); X=lengths(X)
            V=np.clip(X-X0,-.03,.03)
        for _ in range(14): X=push(X,cur[3],out,.7); X=lengths(X)
        pre=cur; rec.append(X.reshape(2,N,L,3).copy())
    rec=rec[-(F+1):]
    if loop:
        gap=rec[0]-rec[-1]; print('  loop seam %.1f mm'%(np.abs(gap).max()*1000)); rec=[r+gap*max(0,(i/F-.7)/.3) for i,r in enumerate(rec)]
    # iron out contact jitter: smooth through time, then make sure nothing slid back into a leg
    C=np.array([r.reshape(-1,3) for r in rec]); T=[P(i) for i in range(F+1)]
    for rnd in range(5):
        for _ in range(3 if rnd<3 else 1):
            if loop: Q=C[:-1]; Q=.25*np.roll(Q,1,0)+.5*Q+.25*np.roll(Q,-1,0); C=np.concatenate([Q,Q[:1]])
            else: Q=np.concatenate([C[:1],C,C[-1:]]); C=.25*Q[:-2]+.5*Q[1:-1]+.25*Q[2:]
        for i in range(F+1):
            X=C[i].copy(); X[FREE==0]=T[i][2][FREE==0]; X=lengths(X); out=OUT@T[i][0].T
            for _ in range(12): X=lengths(push(X,T[i][3],out,.7))
            C[i]=X
    rec=C.reshape(F+1,2,N,L,3)
    for (Rr,H),r in zip(poses,rec):
        Rh=Rr['hips']
        for si,s in enumerate(SD):
            for c in range(N):
                h=r[si,c,0]
                for k in range(3):
                    n=f'coat{c}{k}.{s}'; d=K.nz(r[si,c,k+1]-r[si,c,k]); d0=Rh@K.nz(B[n][1]-B[n][0]); v=np.cross(d0,d); co=float(d0@d)
                    M=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); Rr[n]=(np.eye(3)+M+M@M/(1+co))@Rh; H[n]=h
                    h=h+Rr[n]@(B[n][1]-B[n][0])
