from scenes import *
W,H=1920,1080; a=earth(W,H,3,9.6,sea=1.6,crack=.7,heat=.1,dist=4.6,extra=lambda f,ax,a,c:shed(f,ax,a,5,.9)).out()
b=earth(W,H,3,2,sea=.5,crack=.2,dist=5.4,el=.3,extra=lambda f,ax,a,c:(ringdisc(f,(0,0,0),ax,1.08,.8),ring(f,ax,2,1.4,2.25,.5))).out()
c=skyplanet(1080,1920,0,'blue',42,50,mode=3,alt=.3,glow=(.35,.5,1.),cy=.3); d=skyplanet(1080,1920,0,'orange',13.5,50,mode=3,alt=.2,glow=(1,.5,.15),cy=.3)
r=lambda x:cv2.resize(x,None,fx=540/x.shape[0],fy=540/x.shape[0],interpolation=cv2.INTER_AREA)
cv2.imwrite('t4.png',np.hstack([r(x) for x in(a,b,c,d)])[:,:,::-1])
