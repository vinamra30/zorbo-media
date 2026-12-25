from scenes import *
W,H=1920,1080
def mk(words,seedsp,fn,arrow=True):
    f=earth(W,H,0,9.6,sea=1.2,crack=.62,heat=.07,dist=3.35,el=.13,tilt=.32,off=.42,oy=-.10,shp=(1.17,.72),sp0=seedsp,base=0,clouds=.7,sun=(.55,.35,1.),starsk=.8,extra=lambda f,ax,a,c:shed(f,ax,a,6.2,water=.3,hot=1.2)); im=f.out(ex=1.3,bloom=.6)
    y=190
    for w in words: text(im,w,70,y,250,WH if w!=words[-1] else (255,214,40),anchor='l',fn='Poppins-Bold',st=20); y+=250
    if arrow:
        p=np.array([(360,760),(470,905),(700,880)]); t=np.linspace(0,1,40)[:,None]; q=(1-t)**2*np.array([330,640])+2*t*(1-t)*np.array([330,960])+t*t*np.array([760,850]); 
        for c,w in(((0,0,0),62),((235,30,30),38)):
            cv2.polylines(im,[np.round(q*16).astype(np.int32)],False,c,w,cv2.LINE_AA,4); d=q[-1]-q[-3]; d/=np.linalg.norm(d); n=np.array([-d[1],d[0]]); s=1.22 if w==62 else 1; tip=q[-1]+d*95*s; tri=np.array([tip,q[-1]-d*12*(s-1)*4+n*78*s,q[-1]-d*12*(s-1)*4-n*78*s]); cv2.fillPoly(im,[np.round(tri*16).astype(np.int32)],c,cv2.LINE_AA,4)
    im=cv2.resize(im,(1280,720),interpolation=cv2.INTER_AREA); cv2.imwrite(fn,im[:,:,::-1],[cv2.IMWRITE_JPEG_QUALITY,93]); return im
b=mk(['DAY','89'],.80,'thumb_long.jpg')

