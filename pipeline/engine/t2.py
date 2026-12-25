from scenes import *; import time
W,H=1920,1080; out=[]
def add(n,fn):
    t=time.time(); o=fn(); o=o.out() if isinstance(o,Fr) else o; print(n,round(time.time()-t,2)); out.append(cv2.resize(o,(480,270) if o.shape[1]>o.shape[0] else (270,480),interpolation=cv2.INTER_AREA))
def gnd(alt,k=1,**q):
    hor=780; im=sky(W,H,alt,hor,0,.62); city(im,W,H,hor,alt); plain(im,W,H,hor,alt); fig(im,700,930,330,face='-'); scale(im,700,930,230,148,1); return im
add('night',lambda:gnd(-.3)); add('dusk',lambda:gnd(.05)); add('day',lambda:gnd(.6))
def wv(): im=sky(W,H,.3,780,0,.62,haze=.4); city(im,W,H,780,.3); return rain(water(im,W,H,560,1,.3),W,H,1)
add('flood',wv); add('hurr',lambda:hurricane(W,H,2,3)); add('map',lambda:mapview(W,H,.3,-60,5,1.6,[('AMAZON',-62,-4,CY,1),('QUITO',-78.5,-.2,OR,1)],1))
add('map2',lambda:mapview(W,H,1.6,0,5,1.05,(),1))
add('brk',lambda:earth(W,H,3,9.6,sea=1.6,crack=.8,heat=.12,dist=5,extra=lambda f,ax,a,c:shed(f,ax,a,5,.9)))
add('ring',lambda:earth(W,H,3,2,sea=.5,crack=.35,dist=5.4,el=.35,extra=lambda f,ax,a,c:ring(f,ax,2)))
add('sat',lambda:earth(W,H,3,1,dist=7,el=.6,extra=lambda f,ax,a,c:satring(f,ax,0,1,0)))
add('d1',lambda:earth(W,H,3,1,dist=2.6,el=.1,off=-.5)); add('d52',lambda:earth(W,H,3,6,sea=1.6,crack=.45,dist=3.2))
v=np.vstack([np.hstack(out[i:i+4]) for i in range(0,12,4)]); cv2.imwrite('t2.png',v[:,:,::-1]); out.clear()
W,H=1080,1920; VF=50
add('moon',lambda:skyplanet(W,H,0,'moon',.518,VF)); add('nep',lambda:skyplanet(W,H,0,'nep',7.4,VF)); add('jup',lambda:skyplanet(W,H,0,'jup',21.3,VF,squash=.935,cy=.33)); add('sat',lambda:skyplanet(W,H,0,'sat',17.9,VF,squash=.9,rings=1,cy=.33,tiltv=(.35,1,-.35)))
add('rig',lambda:skyplanet(W,H,0,'blue',42,VF,mode=3,alt=.3,glow=(.35,.5,1.),cy=.3)); add('arc',lambda:skyplanet(W,H,0,'orange',13.5,VF,mode=3,alt=.2,glow=(1,.5,.15),cy=.3))
cv2.imwrite('t3.png',np.hstack(out)[:,:,::-1])
