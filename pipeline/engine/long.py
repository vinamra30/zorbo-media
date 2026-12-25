import json,sys; from scenes import *
W,H=1920,1080; FPS=30; WD='/home/claude/work/L/'; TM=json.load(open(WD+'timing.json')); TOT=TM[-1]['end']+3.2; N=int(TOT*FPS)
ls=lambda i:TM[i]['start']-(.12 if i else 0)
# day keyframes: (line, day) counter runs up into the line
KF=[(0,0),(5,1),(17,10),(24,31),(28,52),(35,73),(42,89)]
LE=57
def dayat(t):
    d=0.
    for i,(l,v) in enumerate(KF[1:],1): 
        a,b=ls(l)-.2,ls(l)+1.5; d=lerp(KF[i-1][1],v,ease(a,b,t)) if t>=a else d
    return d
G_=lambda a,b,u:lerp(a,b,u*u*(3-2*u))
def ground(t,u,alt,sunx,weight=None,figk={},hor=745,fx=.40,fh=330,shk=0,rot=0,haze=0,rn=0,wl=None,collapse=0,fy=0,sc=1,red=0,zoom=1,mount=True,show=True):
    im=sky(W,H,alt,hor,t,sunx,rot,haze,red); city(im,W,H,hor,alt,mount=mount,collapse=collapse)
    if wl is not None: im=water(im,W,H,wl,t,alt)
    else: plain(im,W,H,hor,alt)
    if weight is not None: (scale(im,fx*W,852,240,weight,1,show=False), text(im,f'{weight:.0f} lb',fx*W+235,800,64,OR,box=(10,12,18,225),st=2) if show else 0)
    if figk is not None: fig(im,fx*W,852-fy,fh,**figk)
    if rn: im=rain(im,W,H,t,rn)
    if zoom!=1: M=cv2.getRotationMatrix2D((fx*W+60,905),0,zoom); im=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REFLECT)
    return shake(im,t,shk)
def suncycle(t,per,ph=0): 
    p=(t/per+ph)%1; al=math.sin(2*np.pi*p); return al*.8,(.08+.84*((p*2)%1)) if al>-.15 else None,p
def peak(t,alt,sunx,wl,fogk=0,rn=0,figk={},fx=.5,fy=0,jump=0,rot=0,red=0,shk=0,tents=True,rk=0,up=0,fh=230,weight=None,crackk=0):
    im=sky(W,H,alt,860,t,sunx,rot,fogk,red); L_=np.clip(alt*1.6+.3,.10,1); hz=mixc(HORZ,alt); xs=np.arange(W); r=np.random.default_rng(3)
    for j,(cx,hh,ww) in enumerate(((.12,300,420),(.84,360,480),(.68,220,300))): y=900-hh*np.clip(1-np.abs(xs-cx*W)/ww,0,1)+22*np.sin(xs/31+j)+13*np.sin(xs/13+j*2); poly(im,xs,y,tuple(int(v) for v in hz*.35+np.array([52,66,88])*L_*.7),H)
    if wl is not None and wl<H: im=water(im,W,H,wl-60,t*.8,alt,al=.8,amp=.7)
    base=lambda x:np.interp(x,[0,.18*W,.33*W,.40*W,.62*W,.70*W,.86*W,W],[1240,1010,800,742,742,815,1030,1260])
    y=base(xs)+7*np.sin(xs/17)+4*np.sin(xs/7); poly(im,xs,y,tuple(int(v) for v in np.array([86,78,74])*L_+hz*.08),H); poly(im,xs,y+34+10*np.sin(xs/23),tuple(int(v) for v in np.array([60,55,56])*L_+hz*.05),H)
    if crackk>0:
        q=np.random.default_rng(9)
        for c in range(5):
            x=W*(.36+.075*c); p=[(x,760)]; 
            for s in range(9): p.append((p[-1][0]+q.uniform(-30,30),p[-1][1]+42))
            m=int(len(p)*min(crackk*1.3,1)); 
            if m>1: a=np.round(np.array(p[:m])*16).astype(np.int32); cv2.polylines(im,[a],False,(255,96,20),int(16*crackk)+3,cv2.LINE_AA,4); cv2.polylines(im,[a],False,(255,220,120),int(6*crackk)+1,cv2.LINE_AA,4)
    if tents:
        for i,x in enumerate((.415,.455,.585,.61)): X=x*W; Yt=base(X)+6; s=46+10*(i%2); cv2.fillPoly(im,[np.array([(X-s,Yt),(X+s,Yt),(X,Yt-s*1.3)],np.int32)],tuple(int(v) for v in np.array([(214,96,52),(70,120,170),(196,160,70),(90,140,96)][i])*(.35+.65*L_)),cv2.LINE_AA)
    if weight is not None: scale(im,fx*W,744,170,weight,1,show=False); text(im,f'{weight:.0f} lb',fx*W+190,690,58,OR,box=(10,12,18,225),st=2)
    if figk is not None: fig(im,fx*W,744-fy-jump,fh,**figk)
    if fogk: 
        g=np.clip(np.linspace(.2,1.1,H),0,1)[:,None,None]*fogk*.55; n=cv2.resize(np.roll(hnoise(),int(t*26),1)[:540,:960],(W,H))[...,None]; im=np.clip(im*(1-g*(.5+n))+np.array([128,138,150])*L_*g*(.5+n),0,255).astype(np.uint8)
    if rn: im=rain(im,W,H,t,rn)
    if up: im=rain(im,W,H,t,up,up=1)
    return shake(im,t,shk)
def lab3(p,txt,f,al,col=CY,size=40): 
    x,y,z=f.proj(p); return (x,y,z,txt,al,col,size)
def E_(*a,labs=None,**k):
    f=earth(W,H,*a,**k); im=f.out()
    return im
def bulge(t,u):
    f=earth(W,H,t,1.6,dist=4.6,off=-.0,tilt=0,el=0,shp=(1+.10*ease(.35,.75,u),1-.10*ease(.35,.75,u)),sun=(.6,.2,.9),clouds=.7); 
    f.path(np.stack([np.cos(np.linspace(0,2*np.pi,140)),np.sin(np.linspace(0,2*np.pi,140)),np.zeros(140)],1)*1.0,(.9,.9,1.),2,dash=2,k=.55*ease(.3,.4,u)) if u>.3 else None
    im=f.out(); a=ease(.12,.2,u); x0,y0,_=f.proj((-1.0,0,0)); x1=f.proj((1.0,0,0))[0]; yb=f.proj((0,-1.0,0))[1]; yt=f.proj((0,1.0,0))[1]
    if a>0:
        cv2.arrowedLine(im,(int(W/2),540),(int(lerp(W/2,x1+20,a)),540),(255,140,40),7,cv2.LINE_AA,tipLength=.06); cv2.arrowedLine(im,(int(W/2),540),(int(lerp(W/2,x0-20,a)),540),(255,140,40),7,cv2.LINE_AA,tipLength=.06); text(im,'7,926 MILES',W/2,490,50,OR,al=a); 
        b=ease(.22,.3,u); text(im,'7,900 MILES POLE TO POLE',W/2,yt-52,40,CY,al=b)
    return im
def budget(t,u):
    im=sky(W,H,.35,760,t,.85); plain(im,W,H,760,.35); fig(im,520,900,420,arm=(.3,-.3),face='-'); d=dayat(t+ls(36)); v,k,h,w=phys(73); tot=520; used=tot*(1-w/150.52)*ease(.3,.7,u); x=1180; y=850
    cv2.rectangle(im,(x-6,y-tot-6),(x+166,y+6),(10,12,18),-1); cv2.rectangle(im,(x,y-tot),(x+160,y),(80,190,235),-1); cv2.rectangle(im,(x,y-tot),(x+160,int(y-tot+used)),(255,130,36),-1); text(im,'GRAVITY: 150 lb',x+80,y-tot-62,46); text(im,'WHAT YOU FEEL',x+190,y-200,40,CY,anchor='l'); 
    if used>30: text(im,'KEEPING YOU ON THE TURN',x+190,int(y-tot+used/2),32,OR,al=ease(.35,.5,u),anchor='l')
    cv2.arrowedLine(im,(520,440),(520,440-int(10+used*.9)),(255,130,36),12,cv2.LINE_AA,tipLength=.3) if used>20 else 0
    return im
def satscene(t,u,drift=0):
    f=earth(W,H,t,1.1,dist=8.2,el=.55,fov=40,tilt=.12,base=.02,sun=(.8,.4,.6)); ax=norm((.12,1,0)); P=satring(f,ax,t*.9,1,0); im=f.out()
    for i,p in enumerate(P):
        x,y,z=f.proj(p); th=math.atan2(y-540,x-960); 
        if z>8.2 and math.hypot(x-960,(y-540))<250: continue
        ok=drift*9<i+.5; c=(120,225,255) if ok else (255,80,60); X,Y=int(x),int(y); cv2.rectangle(im,(X-26,Y-7),(X-9,Y+7),c,-1,cv2.LINE_AA); cv2.rectangle(im,(X+9,Y-7),(X+26,Y+7),c,-1,cv2.LINE_AA); cv2.rectangle(im,(X-7,Y-9),(X+7,Y+9),(235,238,245),-1,cv2.LINE_AA)
        if not ok: text(im,'NO SIGNAL',X,Y-38,26,RD,st=4)
    return im
def tv(t,u):
    im=ground(t,u,-.3,None,None,None); img=np.random.default_rng(int(t*24)).integers(20,190,(68,120),dtype=np.uint8); k=ease(.25,.32,u); X0,Y0,w,h=560,250,800,460; cv2.rectangle(im,(X0-22,Y0-22),(X0+w+22,Y0+h+22),(14,16,22),-1); scr=cv2.resize(hurricane(480,276,t,1.,.62,.45,.5),(w,h)); st=cv2.cvtColor(cv2.resize(img,(w,h),interpolation=cv2.INTER_NEAREST),cv2.COLOR_GRAY2RGB); im[Y0:Y0+h,X0:X0+w]=scr if u<.28 else st
    if u>=.28: text(im,'NO SIGNAL',X0+w/2,Y0+h/2,84,WH,box=(10,12,18,235))
    else: text(im,'STORM TRACK',X0+150,Y0+38,34,WH,st=4)
    fig(im,960,925,250,arm=(2.5,-2.5) if u>.3 else (.3,-.3),elb=(.3,-.3)); return im
SH=lambda T,**k:(lambda f,ax,a,c:shed(f,ax,a,T,**k))
def jumpy(t,g,v=5.2): # looped jump, height in px
    per=2*v/g+.55; p=t%per; return max(0,v*p-.5*g*p*p)*62 if p<2*v/g else 0
def ang(k): return dict(arm=(.3+.1*math.sin(k),-.3),face='-')
def lab(u,im): text(im,'WIDER = FASTER',360,540,46,OR,al=ease(.25,.35,u)); text(im,'FARTHER = WEAKER PULL',1550,540,42,CY,al=ease(.6,.7,u)); return im
MAPL=[('AMAZON',-62,-4,CY),('NORTH AUSTRALIA',134,-15,CY),('YOU',-78.5,-.2,OR)]
# line -> list of (weight, fn(t,u))   t = seconds within shot, u = 0..1
S={
0:[(1.0,lambda t,u:E_(t+2,1+5*u,dist=lerp(2.5,2.15,u),el=.12,off=-.45)),(1.0,lambda t,u:E_(t+1,6+4*u,sea=1.2,crack=.65*u,heat=.08*u,dist=3.4)),(1.25,lambda t,u:E_(t,9.6,sea=1.6,crack=.75,heat=.1,dist=lerp(4.9,4.0,u),el=.16,extra=SH(t+2.6))),(.95,lambda t,u:peak(t,.1,.8,None,red=.55,figk=dict(arm=(2.2,-2.0),leg=(.5,-.3),rot=.25+.5*u,face='o'),fy=60+420*u,up=1,shk=5,crackk=1))],
1:[(1,lambda t,u:E_(t,9.6,sea=1.6,crack=.8,heat=.12,dist=lerp(3.0,2.6,u),el=.05,extra=SH(t+4.5)))],
2:[(1.2,lambda t,u:E_(t,1+.8*u,dist=lerp(5.2,3.4,u),el=.25)),(1,lambda t,u:E_(t,2.2+1.5*u,dist=2.4,el=.1,off=.5))],
3:[(1,lambda t,u:ground(t,u,.45,.72,150 if u>.62 else 150*ease(.35,.62,u),ang(t),zoom=lerp(1,1.12,u)))],
4:[(1,lambda t,u:ground(t,u,.45,.72,150,ang(t),zoom=lerp(1.6,1.9,u)))],
5:[(1,lambda t,u:E_(t,1+.1*u,dist=lerp(3.6,3.1,u),el=.2,off=-.3))],
6:[(1,lambda t,u:ground(t,u,.45,.72,150,ang(t),zoom=1.85))],
7:[(1.2,lambda t,u:ground(t,u,lerp(-.3,.35,ease(.1,.8,u)),.70,150,dict(arm=(2.6 if u>.35 else .3,-.3),elb=(.5,-.15),face='o'),rot=u*.05)),(1,lambda t,u:ground(t,u,suncycle(t,4.2,.95)[0],suncycle(t,4.2,.95)[1],150,ang(t),rot=t*.24))],
8:[(1,lambda t,u:satscene(t,u,0))],
9:[(1,lambda t,u:satscene(t,u,0)),(1,lambda t,u:satscene(t+3,u,ease(.1,1,u)*.6)),],
10:[(1,lambda t,u:satscene(t+6,u,.6+.4*u)),(1.3,tv)],
11:[(1,lambda t,u:ground(t,u,.3,.7,None,dict(arm=(.3,-.3),face='-'),wl=None,fx=.35,zoom=1)),(1,lambda t,u:E_(t,1.2,sea=.10*u,dist=lerp(2.6,2.3,u),el=.0,az=0,sp0=.72,sun=(.3,.3,1),clouds=.55))],
12:[(1,bulge)],
13:[(1,lambda t,u:E_(t,1.6,dist=3.,el=.05,tilt=0,sea=.6*u,clouds=.45,sun=(.3,.3,1),sp0=.75))],
14:[(1,lambda t,u:mapview(W,H,.02+.5*u,-40,lerp(28,8,u),1.25,t=t))],
15:[(1.1,lambda t,u:mapview(W,H,.06+.10*u,-62,-4,lerp(1.7,2.1,u),[(n,a,b,c,ease(.15,.25,u)) for n,a,b,c in MAPL],t=t)),(1,lambda t,u:mapview(W,H,.10+.10*u,lerp(120,136,u),-12,2.0,[(n,a,b,c,1) for n,a,b,c in MAPL],t=t)),(.9,lambda t,u:ground(t,u,.25,.7,None,None,wl=lerp(800,690,u),haze=.35,rn=.4))],
16:[(1,lambda t,u:E_(t,1.1+.3*u,sea=.2,dist=lerp(2.8,4.2,u),sun=(.6,.3,.9)))],
17:[(1,lambda t,u:E_(t,1.96,sea=.7,dist=3.2,off=.3,sun=(.6,.3,.9))),(1,lambda t,u:ground(t,u,suncycle(t,3.4,.02)[0],suncycle(t,3.4,.02)[1],None,dict(arm=(.3,-.3),face='-'),rot=t*.3))],
18:[(1,lambda t,u:ground(t,u,suncycle(t,2.6,.05)[0],suncycle(t,2.6,.05)[1],148,dict(arm=(.2,-.2),lean=.25*math.sin(t*1.4),face='o'),rot=t*.38,zoom=1.25))],
19:[(1,lambda t,u:ground(t,u,.3,.75,148,ang(t),zoom=1.85)),(1.2,lambda t,u:ground(t,u,.25,.75,None,dict(arm=(.35,-.35),face='o'),wl=None if u<0 else lerp(1000,850,u),haze=.3,fx=.35))],
20:[(1,lambda t,u:mapview(W,H,.3+1.25*u,-50,0,1.25,[('YOU',-78.5,-.2,OR,1)],t=t)),(1,lambda t,u:ground(t,u,.2,.75,None,None,wl=lerp(700,410,u),haze=.5,rn=.7))],
21:[(1,lambda t,u:peak(t,.3,.75,930,.15,figk=dict(arm=(.9*math.sin(t*5),-.9*math.sin(t*5)),leg=(.45*math.sin(t*5),-.45*math.sin(t*5)),lean=.25,face='-'),fx=lerp(.36,.5,u),fy=0,tents=False)),(1.1,lambda t,u:peak(t,.12,.78,930,.2,figk=dict(arm=(.25,-.25),face='-'),fx=.52))],
22:[(1,lambda t,u:mapview(W,H,.5+1.1*u,-30,52,2.3,t=t)),(.8,lambda t,u:E_(t,1.96,sea=1.6*u+.4,dist=2.7,el=1.05,clouds=.4,sun=(.2,1,.5)))],
23:[(1,lambda t,u:hurricane(W,H,t,2,sz=lerp(.7,.95,u),cx=.5))],
24:[(1,lambda t,u:E_(t,4,sea=1.5,dist=lerp(3.4,3.0,u),clouds=1.4,sun=(.6,.3,.9))),(1.5,lambda t,u:peak(t,suncycle(t,1.75,0)[0],suncycle(t,1.75,0)[1],930,.12,figk=dict(arm=(.25,-.25),face='o'),rot=t*.57,fx=.52))],
25:[(1,lambda t,u:hurricane(W,H,t,2+2*u,sz=.8)),(1,lambda t,u:hurricane(W,H,t+3,4+2.5*u,sz=lerp(.8,1.3,u))),(1,lambda t,u:E_(t,4,sea=1.5,dist=2.6,clouds=1.9,sun=(.6,.3,.9),off=-.3))],
26:[(1,lambda t,u:peak(t,.12,None,930,.85,rn=1,figk=dict(arm=(.5,-.5),lean=.12*math.sin(t*3),face='-'),shk=1.5))],
27:[(1,lambda t,u:peak(t,.12,None,930,.55,rn=.5,figk=dict(arm=(1.9,-1.9) if jumpy(t,7.4)>5 else (.4,-.4),face='o'),jump=jumpy(t,7.4),tents=False))],
28:[(1,lambda t,u:E_(t,6,sea=1.6,crack=.10+.1*u,dist=3.2,off=-.2,sun=(.6,.3,.9))),(1,lambda t,u:peak(t,suncycle(t,1.3,.05)[0],suncycle(t,1.3,.05)[1],930,.1,figk=dict(arm=(.3,-.3),face='-'),rot=t*.75,weight=132,fx=.5,tents=False))],
29:[(1,lambda t,u:peak(t,.4,.75,930,.05,figk=dict(arm=(2.4,-2.4) if jumpy(t,5.6)>5 else (.5,-.5),leg=(.4,-.4) if jumpy(t,5.6)>5 else (.16,-.16)),jump=jumpy(t,5.6),tents=True)),(1,lambda t,u:peak(t,.5,.7,930,.05,figk=dict(arm=(1.3*math.sin(t*7),-1.3*math.sin(t*7)),leg=(.7*math.sin(t*7),-.7*math.sin(t*7)),lean=.3),fx=lerp(.40,.60,u),jump=abs(math.sin(t*7))*26,tents=False))],
30:[(1,lambda t,u:E_(t,6.2,sea=1.6,crack=.16+.2*u,dist=lerp(3.0,2.5,u),el=.05,sun=(.6,.3,.9)))],
31:[(1,lambda t,u:E_(t,6.5,sea=1.6,crack=.3,dist=4.,el=0,tilt=0,shp=(1+.13*u,1-.16*u),clouds=.7,sun=(.6,.2,.9)))],
32:[(1,lambda t,u:E_(t*.4,7,sea=1.6,crack=.3+.4*u,dist=lerp(1.9,1.65,u),el=.05,off=.2,heat=.05*u,clouds=.5,base=.01,sun=(.4,.2,1)))],
33:[(1,lambda t,u:peak(t,.05,.8,930,.2,red=.3,figk=dict(arm=(1.2,-1.2),leg=(.4,-.4),lean=.2*math.sin(t*9),face='o'),shk=15,crackk=u,tents=True)),(1,lambda t,u:E_(t,7,sea=1.6,crack=.72,heat=.07,dist=2.5,off=-.3,sun=(.5,.25,.9)))],
34:[(1,lambda t,u:peak(t,.05,.8,lerp(930,800,ease(0,.8,u)),.25,red=.2,figk=dict(arm=(1.6,-1.6),leg=(.3,-.3),face='o'),shk=6,rn=.5,fx=.51,crackk=.5))],
35:[(1,lambda t,u:E_(t,8,sea=1.6,crack=.6,heat=.05,dist=3.4,off=.25,sun=(.6,.3,.9))),(1,lambda t,u:peak(t,suncycle(t,1.0,0)[0],suncycle(t,1.0,0)[1],930,.1,red=.2,figk=dict(arm=(.5,-.5),face='-'),rot=t,weight=117,tents=False))],
36:[(1,budget)],
37:[(1,lambda t,u:peak(t,.2,.7,930,.1,red=.15,figk=dict(arm=(1.4,-1.4),leg=(.3,-.3),face='-'),fy=lerp(0,190,ease(.35,1,u)),tents=False)),(1,lambda t,u:E_(t,8+7*u,dist=4.2,shp=(1.02,.97),sea=1.6,crack=.2,sun=(.6,.3,.9)))],
38:[(1,lambda t,u:E_(t,8.2,dist=3.6,tilt=0,el=0,shp=(1,1),sea=1.6,crack=.35,sun=(.6,.2,.9)))],
39:[(1,lambda t,u:E_(t,8.5,dist=3.3,sea=1.6,crack=.45+.3*u,heat=.1*u,shp=(1+.12*ease(0,.5,u),1/(1+.12*ease(0,.5,u))**2),sun=(.6,.2,.9)))],
40:[(1,lambda t,u:lab(u,E_(t,9,dist=4.3,tilt=0,el=.03,shp=(1.02+.15*u,1/(1.02+.15*u)**2),sea=1.6,crack=.5,heat=.05,sun=(.5,.2,.9))))],
41:[(1,lambda t,u:E_(t,9.2,dist=lerp(4.4,3.2,u),el=.2,sea=1.6,crack=.6+.2*u,heat=.12*u,roll=.15*u))],
42:[(1,lambda t,u:E_(t,9.6,dist=3.9,el=.14,sea=1.6,crack=.75,heat=.1,off=.2))],
43:[(1,lambda t,u:E_(t,9.6,dist=lerp(5.0,4.2,u),el=.1,sea=1.6,crack=.78,heat=.1,extra=SH(.6+t*.35,amt=.5)))],
44:[(1,lambda t,u:E_(t,9.6,dist=3.4,el=.1,sea=1.6,crack=.8,heat=.1,extra=SH(2+t)))],
45:[(1,lambda t,u:peak(t,.1,.75,930,.35,red=.35,up=1,figk=dict(arm=(1.8,-1.8),leg=(.3,-.3),face='o'),shk=4,crackk=.6)),(1,lambda t,u:E_(t,9.6,dist=2.5,el=.03,off=.7,sea=1.6,crack=.6,heat=.06,extra=SH(4+t,water=.85)))],
46:[(1,lambda t,u:E_(t,9.6,dist=2.2,el=.06,off=1.05,sea=1.6,crack=.8,heat=.12,extra=SH(5.5+t*.6,water=.1))),(1,lambda t,u:E_(t+2,9.6,dist=lerp(4.6,5.8,u),el=.42,sea=1.5,crack=.8,heat=.12,extra=SH(7+t,water=.25)))],
47:[(1,lambda t,u:peak(t,.05,.75,940,.15,red=.55,up=.6,figk=dict(arm=(1.5,-1.5),leg=(.25,-.35),face='o'),weight=0,fy=lerp(6,70,u),shk=2,crackk=.8,tents=False))],
48:[(1,lambda t,u:peak(t,.05,.75,940,.1,red=.55,up=.7,figk=dict(arm=(2.0+.2*math.sin(t),-1.8),leg=(.5,-.3),rot=.2+.5*u,face='-'),fy=lerp(80,520,u),crackk=.9,tents=False))],
49:[(1,lambda t,u:E_(t,9.6-2*u,dist=5.8,el=.3,sea=1.4,crack=.8-.2*u,heat=.1*(1-u),extra=SH(9+t,water=.2))),(1.2,lambda t,u:E_(t+4,7.6-3.6*u,shp=(1.14-.09*u,.77+.13*u),dist=5.6,el=.36,sea=1.1,crack=.6-.2*u,extra=lambda f,ax,a,c:(ring(f,ax,t,1.35,2.35,1),shed(f,ax,a,12+t,water=.2,amt=.6))))],
50:[(1,lambda t,u:E_(t+9,4-2*u,shp=(1.05-.03*u,.90+.06*u),dist=lerp(5.4,4.6,u),el=.3,sea=.8,crack=.4-.2*u,extra=lambda f,ax,a,c:(ringdisc(f,(0,0,0),ax,1.08,.4+.4*u),ring(f,ax,t,1.4,2.25,.8))))],
51:[(1,lambda t,u:E_(t+20,1.8,shp=(1.01,.98),dist=lerp(5.8,3.9,u),el=lerp(.42,.16,u),az=.5*u,sea=.4,crack=.12*(1-u),extra=lambda f,ax,a,c:(ringdisc(f,(0,0,0),ax,1.08,.9),ring(f,ax,t+6,1.4,2.25,.5))))],
52:[(.8,lambda t,u:E_(t,1,dist=3.3,el=.2,sun=(.7,.25,.8))),(1.2,lambda t,u:moonshot(t,u))],
53:[(1,lambda t,u:ground(t,u,lerp(.1,-.05,u),.72,150,ang(t),zoom=lerp(1.2,1.6,u)))],
54:[(.8,lambda t,u:ground(t,u,-.25,None,150,dict(arm=(.25,-.25),face='-'),rot=t*.01,zoom=1.2)),(1,lambda t,u:E_(t,1,dist=lerp(2.5,2.9,u),el=.45,sun=(-.75,.2,-.55),amb=.03,sp0=.78,clouds=.6)),(1.5,lambda t,u:E_(t,1,dist=lerp(2.9,4.4,u),el=.2,sun=(-.2+1.1*u,.25,-.4+1.*u),amb=.02,sp0=.70))],
}
def moonshot(t,u):
    f=Fr(W,H); f.camset((0,.5,5.4),(1.5,0,0),40).stars(); f.globe(axis=(.35,1,0),spin=.3+.02*t); f.globe(pos=(4.1,.2,-1.4),M=Mell((.1,1,0),.42,.42),tex='moon',mode=2,atmk=0,sun=(1,.2,.4)); im=f.out(); a=ease(.35,.5,u); text(im,'+0.002 SECONDS PER CENTURY',960,880,50,CY,al=a); return im
assert len(TM)==len(S),(len(TM),len(S))
SHOTS=[]
for i in range(len(TM)):
    a=ls(i); b=ls(i+1) if i+1<len(TM) else TOT+1; w=sum(x[0] for x in S[i]); sp=b-a
    for wt,fn in S[i]: e=a+sp*wt/w; SHOTS.append((a,e,fn,i)); a=e
CH=[]
for m in TM:
    ws=m['text'].split(); g=[]; cur=[]
    for w in ws:
        cur.append(w)
        if len(cur)>=4 or w[-1] in '.,?': g.append(cur); cur=[]
    if cur: g.append(cur)
    q=[g[0]]
    for c in g[1:]:
        if len(q[-1])==1 and len(c)<4 and q[-1][-1][-1] not in '.?': q[-1]=q[-1]+c
        else: q.append(c)
    L=sum(len(' '.join(c))+3 for c in q); s=m['start']
    for c in q: e=s+(m['end']-m['start'])*(len(' '.join(c))+3)/L; CH.append((s,e,c)); s=e
def hud(im,t):
    if t<ls(3)-.3 or t>ls(52): return
    al=ease(ls(3)-.3,ls(3)+.4,t)*(1-ease(ls(52)-.5,ls(52),t)); d=dayat(t); v,k,h,w=phys(d); 
    if t>=ls(43): w=w*(1-ease(ls(43),ls(47),t))
    ch=any(ls(l)-.2<=t<ls(l)+1.5 for l,_ in KF[1:]); p=1+.10*ch
    if t>ls(49)+2: 
        text(im,'DAY 89',64,74,72,OR,al=al,anchor='l'); return
    text(im,f'DAY {int(d+.001)}',64,74,int(72*p),OR,al=al,anchor='l'); text(im,f'{v:,.0f} MPH',64,146,46,WH,al=al,anchor='l'); 
    text(im,'1 DAY = '+hm(h),W-64,66,42,WH,al=al,anchor='r'); text(im,f'YOU: {max(0,w-.02):.0f} lb',W-64,130,int(52*p),CY,al=al,anchor='r')
def frame(n):
    t=n/FPS; a,b,fn,i=next((s for s in SHOTS if s[0]<=t<s[1]),SHOTS[-1]); im=np.ascontiguousarray(fn(t-a,(t-a)/(b-a))); 
    if i in(5,17,24,28,35,42) : 
        x=t-ls(i); 
        if x<.12: im=tint(im,(255,240,220),.55*(1-x/.12))
        z=1-ease(1.5,1.9,x); text(im,f'DAY {dict(KF)[i]}',W/2,430,230,WH,al=z,sc=1+.10*x,st=16) if z>0 else None
    if i==0: v=1037+8900*(max(0,(t-1.0)/(ls(1)-1.0)))**1.6 if t>1 else 1037; text(im,f'{v:,.0f} MPH',W/2,120,104,OR if t>1 else WH,st=9)
    hud(im,t); c=next((c for c in CH if c[0]<=t<c[1]),None)
    if c: k=min((t-c[0])/.09,1); capline(im,[w.upper() for w in c[2]],W/2,975,62,1,.90+.10*k)
    if t>TOT-3.3: x=ease(TOT-3.3,TOT-2.7,t); text(im,'SUBSCRIBE FOR THE NEXT ONE',W/2,520,76,WH,al=x)
    return im
if __name__=='__main__':
    m=sys.argv[1]
    if m=='sheet':
        out=[]; 
        for k,(a,b,fn,i) in enumerate(SHOTS): im=frame(int((a+(b-a)*float(sys.argv[2]))*FPS)); s=cv2.resize(im,(384,216),interpolation=cv2.INTER_AREA); cv2.putText(s,f'{i} {b-a:.1f}s',(4,212),0,.45,(255,255,0),1); out.append(s)
        while len(out)%6: out.append(out[0]*0)
        rows=[np.hstack(out[j:j+6]) for j in range(0,len(out),6)]; h=len(rows)//2+1
        cv2.imwrite('sA.png',np.vstack(rows[:h])[:,:,::-1]); cv2.imwrite('sB.png',np.vstack(rows[h:])[:,:,::-1]); print(len(SHOTS),TOT)
    elif m=='seg':
        os.makedirs(WD+'seg',exist_ok=True); p,q=int(sys.argv[2]),int(sys.argv[3]); SG=300
        for s in range(p,(N+SG-1)//SG,q):
            o=WD+f'seg/{s:03d}.mp4'
            if os.path.exists(o): continue
            e=Enc(o+'.tmp.mp4',W,H,crf=20); [e.w(frame(n)) for n in range(s*SG,min(N,(s+1)*SG))]; e.close(); os.rename(o+'.tmp.mp4',o); print(s,flush=True)
