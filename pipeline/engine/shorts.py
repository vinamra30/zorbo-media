import json,sys; from scenes import *; import scenes; import aud
W,H=1080,1920; FPS=30; WK='/home/claude/work/'
def top(im,lines,t,y=250,size=78,col=WH):
    p=1+.12*(1-ease(0,.25,t))
    for i,l in enumerate(lines): text(im,l,W/2,y+i*size*1.18,size,col[i] if isinstance(col,list) else col,sc=p,st=10)
def big(im,s,y,size,col=WH,t=9,box=None): text(im,s,W/2,y,size,col,sc=1+.25*(1-ease(0,.16,t)),st=12,box=box)
SH=lambda T,**k:(lambda f,ax,a,c:shed(f,ax,a,T,**k))
def grd(t,alt,sunx,weight,figk,fy=0,hor=1080,fh=500,rot=0,red=0,up=0,shk=0,feet=1275,sx=.5):
    im=sky(W,H,alt,hor,t,sunx,rot,0,red); city(im,W,H,hor,alt); plain(im,W,H,hor,alt)
    if weight is not None: scale(im,sx*W,feet,330,weight,1,show=False)
    fig(im,sx*W,feet-fy,fh,**figk)
    if up: im=rain(im,W,H,t,up,up=1)
    return shake(im,t,shk)
# ---- A: spin faster, silent ----
def A():
    D=20.5
    def sp(t): return 1037*(17/1.)**0 if 0 else 1037+8900*(max(t-1.2,0)/(13.3))**1.7 if t<14.5 else 9937
    ph=np.cumsum([.035*sp(i/FPS)/1037/FPS*1.0 for i in range(int(D*FPS)+2)])
    cuts=[0,1.8,4.4,6.8,9.0,11.0,12.8,14.5,16.4,18.4,D]
    def fr(t):
        v=sp(t); k=v/1037; s=next(i for i in range(len(cuts)-1) if cuts[i]<=t<cuts[i+1]); u=(t-cuts[s])/(cuts[s+1]-cuts[s]); x=t-cuts[s]; kw=dict(sp0=.30+ph[int(t*FPS)],base=0,sun=(.6,.3,.9)); sea=1.7*ease(3,9,t); cr=.8*ease(7.5,14,t); ht=.12*ease(10,15,t); bl=k
        E_=lambda **q:earth(W,H,0,k,**{**kw,**q})
        if s==0: f=E_(dist=lerp(3.9,3.5,u))
        elif s==1: f=E_(sea=sea,dist=2.5,el=0,clouds=.6)
        elif s==2: f=E_(sea=sea,dist=3.8,el=.9,clouds=.6)
        elif s==3: f=E_(sea=sea,crack=cr,dist=lerp(3.4,2.6,u))
        elif s==4: f=E_(sea=sea,crack=cr,heat=ht,dist=4.4,el=0,tilt=0)
        elif s==5: f=E_(sea=sea,crack=cr,heat=ht,dist=2.3,off=.35)
        elif s==6: f=E_(sea=1.7,crack=.75,heat=.1,dist=lerp(5.2,4.6,u))
        elif s==7: f=E_(sea=1.7,crack=.8,heat=.12,dist=5.4,el=.15,extra=SH(.7+x*1.5))
        elif s==8: f=E_(sea=1.7,crack=.8,heat=.12,dist=lerp(3.3,3.9,u),el=.08,off=.35,extra=SH(3.6+x))
        else: f=E_(sea=1.,crack=.45*(1-u),dist=lerp(7.4,6.4,u),el=.33,shp=(1.04,.92),extra=lambda f,ax,a,c:(ringdisc(f,(0,0,0),ax,1.08,.95*ease(0,.5,u)),ring(f,ax,t,1.4,2.3,1)))
        im=f.out(); im=shake(im,t,9*ease(11,14,t)*(1-ease(18,18.5,t)))
        top(im,['WHAT IF EARTH','KEPT SPINNING FASTER? 🌍'.replace(' 🌍','')],t,230,70)
        (big(im,f'{v:,.0f} MPH',1330,124,OR if v>1040 else WH), text(im,'1 DAY = '+hm(24/k),W/2,1452,62,CY,st=8)) if s<9 else None
        lab={1:'THE OCEANS MOVE FIRST',2:'THE POLES RUN DRY',3:'THE GROUND CRACKS',4:'EARTH GETS SQUASHED',6:'IT CAN\'T HOLD ON',7:'IT LETS GO',9:'EARTH GETS A RING'}.get(s)
        if lab: big(im,lab,420,64,YE,x)
        if x<.08 and s: im=tint(im,(255,235,210),.35)
        return im
    hits=[(c,.75) for c in cuts[1:7]]+[(14.5,1.3),(16.4,.9),(18.4,.8)]
    return D,fr,hits,lambda t:.35+.65*ease(1,13,t) if t<14.5 else .85,lambda t:92+70*ease(1,14,t),[(11.4,3.0)],[(11,4)]
# ---- B planets replace moon ----
PL=[(' ','jup',21.4,'',1.5,dict(squash=.935)),('THE MOON','moon',.518,'WHAT YOU SEE NOW',1.5,{}),('MARS','mars',1.01,'2x WIDER',1.15,{}),('VENUS','ven',1.80,'3.5x WIDER',1.15,{}),('EARTH',None,1.90,'3.7x WIDER',1.4,{}),('NEPTUNE','nep',7.35,'14x WIDER',1.9,{}),('URANUS','ura',7.59,'15x WIDER',1.7,{}),('JUPITER','jup',21.4,'41x WIDER. IT DOESN\'T FIT',2.6,dict(squash=.935)),('SATURN','sat',18.0,'35x WIDER',3.0,dict(squash=.9,rings=1,tiltv=(.35,1,-.35)))]
def B():
    cuts=np.cumsum([0]+[p[4] for p in PL]+[2.0]); D=float(cuts[-1])
    def fr(t):
        s=min(int(np.searchsorted(cuts,t,side='right'))-1,len(PL)); x=t-cuts[s]; last=s==len(PL); p=PL[s] if not last else PL[-1]
        z=1.+.05*ease(0,3,x); cy={'jup':.27,'sat':.28}.get(p[1],.36); pop=ease(0,.28,x); a=p[2]*(lerp(.55,1,1-(1-pop)**3) if s and not last else 1)
        if p[1] is None:
            T['earthd']=E['day']; im=skyplanet(W,H,t,'earthd',a,31,sun=(.55,.30,-1.1),cx=.5+.012*math.sin(t*.9),cy=cy,spin=.1+t*.07,hor=.70,alt=-.10)
        else: im=skyplanet(W,H,t,p[1],a,31,sun=(.55,.30,-1.1),cx=.5+.012*math.sin(t*.9),cy=cy,spin=.55+t*.05,hor=.70,alt=-.10,**p[5])
        top(im,['WHAT IF PLANETS','REPLACED THE MOON?'],t,170,68)
        if last: big(im,'WHICH ONE',1300,96,YE,x); big(im,'WOULD YOU KEEP?',1415,96,YE,x)
        else: big(im,p[0],1300,124,OR if s>1 else WH,x); text(im,p[3],W/2,1425,64,CY,st=8)
        if x<.07 and s: im=tint(im,(255,240,220),.3)
        return im
    return D,fr,[(float(c),.55+.12*i) for i,c in enumerate(cuts[1:-1])],lambda t:.35+.5*t/D,lambda t:96+18*t/D,[(float(cuts[7])-2.2,2.2)],[]
# ---- G stars ----
ST=[(' ','blue',42.,' ',1.4,(.35,.5,1.),.50,.3),('THE SUN','sun',.533,'REAL SIZE',1.5,(1.,.75,.4),.75,.55),('SIRIUS','blue',.91,'25x BRIGHTER',1.5,(.6,.75,1.),.75,.75),('ARCTURUS','orange',13.5,'25x WIDER',2.5,(1,.5,.15),.50,.12),('ALDEBARAN','orange',24.,'45x WIDER',2.5,(1,.34,.06),.44,.06),('RIGEL','blue',42.,'NEARLY 80x WIDER',2.7,(.35,.5,1.),.50,.3)]
def Gs():
    cuts=np.cumsum([0]+[p[4] for p in ST]+[4.2,2.2]); D=float(cuts[-1])
    def fr(t):
        s=int(np.searchsorted(cuts,t,side='right'))-1; s=min(s,len(ST)+1); x=t-cuts[s]
        if s<len(ST):
            p=ST[s]; pop=ease(0,.3,x); a=p[2]*(lerp(.4,1,1-(1-pop)**3) if s else 1); im=skyplanet(W,H,t,p[1],a,58,cy=.34,mode=3,alt=p[7],glow=p[5],bright=p[6],spin=t*.01,hor=.70,seacol=(30,60,90) if p[1]!='orange' else (90,40,20),redk=.72 if p[1]=='orange' else 0); im=shake(im,t,0 if s<3 else 2.5*(s-2))
            big(im,p[0],1300,122,OR if s>1 else WH,x); text(im,p[3],W/2,1425,64,CY,st=8)
        else:
            q=s==len(ST); y=t-float(cuts[len(ST)]); f=Fr(W,H); f.camset((0,6.2,9.5),(0,0,0),62); f.stars(.8); R=lerp(.02,3.55,ease(.5,3.0,y)**1.4); 
            for r,c in((.387,(.7,.7,.7)),(.723,(1,.85,.5)),(1.,(.3,.65,1.)),(1.524,(1,.45,.25))): th=np.linspace(0,2*np.pi,200); f.path(np.stack([np.cos(th)*r*1.9,0*th,np.sin(th)*r*1.9],1),c,3,k=.9)
            f.globe(M=Mell((0,1,0),R*1.9,R*1.9),tex='red',mode=3,clouds=0,atmk=.5,atm=(1.,.35,.1),bright=.72,spin=t*.01); im=f.out()
            if R<1: 
                X,Y,_=f.proj((1.9*math.cos(.9),0,1.9*math.sin(.9))); cv2.circle(im,(int(X),int(Y)),13,(90,180,255),-1,cv2.LINE_AA); text(im,'EARTH',X,Y-46,42,CY,st=6)
            if q: big(im,'BETELGEUSE',1300,112,RD,x); text(im,'IT SWALLOWS EARTH' if R>1 else 'IF IT TOOK THE SUN\'S PLACE',W/2,1425,58,WH if R<1 else YE,st=8)
            else: big(im,'WHICH ONE',1300,96,YE,x); big(im,'IS SCARIEST?',1415,96,YE,x)
        top(im,['WHAT IF A BIGGER STAR','REPLACED THE SUN?'],t,170,68)
        if x<.07 and s: im=tint(im,(255,240,220),.3)
        return im
    return D,fr,[(float(c),.55+.13*i) for i,c in enumerate(cuts[1:-1])]+[(float(cuts[6])+2.2,1.2)],lambda t:.3+.6*t/D,lambda t:92+26*t/D,[(float(cuts[6])-.6,2.8)],[(float(cuts[4]),float(cuts[6]-cuts[4]))]
# ---- D Roche, real tidal simulation ----
def D_():
    D=19.5; n=11000; r=np.random.default_rng(2); u=r.normal(size=(n,3)); u/=np.linalg.norm(u,axis=1)[:,None]; RM=.30; loc=u*(RM*r.random(n)**(1/3))[:,None]; sz=np.minimum(r.pareto(1.7,n)*.0034+.0032,.06); col=np.array([.62,.60,.58])*(.55+.7*r.random(n))[:,None]; em0=(r.random(n)**2)*1.2
    GM=1.; T0=8.6; r0=4.5; rR=2.35; th0=2.2
    def orb(t): # inspiral toward the line
        q=min(t,T0)/T0; rr=lerp(r0,rR,q**1.25); return rr,th0+1.9*q+.9*q*q
    rr,th=orb(T0); C=np.array([math.cos(th),0,math.sin(th)])*rr; tv=np.array([-math.sin(th),0,math.cos(th)]); v0=tv*math.sqrt(GM/rr)*.90; P=C+loc*np.array([1.,1.,1.]); V=np.tile(v0,(n,1))+loc*.05; hist=[P.copy()]; dt=1/FPS*2.6/4
    for i in range(int((D-T0)*FPS)+3):
        for _ in range(4): d=np.linalg.norm(P,axis=1)[:,None]; V-=GM*P/d**3*dt; P=P+V*dt
        d=np.linalg.norm(P,axis=1); hit=d<1.0; P[hit]=P[hit]/d[hit,None]*.6; V[hit]=0; hist.append(P.copy())
    cuts=[0,2.4,4.6,6.6,T0,10.6,12.8,15.2,17.4,D]; th=np.linspace(0,2*np.pi,240); LINE=np.stack([np.cos(th)*rR,0*th,np.sin(th)*rR],1)
    def fr(t):
        s=next(i for i in range(len(cuts)-1) if cuts[i]<=t<cuts[i+1]); u=(t-cuts[s])/(cuts[s+1]-cuts[s]); x=t-cuts[s]; f=Fr(W,H); rr,tt=orb(t); C=np.array([math.cos(tt),0,math.sin(tt)])*rr; brk=t>=T0; sun=(.7,.45,.75)
        if s==0: f.camset((0,4.6,8.6),(0,0,0),56)
        elif s==1: f.camset(C*1.0+np.array([.55,.35,1.0]),C,46)
        elif s==2: f.camset((0,7.2-1.6*u,5.6),(0,0,0),56)
        elif s==3: f.camset(C+norm(C)*1.1+np.array([.2,.38,.5]),C*.7,50)
        elif s==4: c2=hist[int((t-T0)*FPS)].mean(0); f.camset(c2+norm(c2)*.55+np.array([0,.55,.9+.5*u]),c2,54)
        elif s==5: f.camset((0,6.5,8.5),(0,0,0),50)
        elif s==6: f.camset((1.2,.55,3.6),(.2,0,0),52)
        elif s==7: f.camset((0,3.2,5.0-.4*u),(0,0,0),50)
        else: f.camset((0,2.3+.3*u,6.2),(0,0,0),50)
        f.stars(1.1); f.globe(sun=sun,axis=(.3,1,0),spin=.3+.02*t,crack=.45*ease(13,16,t),heat=.08*ease(13,16,t))
        k=ease(3,T0,t)
        if s in(0,2,3): f.path(LINE,(1.,.16,.10),5,dash=4,k=1.3+.4*math.sin(t*9),off=t*6)
        if not brk:
            ax=norm(C); st=1+.62*ease(2.3,T0,t)**1.1; f.globe(pos=C,M=Mell(ax,RM/math.sqrt(st),RM*st),tex='moon',mode=2,atmk=0,sun=sun,crack=.75*ease(3.2,T0,t),spin=.2)
            if t>5: m=(em0>.6)&(np.linalg.norm(loc,axis=1)>RM*.9); f.parts(C+loc[m]*(1.04+.42*(t-5)*em0[m,None]*.5),sz[m]*.45,col[m],em0[m]*.5,sun)
        else: q=hist[int((t-T0)*FPS)]; g=np.exp(-(t-T0)*.32); f.parts(q,sz,col,em0*.8*g*(.4+.6*(np.linalg.norm(q,axis=1)<2)),sun)
        if t>14.5: ringdisc(f,(0,0,0),(0,1,0),1.12,.55*ease(15,18.5,t))
        im=f.out(); im=shake(im,t,6*ease(6.5,T0,t)*(1-ease(10.4,10.6,t))+5*ease(12.6,13,t)*(1-ease(15,15.4,t)))
        top(im,['WHAT IF THE MOON','CROSSED THIS LINE?'],t,200,74,[WH,RD])
        lab={1:('IT STARTS TO STRETCH',CY),2:('THIS IS THE ROCHE LIMIT',RD),3:('EARTH PULLS HARDER',YE),4:('GOODBYE, MOON',OR),6:('NOW IT RAINS MOON',OR),7:('AND THE REST?',WH),8:('EARTH KEEPS IT.',YE)}.get(s)
        if lab: big(im,lab[0],1340,78,lab[1],x)
        if t<T0+2 and s!=4: text(im,f'{238900*(rr/r0)**(math.log(11000/238900)/math.log(rR/r0)) if t<T0 else .6500:,.0f} MILES',W/2,1450,64,WH,st=8)
        if (x<.08 and s) : im=tint(im,(255,235,210),.35 if s!=4 else .8)
        return im
    return D,fr,[(c,.6) for c in cuts[1:4]]+[(T0,1.5)]+[(c,.75) for c in cuts[5:9]],lambda t:.35+.65*ease(0,T0,t) if t<T0 else .9-.3*ease(15,19,t),lambda t:94+40*ease(0,T0,t),[(T0-3,3.)],[(6.4,4),(12.7,2.8)]
# ---- voiced ----
def caps(tm):
    out=[]
    for m in tm:
        g=[];c=[]
        for w in m['text'].split():
            c.append(w)
            if len(c)>=3 or w[-1] in '.,?': g.append(c);c=[]
        if c: g.append(c)
        L=sum(len(' '.join(q))+3 for q in g); s=m['start']
        for q in g: e=s+(m['end']-m['start'])*(len(' '.join(q))+3)/L; out.append((s,e,q)); s=e
    return out
def voiced(key,title,shots,tail=.35,tcol=WH):
    tm=json.load(open(WK+key+'/timing.json')); D=tm[-1]['end']+tail; cp=caps(tm); L=[m['start']-(.08 if i else 0) for i,m in enumerate(tm)]+[D]; SS=[]
    for i,q in enumerate(shots):
        a=L[i]; sp=L[i+1]-L[i]; w=sum(z[0] for z in q)
        for z,fn in q: SS.append((a,a+sp*z/w,fn)); a+=sp*z/w
    def fr(t):
        a,b,fn=next((s for s in SS if s[0]<=t<s[1]),SS[-1]); im=np.ascontiguousarray(fn(t-a,(t-a)/(b-a),t)); top(im,title,t,170,68,tcol); c=next((c for c in cp if c[0]<=t<c[1]),None)
        if c: k=min((t-c[0])/.08,1); capline(im,[w.upper() for w in c[2]],W/2,1430,80 if len(' '.join(c[2]))<20 else 64,1,.86+.14*k)
        if t-a<.07 and a>0: im=tint(im,(255,240,220),.3)
        return im
    return D,fr,[(s[0],.5) for s in SS[1:]],SS,L
def C():
    st=dict(arm=(.3,-.3),face='-')
    def pan(im,lb,mph): text(im,f'{lb:.0f} lb',W/2,560,170,CY,st=12); text(im,f'{mph:,.0f} MPH',W/2,425,70,OR,st=8); return im
    def jmp(t,g,v=7): per=2*v/g+.3; p=t%per; return max(0,v*p-.5*g*p*p)*52
    fly=lambda t,u,T:grd(t,.08,.75,None,dict(arm=(2.1+.2*math.sin(t*5),-1.9),leg=(.5,-.3),rot=.2+.5*u,face='o'),fy=40+420*u,red=.4,up=1)
    q=[[(1,lambda t,u,T:pan(fly(t,u,T),0,17641)),(.8,lambda t,u,T:earth(W,H,t,12,dist=3.6,shp=(1.05,.92),sun=(.6,.3,.9)).out())],
       [(1,lambda t,u,T:earth(W,H,t,1,dist=lerp(3.6,3.2,u),sun=(.6,.3,.9)).out()),(1,lambda t,u,T:pan(grd(t,.45,.78,150,st),150,1037))],
       [(1,lambda t,u,T:pan(grd(t,.5,.75,142,dict(arm=(2.2,-2.2) if jmp(t,14)>8 else (.4,-.4),face='-'),fy=jmp(t,14)),142,4148))],
       [(1,lambda t,u,T:pan(grd(t,.35,.75,117,dict(arm=(2.5,-2.5) if jmp(t,9)>8 else (.6,-.6),leg=(.5,-.5) if jmp(t,9)>8 else (.16,-.16)),fy=jmp(t,9)),117,8296))],
       [(1.3,lambda t,u,T:pan(grd(t,.12,.75,0,dict(arm=(1.5+.3*math.sin(t*4),-1.5),leg=(.3,-.4),face='o'),fy=150*u*u,red=.3,up=.8),0,17641)),(1,fly)],
       [(1,lambda t,u,T:shake(earth(W,H,t,9,sea=1.6,crack=.75*u+.1,heat=.1*u,dist=3.8,sun=(.6,.3,.9)).out(),t,6*u)),(1.2,lambda t,u,T:shake(earth(W,H,t,9.6,sea=1.6,crack=.8,heat=.12,dist=lerp(5.2,4.6,u),extra=SH(2+t*1.6),sun=(.6,.3,.9)).out(),t,7))],
       [(1,lambda t,u,T:earth(W,H,t,9.6,sea=1.6,crack=.8,heat=.12,dist=3.4,off=.3,extra=SH(5+t),sun=(.6,.3,.9)).out())]]
    D,fr,h,SS,L=voiced('C',['THE SPEED THAT','THROWS YOU OFF EARTH'],q); return D,fr,h+[(L[4],1.1),(L[5]+1.4,1.2)],lambda t:.35+.4*t/D,lambda t:96+34*t/D,[(L[4]-1.8,1.8)],[(L[5],L[6]-L[5])]
def Es():
    tm=json.load(open(WK+'E/timing.json')); tz=tm[2]['start']  # light runs out
    def space(t,u,T,az=0):
        f=Fr(W,H); q=min(T/tz,1); f.camset((4*math.sin(az),.4,9.6),(0,.62,0),44); f.stars(1.2); lit=1 if q<1 else .015; sunp=np.array([.55,3.05,-.6]); ep=np.array([-.25,-1.15,0]); d=ep-sunp; g=T<.75
        if g: z=1+.25*ease(.45,.75,T); f.globe(pos=sunp,M=Mell((0,1,0),.95*z*(1-ease(.55,.75,T))+.001,.95*z*(1-ease(.55,.75,T))+.001),tex='sun',mode=3,clouds=0,atmk=.8,atm=(1.,.6,.2),bright=1.1+2*ease(.45,.7,T)); f.flare(sunp,(1.,.7,.35),.16,.9*(1-ease(.6,.75,T)))
        f.globe(pos=ep,sun=-d,axis=(.3,1,0),spin=.35+.01*T,bright=lit,atmk=lit,night=1.2,a=.95,c=.95); f.globe(pos=ep+np.array([1.75,.25,-.3]),M=Mell((.1,1,0),.27,.27),tex='moon',mode=2,atmk=0,sun=-d,bright=lit)
        x0=(.10+.78*q) if T>.6 else .2; 
        for i in range(46):
            r=np.random.default_rng(i); a=x0+(.86-x0)*i/46; b=min(a+.045,.86); o=r.normal(size=3)*.17*np.array([1,.3,.6]); 
            if a<.86 and q<1: f.path([sunp+d*a+o*(.5+a),sunp+d*b+o*(.5+b)],(1.,.72,.30),5,k=.95)
        im=f.out(); return im
    def clock(im,T,y=455): 
        s=max(0,500*(1-T/tz)); text(im,f'{int(s//60)}:{int(s%60):02d}',W/2,y,190,WH if s>60 else RD,st=14); return im
    def orbit(t,u,T):
        f=Fr(W,H); f.camset((0,9.5,6.5),(0,0,0),62); f.stars(1.1); th=np.linspace(0,2*np.pi,240); f.path(np.stack([np.cos(th)*3.4,0*th,np.sin(th)*3.4],1),(.45,.75,1.),4,dash=3,k=1.); a=1.3; s=max(0,(u-.12))*7.; p0=np.array([math.cos(a),0,math.sin(a)])*3.4; tv=np.array([math.sin(a),0,-math.cos(a)]); p=p0+tv*s if u>.12 else np.array([math.cos(a+(.12-u)*3),0,math.sin(a+(.12-u)*3)])*3.4
        if s>0: f.path([p0+tv*s*j/20 for j in range(21)],(1.,.5,.15),6,k=1.1)
        f.globe(pos=p,M=Mell((.2,1,0),.34,.34),sun=(0,1,.6),bright=1.,amb=.15,spin=.3+t*.05); im=f.out(); text(im,'67,000 MPH',W/2,480,110,OR,st=12); return im
    def cold(t,u,T):
        im=sky(W,H,-.3,1080,t,None,t*.02); city(im,W,H,1080,-.3,dim=1-ease(.4,.8,u)); im=plain(im,W,H,1080,.05,(150,165,190)); fig(im,540,1270,430,arm=(.9,-.9),elb=(-1.6,1.6),lean=.05*math.sin(t*22),face='o'); im=rain(im,W,H,-t*.6,1,up=1,n=520); text(im,f'{lerp(59,-4,ease(0,.75,u)):.0f}°F',W/2,520,190,CY,st=14); return im
    q=[[(1,lambda t,u,T:clock(space(t,u,T),T))],
       [(1,lambda t,u,T:clock(space(t,u,T,.25),T)),(1,lambda t,u,T:clock(grd(t,.42,.72,None,dict(arm=(.3,-.3)),fh=430),T))],
       [(1,lambda t,u,T:clock(grd(t,.42 if u<.18 else -.32,.72 if u<.18 else None,None,dict(arm=(1.4,-1.4) if u>.18 else (.3,-.3),face='o' if u>.18 else '-'),fh=430),T)),(1,lambda t,u,T:(lambda im:(text(im,'0:00',W/2,455,190,RD,st=14),im)[1])(space(t,u,T,.1)))],
       [(1,orbit)],[(1,cold)],
       [(1,lambda t,u,T:clock(grd(t,.42,.72,None,dict(arm=(2.4,-.3),elb=(.5,-.2),face='o'),fh=430),0))]]
    D,fr,h,SS,L=voiced('E',['WHAT IF THE SUN','VANISHED RIGHT NOW?'],q); return D,fr,h+[(L[2]+.45,1.5)],lambda t:.25+.35*ease(0,tz,t) if t<tz else .55,lambda t:84,[(L[2]-2.2,2.6)],[]
def side(im,cy,z):
    y=int(H/2+(cy-35.3)/180*z*H); text(im,'SEA GOES DOWN',W/2,y-85,70,OR,st=9); text(im,'SEA COMES UP',W/2,y+85,70,CY,st=9); return im
def Fs():
    P=[('MIAMI',-80.2,25.8,CY),('NEW YORK',-74,40.7,OR),('LONDON',-.1,51.5,OR),('MUMBAI',72.9,19,CY),('SYDNEY',151.2,-33.9,CY),('SINGAPORE',103.8,1.3,CY),('AMAZON',-62,-4,CY),('NORTH AUSTRALIA',134,-15,CY)]
    lb=lambda names,a=1:[(n,x,y,c,a) for n,x,y,c in P if n in names]
    q=[[(1,lambda t,u,T:earth(W,H,t,1.6,sea=1.2*u,dist=3.7,sp0=.72,clouds=.6,sun=(.5,.3,1)).out()),(1,lambda t,u,T:mapview(W,H,.1+.4*u,-45,10,1.35,t=t))],
       [(1,lambda t,u,T:earth(W,H,t,2,sea=.6+u,dist=3.8,el=1.0,sp0=.7,clouds=.4,sun=(.2,1,.6)).out()),(1,lambda t,u,T:(lambda im:water(im,W,H,lerp(1150,800,u),t,.25))(city(sky(W,H,.25,1180,t,.7,haze=.3),W,H,1180,.25)))],
       [(1,lambda t,u,T:mapview(W,H,.12+.1*u,-62,-4,1.9,lb(['AMAZON']),t=t)),(1,lambda t,u,T:mapview(W,H,.12+.1*u,134,-14,2.0,lb(['NORTH AUSTRALIA']),t=t))],
       [(1,lambda t,u,T:side(mapview(W,H,.9,lerp(-70,-55,u),32,1.9,(),1,t=t),32,1.9)),(1,lambda t,u,T:side(mapview(W,H,.9,lerp(-20,10,u),32,1.9,(),1,t=t),32,1.9))],
       [(1,lambda t,u,T:mapview(W,H,.9,0,42,2.4,lb(['LONDON']),1,t=t)),(1,lambda t,u,T:mapview(W,H,.9,-78,32,2.4,lb(['MIAMI','NEW YORK']),1,t=t))],
       [(1,lambda t,u,T:mapview(W,H,.9,lerp(-55,60,u),24,1.55,lb(['MIAMI','NEW YORK','LONDON','MUMBAI','SINGAPORE']),1,t=t))]]
    D,fr,h,SS,L=voiced('F',['EARTH SPEEDS UP.','WOULD YOUR CITY FLOOD?'],q,tail=.9); return D,fr,h,lambda t:.35+.3*t/D,lambda t:98,[(L[3]-1.5,1.5)],[]
ALL=dict(A=A,B=B,C=C,D=D_,E=Es,F=Fs,G=Gs)
def sound(k,spec):
    D,fr,hits,inten,bpm,ris,rum=spec; b=aud.bed(D,inten,bpm,seed=ord(k)); fx=np.zeros_like(b)
    for t,a in hits: aud.add(fx,aud.whoosh(.5,.55*min(a,1)),t-.33); aud.add(fx,aud.boom(.62*a),t)
    for t,d in ris: aud.add(fx,aud.riser(d,.9),t)
    for t,d in rum: aud.add(fx,aud.rumble(d,.45),t)
    aud.add(fx,aud.boom(.8),0.02); v=None
    if os.path.exists(WK+k+'/voice.wav'): v,_=aud.sf.read(WK+k+'/voice.wav')
    aud.master(WK+f'{k}.wav',b,fx,v,mg=.62 if v is None else .65)
if __name__=='__main__':
    m,ks=sys.argv[1],sys.argv[2:]
    for k in ks:
        sp=ALL[k](); D,fr=sp[:2]
        if m=='sheet':
            ts=np.linspace(.1,D-.15,14); o=[cv2.resize(np.ascontiguousarray(fr(t)),(216,384),interpolation=cv2.INTER_AREA) for t in map(float,ts)]; cv2.imwrite(f's{k}.png',np.hstack(o)[:,:,::-1]); print(k,round(D,1))
        else:
            e=Enc(WK+k+'.v.mp4',W,H,crf=18); [e.w(np.ascontiguousarray(fr(i/FPS))) for i in range(int(D*FPS))]; e.close(); sound(k,sp); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',WK+k+'.v.mp4','-i',WK+k+'.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',WK+f'spin_{k}.mp4'],check=True); print(k,'done',D,flush=True)
