# Marionette client for the old Firefox. usage: drive.py port url out seconds [js]
import socket,json,sys,time,base64,subprocess,os,tempfile
port,url,out=int(sys.argv[1]),sys.argv[2],sys.argv[3]; steps=json.loads(sys.argv[4])
prof=tempfile.mkdtemp(prefix='ffp'); open(prof+'/user.js','w').write('user_pref("marionette.port",%d);user_pref("webgl.force-enabled",true);user_pref("webgl.disable-fail-if-major-performance-caveat",true);user_pref("media.autoplay.default",0);user_pref("dom.disable_beforeunload",true);user_pref("app.update.enabled",false);user_pref("datareporting.policy.dataSubmissionEnabled",false);user_pref("network.proxy.type",0);user_pref("webgl.enable-webgl2",%s);'%(port,os.environ.get('GL2','false')))
env=dict(os.environ,LIBGL_ALWAYS_SOFTWARE='1',MOZ_DISABLE_CONTENT_SANDBOX='1',HOME=prof)
p=subprocess.Popen(['xvfb-run','-a','-s','-screen 0 1100x760x24','/tmp/ff78/firefox/firefox','--no-remote','--profile',prof,'-marionette','--width','1000','--height','700'],env=env,stdout=open(out+'.ff.log','w'),stderr=subprocess.STDOUT)
s=None
for _ in range(60):
    try: s=socket.create_connection(('127.0.0.1',port),2); break
    except OSError: time.sleep(.5)
s.settimeout(100)
def rd():
    n=b''
    while True:
        c=s.recv(1)
        if c==b':': break
        n+=c
    n=int(n);b=b''
    while len(b)<n: b+=s.recv(n-len(b))
    return json.loads(b)
rd(); i=0
def cmd(name,**a):
    global i; i+=1; m=json.dumps([0,i,name,a]).encode(); s.sendall(str(len(m)).encode()+b':'+m); r=rd()
    if r[2]: raise Exception(r[2].get('message')+' '+str(r[2].get('stacktrace'))[:300])
    return r[3]
try:
    cmd('WebDriver:NewSession',capabilities={}); cmd('WebDriver:SetTimeouts',script=90000,pageLoad=60000); cmd('WebDriver:Navigate',url=url)
    js=lambda c: cmd('WebDriver:ExecuteScript',script=c,args=[])['value']
    js("window.ERR_=[];window.addEventListener('error',function(e){ERR_.push(e.message+' '+(e.filename||'').slice(-12)+':'+e.lineno+':'+e.colno)});window.addEventListener('unhandledrejection',function(e){ERR_.push('rej '+(e.reason&&e.reason.stack||e.reason))});")
    for st in steps:
        if st[0]=='wait':
            t0=time.time()
            while time.time()-t0<st[2]:
                try:
                    if js('return !!('+st[1]+')'): break
                except Exception as e: pass
                time.sleep(.5)
            print('wait',st[1][:50],round(time.time()-t0,1),'s',flush=True)
        elif st[0]=='js': print('js',str(js(st[1]))[:900],flush=True)
        elif st[0]=='sleep': time.sleep(st[1])
        elif st[0]=='pic': open(out+'_'+st[1]+'.png','wb').write(base64.b64decode(cmd('WebDriver:TakeScreenshot',full=False)['value'])); print('pic',st[1],flush=True)
    print('errors',js('return JSON.stringify(ERR_)'))
finally:
    try: cmd('Marionette:Quit',flags=['eForceQuit'])
    except Exception: pass
    p.terminate()
