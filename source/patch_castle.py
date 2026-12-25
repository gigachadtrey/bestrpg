"""Small repairs on the baked castle without baking it again: the torch that hung in an open doorway at the end of the west corridor moves onto the wall beside it,
and the suit of armour beside the chapel door in the dining hall goes (whoever fought there stood behind it). castle.py has both changes already. Run once: patch_castle.py <dir>, then GRID=1 castle.py <dir>"""
import json,sys,numpy as np
d=sys.argv[1]+'/'; J=json.load(open(d+'castle.json')); B=bytearray(open(d+'castle.bin','rb').read())
def A(k):
    o,t,n=J['at'][k]; return np.frombuffer(B,dtype=t,count=n,offset=o)
P=A('pos').reshape(-1,3); far=A('far'); W=P/J['ps']; I=A('idx').reshape(-1,3); near=lambda a,b:(far==0)&(W>=np.array(a)).all(1)&(W<=np.array(b)).all(1)
part=np.empty(len(I),object)
for p in J['parts']: part[p['s']//3:(p['s']+p['n'])//3]=p['m']
def tris(a,b,mats): m=near(a,b); return m[I].all(1)&np.isin(part,mats)
t=tris((-27.05,5.7,-21.75),(-26.3,7.0,-21.25),['iron','flame']); v=np.unique(I[t]); print('torch',t.sum(),W[v].min(0),W[v].max(0)); P[v,2]=P[v,2]-round(1.5*J['ps'])
t=tris((26.55,4.0,-35.75),(27.45,5.98,-34.85),['iron','copper','brass','stone']); keep=W[I[t]]; print('armour',t.sum(),keep.reshape(-1,3).min(0),keep.reshape(-1,3).max(0))
flat=(keep[...,1].max(1)-keep[...,1].min(1)<1e-3)&(keep[...,1].max(1)<4.02); q=np.flatnonzero(t)[~flat]; I[q]=I[q][:,:1]
open(d+'castle.bin','wb').write(B)
