"""Records every spoken line in battle/lines.js with Kokoro-82M (Apache licence) and writes battle/audio/voice/<id>.mp3
usage: python voices.py <folder with kokoro-v1.0.onnx and voices-v1.0.bin> [text to match]"""
import sys,os,json,subprocess,numpy as np,soundfile as sf
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
from fractions import Fraction
from kokoro_onnx import Kokoro
D=sys.argv[1]; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=ROOT+'/battle/audio/voice'; os.makedirs(OUT,exist_ok=True); only=sys.argv[2] if len(sys.argv)>2 else ''
L=json.loads(subprocess.check_output(['node','--input-type=module','-e',f"import {{all,voiceId}} from 'file://{ROOT}/battle/lines.js';console.log(JSON.stringify(all().map(([w,s])=>[w,s,voiceId(w,s)])))"]))
#        voice blend, speed, pitch factor
CAST={'Nila':({'af_heart':.4,'bf_isabella':.6},1.04,1.02),'Blacksmith':({'am_adam':.5,'am_onyx':.5},.94,.92),'Idris':({'am_eric':.5,'bm_fable':.5},1.06,1.04),'Sarro':({'bm_lewis':.6,'bm_george':.4},.92,.96),'Shopkeeper':({'am_onyx':.5,'bm_fable':.5},1.06,1.0),'Gatekeeper':({'am_liam':1},1.0,.98),'Tamo':({'af_sky':.6,'af_jessica':.4},1.06,1.18),'Kesi':({'af_kore':1},1.0,1.0),'Brisa':({'bf_alice':1},1.0,.98),'Narrator':({'bm_daniel':.7,'bf_emma':.3},.95,1.0),'King':({'bm_george':.6,'bm_fable':.4},1.02,1.0),'Lina':({'af_sarah':1},1.08,1.03),'Tess':({'af_nova':1},.94,1.02),'Marta':({'bf_isabella':1},1.0,1),'Rusk':({'am_adam':1},1.02,1),'Joren':({'am_fenrir':1},.98,1),'Ansel':({'bm_lewis':1},.86,.95),'Bo':({'af_jessica':1},1.0,1.17),'???':({'af_aoede':.7,'af_nicole':.3},.90,.97),'Sable':({'af_aoede':1},1.02,1.0),'Mom':({'af_heart':1},.96,1),'Hero':({'am_michael':1},.98,.98),'Dax':({'am_puck':1},1.08,1.02),'Dax!':({'am_puck':1},1.0,1.05),'Innkeeper':({'af_bella':1},1.0,1),'Fruit seller':({'bm_fable':1},1.03,1),'Old Brannoch':({'bm_george':1},.88,.93),'Smith':({'am_onyx':.6,'bm_lewis':.4},.98,.97),'Peddler':({'am_eric':1},.98,.97),'Miller':({'bf_emma':1},.98,1),'Pip':({'af_sky':1},.98,1.15)}
K=Kokoro(D+'/kokoro-v1.0.onnx',D+'/voices-v1.0.bin'); SR=24000; rng=np.random.default_rng(3)
ir=rng.normal(size=int(.22*SR))*np.exp(-np.arange(int(.22*SR))/SR*26); ir=sosfilt(butter(2,[250,4200],'band',fs=SR,output='sos'),ir); ir/=np.sqrt((ir**2).sum())
for who,text,i in L:
    if os.path.exists(f'{OUT}/{i}.mp3') and not only: continue
    if only and only.lower() not in (who+' '+text).lower(): continue
    yell='!!!!' in text; vs,sp,pf=CAST[who]; sp,pf=(sp*.82,pf*1.09) if yell else (sp,pf); v=sum(K.get_voice_style(n)*w for n,w in vs.items()); t=text.replace('wake UP','wake up').replace('Shh.','Shhh.').replace('Grr.','Grrr!').replace('YOU','you').replace('...',',').replace('…','.').replace('’',"'").replace('WATCH OUT FOR WOLVES','watch out for wolves').replace('MAX!!!!!!!!','Maaax!!').replace('BRO!!!!!!!!','Brooo!!').replace('WHAT ARE you DOING!!!!!!!!','What are you doing?!').replace('alive lol','alive, lawl')
    a,sr=K.create(t,voice=v,speed=sp/pf,lang='en-gb' if any(n[0]=='b' for n in vs) else 'en-us',trim=False)
    f=Fraction(pf).limit_denominator(100); a=resample_poly(a,f.denominator,f.numerator) if f!=1 else a
    e=np.sqrt(np.convolve(a**2,np.ones(480)/480,'same')); on=np.where(e>e.max()*.02)[0]; a=a[max(0,on[0]-700):on[-1]+2600]; n=len(a); w=np.ones(n); w[:200]=np.linspace(0,1,200); w[-2200:]=np.linspace(1,0,2200)**2; a=a*w
    a=sosfilt(butter(2,75,'high',fs=SR,output='sos'),a)
    if yell: a=np.tanh(a/np.abs(a).max()*2.0)*.8; a=np.r_[a,np.zeros(9000)]; a=a+.30*fftconvolve(a,ir)[:len(a)]      # at the top of their lungs
    elif who=='Dax!':      # heard through a thick door: no treble, a bit of boom
        a=np.tanh(a/np.abs(a).max()*2.2); a=sosfilt(butter(3,1500,'low',fs=SR,output='sos'),a)*1.0; a=np.r_[a,np.zeros(4000)]; a=a+.22*fftconvolve(a,ir)[:len(a)]
    else: a=np.r_[a,np.zeros(3000)]; a=a+.045*fftconvolve(a,ir)[:len(a)]
    p=np.abs(a); r=np.sqrt((a[p>p.max()*.05]**2).mean()); a=a/r*.13; a=np.tanh(a*1.1)/1.1; a=a*min(1,.89/np.abs(a).max()); q=f'/tmp/v_{i}.wav'; sf.write(q,a,SR)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',q,'-codec:a','libmp3lame','-b:a','56k','-ac','1',f'{OUT}/{i}.mp3'],check=True); os.remove(q); print(i,who,'%.1fs'%(len(a)/SR),'peak %.2f'%np.abs(a).max(),text,flush=True)
