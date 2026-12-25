#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
#define PI 3.14159265f
static inline float cl(float x,float a,float b){return x<a?a:(x>b?b:x);}
static inline float ss(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
/* texture: float RGB or 1ch, equirect, wrap x */
static inline void samp(const u8*t,int w,int h,int ch,float u,float v,float*o){
  u-=floorf(u); float x=u*w-0.5f,y=cl(v,0,1)*h-0.5f; if(x<0)x+=w; if(y<0)y=0; if(y>h-1.001f)y=h-1.001f;
  int x0=(int)x,y0=(int)y; float fx=x-x0,fy=y-y0; int x1=(x0+1)%w; x0%=w; int y1=y0+1;
  const u8*a=t+(y0*w+x0)*ch,*b=t+(y0*w+x1)*ch,*c=t+(y1*w+x0)*ch,*d=t+(y1*w+x1)*ch;
  for(int i=0;i<ch;i++)o[i]=((a[i]*(1-fx)+b[i]*fx)*(1-fy)+(c[i]*(1-fx)+d[i]*fx)*fy)/255.f;}
typedef struct{
 float cam[3],R[9],f;            /* camera pos, rows right/up/fwd, focal in px */
 float pos[3],M[9];              /* centre, world->unit matrix (axis = unit y) */
 float sun[3],spin,cspin,blur;   /* light dir, spin (turns), cloud spin, blur in turns */
 float seaA,crack,heat,cloudk,night,atm[3],atmk,amb,bright,rmean; int nb,mode;
}G;
void globe(float*fb,float*zb,int W,int H,const G*g,const u8*day,int dw,int dh,const u8*nig,const u8*cld,const u8*topo,const u8*depth,const u8*crk){
 float o[3]; for(int i=0;i<3;i++)o[i]=g->cam[i]-g->pos[i];
 const float*M=g->M; float ou[3]; for(int i=0;i<3;i++)ou[i]=M[i*3]*o[0]+M[i*3+1]*o[1]+M[i*3+2]*o[2];
 float C=ou[0]*ou[0]+ou[1]*ou[1]+ou[2]*ou[2]-1;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  float px=(x+.5f-W*.5f)/g->f,py=-(y+.5f-H*.5f)/g->f; float d[3];
  for(int i=0;i<3;i++)d[i]=g->R[i]*px+g->R[3+i]*py+g->R[6+i];
  float l=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]); d[0]*=l;d[1]*=l;d[2]*=l;
  float du[3]; for(int i=0;i<3;i++)du[i]=M[i*3]*d[0]+M[i*3+1]*d[1]+M[i*3+2]*d[2];
  float A=du[0]*du[0]+du[1]*du[1]+du[2]*du[2],B=ou[0]*du[0]+ou[1]*du[1]+ou[2]*du[2];
  float tc=-B/A; if(tc<0)continue; float dmin2=C+1-B*B/A; float dm=sqrtf(dmin2>0?dmin2:0);
  if(dm>1.6f)continue; float*q=fb+(y*W+x)*3; float D=B*B-A*C;
  float pxw=1.0f/(sqrtf(A)*g->f/ (tc) ); /* pixel size in unit space approx */
  pxw=tc*sqrtf(A)/g->f; float cov=cl((1-dm)/pxw+.5f,0,1);
  if(dm<1.6f&&g->atmk>0&&dm>0.98f){ /* halo */
    float p[3]; for(int i=0;i<3;i++)p[i]=ou[i]+du[i]*tc; float s=0,n[3];
    for(int i=0;i<3;i++)n[i]=(M[i]*p[0]+M[3+i]*p[1]+M[6+i]*p[2]); float nl=1/sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]+1e-9f);
    for(int i=0;i<3;i++)s+=n[i]*nl*g->sun[i]; float h=dm>1?dm-1:0; float k=g->atmk*(expf(-h*28)*.75f+expf(-h*7)*.16f)*ss(-.35f,.5f,s)*(1-cov);
    if(zb[y*W+x]>tc) for(int i=0;i<3;i++)q[i]+=g->atm[i]*k; }
  if(cov<=0)continue; float t=D>0?(-B-sqrtf(D))/A:tc; if(t<=0||t>zb[y*W+x])continue;
  float p[3]; for(int i=0;i<3;i++)p[i]=ou[i]+du[i]*t; float pl=1/sqrtf(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]); for(int i=0;i<3;i++)p[i]*=pl;
  float n[3]; for(int i=0;i<3;i++)n[i]=(M[i]*p[0]+M[3+i]*p[1]+M[6+i]*p[2]); float nl=1/sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); for(int i=0;i<3;i++)n[i]*=nl;
  float lat=asinf(cl(p[1],-1,1)),lon=atan2f(p[0],p[2])/(2*PI); float v=.5f-lat/PI;
  float ndl=n[0]*g->sun[0]+n[1]*g->sun[1]+n[2]*g->sun[2]; float ndv=-(n[0]*d[0]+n[1]*d[1]+n[2]*d[2]); if(ndv<0)ndv=0;
  int nb=g->nb<1?1:g->nb; float col[3]={0,0,0},emi[3]={0,0,0};
  float c2=cosf(lat);c2*=c2; float lev=g->seaA*(c2-.6667f);
  for(int b=0;b<nb;b++){ float u=lon-g->spin+(nb>1?g->blur*((b+.5f)/nb-.5f):0); float c[3]; samp(day,dw,dh,3,u,v,c);
    float wet=0;
    if(g->mode==1){ /* earth */
      float tp,dp; samp(topo,dw,dh,1,u,v,&tp); samp(depth,dw,dh,1,u,v,&dp);
      if(dp>.02f)wet=1;
      if(lev>0&&dp<.05f){float f=ss(-.02f,.03f,lev-tp); float sh=cl((lev-tp)*2,0,1); float w[3]={.05f-.03f*sh,.22f-.13f*sh,.36f-.16f*sh}; for(int i=0;i<3;i++)c[i]=c[i]*(1-f)+w[i]*f; wet=f;}
      if(lev<0&&dp>.02f){float f=ss(-.02f,.04f,-lev-dp); float w[3]={.42f,.33f,.22f}; float m=.75f+.5f*c[2]; for(int i=0;i<3;i++)c[i]=c[i]*(1-f)+w[i]*m*f; wet=1-f;}
      if(g->night>0&&nig){float nn[3]; samp(nig,dw,dh,3,u,v,nn); float k=ss(.08f,-.12f,ndl)*g->night*(wet>.5f&&dp<.05f?0:1); float lu=cl(nn[0]*2.4f-.42f,0,1.3f); emi[0]+=lu*2.2f*k/nb;emi[1]+=lu*1.5f*k/nb;emi[2]+=lu*.75f*k/nb;}
      if(g->cloudk>0&&cld){float cc; samp(cld,dw,dh,1,lon-g->cspin+(nb>1?g->blur*((b+.5f)/nb-.5f):0),v,&cc); cc=cl(cc*g->cloudk,0,1); for(int i=0;i<3;i++)c[i]=c[i]*(1-cc)+.92f*cc;}
      if(wet>.5f){ float hv[3]; for(int i=0;i<3;i++)hv[i]=g->sun[i]-d[i]; float hl=1/sqrtf(hv[0]*hv[0]+hv[1]*hv[1]+hv[2]*hv[2]); float nh=cl((n[0]*hv[0]+n[1]*hv[1]+n[2]*hv[2])*hl,0,1); float sp=powf(nh,60)*.35f*(ndl>0); emi[0]+=sp/nb;emi[1]+=sp*.93f/nb;emi[2]+=sp*.8f/nb; }
    }
    if(g->crack>0&&crk){float k; samp(crk,dw,dh,1,u,v,&k); float e=ss(1-g->crack*.42f,1-g->crack*.42f+.17f,k)*cl(g->crack*2,0,1); if(g->mode==1){float bl=cl(c2*1.6f-.35f,.15f,1);e*=bl;} emi[0]+=e*2.6f/nb;emi[1]+=e*e*.85f/nb;emi[2]+=e*e*e*.12f/nb; for(int i=0;i<3;i++)c[i]*=1-.6f*e;}
    for(int i=0;i<3;i++)col[i]+=c[i]/nb; }
  float li=ss(-.12f,.95f,ndl)*1.25f; if(g->mode!=1)li=cl(ndl,0,1)*1.25f; if(g->mode==3)li=1; /* 3 = self lit */
  li=(li+g->amb)*g->bright; float limb=g->mode==3?(.45f+.55f*ndv):1;
  float fr=powf(1-ndv,3)*g->atmk*ss(-.2f,.4f,ndl);
  for(int i=0;i<3;i++){ float c=col[i]*col[i]*.55f+col[i]*.45f; float r=c*li*limb+emi[i]+g->atm[i]*fr*.9f; if(i==0)r+=g->heat*.55f*(.3f+.7f*ndv); if(i==1)r+=g->heat*.14f*(.3f+.7f*ndv); q[i]=q[i]*(1-cov)+r*cov; }
  if(cov>.5f)zb[y*W+x]=t; }
}
/* lit rock particles */
void parts(float*fb,float*zb,int W,int H,const float*cam,const float*R,float f,int n,const float*P,const float*S,const float*C,const float*E,const float*sun,float ghost){
 for(int k=0;k<n;k++){ float o[3]; for(int i=0;i<3;i++)o[i]=P[k*3+i]-cam[i];
  float z=R[6]*o[0]+R[7]*o[1]+R[8]*o[2]; if(z<.02f)continue; float X=(R[0]*o[0]+R[1]*o[1]+R[2]*o[2])/z*f+W*.5f,Y=-(R[3]*o[0]+R[4]*o[1]+R[5]*o[2])/z*f+H*.5f; float r=S[k]/z*f;
  float al=1; if(r<.75f){al=r*r/.5625f;r=.75f;} if(X<-r||Y<-r||X>W+r||Y>H+r)continue;
  float sx=R[0]*sun[0]+R[1]*sun[1]+R[2]*sun[2],sy=-(R[3]*sun[0]+R[4]*sun[1]+R[5]*sun[2]),sz=-(R[6]*sun[0]+R[7]*sun[1]+R[8]*sun[2]);
  float a1=k*1.7f,a2=k*2.9f; int y0=(int)(Y-r*1.2f-1),y1=(int)(Y+r*1.2f+1),x0=(int)(X-r*1.2f-1),x1=(int)(X+r*1.2f+1); if(y0<0)y0=0;if(x0<0)x0=0;if(y1>H-1)y1=H-1;if(x1>W-1)x1=W-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){ float dx=(x+.5f-X)/r,dy=(y+.5f-Y)/r; float d=sqrtf(dx*dx+dy*dy); float th=r>3?atan2f(dy,dx):0; float rr=r>3?1+.13f*sinf(3*th+a1)+.08f*sinf(5*th+a2)+.05f*sinf(9*th+a1*2):1;
   d/=rr; float cov=cl((1-d)*r+.5f,0,1)*al; if(cov<=0||z>zb[y*W+x])continue; float nz=sqrtf(cl(1-d*d,0,1)); float li=dx/rr*sx+dy/rr*sy+nz*sz; if(r>3){li+=.22f*sinf(dx*7+a1)*sinf(dy*6+a2)+.12f*sinf(dx*15+a2)*sinf(dy*13+a1);} li=cl(li,0,1)*1.2f+.05f;
   float*q=fb+(y*W+x)*3; for(int i=0;i<3;i++){float c=C[k*3+i]*li+E[k]*(i==0?1.9f:i==1?.62f:.1f)*(.5f+.5f*d); q[i]=ghost>0?q[i]+c*cov*ghost:q[i]*(1-cov)+c*cov;} if(cov>.6f&&ghost<=0)zb[y*W+x]=z; } } }
void tone(const float*fb,u8*out,int n,float ex){ static u8 L[4097]; static float le=-1; if(le!=ex){for(int i=0;i<=4096;i++){float x=i/1024.f*ex; float v=x/(1+x*.35f)*1.12f; v=powf(cl(v,0,1),.80f); L[i]=(u8)(cl(v,0,1)*255+.5f);} le=ex;} for(int i=0;i<n*3;i++){int k=(int)(fb[i]*1024);out[i]=L[k<0?0:k>4096?4096:k];} }
