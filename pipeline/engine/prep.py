import cv2,numpy as np
T='tex/'; W,H=2048,1024
day=cv2.resize(cv2.imread(T+'earth-blue-marble.jpg'),(W,H),interpolation=cv2.INTER_AREA)[:,:,::-1]
nig=cv2.resize(cv2.imread(T+'earth-night.jpg'),(W,H),interpolation=cv2.INTER_AREA)[:,:,::-1]
c=cv2.imread(T+'earth_clouds_2048.png',cv2.IMREAD_UNCHANGED); print('clouds',c.shape,[c[:,:,i].mean() for i in range(c.shape[2])])
cl=c[:,:,3] if c.shape[2]==4 and c[:,:,3].std()>5 else c[:,:,0]
topo=cv2.resize(cv2.imread(T+'earth-topology.png',0),(W,H),interpolation=cv2.INTER_AREA)
wat=cv2.resize(cv2.imread(T+'earth-water.png',0),(W,H),interpolation=cv2.INTER_AREA)
print('water mean',wat.mean(),'at pacific',wat[512,100],'sahara',wat[380,1140],'topo tibet',topo[330,1520],'amazon',topo[530,680])
w=(wat>127).astype(np.uint8)
if w[380,1140]: w=1-w
w3=np.concatenate([w,w,w],1); d=cv2.distanceTransform(w3,cv2.DIST_L2,5)[:,W:2*W]; dep=np.clip(np.where(w>0,25+d*3.2,0),0,255).astype(np.uint8)
np.savez('earth.npz',day=day,nig=nig,cl=cv2.resize(cl,(W,H)),topo=topo,dep=dep,water=w)
# 3D noise utils on sphere
yy,xx=np.mgrid[0:H,0:W]; lat=np.pi/2-(yy+.5)/H*np.pi; lon=(xx+.5)/W*2*np.pi
P=np.stack([np.cos(lat)*np.sin(lon),np.sin(lat),np.cos(lat)*np.cos(lon)],-1).astype(np.float32)
rng=np.random.default_rng(4)
def vnoise(P,seed):
    r=np.random.default_rng(seed).random((64,64,64),dtype=np.float32); i=np.floor(P).astype(int); f=P-i; f=f*f*(3-2*f); i&=63; j=(i+1)&63
    g=lambda a,b,c:r[a,b,c]
    x0,y0,z0=i[...,0],i[...,1],i[...,2];x1,y1,z1=j[...,0],j[...,1],j[...,2];fx,fy,fz=f[...,0],f[...,1],f[...,2]
    return ((g(x0,y0,z0)*(1-fx)+g(x1,y0,z0)*fx)*(1-fy)+(g(x0,y1,z0)*(1-fx)+g(x1,y1,z0)*fx)*fy)*(1-fz)+((g(x0,y0,z1)*(1-fx)+g(x1,y0,z1)*fx)*(1-fy)+(g(x0,y1,z1)*(1-fx)+g(x1,y1,z1)*fx)*fy)*fz
def fbm(P,seed,o=5): 
    s=0;a=.5
    for k in range(o): s=s+a*vnoise(P*2**k+17*k+31,seed+k); a*=.5
    return s/(1-.5**o)
from scipy.spatial import cKDTree
def cracks(n,seed,warp=.09):
    r=np.random.default_rng(seed); q=r.normal(size=(n,3)); q/=np.linalg.norm(q,axis=1)[:,None]
    w=P+warp*np.stack([fbm(P*5,seed+50+i)-.5 for i in range(3)],-1)*2
    d,_=cKDTree(q).query(w.reshape(-1,3),k=2,workers=2); e=(d[:,1]-d[:,0]).reshape(H,W)
    return e*np.sqrt(n)
e=np.minimum(cracks(26,1)*.8,cracks(150,2)*1.9); crk=np.clip(1-e*1.35,0,1); crk*=.72+.5*fbm(P*4,9)
np.save('crack.npy',np.clip(crk*255,0,255).astype(np.uint8))
moon=cv2.resize(cv2.imread(T+'moon_1024.jpg'),(W,H),interpolation=cv2.INTER_CUBIC)[:,:,::-1]; np.save('moon.npy',np.ascontiguousarray(moon))
def ramp(v,cs):
    xs=np.array([c[0] for c in cs]); return np.stack([np.interp(v,xs,[c[1][i] for c in cs]) for i in range(3)],-1)
def bands(seed,stops,turb,fr):
    w=(fbm(P*np.array([3,9,3],dtype=np.float32)*fr,seed)-.5)*turb+(fbm(P*np.array([9,30,9],dtype=np.float32),seed+9)-.5)*turb*.45
    return np.clip(ramp(np.sin(lat)+w,stops),0,255)
J=[(-1,(120,110,110)),(-.75,(160,140,125)),(-.55,(205,180,150)),(-.42,(225,210,185)),(-.36,(170,115,80)),(-.2,(150,90,60)),(-.12,(230,215,190)),(.06,(240,230,210)),(.12,(175,110,75)),(.28,(140,80,55)),(.34,(225,205,175)),(.5,(190,155,125)),(.6,(215,190,160)),(.8,(140,125,120)),(1,(105,100,105))]
jup=bands(20,J,.11,1.); gx=((lon-3.6+np.pi)%(2*np.pi)-np.pi)*np.cos(-.38); gy=(lat+.38)*1.8; rr=np.sqrt(gx**2+gy**2)/.2; m=np.clip(1.25-rr,0,1)[...,None]; m=np.minimum(m*3,1); jup=jup*(1-m)+np.array([200,95,60])*(.85+.3*fbm(P*12,77))[...,None]*m
S=[(-1,(150,130,95)),(-.6,(205,180,130)),(-.3,(225,200,150)),(-.1,(240,220,175)),(.1,(245,228,188)),(.3,(222,196,145)),(.6,(200,175,125)),(1,(150,140,110))]
sat=bands(30,S,.05,.6); V=[(-1,(215,185,130)),(-.4,(235,210,160)),(0,(245,225,180)),(.4,(232,205,150)),(1,(210,180,125))]
ven=bands(40,V,.7,.8); U=[(-1,(150,205,215)),(0,(165,220,228)),(1,(185,232,238))]; ura=bands(50,U,.1,.4)
N=[(-1,(40,70,170)),(-.4,(55,95,205)),(0,(70,120,225)),(.4,(52,90,200)),(1,(35,60,150))]; nep=bands(60,N,.35,.8)
f=fbm(P*3,70,6); g=fbm(P*11,80,5); mars=ramp(f*.75+g*.25,[(.2,(95,50,35)),(.42,(130,70,45)),(.5,(185,100,60)),(.62,(215,130,80)),(.8,(235,165,115))]); pc=np.clip((np.abs(lat)+.12*(g-.5)*2-1.38)*14,0,1)[...,None]; mars=mars*(1-pc)+240*pc
def star(seed,c0,c1): 
    a=fbm(P*9,seed,5)*.5+(1-np.abs(fbm(P*22,seed+5,4)*2-1))*.5; a=np.clip((a-.35)*2.2,0,1)[...,None]; return np.array(c0)*(1-a)+np.array(c1)*a
out=dict(jup=jup,sat=sat,ven=ven,ura=ura,nep=nep,mars=mars,sun=star(90,(235,120,20),(255,235,150)),blue=star(95,(120,160,255),(235,245,255)),red=star(99,(190,40,10),(255,140,50)),orange=star(97,(215,90,20),(255,190,90)))
for k,v in out.items(): np.save(k+'.npy',np.clip(v,0,255).astype(np.uint8))
sheet=np.hstack([cv2.resize(out[k].astype(np.uint8),(256,128)) for k in out]+[cv2.cvtColor(cv2.resize(np.load('crack.npy'),(256,128)),cv2.COLOR_GRAY2RGB)]); cv2.imwrite('tex.png',sheet[:,:,::-1])
