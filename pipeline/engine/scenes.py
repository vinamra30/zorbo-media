from lib import *
# ---------- physics (rigid-Earth readouts) ----------
def phys(day): 
    v=1037+100*day; k=v/1037; return v,k,24/k,max(0,150.52*(1-.003456*k*k))
def hm(h): m=int(round(h*60)); return f'{m//60}h {m%60:02d}m'
def shape(k):
    x=min(.003456*k*k/.318,1.); a=1+.16*x**1.4; return a,1/a**2
def spinacc(k,t,base=.035): return base*k*t
# ---------- space ----------
def earth(W,H,t,k=1,sea=0,crack=0,heat=0,dist=3.4,el=.18,az=0,fov=40,tilt=.2,sun=(.9,.25,.75),off=0,oy=0,clouds=1.1,sp0=.32,shp=None,extra=None,roll=0,night=1,atmk=1,base=.035,lines=None,amb=.012,starsk=1):
    f=Fr(W,H); cam=np.array([dist*math.sin(az)*math.cos(el),dist*math.sin(el),dist*math.cos(az)*math.cos(el)]); 
    f.camset(cam,(0,0,0),fov,roll=roll); r,u=f.R[0],f.R[1]; f.camset(cam,-off*r-oy*u,fov,roll=roll); f.stars(starsk)
    a,c=shp or shape(k); rate=base*k; ax=norm((tilt,1,0)); 
    f.globe(a=a,c=c,axis=ax,spin=sp0+rate*t,cspin=sp0+rate*t*1.01+.01*t,blur=min(rate/30*.6,.06),sea=sea,crack=crack,heat=heat,clouds=clouds,sun=sun,night=night,atmk=atmk,amb=amb)
    if extra: extra(f,ax,a,c)
    if lines: lines(f,ax,a,c)
    return f
def basis(ax): x=norm(np.cross(ax,(.03,.02,1))); return x,np.cross(x,ax)
def ringpts(ax,r,n=160,h=0): x,z=basis(ax); th=np.linspace(0,2*np.pi,n); return np.cos(th)[:,None]*x*r+np.sin(th)[:,None]*z*r+np.array(ax)*h
_rng=np.random.default_rng(8); NP=9000; PQ=dict(t0=_rng.random(NP),th=_rng.random(NP)*2*np.pi,s=np.minimum(_rng.pareto(2.2,NP)*.0032+.0016,.03),v=_rng.random(NP),h=_rng.normal(size=NP),c=_rng.random(NP))
def shed(f,ax,a,T,amt=1.,rate=.35,sun=(.9,.25,.75),water=.4,hot=1.,reach=1.):
    """mass leaving the equator; T seconds since start"""
    q=PQ; n=int(NP*min(amt,1)); t0=q['t0'][:n]*6; tau=np.maximum(T-t0,0); m=tau>0; x,z=basis(ax)
    r=a*(1+ (0.05+.22*q['v'][:n])*reach*tau**.85*.55); r=np.minimum(r,a*(1.25+1.15*q['v'][:n])); th=q['th'][:n]+2*np.pi*rate*(t0+ tau*(a/r)**1.5)
    P=(np.cos(th)*r)[:,None]*x+(np.sin(th)*r)[:,None]*z+(q['h'][:n]*.018*(1+tau*.2))[:,None]*np.array(ax); wt=q['c'][:n]<water
    C=np.where(wt[:,None],np.array([.55,.75,1.]),np.array([.52,.43,.36])*(.6+.8*q['v'][:n,None])); Em=np.where(wt,0,np.exp(-tau*.55)*1.1*hot); S=q['s'][:n]*np.where(wt,.7,1.25)
    f.parts(P[m],S[m],C[m],Em[m],sun)
RQ=dict(th=_rng.random(16000)*2*np.pi,u=_rng.random(16000),h=_rng.normal(size=16000)*.004,s=_rng.random(16000)**3*.006+.0022,c=_rng.random((16000,1)))
def ring(f,ax,t,r0=1.35,r1=2.3,al=1,sun=(.9,.25,.75),w0=.05,n=16000):
    q=RQ; u=q['u'][:n]; r=r0+(r1-r0)*u; g=(np.sin(u*37)*.5+np.sin(u*91+1)*.5); r=r+.012*g; th=q['th'][:n]+2*np.pi*w0*t*(1.35/r)**1.5; x,z=basis(ax)
    P=(np.cos(th)*r)[:,None]*x+(np.sin(th)*r)[:,None]*z+q['h'][:n,None]*np.array(ax); C=np.array([.75,.66,.56])*(.55+.7*q['c'][:n]); k=int(n*al); f.parts(P[:k],q['s'][:k],C[:k],np.zeros(k),sun)
def satring(f,ax,t,ks,drift):
    f.path(ringpts(ax,2.6),(.3,.8,1.),2,dash=3,k=.7); x,z=basis(ax); out=[]
    for i in range(9): th=i*2*np.pi/9+.35+2*np.pi*(.035*t); out.append(np.cos(th)*x*2.6+np.sin(th)*z*2.6)
    return out
# ---------- ground ----------
@functools.lru_cache(6)
def gset(W,H,hor,seed=5):
    r=np.random.default_rng(seed); x=np.arange(W); U=min(W,H)/1080
    def ridge(sc,amp,base,sd,rough=.55):
        q=np.random.default_rng(sd); y=np.zeros(W); a=1.;fr=sc
        for o in range(7): n=int(W/fr)+3; y+=a*np.interp(x/fr,np.arange(n),q.random(n)-.5); a*=rough; fr/=2
        return base-amp*y
    m1=ridge(620*U,330*U,hor-95*U,seed); m2=ridge(420*U,230*U,hor-28*U,seed+1)
    b=[];X=-20*U
    while X<W:
        w=r.uniform(46,120)*U; h=r.pareto(2.6)*150*U+r.uniform(50,190)*U; b.append((X,w,min(h,430*U),r.random())); X+=w+r.uniform(-6,14)*U
    return m1,m2,b
def poly(img,xs,ys,col,H): p=np.stack([np.r_[xs[0],xs,xs[-1]],np.r_[H+5,ys,H+5]],1); cv2.fillPoly(img,[np.round(p*16).astype(np.int32)],col,cv2.LINE_AA,4)
def mixc(stops,v): xs=[s[0] for s in stops]; return np.array([np.interp(v,xs,[s[1][i] for s in stops]) for i in range(3)])
ZEN=[(-.35,(4,7,18)),(-.08,(16,20,52)),(.05,(38,62,124)),(.35,(34,104,196)),(1,(36,116,214))]; HORZ=[(-.35,(10,14,32)),(-.1,(70,42,74)),(.0,(236,112,56)),(.12,(255,176,104)),(.4,(158,200,236)),(1,(168,208,240))]
@functools.lru_cache(3)
def starimg(W,H): 
    f=Fr(int(W*1.6)//4*4,int(H*1.6)//4*4); f.camset((0,0,0),(0,.3,1),70).stars(1.6); return f.out(bloom=.3)
def sky(W,H,alt,hor,t=0,sunx=None,rot=0,haze=0,red=0):
    y=np.linspace(0,1,H)[:,None]*H/hor; y=np.clip(y,0,1)**1.7; c=mixc(ZEN,alt)*(1-y)+mixc(HORZ,alt)*y
    if haze: c=c*(1-haze)+np.array([92,100,112])*(.25+.75*np.clip(alt+.25,0,1))*haze
    if red: c=c*(1-red)+np.array([150,38,14])*(.35+.9*y)*red
    img=np.repeat(np.clip(c,0,255)[:,None,:],W,1).astype(np.uint8); nk=ease(.05,-.18,alt)*(1-haze) if alt<.05 else 0
    if nk>0:
        s=starimg(W,H); M=cv2.getRotationMatrix2D((s.shape[1]/2,s.shape[0]*.55),-rot*360,1); M[0,2]+=W/2-s.shape[1]/2; M[1,2]+=H*.5-s.shape[0]*.55; img=cv2.addWeighted(img,1,cv2.warpAffine(s,M,(W,H)),nk,0)
    if sunx is not None and alt>-.12:
        U=min(W,H)/1080; X=sunx*W; Y=hor-alt*hor*.86; yy,xx=np.ogrid[0:H:4,0:W:4]; d=np.sqrt((xx-X)**2+(yy-Y)**2)/U; g=np.exp(-d/70)*1.0+np.exp(-d/260)*.45; g=cv2.resize((g*(1-.75*haze)).astype(np.float32),(W,H)); col=mixc([(0,(255,130,50)),(.4,(255,236,200)),(1,(255,248,228))],alt); img=np.clip(img+g[...,None]*col,0,255).astype(np.uint8); cv2.circle(img,(int(X*8),int(Y*8)),int(34*U*8),tuple(int(v) for v in np.minimum(col+20,255)),-1,cv2.LINE_AA,3)
    return img
def city(img,W,H,hor,alt,seed=5,dx=0,mount=True,collapse=0,dim=1.):
    m1,m2,b=gset(W,H,hor,seed); L_=np.clip(alt*1.6+.28,.07,1); hz=mixc(HORZ,alt); xs=np.arange(W); U=min(W,H)/1080
    if mount: poly(img,xs,m1,tuple(int(v) for v in hz*.45+np.array([46,60,86])*L_*.7),H); poly(img,xs,m2,tuple(int(v) for v in hz*.2+np.array([32,46,58])*L_*.9),H)
    lit=ease(.12,-.06,alt)*dim; r=np.random.default_rng(seed+3)
    for i,(x,w,h,q) in enumerate(b):
        c=(np.array([44,54,74])*(.6+.6*q)*L_+hz*.10); lean=collapse*(q-.5)*1.1; h2=h*(1-collapse*q*.85); x+=dx
        p=np.array([(x,hor+6),(x+w,hor+6),(x+w+math.sin(lean)*h2,hor-h2),(x+math.sin(lean)*h2,hor-h2)]); cv2.fillPoly(img,[np.round(p*16).astype(np.int32)],tuple(int(v) for v in c),cv2.LINE_AA,4)
        q2=np.random.default_rng(seed*100+i); ww=13*U
        for yy in np.arange(12*U,h2-8*U,21*U):
            for xx in np.arange(8*U,w-12*U,18*U):
                on=q2.random()
                if on<.5:
                    a=lit*(.5+on); s=math.sin(lean)*yy; X0,Y0=int(x+xx+s),int(hor-yy)
                    if a>.05 and 0<=X0<W-3: img[max(0,Y0-int(9*U)):Y0,X0:X0+int(9*U)]=(np.array([255,204,120])*a+c*(1-a)).astype(np.uint8)
    return img
def plain(img,W,H,y0,alt,col=(74,66,58)):
    L_=np.clip(alt*1.6+.3,.1,1); g=np.linspace(1.15,.45,H-int(y0))[:,None]; c=np.array(col)*L_+mixc(HORZ,alt)*.08; img[int(y0):]=np.clip(g*c,0,255).astype(np.uint8)[:,None,:]; return img
def fig(img,x,y,h,arm=(.35,-.35),leg=(.16,-.16),lean=0,knee=(0,0),elb=(.15,-.15),col=(250,250,250),rot=0,face=None,seated=False):
    """x,y = feet; angles rad from straight down"""
    c,s=math.cos(rot),math.sin(rot); hy=h*.47
    def P(px,py): py-=hy; X=px*c-py*s; Y=px*s+py*c; return (x+X, y-hy+Y+0 if False else y-hy+ (px*s+py*c)+hy*0)
    hip=(0,h*.47-h*.0); hipy=-(h*.46)
    def rel(px,py): # py up negative from feet
        qx,qy=px,py+h*.5; return (x+qx*c-qy*s, y-h*.5+qx*s+qy*c)
    sh=(math.sin(lean)*h*.30,hipy-math.cos(lean)*h*.30); hd=(sh[0]+math.sin(lean)*h*.13,sh[1]-h*.135); S=[]
    S.append(((0,hipy),sh))
    for a,e in zip(arm,elb): e1=(sh[0]+math.sin(a)*h*.17,sh[1]+math.cos(a)*h*.17+h*.02); e2=(e1[0]+math.sin(a+e)*h*.16,e1[1]+math.cos(a+e)*h*.16); S+=[((sh[0],sh[1]+h*.02),e1),(e1,e2)]
    for a,k in zip(leg,knee): e1=(math.sin(a)*h*.235,hipy+math.cos(a)*h*.235); e2=(e1[0]+math.sin(a-k)*h*.235,e1[1]+math.cos(a-k)*h*.235); S+=[((0,hipy),e1),(e1,e2)]
    q=lambda p:tuple(int(round(v*16)) for v in rel(*p)); w=max(2,int(h*.055))
    for cc,ww,rr in(((12,14,20),w+max(4,int(h*.03)),h*.125),(col,w,h*.108)):
        for a,b in S: cv2.line(img,q(a),q(b),cc,ww,cv2.LINE_AA,4)
        cv2.circle(img,q(hd),int(rr*16),cc,-1,cv2.LINE_AA,4)
    if face:
        for sx in(-1,1): cv2.ellipse(img,q((hd[0]+sx*h*.035,hd[1]-h*.012)),(int(h*.012*16),int(h*.022*16)),math.degrees(rot),0,360,(15,15,20),-1,cv2.LINE_AA,4)
        if face=='o': cv2.ellipse(img,q((hd[0],hd[1]+h*.045)),(int(h*.022*16),int(h*.026*16)),0,0,360,(15,15,20),-1,cv2.LINE_AA,4)
        else: cv2.line(img,q((hd[0]-h*.022,hd[1]+h*.045)),q((hd[0]+h*.022,hd[1]+h*.045)),(15,15,20),max(2,int(h*.012)),cv2.LINE_AA,4)
def scale(img,x,y,w,val,U,glow=OR,show=True,unit=' lb'):
    h=w*.16; cv2.rectangle(img,(int(x-w/2),int(y)),(int(x+w/2),int(y+h)),(12,14,20),-1); cv2.rectangle(img,(int(x-w/2+5*U),int(y+4*U)),(int(x+w/2-5*U),int(y+h-5*U)),(206,212,222),-1); cv2.rectangle(img,(int(x-w*.2),int(y+h*.22)),(int(x+w*.2),int(y+h*.75)),(24,30,40),-1)
    if show: text(img,f'{val:.0f}{unit}',x,y+h*2.05,int(62*U),glow,box=(10,12,18,225),st=2)
def water(img,W,H,y,t,alt,al=.9,amp=1.,col=(18,70,108)):
    U=min(W,H)/1080; xs=np.arange(0,W+8,8); L_=np.clip(alt*1.5+.35,.16,1); base=np.array(col)*L_+mixc(HORZ,alt)*.12
    if y>=H: return img
    top=img.copy()
    for i,(o,k) in enumerate(((0,1.25),(18,1.0),(46,.82))):
        ys=y+o*U+amp*U*(11*np.sin(xs/(150*U)+t*(1.6+i*.5)+i*2)+7*np.sin(xs/(63*U)-t*2.3+i)); poly(top,xs,ys,tuple(int(v) for v in np.clip(base*k,0,255)),H)
        if i==0: cv2.polylines(top,[np.round(np.stack([xs,ys],1)*16).astype(np.int32)],False,tuple(int(v) for v in np.clip(base*1.2+90*L_,0,255)),max(2,int(4*U)),cv2.LINE_AA,4)
    return cv2.addWeighted(top,al,img,1-al,0)
def rain(img,W,H,t,k=1.,up=0,n=420,alt=.3):
    r=np.random.default_rng(3); U=min(W,H)/1080; x=r.random(n)*W*1.2; p=r.random(n); z=.5+r.random(n); lay=np.zeros((H,W),np.uint8); v=(-.55 if up else 1.5)*z
    y=((p+v*t)%1.15-.07)*H; l=(24 if up else 62)*U*z; sl=0 if up else .16
    for i in range(int(n*min(k,1))):
        X=(x[i]-sl*y[i]) ; 
        if up: cv2.circle(lay,(int(X*8),int(y[i]*8)),int(5*U*z[i]*8),190,-1,cv2.LINE_AA,3)
        else: cv2.line(lay,(int(X),int(y[i])),(int(X-sl*l[i]),int(y[i]+l[i])),110,max(1,int(2.2*U*z[i])),cv2.LINE_AA)
    return cv2.add(img,cv2.merge([(lay*c).astype(np.uint8) for c in(.75,.88,1.)]))
def shake(img,t,a):
    if a<=0: return img
    H,W=img.shape[:2]; dx=a*(math.sin(t*61)+.6*math.sin(t*97+1)); dy=a*(math.sin(t*73+2)+.6*math.sin(t*113)); M=np.float32([[1.03,0,-.015*W+dx],[0,1.03,-.015*H+dy]]); return cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
def tint(img,col,k): return cv2.addWeighted(img,1-k,np.full_like(img,col),k,0)
# ---------- flat map ----------
_tp=E['topo'].astype(np.float32)/255; _dp=E['dep'].astype(np.float32)/255
def flood(sea,W=1920):
    d=E['day']; h=d.shape[0]; lat=np.linspace(np.pi/2,-np.pi/2,h)[:,None]; lev=sea*(np.cos(lat)**2-.6667); f=np.clip((lev-_tp+.02)/.05,0,1)*(_dp<.05)*(lev>0); g=np.clip((-lev-_dp+.02)/.06,0,1)*(_dp>.02)*(lev<0)
    c=d.astype(np.float32)*1.12; f=f[...,None]*.92; g=g[...,None]; c=c*(1-f)+np.array([22,92,168])*f; c=c*(1-g)+np.array([150,118,80])*(.75+.5*d[...,2:]/255.)*g; return np.clip(c,0,255).astype(np.uint8)
def mapview(W,H,sea,cx,cy,zoom,labels=(),line=0,dim=0,t=0):
    m=_floodc(round(sea,2)); h,w=m.shape[:2]; m=np.concatenate([m[:,w-400:],m,m[:,:400]],1); s=zoom*H/h; X=(cx+180)/360*w+400; Y=(90-cy)/180*h; M=np.float32([[s,0,W/2-X*s],[0,s,H/2-Y*s]]); img=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); U=min(W,H)/1080; P=lambda lo,la:(((lo+180)/360*w+400)*s+W/2-X*s,((90-la)/180*h)*s+H/2-Y*s)
    if dim: img=tint(img,(4,8,18),dim)
    if line:
        for la in(35.3,-35.3):
            y=int(P(0,la)[1]); 
            for x0 in range(int(-60*U+(t*40*U)%(60*U)),W,int(60*U)): cv2.line(img,(x0,y),(x0+int(34*U),y),(255,214,70),max(2,int(6*U*line)),cv2.LINE_AA)
    for (n,lo,la,col,al) in labels:
        if al<=0: continue
        x,y=P(lo,la); cv2.circle(img,(int(x*8),int(y*8)),int(13*U*8),(10,12,18),-1,cv2.LINE_AA,3); cv2.circle(img,(int(x*8),int(y*8)),int(9*U*8),col,-1,cv2.LINE_AA,3); text(img,n,x,y-(46 if W>H else 62)*U,int((38 if W>H else 58)*U),col,al=al,st=6)
    return img
# ---------- hurricane ----------
@functools.lru_cache(1)
def hnoise():
    r=np.random.default_rng(12); s=0
    for o in range(6): 
        n=6*2**o; g=r.random((n,n)).astype(np.float32); g=np.pad(g,((0,1),(0,1)),mode='wrap'); s=s+cv2.resize(g,(1024,1024),interpolation=cv2.INTER_CUBIC)*.55**o
    s=(s-s.min())/(s.max()-s.min()); return s
def hurricane(W,H,t,k,cx=.5,cy=.5,sz=.62,alt=1.):
    s=4; yy,xx=np.mgrid[0:H:s,0:W:s].astype(np.float32); U=min(W,H); dx=(xx-cx*W)/U/sz;dy=(yy-cy*H)/U/sz*1.12; r=np.sqrt(dx*dx+dy*dy)+1e-4; th=np.arctan2(dy,dx); w=k*.9/(r+.22); sw=th-3.1*np.log(r+.05)+w*t*.35+t*k*.3
    n=hnoise(); N=1024
    def smp(a,b): return cv2.remap(n,((a%1)*N).astype(np.float32),((b%1)*N).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    A=smp(sw/(2*np.pi)*3/3,r*.5)*.6+smp(sw/(2*np.pi)*2,r*1.3+.3)*.4; arm=.5+.5*np.cos(sw*2); d=np.clip(arm*.75+(A-.5)*2.2+.35-r*.55,0,1)*np.clip((1.75-r)*1.6,0,1); d=np.maximum(d,np.exp(-((r-.2)/.13)**2)*(.75+.5*A)); eye=1/(1+np.exp(-(r-.085)*90)); d=np.clip(d*eye,0,1)
    d=cv2.GaussianBlur(cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC),(0,0),2); sh=np.clip(d-np.roll(d,(-6,-6),(0,1)),-.25,.25)*1.7; c=np.array([10,42,78],np.float32)*(1-d[...,None])+np.array([236,241,250],np.float32)*(d*(.80+sh))[...,None]; return np.clip(c*alt,0,255).astype(np.uint8)
# ---------- planet in a real sky ----------
def skyplanet(W,H,t,tex,ang,vfov,cx=.5,cy=.36,mode=2,rings=0,sun=(.7,.35,-.6),alt=-.3,spin=0,squash=1,glow=None,hor=.70,tiltv=(.25,1,0),bright=1.15,seed=5,seacol=(16,40,66),redk=0):
    """true angular size: ang deg wide disc, vfov = vertical field of view of the frame"""
    f=Fr(W,H); f.f=H/2/math.tan(math.radians(vfov/2)); f.R=np.diag([1.,1.,1.]); f.cam=np.zeros(3); D=100.; R=D*math.sin(math.radians(ang/2)); p=np.array([(cx-.5)*W/f.f,-(cy-.5)*H/f.f,1.]); p=p/np.linalg.norm(p)*D
    f.stars(1.2 if alt<0 else 0,seed=7); 
    if alt>=0 or glow: pass
    f.globe(pos=p,M=Mell(tiltv,R,R*squash),sun=sun,spin=spin,tex=tex,mode=mode,clouds=0,atmk=.10,atm=(1.,.85,.7),amb=.015,bright=bright)
    if rings:
        ax=norm(tiltv); q=RQ; u=q['u']; r=R*(1.24+1.04*u); gap=(abs(u-.76)>.028)&(u>.0); th=q['th']+t*.12/(1+u); x,z=basis(ax); P=p+(np.cos(th)*r)[:,None]*x+(np.sin(th)*r)[:,None]*z; ringdisc(f,p,ax,R)
    o=f.out(bloom=.45); hy=int(H*hor); g=sky(W,H,alt,hy,red=redk); img=cv2.add(o,(g*.75).astype(np.uint8)) if alt<0 else np.maximum(o,g)
    if glow is not None:
        X,Y,_=f.proj(p); rp=R/D*f.f; yy,xx=np.ogrid[0:H:4,0:W:4]; d=np.maximum(np.sqrt((xx-X)**2+(yy-Y)**2)-rp,0)/H; gg=cv2.resize((np.exp(-d*14)*.55+np.exp(-d*3.2)*.22).astype(np.float32),(W,H)); img=np.clip(img+gg[...,None]*np.array(glow)*255,0,255).astype(np.uint8)
    up=img[:hy].copy(); city(img,W,H,hy,alt if glow is None else .05,seed=seed,mount=False); n=H-hy; src=cv2.flip(img[max(0,hy-n):hy],0); src=cv2.resize(src,(W,n)); yy,xx=np.mgrid[0:n,0:W].astype(np.float32); amp=2+yy/n*16*W/1080; mx=xx+amp*np.sin(yy/ (5+yy*.05)+t*4)+amp*.5*np.sin(xx/60+t*2+yy*.2); src=cv2.remap(src,mx.astype(np.float32),yy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); fd=np.linspace(.72,.30,n)[:,None,None]; img[hy:]=np.clip(src*fd+np.array(seacol)*.25,0,255).astype(np.uint8)
    return img
def ringdisc(f,p,ax,R,k=1.):
    p=f.R@(np.asarray(p,float)-f.cam); ax=f.R@np.asarray(ax,float); H,W=f.H,f.W; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.stack([(xx+.5-W/2)/f.f,-(yy+.5-H/2)/f.f,np.ones_like(xx)],-1); ax=ax.astype(np.float32); den=d@ax; t=(p@ax)/den; q=d*t[...,None]-p.astype(np.float32); r=np.linalg.norm(q,axis=-1)/R; u=(r-1.24)/1.04; ok=(u>0)&(u<1)&(t>0); ln=np.linalg.norm(d,axis=-1)*t
    b=.62+.22*np.sin(u*61)+.12*np.sin(u*173+1)+.08*np.sin(u*401); b=b*np.where(u<.25,.35+u*1.6,1)*np.where(abs(u-.775)<.022,.05,1)*np.clip(u*14,0,1)*np.clip((1-u)*25,0,1); a=np.where(ok&(ln<f.zb),b,0)[...,None].astype(np.float32)*.88*k; c=np.array([.86,.76,.60],np.float32); f.fb[:]=f.fb*(1-a*.85)+c*a*.95

@functools.lru_cache(4)
def _floodc(s): return flood(s)
