from lib import *; import time
W,H=960,540; out=[]
def go(fn): t=time.time(); f=Fr(W,H); fn(f); o=f.out(); out.append(o); print(round(time.time()-t,2))
go(lambda f:f.camset((0,.7,3.4),(0,0,0)).stars().globe(axis=(.35,1,0),spin=.3))
go(lambda f:f.camset((0,.7,3.4),(0,0,0)).stars().globe(axis=(.35,1,0),spin=.3,sea=.5,clouds=.7,sun=(.6,.3,1)))
go(lambda f:f.camset((0,.7,3.4),(0,0,0)).stars().globe(axis=(.35,1,0),a=1.2,c=.75,spin=.3,sea=.7,crack=.8,heat=.15,clouds=.5,blur=.01))
go(lambda f:f.camset((0,.2,3.),(0,0,0)).stars().globe(tex='moon',mode=2,atmk=0,crack=.7,sun=(1,.3,.6)))
for k in ('jup','sat','ven','mars','nep','sun','red'): go(lambda f:f.camset((0,.2,3.),(0,0,0)).stars().globe(tex=k,mode=3 if k in('sun','red') else 2,atmk=.25,atm=(1,.7,.4),sun=(1,.3,.6),clouds=0))
while len(out)%4: out.append(out[-1]*0)
cv2.imwrite('t1.png',cv2.resize(np.vstack([np.hstack(out[i:i+4]) for i in range(0,len(out),4)]),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)[:,:,::-1])
