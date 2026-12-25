import ctypes as C,numpy as np,cv2,math,os,subprocess,functools
from PIL import Image,ImageDraw,ImageFont
HERE='/home/claude/eng/'; L=C.CDLL(HERE+'eng.so'); cv2.setNumThreads(1)
F3=C.c_float*3;F9=C.c_float*9
class G(C.Structure): _fields_=[('cam',F3),('R',F9),('f',C.c_float),('pos',F3),('M',F9),('sun',F3),('spin',C.c_float),('cspin',C.c_float),('blur',C.c_float),('seaA',C.c_float),('crack',C.c_float),('heat',C.c_float),('cloudk',C.c_float),('night',C.c_float),('atm',F3),('atmk',C.c_float),('amb',C.c_float),('bright',C.c_float),('rmean',C.c_float),('nb',C.c_int),('mode',C.c_int)]
ptr=lambda a:a.ctypes.data_as(C.c_void_p) if a is not None else None
E=np.load(HERE+'earth.npz'); E={k:np.ascontiguousarray(E[k]) for k in E.files}; CRK=np.ascontiguousarray(np.load(HERE+'crack.npy'))
T={k:np.ascontiguousarray(np.load(HERE+k+'.npy')) for k in 'moon jup sat ven ura nep mars sun blue red orange'.split()}
FB='/usr/share/fonts/truetype/google-fonts/'
def norm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def ease(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def look(cam,tgt,up=(0,1,0),roll=0):
    f=norm(np.asarray(tgt,float)-cam); r=norm(np.cross(f,up)); u=np.cross(r,f)
    if roll: c,s=math.cos(roll),math.sin(roll); r,u=c*r+s*u,-s*r+c*u
    return np.stack([r,u,f])
def Mell(axis=(0,1,0),a=1,c=1):
    """oblate about axis: equatorial a, polar c; unit y = axis"""
    y=norm(axis); x=norm(np.cross(y,(0.03,0.02,1))); z=np.cross(x,y); return np.stack([x/a,y/c,z/a])
class Fr:
    def __init__(s,W,H,seed=1,stars=1.0):
        s.W,s.H=W,H; s.fb=np.zeros((H,W,3),np.float32); s.zb=np.full((H,W),1e9,np.float32); s.R=np.eye(3); s.cam=np.zeros(3); s.f=W
    def camset(s,cam,tgt,fov=40,up=(0,1,0),roll=0):
        s.cam=np.asarray(cam,float); s.R=look(s.cam,tgt,up,roll); s.f=(s.H/2 if s.H<s.W else s.W/2)/math.tan(math.radians(fov/2)); return s
    def stars(s,k=1.0,streak=0,seed=3):
        d=_stars(seed); v=d[0]@s.R.T; m=v[:,2]>.05; v=v[m]; x=(v[:,0]/v[:,2]*s.f+s.W/2); y=(-v[:,1]/v[:,2]*s.f+s.H/2); b=d[1][m]*k; c=d[2][m]
        ok=(x>1)&(x<s.W-3)&(y>1)&(y<s.H-3); x,y,b,c=x[ok],y[ok],b[ok],c[ok]; xi,yi=x.astype(int),y.astype(int); fx,fy=x-xi,y-yi
        for dx,dy,w in((0,0,(1-fx)*(1-fy)),(1,0,fx*(1-fy)),(0,1,(1-fx)*fy),(1,1,fx*fy)): np.add.at(s.fb,(yi+dy,xi+dx),(c*(b*w)[:,None]).astype(np.float32))
        return s
    def globe(s,pos=(0,0,0),a=1,c=1,axis=(0,1,0),M=None,sun=(1,.2,.4),spin=0,cspin=None,blur=0,sea=0,crack=0,heat=0,clouds=1.15,night=1,atm=(.25,.55,1.),atmk=1,amb=.012,bright=1,tex=None,mode=1):
        g=G(); g.cam=F3(*s.cam); g.R=F9(*s.R.ravel()); g.f=s.f; g.pos=F3(*map(float,pos)); g.M=F9(*(M if M is not None else Mell(axis,a,c)).ravel()); g.sun=F3(*norm(sun)); g.spin=spin%1; g.cspin=(spin if cspin is None else cspin)%1; g.blur=blur; g.nb=1 if blur<.0006 else (4 if blur<.006 else 9 if blur<.02 else 18)
        g.seaA,g.crack,g.heat,g.cloudk,g.night,g.atmk,g.amb,g.bright,g.mode=sea,crack,heat,clouds,night,atmk,amb,bright,mode; g.atm=F3(*atm)
        t=E['day'] if tex is None else T[tex]
        L.globe(ptr(s.fb),ptr(s.zb),s.W,s.H,C.byref(g),ptr(t),t.shape[1],t.shape[0],ptr(E['nig']),ptr(E['cl']),ptr(E['topo']),ptr(E['dep']),ptr(CRK)); return s
    def parts(s,P,S,Cc,Em,sun=(1,.2,.4),ghost=0):
        P,S,Cc,Em=[np.ascontiguousarray(x,dtype=np.float32) for x in(P,S,Cc,Em)]; f=lambda a:ptr(np.ascontiguousarray(a,dtype=np.float32))
        a,b,c=[np.ascontiguousarray(x,dtype=np.float32) for x in(s.cam,s.R,norm(sun))]
        L.parts(ptr(s.fb),ptr(s.zb),s.W,s.H,ptr(a),ptr(b),C.c_float(s.f),len(P),ptr(P),ptr(S),ptr(Cc),ptr(Em),ptr(c),C.c_float(ghost)); return s
    def proj(s,p):
        v=s.R@(np.asarray(p,float)-s.cam); return (v[0]/v[2]*s.f+s.W/2,-v[1]/v[2]*s.f+s.H/2,v[2])
    def path(s,pts,col,w=2,dash=0,k=1.,off=0):
        """glowing 3D polyline with depth test"""
        lay=np.zeros((s.H,s.W),np.uint8); pts=np.asarray(pts,float); v=(pts-s.cam)@s.R.T
        for i in range(len(pts)-1):
            if dash and int(i+off)%(2*dash)>=dash: continue
            if v[i,2]<.02 or v[i+1,2]<.02: continue
            q=[(int((v[j,0]/v[j,2]*s.f+s.W/2)*16),int((-v[j,1]/v[j,2]*s.f+s.H/2)*16)) for j in(i,i+1)]
            if max(abs(c) for a in q for c in a)>4e5: continue
            mx,my=(q[0][0]+q[1][0])//32,(q[0][1]+q[1][1])//32
            if 0<=mx<s.W and 0<=my<s.H and s.zb[my,mx]<v[i,2]*.999: continue
            cv2.line(lay,q[0],q[1],255,w,cv2.LINE_AA,4)
        s.fb+=lay[...,None].astype(np.float32)/255*np.array(col,np.float32)*k; return s
    def flare(s,p,col=(1,.8,.5),r=.1,k=1.):
        x,y,z=s.proj(p); 
        if z<0: return s
        R=r*s.H; yy,xx=np.ogrid[0:s.H:4,0:s.W:4]; d=np.sqrt((xx-x)**2+(yy-y)**2)/R; g=(np.exp(-d*2.2)*.8+np.exp(-d*.7)*.15).astype(np.float32)*k; g=cv2.resize(g,(s.W,s.H),interpolation=cv2.INTER_LINEAR); s.fb+=g[...,None]*np.array(col,np.float32); return s
    def out(s,ex=1.15,bloom=.55,vig=.35):
        sm=cv2.resize(s.fb,(s.W//4,s.H//4),interpolation=cv2.INTER_AREA); b=np.maximum(sm-.75,0); b=np.minimum(b,3); b1=cv2.GaussianBlur(b,(0,0),s.H/160 if s.H<s.W else s.W/160); b2=cv2.GaussianBlur(cv2.resize(b,(s.W//16,s.H//16),interpolation=cv2.INTER_AREA),(0,0),6)
        s.fb+=cv2.resize(b1,(s.W,s.H))*bloom+cv2.resize(b2,(s.W,s.H))*bloom*.7
        o=np.empty((s.H,s.W,3),np.uint8); L.tone(ptr(s.fb),ptr(o),s.W*s.H,C.c_float(ex)); return o
@functools.lru_cache(8)
def _stars(seed):
    r=np.random.default_rng(seed); d=r.normal(size=(9000,3)); d/=np.linalg.norm(d,axis=1)[:,None]; b=np.clip(r.pareto(1.5,9000)*.30+.14,0,4); t=r.random(9000)[:,None]; return d,b,np.array([.75,.85,1.])*(1-t)+np.array([1.,.85,.65])*t
# ---------- text ----------
@functools.lru_cache(64)
def font(n,s): return ImageFont.truetype(FB+n+'.ttf',s)
@functools.lru_cache(3000)
def tsprite(txt,size,col,fn='Poppins-Bold',st=6,box=None):
    f=font(fn,size); b=f.getbbox(txt,stroke_width=st); p=14; w,h=b[2]-b[0]+2*p,int(size*1.35)+2*p
    im=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(im)
    if box: d.rounded_rectangle((0,0,w-1,h-1),radius=int(size*.28),fill=box)
    d.text((p-b[0],p-int(size*.12)),txt,font=f,fill=col+(255,),stroke_width=st,stroke_fill=(0,0,0,255)); a=np.array(im); a=a.astype(np.float32); a[...,:3]*=a[...,3:]/255; return a
def put(img,sp,x,y,al=1.,sc=1.,anchor='c'):
    if al<=0: return
    if sc!=1: sp=cv2.resize(sp,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR if sc>1 else cv2.INTER_AREA)
    h,w=sp.shape[:2]; X=int(x-(w/2 if anchor=='c' else 0 if anchor=='l' else w)); Y=int(y-h/2); x0,y0=max(X,0),max(Y,0); x1,y1=min(X+w,img.shape[1]),min(Y+h,img.shape[0])
    if x1<=x0 or y1<=y0: return
    s=sp[y0-Y:y1-Y,x0-X:x1-X]; r=img[y0:y1,x0:x1].astype(np.float32); a=s[...,3:]/255*al; img[y0:y1,x0:x1]=np.clip(r*(1-a)+s[...,:3]*al,0,255).astype(np.uint8)
def text(img,txt,x,y,size,col=(255,255,255),al=1,sc=1,anchor='c',fn='Poppins-Bold',st=6,box=None): put(img,tsprite(txt,size,col,fn,st,box),x,y,al,sc,anchor)
WH=(255,255,255);OR=(255,140,40);CY=(80,215,255);RD=(255,70,50);YE=(255,214,70)
import re
NUM=re.compile(r'\d')
def capline(img,words,x,y,size,al=1,sc=1,hot=()):
    f=font('Poppins-Bold',size); sp=f.getlength(' ')*1.05; ws=[f.getlength(w) for w in words]; tot=sum(ws)+sp*(len(words)-1); cx=x-tot*sc/2
    for i,(w,l) in enumerate(zip(words,ws)): put(img,tsprite(w,size,OR if (NUM.search(w) or i in hot) else WH,'Poppins-Bold',max(5,size//11)),cx+l*sc/2,y,al,sc); cx+=(l+sp)*sc
class Enc:
    def __init__(s,path,W,H,fps=30,crf=19): s.p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf',str(crf),'-pix_fmt','yuv420p',path],stdin=subprocess.PIPE)
    def w(s,f): s.p.stdin.write(f.tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
