// Tela por restricciones de posición: aristas, cizalla y flexión; choca con la piel animada caminando por su malla
#include <math.h>
#include <stdlib.h>
#include <string.h>
static inline float dot(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
void sim(int n,int nf,const float*B,const float*N,float*x,int ne,const int*E,const float*L,const float*K,const int*no,const int*nb,const float*pin,const float*dmax,const float*dmin,int sub,int iters,float dt,float g,float wind,float damp,float fric){
 float*p=malloc(12L*n),*v=calloc(3L*n,4),*b=malloc(12L*n),*m=malloc(12L*n);int*r=malloc(4L*n);for(int i=0;i<n;i++)r[i]=i;
 int T=(nf-1)*sub;for(int s=1;s<=T;s++){float f=(float)s/sub;int a=(int)f;if(a>nf-2)a=nf-2;f-=a;const float*B0=B+3L*n*a,*B1=B0+3L*n,*N0=N+3L*n*a,*N1=N0+3L*n;
  for(int i=0;i<3*n;i++){b[i]=B0[i]+(B1[i]-B0[i])*f;m[i]=N0[i]+(N1[i]-N0[i])*f;}
  for(int i=0;i<n;i++){float*V=v+3*i,*q=m+3*i;V[1]-=g*dt;float w=q[2]>0?-wind*q[2]:-wind*.15f;for(int k=0;k<3;k++){V[k]*=damp;}V[2]+=w*dt;for(int k=0;k<3;k++)p[3*i+k]=x[3*i+k]+V[k]*dt;}
  for(int it=0;it<iters;it++){
   for(int e=0;e<ne;e++){int i=E[2*e],j=E[2*e+1];float wi=1-pin[i],wj=1-pin[j],w=wi+wj;if(w<=0)continue;float d[3]={p[3*j]-p[3*i],p[3*j+1]-p[3*i+1],p[3*j+2]-p[3*i+2]};float l=sqrtf(dot(d,d))+1e-9f,c=l-L[e];float k=K[e];if(c<0)k*=K[e]<.2f?1.f:.55f;c*=k/(l*w);for(int q=0;q<3;q++){p[3*i+q]+=d[q]*c*wi;p[3*j+q]-=d[q]*c*wj;}}
   for(int i=0;i<n;i++){float*P=p+3*i;int R=r[i];if(it%4==0){for(int h=0;h<3;h++){float*q=b+3*R;float best=(P[0]-q[0])*(P[0]-q[0])+(P[1]-q[1])*(P[1]-q[1])+(P[2]-q[2])*(P[2]-q[2]);int br=R;for(int k=no[R];k<no[R+1];k++){int j=nb[k];q=b+3*j;float D=(P[0]-q[0])*(P[0]-q[0])+(P[1]-q[1])*(P[1]-q[1])+(P[2]-q[2])*(P[2]-q[2]);if(D<best){best=D;br=j;}}if(br==R)break;R=br;}r[i]=R;}
    float*q=b+3*R,*u=m+3*R;float d=(P[0]-q[0])*u[0]+(P[1]-q[1])*u[1]+(P[2]-q[2])*u[2];if(d<dmin[i])for(int k=0;k<3;k++)P[k]+=u[k]*(dmin[i]-d);else if(d>dmax[i])for(int k=0;k<3;k++)P[k]+=u[k]*(dmax[i]-d)*.5f;
    if(pin[i]>0){float t=pin[i];for(int k=0;k<3;k++)P[k]+=(b[3*i+k]+m[3*i+k]*dmin[i]*1.6f-P[k])*t;}}}
  for(int i=0;i<n;i++){int R=r[i];float*P=p+3*i,*q=b+3*R,*u=m+3*R;float d=(P[0]-q[0])*u[0]+(P[1]-q[1])*u[1]+(P[2]-q[2])*u[2];float bv[3];for(int k=0;k<3;k++){float o=B0[3*R+k]+(B1[3*R+k]-B0[3*R+k])*(f>1.f/sub?f-1.f/sub:0);bv[k]=(q[k]-o)/dt;}
   for(int k=0;k<3;k++)v[3*i+k]=(P[k]-x[3*i+k])/dt;if(d<dmin[i]*1.6f)for(int k=0;k<3;k++)v[3*i+k]+=(bv[k]-v[3*i+k])*fric;memcpy(x+3*i,P,12);}}
 free(p);free(v);free(b);free(m);free(r);}
