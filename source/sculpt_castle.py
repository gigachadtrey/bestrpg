# Parts for the castle cast. sculpt.py runs the block that belongs to WHO, inside its own names (tube, slab, add, trow, side ...).
if KNI:
    # ---- ghost knight: full plate over torn cloth, a closed helm with a black slit (the game puts the glowing eyes in it)
    A_='armor'; hd={'head':1}
    # legs: cuisse, knee, greave, pointed sabaton
    for s,n in((1,'L'),(-1,'R')):
        a,b,c=side(HIP+V(0,0,-.005),s),side(KN,s),side(V(.108,.020,.095),s); k=.5; P=lambda t:a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k))
        lw=lerpw((-.10,{'hips':1}),(0,{'hips':.5,f'thigh.{n}':.5}),(.12,{f'thigh.{n}':1}),(.44,{f'thigh.{n}':1}),(.5,{f'thigh.{n}':.5,f'shin.{n}':.5}),(.56,{f'shin.{n}':1}),(1,{f'shin.{n}':1}))
        ts=[-.10,-.04,.04,.14,.28,.40,.47,.53,.60,.72,.86,.97]; rr=[(.060,.058),(.084,.082),(.094,.096),(.094,.096),(.086,.088),(.076,.078),(.066,.067),(.064,.064),(.070,.068),(.070,.070),(.058,.056),(.062,.066)]
        tube('gleg.'+n,A_,[P(t) for t in ts],rr,[lw(t) for t in ts],n=12,p=2.2)
        tube('gthigh.'+n,A_,[P(t) for t in(.06,.07,.36,.39)],[(.098,.100),(.106,.108),(.090,.092),(.080,.082)],[lw(.14)]*4,n=12,p=2.2,dens=1.2)
        kc=b+V(0,-.060,.004); rs=[]
        for z,w_,d in((-.085,.016,.004),(-.050,.046,-.014),(.0,.058,-.030),(.045,.048,-.016),(.080,.018,.004)): rs.append([kc+V(w_*q,d+abs(q)**2*.045,z) for q in(-1,-.5,0,.5,1)])
        add('gknee.'+n,A_,rs,{f'shin.{n}':.55,f'thigh.{n}':.45},closed=False,flip=False,flat=True,dens=1.4)
        slab('gfan.'+n,A_,b+V(.070*s,.0,.0),Y,Z,X*s,.034,.042,.008,{f'shin.{n}':.5,f'thigh.{n}':.5},bev=.55)
        rs=[];ws=[]
        for y,w_,h,dx in((.090,.022,.080,0),(.074,.042,.100,0),(.025,.048,.126,0),(-.035,.050,.104,.003),(-.09,.054,.076,.007),(-.135,.050,.058,.008),(-.185,.034,.040,.007),(-.235,.010,.022,.005)):
            cx=.108+dx; prof=[(-1,0),(-1.05,.24),(-.86,.62),(-.40,.93),(0,1.05),(.40,.93),(.86,.62),(1.05,.24),(1,0),(0,0)]
            rs.append([side(V(cx+w_*q,y,.003+h*r),s) for q,r in prof]); ws.append({f'toe.{n}':1} if y<-.12 else {f'toe.{n}':.4,f'foot.{n}':.6} if y<-.08 else {f'foot.{n}':1})
        add('gsab.'+n,A_,rs,ws,cap0=True,cap1=True,dens=1.3,flat=True)
    # body: cuirass with a keel, plackart, four fauld lames and hanging tassets
    keel=lambda q,o:q+V(0,-o*np.exp(-(q[0]/.045)**2)*(q[1]<.01),0)
    zs=[1.030,1.050,1.12,1.20,1.28,1.35,1.41,1.450,1.475]; of=[.018,.030,.026,.030,.036,.034,.026,.014,.004]
    add('gbody',A_,[[keel(q,.020) for q in trow(z,20,o)] for z,o in zip(zs,of)],[tw(z) for z in zs],dens=1.2)
    add('gplack',A_,[[keel(q,.026) for q in trow(z,20,o)] for z,o in((1.045,.032),(1.055,.040),(1.17,.040),(1.215,.034))],[tw(z) for z in(1.045,1.055,1.17,1.215)],dens=1.2)
    for i,(z,o) in enumerate(((1.045,.036),(.995,.040),(.945,.046),(.895,.052))):
        add(f'gfauld{i}',A_,[trow(max(z+dz,.87),20,o+oo) for dz,oo in((.012,-.010),(.004,.002),(-.044,.012),(-.050,.002))],{'hips':1} if i else {'hips':.7,'spine':.3},dens=1.3,flat=True)
    for s,n in((1,'L'),(-1,'R')):
        g=[[V((.100+.052*q)*s,-.130-.018*(1-abs(q)**2)+.035*abs(q)**3-.012*v,.872-.170*v-(.030*(1-abs(q)) if v==1 else 0)) for q in(np.linspace(-1,1,6)*s)] for v in(0,.45,1)]
        add('gtass.'+n,A_,g[::-1],{f'thigh.{n}':.75,'hips':.25},closed=False,flip=False,dens=1.3,flat=True)
    # what is left of the surcoat: torn strips, front and back
    r_=np.random.default_rng(4)
    for fb,y0_ in((-1,-.118),(1,.150)):
        for k in range(5):
            x0_=(-.105+.0525*k); L_=r_.uniform(.46,.70); g=[]
            for v in np.linspace(0,1,6): 
                w_=.032*(1-.75*v**3); xx=x0_*(1+.35*v)+.012*sin(v*5+k); g.append([V(xx+q*w_,y0_+fb*(.030+.050*v)+.010*sin(v*6+k*2),.985-L_*v) for q in(-1,0,1)])
            wt=[{'hips':1}]*2+[{'hips':.6,'thigh.L' if x0_>0 else 'thigh.R':.4}]*4
            add(f'gstrip{fb}{k}','tatter',g,wt,closed=False,flip=False); add(f'gstripb{fb}{k}','tatter',g,wt,closed=False,flip=True)
    # arms: rerebrace, winged elbow, vambrace, flared cuff
    for s,n in((1,'L'),(-1,'R')):
        a,b,c=side(SH,s),side(EL,s),side(WR,s); inn=side(V(.105,.014,1.440),s); k=.523; P=lambda t:a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k))
        aw=lerpw((-.2,{'chest':.8,f'shoulder.{n}':.2}),(0,{'chest':.15,f'shoulder.{n}':.35,f'upperarm.{n}':.5}),(.12,{f'upperarm.{n}':1}),(.44,{f'upperarm.{n}':1}),(.523,{f'upperarm.{n}':.5,f'forearm.{n}':.5}),(.6,{f'forearm.{n}':1}),(1,{f'forearm.{n}':1}))
        ts=[0,.1,.24,.38,.46,.523,.60,.72,.86,.98]; tube('garm.'+n,A_,[inn]+[P(t) for t in ts],[(.050,.044),(.066,.064),(.074,.070),(.070,.066),(.064,.060),(.054,.052),(.054,.052),(.062,.058),(.062,.057),(.052,.046),(.044,.038)],[aw(-.2)]+[aw(t) for t in ts],n=10,dens=1.1)
        slab('gelb.'+n,A_,P(.523)+V(.018*s,.030,0),nz(b-a),Y,nz(np.cross(nz(b-a),Y)),.050,.040,.052,{f'upperarm.{n}':.5,f'forearm.{n}':.5},bev=.5,dens=1.3)
        tube('gcuff.'+n,A_,[P(.99),P(.985),P(.88),P(.84),P(.85)],[(.044,.038),(.050,.045),(.070,.064),(.080,.074),(.066,.060)],{f'forearm.{n}':1},n=10,dens=1.3)
        # pauldron: four lames, the top one with a raised rim
        d=nz(b-a); up_=nz(np.cross(V(0,1,0),d)); up_=up_ if up_[2]>0 else -up_
        for i,(t,r,l) in enumerate(((-.050,.108,.082),(.024,.100,.056),(.072,.090,.050),(.114,.080,.044))):
            rs=[]
            for u,kk in((0,.90),(.12,1.0),(.75,1.06),(1,1.03)):
                cc=a+d*(t+l*u); row=[]
                for q in np.linspace(-1,1,9):
                    th=q*radians(104 if i==0 else 88); row.append(cc+(up_*cos(th)-Y*sin(th)*.98)*r*kk*(1 if i or u else .60)-(d*.020 if(i==0 and u==0) else 0))
                rs.append(row if s>0 else row[::-1])
            add(f'gpaul{i}.{n}',A_,rs,{f'upperarm.{n}':.45,f'shoulder.{n}':.4,'chest':.15} if i==0 else {f'upperarm.{n}':.75,f'shoulder.{n}':.25} if i==1 else {f'upperarm.{n}':1},closed=False,flip=False,dens=1.4,flat=True)
        if BIG:      # spikes
            for q,(t,h_) in enumerate(((-.02,.15),(.035,.11),(.085,.08))): cc=a+d*t+up_*(.100-.008*q); tube(f'gspike{q}.{n}','horn',[cc-up_*.02,cc+up_*h_*.5-d*.01,cc+up_*h_-d*.03],[.024,.016,.002],{f'upperarm.{n}':.5,f'shoulder.{n}':.5},n=6,cap0=True,cap1=True,flat=True)
    # gorget, helm: skull, pointed visor, slit, crest
    add('ggorg',A_,[ell(V(0,.016,z),-Y,X,a_,b_,16) for z,a_,b_ in((1.448,.112,.138),(1.462,.110,.130),(1.500,.082,.082),(1.545,.086,.084),(1.548,.076,.074))],[{'chest':1},{'chest':1},{'chest':.7,'neck':.3},{'neck':1},{'neck':1}],flip=False,dens=1.3,flat=True)
    HL=((1.528,.070,.080,.070),(1.545,.084,.104,.088),(1.600,.089,.118,.098),(1.655,.092,.122,.106),(1.715,.092,.112,.108),(1.760,.080,.092,.096),(1.795,.054,.060,.068),(1.812,.016,.018,.022))
    def hring(w_,f_,b_,z): return [V(sin(t)*w_*(1-.10*max(cos(t),0)**2),.010+(-cos(t)*f_*(1+.12*max(cos(t),0)**6) if cos(t)>0 else -cos(t)*b_),z) for t in np.linspace(0,2*pi,24,endpoint=False)]
    add('ghelm',A_,[hring(w_,f_,b_,z) for z,w_,f_,b_ in HL],hd,cap1=True,dens=1.6)
    VZ=((1.540,.080,.106),(1.560,.090,.126),(1.610,.096,.144),(1.648,.098,.134),(1.652,.094,.124))      # visor below the slit
    add('gvis',A_,[[V(sin(t)*w_,.010-cos(t)*f_*(1+.16*max(cos(t),0)**5),z+.010*abs(sin(t))) for t in np.linspace(-1.75,1.75,19)] for z,w_,f_ in VZ],hd,closed=False,flip=False,dens=1.6,flat=True)
    add('gbrow',A_,[[V(sin(t)*w_,.010-cos(t)*f_*(1+.10*max(cos(t),0)**5),z+.012*abs(sin(t))) for t in np.linspace(-1.75,1.75,19)] for z,w_,f_ in((1.684,.094,.120),(1.686,.100,.132),(1.712,.099,.128),(1.725,.093,.114))],hd,closed=False,flip=False,dens=1.6,flat=True)
    add('gslit','shade',[[V(sin(t)*.0955,.010-cos(t)*.1235*(1+.11*max(cos(t),0)**5),z+.010*abs(sin(t))) for t in np.linspace(-1.55,1.55,19)] for z in(1.650,1.688)],hd,closed=False,flip=False,dens=1.2)
    rs=[]
    for q in np.linspace(0,1,9): t=pi*(.30+.62*q); cc=V(0,.012-cos(t)*.122,1.690+sin(t)*.126); o_=nz(V(0,-cos(t),sin(t))); h_=.020*sin(pi*q)**.6; rs.append([cc-X*.012-o_*.01,cc-X*.004+o_*h_,cc+X*.004+o_*h_,cc+X*.012-o_*.01])
    add('gcrest','brass',rs,hd,closed=False,flip=False,dens=1.2); add('gcrestb','brass',rs,hd,closed=False,flip=True,dens=1.2)
    if BIG:
        for s in(1,-1): tube(f'ghorn{s}','horn',[V(.082*s,.010,1.735),V(.135*s,.000,1.765),V(.180*s,-.012,1.835),V(.185*s,-.040,1.915),V(.160*s,-.072,1.985)],[.030,.028,.023,.014,.002],hd,n=8,cap0=True,cap1=True,dens=1.2)
        tube('gcrown','brass',[V(sin(t)*.102,.010-cos(t)*.124,1.738) for t in np.linspace(0,2*pi,25)],[.011]*25,hd,n=6,ref=Z,dens=1.2)
        for i in range(8): t=2*pi*i/8; cc=V(sin(t)*.102,.010-cos(t)*.124,1.742); tube(f'gpt{i}','brass',[cc,cc+V(sin(t)*.012,-cos(t)*.012,.060)],[.012,.001],hd,n=5,cap1=True)
    # a cape in rags
    g=[];ws=[]
    for v in np.linspace(0,1,9):
        row=[];wr=[]
        for q in np.linspace(-1,1,13):
            hem=(.10+.05*sin(q*9)+.09*abs(sin(q*23)))*v**4; x_=q*(.165+.17*v); y_=.128+.075*(1-abs(q)**2)*min(1,v*4)+.16*v**1.3+.018*sin(q*8+v*3)*v; row.append(V(x_,y_,1.452-(1.24-hem)*v-.02*abs(q)**2)); s_='L' if q>0 else 'R'
            wr.append({'chest':1} if v<.30 else {'chest':.4,'spine':.4,'hips':.2} if v<.42 else {'hips':1} if v<.6 else {'hips':.75,f'thigh.{s_}':.25})
        g.append(row);ws.append(wr)
    add('gcape','tatter',g[::-1],ws[::-1],closed=False,flip=False,dens=.8); add('gcapeb','tatter',g[::-1],ws[::-1],closed=False,flip=True,dens=.8)
    # greatsword in the right hand
    w_={'weapon':1}; G_=lambda l,e=0.,t=0.:GRIP+f0*l+h0*e+n0*t; L_=1.38 if BIG else 1.16; W_=.066 if BIG else .046
    tube('ghilt','grip',[G_(-.24),G_(-.10),G_(.09)],[.015,.018,.016],w_,n=7,ref=h0); tube('gpom','brass',[G_(-.29),G_(-.265),G_(-.24)],[.010,.030,.012],w_,n=8,ref=h0,cap0=True)
    slab('gguard','brass',G_(.105),h0,n0,f0,.155 if BIG else .125,.018,.018,w_,bev=.7,dens=1.4)
    for s in(1,-1): tube(f'gquil{s}','brass',[G_(.105,.12*s),G_(.125,.155*s),G_(.165,.175*s)],[.014,.013,.003],w_,n=6,ref=n0,cap1=True)
    rs=[]
    for l,w1,t1 in((.12,W_,.011),(.30,W_*.95,.011),(.70,W_*.86,.009),(L_-.16,W_*.72,.007),(L_-.02,W_*.10,.002)): rs.append([G_(l,w1),G_(l,0,t1),G_(l,-w1),G_(l,0,-t1)])
    add('gblade','gsteel',rs,w_,cap1=True,flat=True,dens=1.2)
if KING:
    # ---- the king: red robe to the floor, ermine at the shoulders, the hem and the cuffs, and a crown a little too big for him
    zs=[1.00,1.03,1.08,1.15,1.22,1.30,1.38,1.43,1.468]; of=[.040,.052,.060,.058,.048,.034,.026,.020,.010]; bel=lambda q:q+V(0,-.052*np.exp(-((q[2]-1.10)/.085)**2)*np.exp(-(q[0]/.115)**2)*(q[1]<.02),0)
    add('krobe','robe',[[bel(q) for q in trow(z,22,o)] for z,o in zip(zs,of)],[tw(z) for z in zs],dens=1.2)
    SK=smooth([(0,.186,.150,.008),(.08,.198,.166,.010),(.35,.214,.188,.014),(.7,.244,.220,.018),(1,.292,.276,.026)]); rs=[];ws=[]
    for v in(0,.05,.14,.28,.42,.58,.76,.90,1.0):
        rx,ry,cy=SK(v); z=1.045-.985*v; row=[];wr=[]
        for q in range(36):
            t=2*pi*q/36; kk=1+.05*v**.7*sin(q*pi/2+.6*sin(q*.9)); x,y=sin(t)*rx*kk,cy-cos(t)*ry*kk-(.040*max(cos(t),0)**2*(1-v)**2); row.append(V(x,y,z))
            f=np.clip((v-.10)/.5,0,1)*.62; a_=np.clip(.5+x/.16,0,1); wr.append({k_:w1 for k_,w1 in {'hips':1-f,'thigh.L':f*a_,'thigh.R':f*(1-a_)}.items() if w1>1e-3})
        rs.append(row);ws.append(wr)
    add('kskirt','robe',rs[::-1],ws[::-1],dens=.9)
    H_=lambda z_,k1:[V(q[0]*k1,.026+(q[1]-.026)*k1,z_) for q in rs[-1]]
    add('khem','ermine',[H_(.060,.92),H_(.040,1.0),H_(.050,1.045),H_(.110,1.050),H_(.135,1.0)],[ws[-1]]*5,flip=False,dens=.9)
    # fur down the front, belt, mantle
    fr=[V(0,rs[0][0][1]-.012,1.045)]+[V(0,r_[0][1]-.014,r_[0][2]) for r_ in rs[1:-1]]; up2=[bel(trow(z,22,o)[0])+V(0,-.012,0) for z,o in zip(zs[1:],of[1:])][::-1]
    pts=up2[:-1]+fr; ww=[tw(p_[2]) if p_[2]>1.03 else {'hips':.6,'thigh.L':.2,'thigh.R':.2} for p_ in pts]
    tube('kfur','ermine',pts,[(.034,.014)]*len(pts),ww,n=8,ref=X,cap0=True,cap1=True,dens=1.2)
    add('kbelt','dbelt',[[bel(q) for q in trow(z,22,o)] for z,o in((1.030,.056),(1.034,.070),(1.072,.072),(1.076,.058))],{'hips':.7,'spine':.3},flip=False,dens=1.2); bc_=bel(trow(1.053,22,.074)[0]); slab('kbuck','brass',bc_+V(0,-.020,0),X,Z,-Y,.036,.030,.008,{'hips':.7,'spine':.3},dens=2); slab('kgem','gem',bc_+V(0,-.030,0),X,Z,-Y,.015,.013,.007,{'hips':.7,'spine':.3},bev=.5,dens=2)
    g=[]
    for z,rx,ry,cy in((1.505,.078,.072,.018),(1.500,.092,.086,.018),(1.478,.128,.106,.018),(1.440,.182,.132,.016),(1.385,.226,.150,.014),(1.325,.240,.158,.012),(1.300,.232,.152,.012),(1.310,.216,.138,.012)):
        g.append([V(sin(t)*rx,cy-cos(t)*ry,z-.030*abs(sin(t))**4*(1.505-z)/.2) for t in np.linspace(0,2*pi,28,endpoint=False)])
    mw=[[{'chest':1}]*28,[{'chest':1}]*28,[{'chest':1}]*28]+[[({'chest':1-.55*abs(sin(t))**2,('upperarm.L' if sin(t)>0 else 'upperarm.R'):.30*abs(sin(t))**2,('shoulder.L' if sin(t)>0 else 'shoulder.R'):.25*abs(sin(t))**2} if abs(sin(t))>.05 else {'chest':1}) for t in np.linspace(0,2*pi,28,endpoint=False)]]*5
    g=[[q+nz(V(q[0],q[1]-.016,0))*(.030 if i in(3,4,5) else .018 if i==6 else 0) for q in r1] for i,r1 in enumerate(g)]
    add('kmant','ermine',g[::-1],mw[::-1],flip=False,dens=1.1)
    for t in(-.42,0,.42): p_=V(sin(t)*.150,.016-cos(t)*.128,1.432); slab(f'kbr{t}','brass',p_+V(0,-.012,0),X,Z,-Y,.013,.013,.006,{'chest':1},bev=.5,dens=2)
    for s,n in((1,'L'),(-1,'R')):
        a,b,c=side(SH,s),side(EL,s),side(WR,s); k=.523; P=lambda t:a+(b-a)*(t/k) if t<=k else b+(c-b)*((t-k)/(1-k)); inn=side(V(.108,.014,1.428),s)
        aw=lerpw((-.2,{'chest':.8,f'shoulder.{n}':.2}),(0,{'chest':.15,f'shoulder.{n}':.35,f'upperarm.{n}':.5}),(.12,{f'upperarm.{n}':1}),(.44,{f'upperarm.{n}':1}),(.523,{f'upperarm.{n}':.5,f'forearm.{n}':.5}),(.6,{f'forearm.{n}':1}),(1,{f'forearm.{n}':1}))
        ts=[0,.08,.20,.34,.46,.523,.60,.72,.82,.92,.90,.80]; rr=[.062,.068,.070,.068,.068,.069,.072,.080,.088,.094,.080,.060]
        tube('ksleeve.'+n,'robe',[inn]+[P(t) for t in ts],[(.044,.042)]+[(r_*1.05,r_*.95) for r_ in rr],[aw(-.2)]+[aw(t) for t in ts],n=14,dens=1.1)
        tube('kcuff.'+n,'ermine',[P(.835),P(.83),P(.88),P(.945),P(.95)],[(.088,.080),(.104,.094),(.112,.102),(.108,.098),(.094,.084)],{f'forearm.{n}':1},n=14,dens=1.2)
    # head: grey hair to the collar, a full beard, moustache, the crown
    for s in(1,-1):
        for i,(az,x_,y_,z_) in enumerate(((66,.092,-.030,1.560),(80,.100,-.004,1.530),(96,.102,.024,1.520),(114,.094,.054,1.512),(134,.074,.084,1.508),(156,.044,.104,1.506))): flow(az*s,18,(x_*s,y_,z_),.028,'hair',.018+.008*(i%2),part=-10 if s>0 else 10,top=56)
    flow(180,16,(0,.112,1.506),.030,'hair',.020)
    def beard(x,y,z,tx,ty,tz,w1): a_=V(x,y,z); b_=V(tx,ty,tz); tube('lock','hair',[a_+(b_-a_)*q+V(0,-.016*sin(pi*q),0) for q in(0,.3,.65,1)],[(.006,w1*.8),(.012,w1),(.011,w1*.85),(.001,.002)],{'head':1},n=7,ref=-Y,cap0=True,cap1=True,dens=1.4)
    for q in(1,-1):
        for x,y,z,tx,ty,tz,w1 in((.010,-.080,1.566,.006,-.122,1.405,.021),(.030,-.072,1.572,.028,-.112,1.420,.021),(.050,-.050,1.588,.050,-.088,1.450,.020),(.062,-.026,1.612,.066,-.056,1.490,.019)): beard(x*q,y,z,tx*q,ty,tz,w1)
        tube('lock','hair',[V(.002*q,-.099,1.605),V(.016*q,-.100,1.605),V(.034*q,-.090,1.594),V(.048*q,-.080,1.598)],[(.007,.008),(.008,.009),(.006,.007),(.001,.001)],{'head':1},n=6,ref=Z,cap0=True,cap1=True,dens=1.5)
    cr=lambda t,r_,z:V(sin(t)*r_*.90,.008-cos(t)*r_*1.06,z)
    add('kcap','robe',[[cr(t,r_,z) for t in np.linspace(0,2*pi,20,endpoint=False)] for r_,z in((.104,1.735),(.112,1.770),(.100,1.812),(.062,1.838),(.012,1.842))],{'head':1},cap1=True,dens=1.2)
    add('kcrown','brass',[[cr(t,r_,z) for t in np.linspace(0,2*pi,24,endpoint=False)] for r_,z in((.106,1.716),(.116,1.718),(.119,1.738),(.113,1.744),(.115,1.768),(.108,1.768))],{'head':1},flip=False,dens=1.4)
    for i in range(8): t=2*pi*i/8; cc=cr(t,.112,1.764); o_=nz(V(sin(t),-cos(t),0)); tube(f'kpt{i}','brass',[cc,cc+o_*.004+Z*.030,cc+o_*.012+Z*.058],[(.018,.006),(.011,.005),(.002,.002)],{'head':1},n=6,ref=np.cross(Z,o_),cap1=True); tube(f'kball{i}','brass',[cc+o_*.012+Z*.052,cc+o_*.012+Z*.060,cc+o_*.012+Z*.068],[.003,.008,.003],{'head':1},n=6,cap0=True,cap1=True); slab(f'kj{i}','gem' if i%2 else 'glow2',cr(t,.120,1.730),nz(np.cross(Z,o_)),Z,o_,.009,.008,.005,{'head':1},bev=.5,dens=2)
if MAG:
    # ---- a wooden staff, taller than she is wide: a twisted branch that curls round a drop of blue glass
    w_={'weapon':1}; G_=lambda l,e=0.,t=0.:GRIP+f0*l+h0*e+n0*t
    ls=[-.92,-.66,-.44,-.25,-.05,.12,.30,.48,.62]; tube('staff','wood',[G_(l,.008*sin(l*9),.007*cos(l*8)) for l in ls],[.0125,.014,.015,.016,.0165,.0165,.018,.021,.024],w_,n=8,ref=h0,cap0=True,dens=1.2)
    cu=[G_(.60)]+[G_(.72+.095*sin(q),.030+.085*cos(q)-.03) for q in np.linspace(-2.9,1.9,11)]; tube('staffc','wood',cu,np.linspace(.024,.006,12).tolist(),w_,n=7,ref=n0,cap1=True,dens=1.2)
    tube('staffb','leather',[G_(-.06),G_(.0),G_(.075)],[.0205,.0215,.0205],w_,n=8,ref=h0,dens=1.4)
    tube('staffg','drop',[G_(.655),G_(.690),G_(.725),G_(.760),G_(.795)],[.004,.030,.038,.026,.002],w_,n=7,ref=h0,cap0=True,cap1=True,flat=True,dens=2)
    STOW_D=nz(V(.30,.03,.95)); STOW_G=V(-.055,.215,1.235); STOW_N=nz(Y-STOW_D*STOW_D[1]); STOW_E=np.cross(STOW_N,STOW_D)      # on her back it stands head up
