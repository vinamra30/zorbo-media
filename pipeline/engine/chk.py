import sys; import long as Lg; from lib import *
ts=[float(x) for x in sys.argv[1:]]; o=[cv2.resize(Lg.frame(int(t*30)),(640,360),interpolation=cv2.INTER_AREA) for t in ts]
while len(o)%4:o.append(o[0]*0)
cv2.imwrite('chk.png',np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)])[:,:,::-1])
