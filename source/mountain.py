"""The mountain road: gusting wind with a slow, distant pad and a few glass bells. Loops from 4 s to 52 s. Use: mountain.py outdir"""
import sys,numpy as np,subprocess
from scipy.io import wavfile
SR=44100; L=48; N=SR*L; t=np.arange(N)/SR; R=np.random.default_rng(5); f=np.fft.rfftfreq(N,1/SR); out=np.zeros((2,N))
per=lambda k,p: .5+.5*np.sin(2*np.pi*k*t/L+p)              # slow swell that fits the loop exactly
def band(c,w):                                             # looping band of noise
    s=np.exp(-.5*((np.log2(np.maximum(f,1)/c))/w)**2)*np.exp(2j*np.pi*R.random(len(f)))/np.maximum(f,20)**.5; x=np.fft.irfft(s,N); return x/np.std(x)
for ch in(0,1):
    out[ch]+=.050*band(230,.7)*(.35+per(3,ch*.6)*per(5,1.)); out[ch]+=.024*band(620,.35)*(.15+per(5,2+ch*.7)*per(7,.4))**1.5; out[ch]+=.007*band(1500,.25)*per(4,4+ch)**3
hz=lambda m:440*2**((m-69)/12)
for i,ch in enumerate([(40,47,55,59,66),(36,48,55,59,64),(45,52,57,60,64),(43,50,55,59,62)]):   # four chords, 12 s each
    c=(i*12+6)*SR; k=(np.arange(N)-c+N//2)%N-N//2; e=np.exp(-.5*(k/SR/4.1)**2)
    for j,m in enumerate(ch):
        for d in(-1,1):
            q=np.round(hz(m)*(1+d*.0016)*L)/L; w=np.sin(2*np.pi*q*t+j+d)+.22*np.sin(4*np.pi*q*t+j); out[0 if d<0 else 1]+=.016*e*w; out[1 if d<0 else 0]+=.008*e*w
for at,m,p in[(3,83,.3),(8.5,78,.7),(15,79,.4),(21.5,83,.6),(27,76,.3),(34,84,.7),(40,81,.4),(44.5,86,.6)]:
    s=np.arange(SR*6)/SR; b=sum(a*np.sin(2*np.pi*hz(m)*r*s)*np.exp(-s*z) for r,a,z in[(1,1,1.1),(2.76,.30,2.4),(5.4,.10,5)])*np.minimum(1,s/.004)*.030
    for dl,g in((0,1),(.43,.42),(.86,.2),(1.29,.1)): ix=(int((at+dl)*SR)+np.arange(len(b)))%N; out[0,ix]+=b*g*(1-p); out[1,ix]+=b*g*p
out*=.5/np.abs(out).max(); x=np.concatenate([out[:,-4*SR:],out,out[:,:2*SR]],1); p=sys.argv[1]
print('rms',np.sqrt((out**2).mean()).round(3),'seam jump',np.abs(out[:,0]-out[:,-1]).max().round(4))
wavfile.write(p+'/mountain.wav',SR,(x.T*32767).astype(np.int16)); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',p+'/mountain.wav','-b:a','160k',p+'/mountain.mp3'],check=True)
