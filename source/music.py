"""Original battle theme and victory cue. Notes are written here, played by FluidR3 GM (MIT-licensed samples), mixed with numpy.
needs: fluidsynth, fluid-soundfont-gm, ffmpeg, mido, scipy.   python3 source/music.py outdir [battle boss town win lose]"""
import mido,numpy as np,subprocess,sys,os,base64,json,random
from concurrent.futures import ThreadPoolExecutor
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.io import wavfile
SR=44100; SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
N={n:i for i,n in enumerate(['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'])}
N['Db'],N['Gb']=1,6
def P(s): return N[s[:-1]]+12*(int(s[-1])+1)
def mel(txt,t=0):
    """'D5:1.5 A4:.5 -:1' -> [(beat,pitch,len)]"""
    o=[]
    for w in txt.replace('|',' ').split():
        n,l=w.split(':'); l=float(l)
        if n!='-': o.append((t,P(n),l))
        t+=l
    return o,t
CH={'Dm':(2,[0,3,7]),'Bb':(10,[0,4,7]),'C':(0,[0,4,7]),'F':(5,[0,4,7]),'Gm':(7,[0,3,7]),'A':(9,[0,4,7]),'Am':(9,[0,3,7]),'Eb':(3,[0,4,7]),'Cm':(0,[0,3,7]),'Fm':(5,[0,3,7]),'Ab':(8,[0,4,7]),'G':(7,[0,4,7]),'Db':(1,[0,4,7]),'Cdim':(0,[0,3,6]),'D':(2,[0,4,7]),'Em':(4,[0,3,7]),'Bm':(11,[0,3,7]),'C2':(0,[0,4,7])}
def tones(c,lo): r,iv=CH[c]; b=lo+((r-lo)%12); return [b+i for i in iv]
def voiced(c,lo): return sorted(lo+((CH[c][0]+i-lo)%12) for i in CH[c][1])      # close voicing: smallest moves between chords
class Song:
    def __init__(s,bpm): s.bpm=bpm; s.tr={}
    def add(s,name,t,p,l,v): s.tr.setdefault(name,[]).append((t,int(p),l,v))
    def line(s,name,txt,t0,v,tr=0,leg=.95,acc=8):
        for t,p,l in mel(txt)[0]: s.add(name,t0+t,p+tr,l*leg,v+(acc if t%2==0 else 0))
D=dict(k=36,s=38,s2=40,h=42,o=46,r=51,rb=53,c=49,c2=57,t1=50,t2=47,t3=45,t4=41,sp=55,ch=52)
def battle():
    S=Song(158); A=S.add
    ARR=[('I',['Dm','Dm','Bb','A']),('A',['Dm','Dm','Bb','C','Dm','F','Gm','A']),('A2',['Dm','Dm','Bb','C','Bb','C','Dm','A']),('B',['Bb','C','Am','Dm','Gm','C','F','A']),('C',['Dm','Dm','Eb','Dm','Dm','Dm','Gm','A']),('D',['Bb','C','Dm','F','Gm','Bb','Dm','A']),('A',['Dm','Dm','Bb','C','Dm','F'])]
    MA='D5:1.5 A4:.5 D5:.5 E5:.5 F5:1 | E5:.75 D5:.75 C5:.5 A4:2 | Bb4:1.5 C5:.5 D5:1 F5:1 | E5:1.5 D5:.5 C5:1 G4:1 | A5:1.5 G5:.5 F5:.5 E5:.5 D5:1 | F5:.75 G5:.75 A5:.5 C6:2 | Bb5:1.5 A5:.5 G5:1 D5:1 | E5:1 C#5:1 A4:.5 C#5:.5 E5:1'
    MA2='D5:1.5 A4:.5 D5:.5 E5:.5 F5:1 | E5:.75 D5:.75 C5:.5 A4:1 A5:1 | Bb5:1.5 A5:.5 F5:1 D5:1 | G5:1.5 F5:.5 E5:1 C5:1 | D5:.5 F5:.5 Bb5:1 A5:1 F5:1 | G5:1.5 A5:.5 Bb5:1 G5:1 | A5:3 F5:.5 G5:.5 | A5:.5 G5:.5 E5:.5 C#5:.5 A5:2'
    MB='D5:3 F5:1 | E5:2 C5:1 G5:1 | E5:3 C5:.5 D5:.5 | F5:2 A5:2 | Bb5:2 A5:1 G5:1 | G5:1.5 A5:.5 E5:2 | F5:2 C5:1 A4:1 | C#5:2 E5:1 A5:1'
    MD='D5:1 F5:1 Bb5:2 | C6:1.5 Bb5:.5 G5:1 E5:1 | A5:1.5 F5:.5 D5:1 A5:1 | C6:2 A5:1 F5:1 | Bb5:1.5 A5:.5 G5:1 Bb5:1 | D6:2 C6:1 Bb5:1 | A5:3 G5:.5 F5:.5 | E5:1 A5:1 C#6:1 E6:1'
    b=0; sec={}; seen=0
    for name,ch in ARR:
        t0=b*4; key=name+str(seen) if name=='A' else name
        if name=='A': seen+=1
        sec[key]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; r=tones(c,38)[0]; r=r if r<48 else r-12; q=voiced(c,62); last=i%8==7; nxt=ch[(i+1)%len(ch)]
            rock=name in('A','A2','D')
            # strings ostinato: running sixteenths that climb and fall through the chord
            if name in('I','A','A2','D'):
                iv=CH[c][1]; sc=[0,iv[2],12,12+iv[1],12+iv[2],12+iv[1],12,iv[2]]; base=50+((CH[c][0]-50)%12); base=base if base<58 else base-12
                for k in range(16): A('viola',t+k*.25,base+sc[k%8]+(0 if k<8 or name!='D' else (12 if k%8==4 else 0)),.22,66+(20 if k%4==0 else 0)+(10 if k%16 in(6,14) else 0)+(i*6 if name=='I' else 0))
            # guitars: chugs with pushed accents
            pat={'A':'X.xxx.X.x.xxX.x.','A2':'X.xxX.xxX.xxX.X.','D':'X.x.X.x.X.x.X.xx','C':'X..X..X.X..X..X.','I':'................'}.get(name)
            if pat:
                for k,x in enumerate(pat):
                    if x=='.': continue
                    L=.42 if x=='X' else .17
                    for g in('gtrL','gtrR'):
                        A(g,t+k*.25,r,L,104 if x=='X' else 82); A(g,t+k*.25,r+7,L,98 if x=='X' else 74)
                        if x=='X': A(g,t+k*.25,r+12,L,90)
            if name=='B' :
                for g in('gtrL','gtrR'): [A(g,t,r+d,3.8,74) for d in(0,7,12)]
            if name=='I' and i>1: [A(g,t,r+d,3.9,84+6*i) for g in('gtrL','gtrR') for d in(0,7,12)]
            # bass
            bp={'A':[0,.5,1,1.5,2,2.5,3,3.5],'A2':[0,.5,.75,1.25,1.5,2,2.5,2.75,3.25,3.5],'D':[.25*k for k in range(0,16) if k%4!=3],'B':[0,.75,1.5,2,2.75,3.5],'C':[0,.75,1.5,2,2.75,3.5],'I':[0,.5,1,1.5,2,2.5,3,3.5]}[name]
            br=r-12 if r>=38 else r
            br=br if br>=26 else br+12
            for k,x in enumerate(bp):
                p=br+(12 if name in('A','B') and x in(1.5,3.5) else 0); 
                if x==3.5 and nxt!=c: p=br+(7 if name!='C' else 12)
                A('bass',t+x,p,.45 if name!='D' else .22,104 if x in(0,2) else 88)
            # pads and choir
            if name in('A2','B','D'):
                for p in q: A('choir',t,p,3.95,70 if name=='B' else 82)
            for p in voiced(c,57): A('pad',t,p,3.95,60 if name!='B' else 74)
            # low brass: long roots, stabs in C
            if name in('A','D','I'): A('tbn',t,r+12 if r<44 else r,1.4,92); A('tbn',t+2,(r+12 if r<44 else r)+7*(name=='D'),1.7,84)
            if name=='C':
                for x in(0,.75,1.5,2,2.75,3.5):
                    for p in voiced(c,55): A('brass',t+x,p,.24,100 if x in(0,2) else 84)
                riff=[62,65,62,68,67,65,62,60,62,65,69,68,67,65,64,61] if c!='A' else [57,61,64,67,64,61,57,61,64,67,70,67,69,73,76,79]
                off={'Dm':0,'Eb':1,'Gm':5,'A':0}[c]
                for k,p in enumerate(riff):
                    A('piano',t+k*.25,p+off+(12 if i>=4 else 0),.24,96 if k%3==0 else 78); A('piano',t+k*.25,p+off-12,.24,80); 
                    if i>=4: A('pizz',t+k*.25,p+off+12,.2,84)
            if name=='B':
                ar=voiced(c,60); ar=ar+[ar[0]+12]
                for k in range(16): A('piano',t+k*.25,ar[[0,1,2,3,2,1,2,3,2,1,0,1,2,3,2,1][k]]+12,.3,70+(16 if k%4==0 else 0))
                A('celli',t,r+12,3.9,84); A('celli',t+2,r+19 if i%2 else r+15+(CH[c][1][1]==4),1.9,74)
            # drums
            d=lambda x,p,v: A('drums',t+x,D[p],.2,v)
            if rock or name=='B':
                ks={'A':[0,.75,2,2.75],'A2':[0,.75,1.5,2,2.75,3.5],'B':[0,1.5,2],'D':[0,.5,.75,1.5,2,2.5,2.75,3.5]}[name]
                for x in ks: d(x,'k',116)
                fill=last or(name in('A','D') and i==3)
                for x in(1,3):
                    if not(fill and last and x==3): d(x,'s',120); d(x,'s2',70)
                for x in(1.75,2.25): d(x,'s',42)
                cy='r' if name in('D','B') else 'h'
                for k in range(8):
                    if fill and last and k>=4: break
                    d(k*.5,cy,92 if k%2==0 else 66)
                if not last: d(3.5,'o',80) if cy=='h' else d(0,'rb',70)
                if i==0 or(name=='D' and i%2==0) or(i==4): d(0,'c',116 if i==0 else 98)
                if i==0: d(0,'c2',104)
                if fill and last: [d(2+k*.25,['s','s','t1','t1','t2','t3','t4','t4'][k],88+5*k) for k in range(8)]
                elif fill: [d(3+k*.25,['t1','t2','t3','t4'][k],100) for k in range(4)]
            if name=='C':
                for x in(0,.75,1.5,2,2.75,3.5): d(x,'k',112)
                for k in range(8): d(k*.5,'h',74 if k%2 else 90)
                if i>=2: d(2,'s',114)
                if i in(0,4): d(0,'c',110)
                if i==6: [d(k*.5,'s',60+6*k) for k in range(8)]
                if i==7: [d(k*.25,'s',70+3*k) for k in range(16)]
                for x in(0,.75,1.5): A('taiko',t+x,45,.5,112); A('taiko',t+2+x,41,.5,104)
            if name=='I':
                for x in([0,1.5,3] if i<2 else [0,.75,1.5,2,2.75,3.5]): A('taiko',t+x,43,.6,96+8*i); A('timp',t+x,38 if c!='A' else 45,.6,92+8*i)
                if i in(0,2): d(0,'c',110)
                if i==3: [d(k*.25,'s',58+4*k) for k in range(16)]
                if i<2: [d(k*.5,'h',50+3*k) for k in range(8)]
            if last or i==0: A('timp',t,38 if c!='A' else 33+12,1,104)
            if last: [A('timp',t+2+k*.25,45,.25,66+6*k) for k in range(8)]
        if name=='A': S.line('tpt',MA if len(ch)==8 else ' | '.join(MA.split(' | ')[:len(ch)]),t0,100); S.line('horn',MA if len(ch)==8 else ' | '.join(MA.split(' | ')[:len(ch)]),t0,98,-12)
        if name=='A2': S.line('tpt',MA2,t0,104); S.line('vln',MA2,t0,96,12); S.line('horn',MA2,t0,100,-12); S.line('lead',MA2,t0,84)
        if name=='B': S.line('vln',MB,t0,98,0,1.0); S.line('vln',MB,t0,84,12,1.0); S.line('horn',MB,t0,86,-12,1.0)
        if name=='D':
            for q_,v,tr in(('tpt',108,0),('vln',102,12),('horn',104,-12),('lead',92,0),('brass',92,-12),('choirT',96,0)): S.line(q_,MD,t0,v,tr)
        if name=='I': S.line('horn','D4:3 A3:1 | D4:1 E4:1 F4:2 | Bb3:1 D4:1 F4:1 G4:1 | A4:3.8',t0,100); S.line('tpt','-:4 | -:4 | F4:1 Bb4:1 D5:1 F5:1 | E5:2 C#5:.5 E5:.5 A5:.9',t0,96)
        b+=len(ch)
    return S,sec,b*4
def boss():
    """The alpha: C minor, faster and heavier. Bell and choir over a low riff that leans on the flat second, a church-organ break, then the tune at full height."""
    S=Song(172); A=S.add
    ARR=[('I',['Cm','Cm','Db','G']),('A',['Cm','Cm','Db','Cm','Cm','Cm','Ab','G']),('B',['Cm','Ab','Fm','G','Cm','Eb','Ab','G']),('C',['Cm','Db','Cm','G','Fm','Db','Cdim','G']),('E',['Cm','Cm','Db','G']),('D',['Ab','Bb','Cm','Eb','Fm','G','Ab','G']),('B',['Cm','Ab','Fm','G','Cm','Eb','Ab','G']),('A',['Cm','Cm','Db','Cm'])]
    MB='C5:1.5 Eb5:.5 G5:2 | Ab5:1.5 G5:.5 Eb5:1 C5:1 | F5:1.5 Ab5:.5 C6:1 Ab5:1 | G5:2 B4:1 D5:1 | Eb5:1.5 F5:.5 G5:1 C6:1 | Bb5:1.5 G5:.5 Eb5:1 G5:1 | Ab5:1 C6:1 Eb6:1.5 D6:.5 | B5:2 D6:1 G5:1'
    MD='C6:2 Ab5:1 Eb6:1 | D6:1.5 C6:.5 Bb5:1 F5:1 | G5:1 C6:1 Eb6:2 | D6:1 Bb5:1 G5:1 Eb5:1 | F5:1 Ab5:1 C6:1.5 F6:.5 | Eb6:1 D6:1 B5:1 G5:1 | C6:1.5 D6:.5 Eb6:2 | D6:1 B5:1 G5:1 D6:.9'
    RIFF={'Cm':[0,-1,12,0,-1,1,0,-1,3,0,-1,6,5,-1,3,1],'Db':[1,-1,13,1,-1,3,1,-1,5,1,-1,8,6,-1,5,3],'Ab':[8,-1,20,8,-1,7,8,-1,10,8,-1,12,10,-1,8,7],'G':[7,-1,19,7,-1,8,7,-1,11,7,-1,14,11,-1,8,5]}
    b=0; sec={}; seen={}
    for name,ch in ARR:
        t0=b*4; k_=name+str(seen.get(name,0)); seen[name]=seen.get(name,0)+1; sec[k_]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; q=voiced(c,60); lo=36+CH[c][0]; lo=lo if lo<44 else lo-12; last=i==len(ch)-1; d=lambda x,p,v: A('drums',t+x,D[p],.2,v)
            if i%2==0 and name in('I','C','D'): A('bell',t,60 if c!='Db' else 61,4,112); A('bell',t,48,4,96)
            if name in('I','A','E'):
                if name!='I' or i>1:
                    rf=RIFF.get(c,RIFF['Cm'])
                    for k,p in enumerate(rf):
                        if p<0: continue
                        for g in('gtrL','gtrR'): A(g,t+k*.25,36+p,.22 if k%4 else .4,112 if k%4==0 else 92); A(g,t+k*.25,43+p,.2 if k%4 else .4,96 if k%4==0 else 74)
                        A('bass',t+k*.25,24+p if p>3 else 36+p-(0 if p<4 else 12),.24,108 if k%4==0 else 92); A('cello',t+k*.25,48+p,.22,104 if k%4==0 else 82)
                for k in range(16): A('viola',t+k*.25,q[[0,1,2,1][k%4]]+(12 if k%8>3 else 0),.2,62+(24 if k%4==0 else 0)+i*3)
                # the choir spits the chord on the off-beats
                for x,v in((0,112),(.75,96),(1.5,104),(2.5,100),(3,112)) if name!='I' else ((0,100),(2,96)):
                    for p in q: A('choirT',t+x,p,.42 if name!='I' else 1.8,v); 
                    if name=='E' or i>3: [A('brass',t+x,p-12,.35,v) for p in q]
            if name in('B','D'):
                pat='X.xxX.xxX.xxX.xx' if name=='B' else 'X.X.xxX.X.X.xxxx'
                for k,x in enumerate(pat):
                    if x=='.': continue
                    for g in('gtrL','gtrR'): [A(g,t+k*.25,lo+o,.42 if x=='X' else .17,106 if x=='X' else 82) for o in((0,7,12) if x=='X' else (0,7))]
                    A('bass',t+k*.25,lo-12 if lo>=36 else lo,.22,108 if x=='X' else 88)
                for k in range(16): A('viola',t+k*.25,(q+[q[0]+12])[[0,1,2,3,2,1,2,3,3,2,1,0,1,2,3,2][k]],.22,64+(22 if k%4==0 else 0))
                for p in q: A('choir',t,p,3.95,92); A('pad',t,p,3.95,70)
                A('tbn',t,lo+12,1.8,104); A('tbn',t+2,lo+12+(7 if name=='D' else 0),1.8,96)
            if name=='C':     # organ alone with bass and a galloping kick: figures that run up and down the chord
                e=[q[0],q[1],q[2],q[0]+12,q[1]+12,q[2]+12]; fig=[0,2,1,3,2,4,3,5,4,3,5,4,3,2,1,2] if i%2==0 else [5,4,3,4,3,2,3,2,1,2,1,0,1,2,3,4]
                for k,p in enumerate(fig): A('organ',t+k*.25,e[p]+(12 if i>3 else 0),.25,100)
                for p in(lo,lo+12): A('organ',t,p,3.9,96)
                for x in(0,1.5,3): [A('organ',t+x,p-12,.8,88) for p in q]; [A('brass',t+x,p-12,.5,104) for p in q] if i>3 else 0
                for k in range(8): A('bass',t+k*.5,lo-12 if lo>=36 else lo,.3,96)
                for p in q: A('choir',t,p,3.95,70+3*i)
            # drums
            if name in('A','B','D','E'):
                ks={'A':[0,.25,.75,1.5,2,2.25,2.75,3.5],'E':[0,.25,.75,1.5,2,2.25,2.75,3.5],'B':[0,.5,.75,1.5,2,2.5,2.75,3.5],'D':[k*.25 for k in range(16) if k%4!=1]}[name]
                fill=last or i==3
                for x in ks: d(x,'k',120 if x%1==0 else 104)
                for x in(1,3):
                    if not(last and x==3): d(x,'s',124); d(x,'s2',84)
                for k in range(8):
                    if last and k>3: break
                    d(k*.5,'ch' if name=='D' and k%2==0 else 'rb' if name=='D' else 'r' if name=='B' else 'h',98 if k%2==0 else 72)
                if i%4==0 or name=='D' and i%2==0: d(0,'c',120); d(0,'c2',100 if i==0 else 60)
                if last: [d(2+k*.25,['s','s','t1','t1','t2','t2','t4','t4'][k],96+4*k) for k in range(8)]
                elif fill: [d(3+k*.25,['t1','t2','t3','t4'][k],108) for k in range(4)]
            else:
                for x in(0,.75,1.5,2,2.75,3.5): A('taiko',t+x,43 if x%2 else 38,.6,112 if x in(0,2) else 92); 
                if name=='C': [d(k*.25,'k',100 if k%4==0 else 78) for k in range(16) if k%4!=1]; [d(x,'s',104) for x in(1,3)] if i>3 else 0
                if i==0: d(0,'c',116)
                if last: [d(k*.25,'s',52+4*k) for k in range(16)]
            for x in((0,2) if name!='I' else (0,1.5,3)): A('timp',t+x,36+CH[c][0]%12 if CH[c][0]<8 else 24+CH[c][0],.7,108)
            if last: [A('timp',t+3+k*.25,43,.25,84+8*k) for k in range(4)]
        if name=='B': S.line('horn',MB,t0,108,-12); S.line('tpt',MB,t0,102 if seen[name]>1 else 88); S.line('vln',MB,t0,100,0,1.); S.line('vln',MB,t0,86,12,1.); 
        if name=='B' and seen[name]>1: S.line('lead',MB,t0,90); S.line('organ',MB,t0,84)
        if name=='D':
            for q_,v,tr in(('tpt',112,0),('vln',106,0),('vln',90,12),('horn',110,-12),('lead',96,0),('brass',100,-12),('choirT',104,0),('organ',84,-12)): S.line(q_,MD,t0,v,tr)
        if name=='I': S.line('horn','C4:3 Db4:1 | C4:2 G3:2 | Db4:2 F4:1 Ab4:1 | G4:3.8',t0,108); S.line('tbn','C3:3 Db3:1 | C3:2 G2:2 | Db3:2 F3:1 Ab3:1 | G3:3.8',t0,108)
        b+=len(ch)
    return S,sec,b*4
def town():
    """Morning in the village: picked guitar, a flute tune that a violin answers, light hand drum. G major, unhurried."""
    S=Song(92); A=S.add
    ARR=[('I',['G','C2','G','D']),('A',['G','Em','C2','D','G','Bm','C2','D']),('B',['Em','Bm','C2','G','Am','G','C2','D']),('A',['G','Em','C2','D','G','Bm','C2','G']),('C',['C2','D','Bm','Em','C2','G','Am','D']),('A',['G','Em','C2','D'])]
    MA='D5:1 G5:1 B5:1.5 A5:.5 | G5:1.5 F#5:.5 E5:2 | E5:.5 F#5:.5 G5:1 C6:1 B5:.5 A5:.5 | A5:3 -:1 | D5:1 G5:1 B5:1.5 C6:.5 | D6:1.5 B5:.5 F#5:2 | G5:.5 A5:.5 B5:1 E5:1 G5:1 | %s'
    MB='B5:1.5 A5:.5 G5:1 E5:1 | F#5:2 D5:2 | E5:1 G5:1 C6:1 B5:.5 A5:.5 | B5:3 D5:1 | C6:1.5 B5:.5 A5:1 E5:1 | B5:1.5 A5:.5 G5:1 D5:1 | E5:1 G5:1 A5:1 C6:1 | A5:3 -:1'
    MC='G5:2 E5:1 G5:1 | A5:1.5 B5:.5 A5:1 F#5:1 | D5:1 F#5:1 B5:1.5 A5:.5 | G5:3 E5:1 | C6:1.5 B5:.5 G5:1 E5:1 | D5:1 G5:1 B5:2 | C6:1 B5:1 A5:1 E5:1 | F#5:1 A5:1 D6:1.5 C6:.5'
    b=0; sec={}; n=0
    for name,ch in ARR:
        t0=b*4; sec[name+(str(n) if name=='A' else '')]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; r=tones(c,43)[0]; q=voiced(c,57); q5=q+[q[0]+12,q[1]+12]
            for k,p in enumerate([0,2,3,4,2,3,1,3]): A('nylon',t+k*.5,q5[p],1.4,74+(12 if k==0 else 0)-(6 if k%2 else 0))
            A('nylon',t,r-12 if r>50 else r,1.9,86); A('nylon',t+2,r+7 if r<48 else r-5,1.9,76)
            if name!='I': A('upright',t,r-12,1.7,84); A('upright',t+2,(r-5 if r>=48 else r+7)-(12 if r<43 else 0)-(12 if r-5>=43 else 0),1.6,74)
            if name in('B','C') or n==2:
                for p in q: A('pad',t,p,3.95,58)
            if name=='C': [A('harp',t+k*.25,(q5+[q[2]+12,q[0]+24,q[1]+24])[k],1.2,66) for k in range(8)]
            if name!='I' and not(name=='A' and n==0 and i<4):
                for x,p,v in((0,64,70),(1.5,63,56),(2,64,60),(2.5,63,50),(3.5,63,58)): A('hand',t+x,p,.3,v)
                for k in range(8): A('hand',t+k*.5,70,.1,40 if k%2 else 30)
        e='A5:2 F#5:1 D5:1' if n==0 else 'G5:3 -:1'
        if name=='A': S.line('flute' if n!=1 else 'fiddle',MA%e if len(ch)==8 else ' | '.join((MA%e).split(' | ')[:4]),t0,92,0,.98,4); n+=1
        if name=='B': S.line('fiddle',MB,t0,86,0,1.,4); S.line('oboe',MB,t0,58,-12,1.,2)
        if name=='C': S.line('flute',MC,t0,92,0,1.,4); S.line('fiddle',MC,t0,72,-12,1.,2)
        b+=len(ch)
    return S,sec,b*4
def overworld():
    """The world map: open sky, a long road. Horn and strings carry the tune over a rolling harp and light drums. D major."""
    S=Song(104); A=S.add
    MA='D5:1.5 E5:.5 F#5:1 A5:1 | G5:1.5 F#5:.5 E5:2 | D5:1 B4:1 D5:1 G5:1 | F#5:1.5 E5:.5 E5:2 | D5:1.5 E5:.5 F#5:1 A5:1 | B5:1.5 A5:.5 G5:2 | F#5:1 E5:1 D5:1 E5:1 | %s'
    MB='B5:2 A5:1 G5:1 | A5:1.5 F#5:.5 D5:2 | G5:2 F#5:1 E5:1 | F#5:3 D5:1 | B5:2 C#6:1 D6:1 | A5:1.5 F#5:.5 D5:2 | E5:1 F#5:1 G5:1 B5:1 | A5:4'
    ARR=[('I',['D','G','D','A']),('A',['D','A','G','A','D','G','Em','A']),('A',['D','A','G','A','D','G','A','D']),('B',['G','D','Em','Bm','G','D','Em','A']),('A',['D','A','G','A','D','G','A','D'])]
    ARR=ARR+ARR[1:2]; b=0; sec={}; n=0
    for name,ch in ARR:
        t0=b*4; sec[name+(str(n) if name=='A' else '')]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; r=tones(c,38)[0]; q=voiced(c,57); u=[q[0],q[1],q[2],q[0]+12,q[1]+12,q[0]+12,q[2],q[1]]
            for k in range(8): A('harp',t+k*.5,u[k],1.3,70+(12 if k==0 else 0))
            A('upright',t,r,1.8,84); A('upright',t+2,r+7 if r<45 else r-5,1.7,74)
            for x in q: A('pad',t,x,3.95,60)
            if name!='I':
                for x,p,v in((0,64,74),(1,63,46),(1.5,63,58),(2,64,66),(3,63,58),(3.5,63,50)): A('hand',t+x,p,.3,v)
                for k in range(8): A('hand',t+k*.5,70,.1,42 if k%2 else 30)
        if name=='A':
            m=MA%('C#5:2 E5:2' if n==0 or n==3 else 'D5:3 -:1'); S.line('fiddle' if n==1 else 'flute',m,t0,92,0,.98,4)
            if n==2: S.line('fiddle',m,t0,80,-12,1.,3)
            n+=1
        if name=='B': S.line('fiddle',MB,t0,90,0,1.,4); S.line('oboe',MB,t0,62,-12,1.,2)
        b+=len(ch)
    return S,sec,b*4
def ride():
    """On horseback: a gallop. The low strings and a shaker keep the hoofbeat (long, short short), a trumpet-like horn line over wide open chords. G major, 152."""
    S=Song(152); A=S.add
    MA='G4:1 B4:.5 D5:.5 G5:2 | F#5:1 E5:.5 D5:.5 E5:2 | C5:1 E5:.5 G5:.5 A5:1.5 G5:.5 | F#5:2 D5:2 | G5:1 F#5:.5 G5:.5 B5:2 | A5:1 G5:.5 F#5:.5 E5:2 | C5:1 D5:.5 E5:.5 G5:1 E5:1 | %s'
    MB='E5:1.5 G5:.5 B5:2 | A5:1.5 G5:.5 E5:2 | C5:1.5 E5:.5 A5:1 G5:1 | F#5:3 D5:1 | E5:1.5 G5:.5 B5:1 D6:1 | C6:1.5 B5:.5 A5:2 | G5:1 A5:1 B5:1 G5:1 | A5:4'
    ARR=[('I',['G','C','G','D']),('A',['G','Em','C','D','G','Em','C','D']),('A',['G','Em','C','D','G','Em','D','G']),('B',['Em','C','Am','D','Em','C','G','D']),('A',['G','Em','C','D','G','Em','D','G']),('A',['G','Em','C','D','G','Em','C','D'])]
    b=0; sec={}; n=0
    for name,ch in ARR:
        t0=b*4; sec[name+(str(n) if name=='A' else '')]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; r=tones(c,36)[0]; q=voiced(c,55)
            for k in range(4):
                for o_,v in((0,92),(.5,62),(.75,70)): A('upright',t+k+o_,r if k%2==0 else (r+7 if r<43 else r-5),.42 if o_==0 else .2,v)
                for o_,v in((0,64),(.5,44),(.75,52)): A('hand',t+k+o_,70,.1,v)
                A('hand',t+k,64 if k%2==0 else 63,.3,72 if k%2==0 else 58)
                for o_,v in((.5,66),(.75,58)):
                    for x in q: A('harp',t+k+o_,x+12,.4,v-8)
            for x in q: A('pad',t,x,3.95,64)
        if name=='A':
            m=MA%('D5:1 E5:1 F#5:2' if n in(0,3) else 'G5:3 -:1'); S.line('flute' if n%2==0 else 'fiddle',m,t0,94,0,.94,6); S.line('oboe',m,t0,66,-12,.94,3)
            if n>=2: S.line('fiddle',m,t0,78,0 if n%2==0 else -12,.96,3)
            n+=1
        if name=='B': S.line('fiddle',MB,t0,94,0,1.,5); S.line('flute',MB,t0,60,12 if False else 0,.98,2)
        b+=len(ch)
    return S,sec,b*4
def shore():
    """The strange beach: slow guitar, a flute that is not sure where it is. Waves go in underneath afterwards. F major with a warm bIII."""
    S=Song(66); A=S.add; ARR=[('A',['F','C2','Gm','Bb','F','Am','Bb','C2']),('B',['Bb','F','Eb','C2','Dm','Am','Bb','C2'])]; ARR=ARR*2; b=0; sec={}
    M={'A':'C5:2 A4:1 C5:1 | E5:3 -:1 | D5:2 Bb4:1 D5:1 | F5:3 -:1 | C5:2 F5:1 A5:1 | G5:2 E5:2 | F5:1.5 D5:.5 Bb4:2 | C5:3 -:1','B':'D5:1 F5:1 Bb5:2 | A5:2 F5:2 | G5:1.5 F5:.5 Eb5:2 | E5:3 -:1 | F5:1 E5:1 D5:2 | C5:2 E5:2 | D5:1 F5:1 A5:1 G5:1 | E5:3 -:1'}
    for z,(name,ch) in enumerate(ARR):
        t0=b*4; sec[name+str(z//2)]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; r=tones(c,41)[0]; q=voiced(c,57)
            for k,x in enumerate([q[0],q[2],q[1]+12,q[2],q[0]+12,q[1]]): A('nylon',t+(0,.75,1.5,2,2.5,3.25)[k],x,2.2,68+(8 if k==0 else 0))
            A('nylon',t,r,3.6,78)
            for x in q: A('pad',t,x,3.98,56)
        S.line('flute',M[name],t0,78,0,1.,3); b+=len(ch)
    return S,sec,b*4
def castle():
    """The ruined castle: E minor, slow, mostly bells and low strings with a lot of room in it. A harp keeps walking so that you do too."""
    S=Song(84); A=S.add; CH.setdefault('Em',(4,[0,3,7])); CH.setdefault('B',(11,[0,4,7])); CH.setdefault('F#dim',(6,[0,3,6]))
    ARR=[('A',['Em','Em','C','B','Em','G','Am','B']),('B',['C','D','Em','Em','Am','Em','F#dim','B'])]*2
    MA='B4:3 E5:1 | F#5:1.5 E5:.5 B4:2 | C5:2 B4:1 G4:1 | F#4:4 | B4:3 E5:1 | G5:1.5 F#5:.5 D5:2 | C5:1 E5:1 A4:2 | B4:2 D#5:2'.replace('D#5','Eb5')
    MB='E5:2 G5:2 | F#5:1.5 E5:.5 D5:2 | E5:1 B4:3 | -:2 G4:1 B4:1 | C5:2 E5:1 A5:1 | G5:2 E5:2 | F#5:1 E5:1 C5:2 | B4:4'
    b=0; sec={}; seen={}
    for name,ch in ARR:
        t0=b*4; k_=name+str(seen.get(name,0)); n=seen.get(name,0); seen[name]=n+1; sec[k_]=t0
        for i,c in enumerate(ch):
            t=t0+4*i; q=voiced(c,52); lo=28+(CH[c][0]-28)%12
            A('upright',t,lo+12,3.8,70); A('cello',t,lo+12,4,58)
            for p in q: A('viola',t,p,4.05,46)
            u=voiced(c,64); w=[lo+24,u[0],u[1],u[2],u[1]+12-12,u[2],u[1],u[0]]
            for k,p in enumerate(w): A('harp',t+k*.5,p,.9,62-(8 if k%2 else 0)+(6 if k==0 else 0))
            if i%4==0: A('bell',t,lo+24,4,60)
            if name=='B':
                for p in q: A('choir',t,p+12,4.05,44)
        S.line('flute' if name=='A' else 'oboe',MA if name=='A' else MB,t0,70 if name=='A' else 60,0,1.0,4)
        b+=len(ch)
    return S,sec,b*4
def title():
    """The title screen: a lone piano over a ringing bell, a cello that answers, then strings and choir open the tune up. E minor turning to G major, slow."""
    S=Song(76); A=S.add
    ARR=[('I',['Em','C2','G','D']),('A',['Em','C2','G','D','Em','C2','Am','D']),('B',['C2','D','Bm','Em','C2','G','Am','D']),('C',['G','D','Em','C2','G','Bm','C2','D']),('T',['Em','C2','G','D']),('A',['Em','C2','G','D'])]
    MA='E5:1.5 F#5:.5 G5:1 B5:1 | A5:1.5 G5:.5 E5:2 | D5:1 G5:1 B5:1.5 A5:.5 | F#5:3 -:1 | E5:1.5 F#5:.5 G5:1 B5:1 | C6:1.5 B5:.5 G5:2 | A5:1 G5:1 E5:1 C5:1 | D5:3 -:1'
    MB='G4:2 E4:1 G4:1 | A4:3 F#4:1 | B4:2 F#4:1 D4:1 | G4:3 -:1 | E4:1 G4:1 C5:1.5 B4:.5 | B4:2 G4:1 D4:1 | C5:2 B4:1 A4:1 | A4:3 -:1'
    MC='D5:1 G5:1 B5:2 | A5:1.5 B5:.5 A5:1 F#5:1 | G5:1 B5:1 E6:2 | D6:1.5 C6:.5 G5:2 | B5:1 D6:1 G6:2 | F#6:1.5 D6:.5 B5:2 | E6:1 D6:1 C6:1 G5:1 | A5:3 -:1'
    b=0; sec={}; n=0
    for name,ch in ARR:
        t0=b*4; sec[name+(str(n) if name=='A' else '')]=t0; big=name=='C'
        for i,c in enumerate(ch):
            t=t0+4*i; r=tones(c,40)[0]; r=r if r<48 else r-12; q=voiced(c,59); w=[r,r+7,q[0],q[1],q[2],q[1]+12,q[2],q[1]]
            for k,p in enumerate(w): A('piano',t+k*.5,p,2.2 if k<2 else 1.3,(66 if big else 58)+(12 if k==0 else 0)-(5 if k%2 else 0))
            if i%4==0: A('bell',t,q[0]+12,4,54 if name in('I','T') else 46)
            if name in('B','T') or n==2 and name=='A':
                for p in q: A('pad',t,p,3.95,62)
            if big:
                for p in q: A('pad',t,p,3.95,78); A('choir',t,p,3.95,66)
                [A('harp',t+k*.25,(q+[v+12 for v in q]+[q[0]+24,q[1]+24])[k],1.4,62) for k in range(8)]
                A('bass',t,r-12 if r>=40 else r,3.8,74); A('celli',t,r+12,3.9,76)
            if name in('I','T') and i%2==0: A('harp',t+2,q[0]+24,2,46); A('harp',t+2.5,q[1]+24,1.5,42)
        if name=='A': S.line('piano',MA if len(ch)==8 else ' | '.join(MA.split(' | ')[:4]),t0,84,0,1.1,4); n+=1; (n==2 and S.line('flute',' | '.join(MA.split(' | ')[:4]),t0,62,0,1.,2))
        if name=='B': S.line('cello',MB,t0,88,0,1.02,3)
        if big: S.line('vln',MC,t0,84,0,1.02,3); S.line('horn',MC,t0,66,-12,1.02,3); S.line('piano',MC,t0,70,0,1.1,3)
        b+=len(ch)
    return S,sec,b*4
def lose():
    S=Song(66); S.line('cello','G3:1 F3:.5 Eb3:.5 D3:1 C3:3',0,96); S.line('piano','G4:1 F4:.5 Eb4:.5 D4:1 C4:3',0,84)
    for t,c,l in((0,'Eb',1),(1,'Bb',1),(2,'G',1),(3,'Cm',3)): [S.add('pad',t,p,l,76) for p in voiced(c,55)]; S.add('bass',t,24+CH[c][0]%12+(12 if CH[c][0]<4 else 0),l,84)
    S.add('bell',3,48,3,80); return S,{},7
def win():
    S=Song(132); A=S.add
    # a short, bright cadence in D major of its own
    S.line('tpt','A4:.5 D5:.5 F#5:.5 A5:1 G5:.5 F#5:.5 E5:.5 | G5:.75 A5:.75 B5:.5 A5:1 C#6:1 | D6:4',0,106); S.line('horn','A4:.5 D5:.5 F#5:.5 A5:1 G5:.5 F#5:.5 E5:.5 | G5:.75 A5:.75 B5:.5 A5:1 C#6:1 | D6:4',0,98,-12); S.line('vln','-:4 | G5:.75 A5:.75 B5:.5 A5:1 C#6:1 | D6:4',0,96,12)
    for t,l,ps in((0,1.4,(50,54,57,62)),(1.5,2.4,(43,50,55,59)),(4,1.9,(43,50,55,59)),(6,1.9,(45,52,57,61)),(8,4,(38,50,54,57,62,66))):
        for p in ps: A('brass',t,p,l,90); A('pad',t,p+12,l,78); A('choir',t,p+12,l,76)
        A('bass',t,ps[0]-12 if ps[0]>40 else ps[0],l,96)
    for x,p,v in((0,'c',110),(0,'k',112),(1.5,'k',104),(1.5,'s',96),(4,'c',100),(4,'k',110),(5,'s',100),(6,'k',108),(8,'c',118),(8,'c2',110),(8,'k',118)): A('drums',x,D[p],.3,v)
    for k in range(8): A('drums',6+k*.25,D['s'],.2,66+6*k); A('timp',6+k*.25,45,.3,60+6*k)
    A('timp',8,38,2,112)
    for k,p in enumerate((62,66,69,74,78,81,86,90)): A('piano',8+k*.125,p,3,80)
    return S,{},14
#        program, gain, pan, reverb send, low cut
MIX={'drums':(16,1.0,0,.10,30),'taiko':(116,.75,0,.30,30),'timp':(47,.75,.1,.35,35),'bass':(34,.95,0,.02,35),'gtrL':(30,.36,-.8,.06,90),'gtrR':(29,.40,.8,.06,90),'viola':(48,.62,-.25,.22,160),'vln':(48,.72,.3,.32,220),'pad':(49,.34,0,.35,180),'celli':(42,.6,-.3,.3,70),'choir':(52,.42,0,.45,200),'choirT':(52,.5,0,.45,250),'tpt':(56,.80,.15,.28,200),'horn':(60,.80,-.3,.34,110),'tbn':(57,.55,.3,.26,70),'brass':(61,.55,-.1,.24,110),'piano':(0,.62,.25,.18,150),'pizz':(45,.6,-.4,.3,200),'lead':(81,.13,-.1,.2,250),'organ':(19,.62,0,.30,90),'bell':(14,.62,.1,.45,120),'cello':(42,.70,-.2,.16,80),'nylon':(24,.80,-.15,.16,80),'upright':(32,.62,0,.08,40),'flute':(73,.66,.12,.34,250),'fiddle':(40,.52,.28,.34,200),'oboe':(68,.30,-.3,.3,200),'harp':(46,.42,.4,.34,150),'hand':(16,.42,.2,.18,120)}
def render(tag,S,total):
    rnd=random.Random(5); jit={}
    def stem(n):
        prog,*_=MIX[n]; dr=n in('drums','hand'); ch=9 if dr else 0; m=mido.MidiFile(ticks_per_beat=960); tr=mido.MidiTrack(); m.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(S.bpm))); tr.append(mido.Message('program_change',program=prog,channel=ch)); ev=[]; R=random.Random(n)
        cyc=S.cycle if hasattr(S,'cycle') else None; J={}
        for t,p,l,v in S.tr[n]:
            key=(round((t-S.first)%S.cycle,3) if cyc and t>=S.first else round(t,3)-999,p); j=J.setdefault(key,(R.gauss(0,.006 if not dr else .003),R.gauss(0,4)))     # same wobble on both passes, so the loop joins cleanly
            s=max(0,t+j[0]*S.bpm/60); v=int(min(127,max(20,v+j[1]))); ev+=[(s,1,p,v),(s+l,0,p,0)]
        ev.sort(key=lambda e:(e[0],e[1])); last=0
        for t,on,p,v in ev: k=int(t*960); tr.append(mido.Message('note_on' if on else 'note_off',note=p,velocity=v,channel=ch,time=k-last)); last=k
        f=f'{OUT}/{tag}_{n}'; m.save(f+'.mid'); subprocess.run(['fluidsynth','-ni','-R','0','-C','0','-g','0.5','-r',str(SR),'-F',f+'.wav',SF,f+'.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        x=wavfile.read(f+'.wav')[1].astype(np.float32)/32768; L=int((total*60/S.bpm+4)*SR); y=np.zeros((L,2),np.float32); k=min(L,len(x)); y[:k]=x[:k]; return n,y
    with ThreadPoolExecutor(4) as ex: st=dict(ex.map(stem,list(S.tr)))
    L=len(next(iter(st.values()))); dry=np.zeros((L,2)); send=np.zeros((L,2)); info={}
    for n,x in st.items():
        _,g,pan,rv,lc=MIX[n]; x=sosfilt(butter(2,lc,'high',fs=SR,output='sos'),x,axis=0)
        if n.startswith('gtr'): x=sosfilt(butter(2,5200,'low',fs=SR,output='sos'),x,axis=0)
        act=np.abs(x).max(1)>.002; rms=np.sqrt((x[act]**2).mean())+1e-9; x=x*(.1/rms if n!='drums' else .13/rms)                  # level every instrument first, then balance by ear-independent gains
        mono=x.mean(1,keepdims=True); w=.55 if n not in('gtrL','gtrR','bass') else .0; x=mono+(x-mono)*(w/.5); a=(pan+1)*np.pi/4; x=x*np.array([np.cos(a),np.sin(a)])*1.414*g
        info[n]=20*np.log10(np.sqrt((x[act]**2).mean())); dry+=x; send+=x*rv
    r=np.random.default_rng(3); T=int(2.1*SR); tt=np.arange(T)/SR; ir=r.normal(size=(T,2))*np.exp(-tt/.42)[:,None]; ir=sosfilt(butter(2,[220,6200],'band',fs=SR,output='sos'),ir,axis=0); ir[:int(.018*SR)]=0; ir/=np.sqrt((ir**2).sum(0))
    wet=np.stack([fftconvolve(send[:,c],ir[:,c])[:L] for c in(0,1)],1); mix=dry+wet*1.0
    mix=sosfilt(butter(2,32,'high',fs=SR,output='sos'),mix,axis=0)
    # presence and air, then glue compression and a soft ceiling
    hi=sosfilt(butter(1,5000,'high',fs=SR,output='sos'),mix,axis=0); mix=mix+hi*.45
    e=np.sqrt(np.convolve((mix**2).mean(1),np.ones(2205)/2205,'same'))+1e-6; ref=np.percentile(e,60); gr=np.minimum(1,(ref*1.0/e)**.45); mix*=gr[:,None]
    mix=mix/np.percentile(np.abs(mix),99.7)*.80; mix=np.tanh(mix*1.15)/np.tanh(1.15*1.25); mix*=.93/np.abs(mix).max()
    return mix,info
def save(k,m,rate='160k'): wavfile.write(f'{OUT}/{k}.wav',SR,(m*32767).astype(np.int16)); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{OUT}/{k}.wav','-b:a',rate,'-metadata',f'title={k}',f'{OUT}/{k}.mp3'],check=True)
def looped(k,song,first,again,into):
    """render once through and on into the repeat, then blend the last third of a second so the jump back cannot be heard"""
    S,sec,tot=song(); S.first=sec[first]; S.cycle=sec[again]-sec[first]; bt=60/S.bpm; mix,info=render(k,S,tot); a=(sec[first]+into)*bt; e=(sec[again]+into)*bt; ia,ie=int(round(a*SR)),int(round(e*SR)); xf=int(.35*SR); w=np.linspace(0,1,xf)[:,None]; w=w*w*(3-2*w)
    mix[ie-xf:ie]=mix[ie-xf:ie]*(1-w)+mix[ia-xf:ia]*w; mix[ie:ie+SR]=mix[ia:ia+SR]; mix=mix[:ie+SR]; save(k,mix); LOOP[k]=[ia/SR,ie/SR]
    db=lambda x:round(float(20*np.log10(np.sqrt((x**2).mean())+1e-9)),1); F=np.abs(np.fft.rfft(mix[ia:ie].mean(1)))**2; fr=np.fft.rfftfreq(ie-ia,1/SR); T_=F.sum()
    print(k,'loop %.2f-%.2f'%(a,e),'seam step %.3f typical %.3f'%(np.abs(mix[ie]-mix[ie-1]).max(),np.percentile(np.abs(np.diff(mix[ia:ie],axis=0)),99)),{n:db(mix[int(v*bt*SR):int((v+16)*bt*SR)]) for n,v in sec.items() if int((v+4)*bt*SR)<len(mix)},{n:round(float(10*np.log10(F[(fr>=l)&(fr<h)].sum()/T_)),1) for n,l,h in(('sub',20,60),('bass',60,200),('lowmid',200,600),('mid',600,2000),('pres',2000,5000),('air',5000,14000))},{n:round(float(v),1) for n,v in info.items()})
def cue(k,song,secs): S,_,t=song(); S.first=1e9; S.cycle=1; m,_=render(k,S,t); m=m[:int(secs*SR)]; m[-SR:]*=np.linspace(1,0,SR)[:,None]; save(k,m)
def waves():
    """put the sea under the beach tune: one slow swell after another, each fitting the loop exactly"""
    f=OUT+'/beach.wav'; x=wavfile.read(f)[1].astype(float)/32767; a,e=[int(round(v*SR)) for v in LOOP['beach']]; n=e-a; R=np.random.default_rng(8); fr=np.fft.rfftfreq(n,1/SR); t=np.arange(n)/n; w=np.zeros((n,2)); K=round(n/SR/8.2)
    for c in(0,1):
        band=lambda m,q:(lambda z:z/z.std())(np.fft.irfft(np.exp(-.5*(np.log2(np.maximum(fr,1)/m)/q)**2)*np.exp(2j*np.pi*R.random(len(fr)))/np.maximum(fr,20)**.5,n)); ph=(t*K-.05*c)%1; up=np.where(ph<.32,(ph/.32)**2.2,np.exp(-(ph-.32)*4.6)); ph2=(t*(K+3)+.4+.07*c)%1; u2=np.where(ph2<.4,(ph2/.4)**2,np.exp(-(ph2-.4)*5)); w[:,c]=band(420,1.0)*(.16+.8*up)+band(2600,.8)*up**1.6*.55+band(900,.8)*u2*.35
    w*=.075; L=len(x); x=x*.72; x+=w[(np.arange(L)-a)%n]; print('beach peak %.2f'%np.abs(x).max(),'seam %.4f'%np.abs(x[e]-x[e-1]).max()); save('beach',x*min(1,.93/np.abs(x).max()))
JOBS={'castle':lambda:looped('castle',castle,'A0','A1',8),'beach':lambda:(looped('beach',shore,'A0','A1',8),waves()),'ride':lambda:looped('ride',ride,'A0','A3',8),'map':lambda:looped('map',overworld,'A0','A3',8),'battle':lambda:looped('battle',battle,'A0','A1',8),'boss':lambda:looped('boss',boss,'A0','A1',8),'town':lambda:looped('town',town,'A0','A2',8),'title':lambda:looped('title',title,'A0','A1',8),'win':lambda:cue('win',win,8.6),'lose':lambda:cue('lose',lose,7.5)}
LOOP={}
for k in sys.argv[2:] or JOBS: JOBS[k]()
f=OUT+'/loops.json'; o=json.load(open(f)) if os.path.exists(f) else {}; o.update(LOOP); json.dump(o,open(f,'w'))
