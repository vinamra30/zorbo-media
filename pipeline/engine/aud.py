import numpy as np,soundfile as sf
from scipy.signal import fftconvolve,butter,sosfilt
SR=44100; rg=np.random.default_rng(1)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-np.maximum(t-a,0)/d)
def filt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x)
def boom(k=1.,d=1.3): n=int(SR*3); t=np.arange(n)/SR; f=34+70*np.exp(-t*7); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/d*1.6); s+=filt(rg.normal(size=n),420,'low')*np.exp(-t*5)*1.3; return np.tanh(s*1.7)*k*.8
def whoosh(d=.7,k=1.): n=int(SR*d); t=np.linspace(0,1,n); x=rg.normal(size=n); a=filt(x,[300,1400],'band'); b=filt(x,[1200,5500],'band'); e=np.sin(np.pi*t**1.6)**2; return (a*(1-t)+b*t)*e*.55*k
def riser(d=3.,k=1.): n=int(SR*d); t=np.linspace(0,1,n); x=filt(rg.normal(size=n),[500,7000],'band')*t**2.6*.35; f=90*2**(t*2.6); s=np.sin(2*np.pi*np.cumsum(f)/SR)*t**2*.25+np.sin(2*np.pi*np.cumsum(f*1.503)/SR)*t**2.4*.12; return (x+s)*k
def tick(k=1.): n=int(SR*.05); t=np.arange(n)/SR; return (np.sin(2*np.pi*2100*t)+.5*rg.normal(size=n))*np.exp(-t*140)*.35*k
def rumble(d,k=1.): n=int(SR*d); x=filt(rg.normal(size=n),95,'low',3)*3.2; m=np.interp(np.arange(n),np.arange(0,n+4000,4000),.4+.8*rg.random(n//4000+2)); e=np.minimum(np.minimum(np.arange(n)/SR/.5,1),(n-np.arange(n))/SR/.7); return x*m*np.clip(e,0,1)*k
def add(b,x,t,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),len(b)-i); 
    if n>0: b[i:i+n,0]+=x[:n]*(1-max(pan,0)); b[i:i+n,1]+=x[:n]*(1+min(pan,0))
def kick(k): n=int(SR*.42); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(43+95*np.exp(-t*32))/SR)*np.exp(-t*9)*k
def bed(dur,inten,bpm,root=36.71*1,seed=2,pulse=True):
    """inten(t),bpm(t) functions. dark drone + pulse + sparse minor motif"""
    n=int(dur*SR); b=np.zeros((n,2)); t=np.arange(n)/SR; g=np.arange(0,dur+1,.25); I=np.interp(t,g,[inten(x) for x in g]); r=np.random.default_rng(seed)
    for m,a in((1,.5),(1.5,.16),(2,.26),(2.378,.10),(3,.09),(4,.06)):
        for ch,dt in((0,.997),(1,1.003)): 
            f=root*2*m*dt; w=np.sin(2*np.pi*f*t+r.random()*6)+.35*np.sin(4*np.pi*f*t)+.2*np.sin(6*np.pi*f*t); b[:,ch]+=w*a*(.6+.4*np.sin(2*np.pi*t*(.05+.03*m)+m))*.11*(.55+.6*I)
    air=filt(r.normal(size=n),[250,900],'band')*.02; b+=air[:,None]*(.5+I)[:,None]
    T=0;i=0; mot=[0,3,7,3,0,-2,3,2]; mel=np.zeros((n,2))
    while T<dur-.3:
        I0=inten(T); B=60/bpm(T)
        if pulse and I0>.12: add(b,kick(.30+.38*I0),T); 
        if pulse and I0>.35: add(b,kick(.16+.2*I0),T+B*.5*(1 if i%2 else .75))
        if I0>.5: add(b,tick(.10+.22*I0),T+B*.5,.4); add(b,tick(.07+.15*I0),T+B*.25,-.4); add(b,tick(.07+.15*I0),T+B*.75,-.2)
        if i%4==0:
            f=root*8*2**(mot[(i//4)%8]/12); m=int(SR*2.6); tt=np.arange(m)/SR; x=(np.sin(2*np.pi*f*tt+1.3*np.sin(2*np.pi*f*2*tt)*np.exp(-tt*3)))*np.exp(-tt*1.5)*np.minimum(tt/.01,1)*(.05+.045*I0); add(mel,x,T,.35*(-1)**(i//4))
        T+=B; i+=1
    ir=r.normal(size=(int(SR*2.6),2))*np.exp(-np.arange(int(SR*2.6))/SR*2.1)[:,None]; ir/=np.sqrt((ir**2).sum(0)); wet=np.stack([fftconvolve(mel[:,c],ir[:,c])[:n] for c in(0,1)],1); return b+mel*.7+wet*.8
def rev(b,k=.25,d=1.8): 
    r=np.random.default_rng(5); ir=r.normal(size=(int(SR*d),2))*np.exp(-np.arange(int(SR*d))/SR*3)[:,None]; ir/=np.sqrt((ir**2).sum(0)); return b+k*np.stack([fftconvolve(b[:,c],ir[:,c])[:len(b)] for c in(0,1)],1)
def master(path,music,fx,voice=None,vsr=24000,vgain=1.,mg=.55):
    n=len(music); out=music*mg+rev(fx)*.62
    if voice is not None:
        v=np.interp(np.arange(int(len(voice)/vsr*SR))/SR,np.arange(len(voice))/vsr,voice); v=np.pad(v,(0,max(0,n-len(v))))[:n]; v=filt(v,75,'high'); v=v/np.sqrt((v[np.abs(v)>.02]**2).mean())*.135; v=np.tanh(v*1.25)/1.12
        e=np.convolve(np.abs(v[::50]),np.ones(180)/180,'same'); d=1/(1+np.clip(e/.03,0,1.)*1.15); d=np.interp(np.arange(n),np.arange(len(d))*50,d); out=out*d[:,None]+v[:,None]*vgain*1.45
    f=np.ones(n); m=int(SR*.35); f[-m:]=np.linspace(1,0,m); out*=f[:,None]; pk=np.abs(out).max(); out=np.tanh(out/max(pk,1e-6)*1.5)/np.tanh(1.5)*.93; sf.write(path,out.astype(np.float32),SR); return out
