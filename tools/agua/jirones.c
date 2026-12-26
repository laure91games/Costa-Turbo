// jirones de agua: 16 desgarros de una lámina que se rompe en hilos y gotas. R lámina, G luz, B gotas sueltas
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define T 512
#define SS 2
#define M (T*SS)
static unsigned long long sd;static inline float rn(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd>>40)*(1.f/16777216.f);}
static inline float ha(int x,int y,int s){unsigned h=x*374761393u+y*668265263u+s*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffffff)*(1.f/16777216.f);}
static inline float vn(float x,float y,int s){int i=floorf(x),j=floorf(y);float a=x-i,b=y-j;a=a*a*a*(a*(a*6-15)+10);b=b*b*b*(b*(b*6-15)+10);float p=ha(i,j,s),q=ha(i+1,j,s),r=ha(i,j+1,s),t=ha(i+1,j+1,s);return (p+(q-p)*a)*(1-b)+(r+(t-r)*a)*b;}
static float fb(float x,float y,int s,int o){float a=0,w=.5f;for(int i=0;i<o;i++){a+=w*(vn(x,y,s+i*31)-.5f);w*=.55f;x=x*1.93f+3.1f;y=y*1.93f+1.7f;}return a;}
static inline float mix_(float a,float b,float t){return a+(b-a)*t;}
static float d[M*M],g[M*M],sh[M*M],tm[M*M];
static void blur(float*a,float*b,int r){for(int k=0;k<2;k++){for(int y=0;y<M;y++){float s=0;for(int x=-r;x<=r;x++)s+=a[y*M+(x<0?0:x>=M?M-1:x)];for(int x=0;x<M;x++){b[y*M+x]=s/(2*r+1);int p=x+r+1,q=x-r;s+=a[y*M+(p>=M?M-1:p)]-a[y*M+(q<0?0:q)];}}
 for(int x=0;x<M;x++){float s=0;for(int y=-r;y<=r;y++)s+=b[(y<0?0:y>=M?M-1:y)*M+x];for(int y=0;y<M;y++){a[y*M+x]=s/(2*r+1);int p=y+r+1,q=y-r;s+=b[(p>=M?M-1:p)*M+x]-b[(q<0?0:q)*M+x];}}}}
static inline void sp(float*A,float x,float y,float w){int i=x,j=y;if(i<1||j<1||i>=M-2||j>=M-2)return;float a=x-i,b=y-j;A[j*M+i]+=w*(1-a)*(1-b);A[j*M+i+1]+=w*a*(1-b);A[(j+1)*M+i]+=w*(1-a)*b;A[(j+1)*M+i+1]+=w*a*b;}

// celdas: distancia al borde entre celdas vecinas (los hilos de la lámina perforada) y azar de la celda
static void celda(float x,float y,int s,float*bor,float*az){int i=floorf(x),j=floorf(y);float fx=x-i,fy=y-j,m=9,mx=0,my=0;int bi=0,bj=0;for(int b=-1;b<2;b++)for(int a=-1;a<2;a++){float rx=a+ha(i+a,j+b,s)*.92f+.04f-fx,ry=b+ha(i+a,j+b,s+1)*.92f+.04f-fy,q=rx*rx+ry*ry;if(q<m){m=q;mx=rx;my=ry;bi=a;bj=b;}}
 float e=9;for(int b=-2;b<3;b++)for(int a=-2;a<3;a++){float rx=bi+a+ha(i+bi+a,j+bj+b,s)*.92f+.04f-fx,ry=bj+b+ha(i+bi+a,j+bj+b,s+1)*.92f+.04f-fy,dx=rx-mx,dy=ry-my,l=dx*dx+dy*dy;if(l>1e-5f){float q=(.5f*(mx+rx)*dx+.5f*(my+ry)*dy)/sqrtf(l);if(q<e)e=q;}}*bor=e;*az=ha(i+bi,j+bj,s+2);}
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float hg[M*M];
int main(){unsigned char*o=calloc(4*T*4*T*3,1);for(int k=0;k<16;k++){sd=88172645463325252ull+k*7919ull*1000003ull;for(int i=0;i<40;i++)rn();memset(d,0,sizeof d);memset(g,0,sizeof g);int s=k*1000+7;
  float roto=(k%4)/3.f,ab=.75f+.5f*ha(k,3,1); // de lámina casi entera a hilos y gotas
  for(int capa=0;capa<3;capa++){int S=s+capa*211;float es=capa==0?1.f:capa==1?1.45f:2.3f,pe=capa==0?1.f:capa==1?.8f:.55f;
  #pragma omp parallel for
  for(int j=0;j<M;j++)for(int i=0;i<M;i++){float X=(i+.5f)/M*2-1,Y=1-(j+.5f)/M; // Y: 0 abajo (sale del casco) .. 1 punta
   float q=X/(.50f+.46f*powf(Y,.8f)*ab);q+=.16f*fb(X*1.7f+capa*5,Y*1.3f,S+700,3)*2;
   float dedo=.50f+.60f*vn(q*3.4f+capa*7,k*3.3f,S+20)*.62f+.60f*vn(q*9.f+capa*3,k*1.7f+9,S+24)*.30f+.05f*capa,lar=dedo*(1-.55f*powf(fabsf(q),2.2f));
   if(fabsf(q)>1.12f||Y>lar*1.12f)continue;float a=Y/lar,bo=ss(1.12f,.72f,fabsf(q));
   float wx=fb(q*2.6f,Y*2.1f,S+100,4)*.55f+fb(q*9.f,Y*6.f,S+130,3)*.10f,wy=fb(q*2.6f+31,Y*2.1f,S+160,4)*.55f+fb(q*9.f+11,Y*6.f,S+190,3)*.12f;
   float e1,z1,e2,z2;celda((q+wx)*8.6f*es,(Y+wy)*4.6f*es+2.f*powf(Y,2)*es,S+300,&e1,&z1);celda((q+wx*1.2f)*23.f*es+5,(Y+wy*1.2f)*13.f*es,S+400,&e2,&z2);
   float ag=ss(.0f,.86f,a*(.85f+.60f*z1)+.10f+roto*.34f+.55f*fb(q*4.f,Y*3.f,S+500,3)); // cuánto ha crecido el agujero
   float an=mix_(.40f,.045f,powf(ag,.55f)),hilo=ss(an,an*.30f,e1),pel=1-ss(.18f,.62f,ag); // borde grueso del agujero y película que queda
   float an2=mix_(.36f,.05f,powf(ag,.6f)),h2=ss(an2,an2*.3f,e2)*(1-ss(.55f,.95f,ag))*.75f;
   float cor=ss(.30f,.62f,vn(q*34.f*es,Y*13.f*es,S+600)*.55f+vn(q*15.f,Y*6.f,S+620)*.45f+.55f*(1-ss(.45f,1.f,a))); // la punta de los hilos se corta en gotas
   float v=fmaxf(hilo*cor,fmaxf(h2*cor,pel*(.16f+.62f*ss(.30f,.75f,vn(q*26,Y*6,S+640)*.6f+vn(q*61,Y*15,S+660)*.4f))));v*=bo*ss(1.10f,.80f,a)*ss(-.02f,.30f,Y+.10f*(vn(q*8,k,S+680)-.5f));v*=.62f+.55f*(1-a*.55f);
   d[j*M+i]=1-(1-d[j*M+i])*(1-fminf(1,v*pe));}}
  int nd=30000;for(int q=0;q<nd;q++){float X=rn()*1.9f-.95f,Y=powf(rn(),.60f);float w=.50f+.46f*powf(Y,.8f)*ab,L=.72f*(1-.5f*powf(fabsf(X/w),2.2f));if(fabsf(X)>w||rn()>ss(1.62f,.50f,Y/L)*ss(.02f,.30f,Y))continue;float cl=vn(X*7,Y*5,s+900)*.6f+vn(X*17,Y*12,s+920)*.4f;if(rn()>ss(.36f,.70f,cl))continue;float r=(.34f+2.5f*powf(rn(),13))*SS;float x=(X*.5f+.5f)*M,y=(1-Y)*M,st=1.15f+rn()*1.6f,in=(X)*.55f;int R=r*st+3;
   for(int b=-R;b<=R;b++)for(int a=-R;a<=R;a++){int I=x+a,J=y+b;if(I<0||J<0||I>=M||J>=M)continue;float aa=a+in*b,z=sqrtf(aa*aa+b*b/(st*st));float c=r+.6f-z;if(c<=0)continue;if(c>1)c=1;if(g[J*M+I]<c)g[J*M+I]=c;}}
  // luz: relieve de la lámina iluminado desde arriba y sombra de lo que tiene encima
  for(int i=0;i<M*M;i++)hg[i]=d[i]+.0f;blur(hg,tm,1);memcpy(sh,d,sizeof d);blur(sh,tm,14);static float som[M*M];for(int x=0;x<M;x++){float t=0;for(int y=0;y<M;y++){som[y*M+x]=expf(-t*.0042f);t+=sh[y*M+x];}}blur(som,tm,5);
  int ox=(k%4)*T,oy=(k/4)*T;for(int y=0;y<T;y++)for(int x=0;x<T;x++){float a=0,b=0,c=0;for(int q=0;q<SS*SS;q++){int I=(y*SS+q/SS)*M+x*SS+q%SS;a+=d[I];b+=g[I];int Y=y*SS+q/SS,X=x*SS+q%SS;float gy=hg[(Y<M-2?Y+2:M-1)*M+X]-hg[(Y>1?Y-2:0)*M+X],gx=hg[Y*M+(X<M-2?X+2:M-1)]-hg[Y*M+(X>1?X-2:0)];c+=som[I]*(.62f+.75f*gy+.25f*gx);}a/=SS*SS;b/=SS*SS;c/=SS*SS;
    float bx=fminf(1,fminf(fminf(x,T-1-x),fminf(y+2,T-1-y))/10.f);a*=bx;b*=bx;unsigned char*P=o+((oy+y)*4*T+ox+x)*3;P[0]=255*fminf(1,a)+.5f;P[1]=255*fmaxf(.04f,fminf(1,.12f+c))+.5f;P[2]=255*fminf(1,b)+.5f;}
  fprintf(stderr,"%d ",k);}
 FILE*f=fopen("jir.ppm","wb");fprintf(f,"P6\n%d %d\n255\n",4*T,4*T);fwrite(o,1,4*T*4*T*3,f);fclose(f);}
