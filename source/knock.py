"""Somebody at the door: python3 source/knock.py outdir. Cut from a real recording, BigSoundBank #0015 "Door" by Joseph Sardin (CC0, raw/knock/).
Writes doorknock (three polite ones), rattle (impatient) and bang (fists, the frame shakes)."""
import numpy as np,subprocess,sys,os
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.io import wavfile
SR=44100;O=sys.argv[1];os.makedirs(O,exist_ok=True);rg=np.random.default_rng(4);R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',R+'/raw/knock/door-s0015.mp3','-ac','1','-ar','44100','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
F=lambda y,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),y)
def cut(at):          # one knock, from just before the knuckles land
    a=int((at-.05)*SR);s=x[a:a+int(.30*SR)];i=np.argmax(np.abs(s)>.12*np.abs(s).max());s=s[max(0,i-60):][:int(.21*SR)].copy();n=int(.05*SR);s[-n:]*=np.linspace(1,0,n)**2;s[:30]*=np.linspace(0,1,30);return s/np.sqrt((s**2).sum())
H=[cut(t) for t in(.17,.92,1.55,2.2,2.87,3.41,3.63,3.87)]
def bright(s,lo,mid,hi):return s*1+F(s,110,'low')*lo+F(s,(300,1100),'band')*mid+F(s,1100,'high')*hi
def slow(s,k):        # lower and longer: a heavier hand on the same door
    n=int(len(s)*k);return np.interp(np.arange(n)/k,np.arange(len(s)),s)
def click(d,f,g):     # knuckle on wood, a millisecond or two
    n=int(.02*SR);t=np.arange(n)/SR;return g*F(rg.normal(size=n)*np.exp(-t/d),(f*.6,f*1.6),'band')
def latch(g):         # the bolt jumps in its plate
    n=int(.09*SR);t=np.arange(n)/SR;return g*sum(a*np.sin(2*np.pi*f*t+rg.random()*6)*np.exp(-t/d) for f,a,d in((1870,1,.016),(2630,.7,.012),(3910,.5,.009),(5230,.25,.006)))
def play(hits,room,wet,top):
    n=int((max(h[0] for h in hits)+.9)*SR);y=np.zeros(n)
    for t,s in hits:a=int(t*SR);y[a:a+len(s)]+=s[:n-a]
    m=int(room*2.4*SR);ir=rg.normal(size=m)*np.exp(-np.arange(m)/SR/(room/2.8));ir[:int(.004*SR)]=0
    for d,g in((.007,9),(.013,7),(.021,6),(.034,4)):ir[int(d*SR)]+=g          # the first echoes from the walls of a small room
    ir=F(F(ir,170,'high'),5200,'low');ir/=np.sqrt((ir**2).sum());y=y+wet*fftconvolve(y,ir)[:n];y=F(F(y,55,'high'),top,'low');f=int(.12*SR);y[-f:]*=np.linspace(1,0,f);return y
def out(n,y,p,k=1.6):
    y=np.tanh(y/np.abs(y).max()*k)/np.tanh(k)*p;wavfile.write(f'{O}/{n}.wav',SR,(y*32767).astype(np.int16));subprocess.run(['ffmpeg','-v','error','-y','-i',f'{O}/{n}.wav','-b:a','128k',f'{O}/{n}.mp3'],check=True);os.remove(f'{O}/{n}.wav')
kn=lambda i,g:g*bright(H[i],.2,1.5,3.2)
def one(t,i,g):return[(t,kn(i,g)),(t,click(.0016,2300,.035*g)),(t+.004,click(.0012,3100,.018*g))]
out('doorknock',play(one(0,5,.86)+one(.245,6,.92)+one(.50,7,1.08),.42,.34,7500),.92)
out('rattle',play(one(0,3,.85)+one(.155,1,.80)+one(.305,6,.95)+one(.465,4,.88)+one(.615,7,1.12),.42,.32,7800),.92)
def fist(t,i,g,k):return[(t,g*bright(slow(H[i],k),3.2,1.7,2.6)),(t,click(.004,900,.05*g)),(t+.022,latch(.012*g)),(t+.055,latch(.007*g))]
out('bang',play(fist(0,7,1.,1.32)+fist(.27,5,1.05,1.38)+fist(.53,6,1.,1.30)+fist(.86,7,1.25,1.42),.5,.36,6800),.96,2.0)
