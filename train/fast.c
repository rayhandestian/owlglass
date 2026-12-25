// The primitives of svgnet.py and their gradients. Images are planar float [B][3][H][W].
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC fast.c -o fast.so -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define P restrict
#define LEAK .05f
typedef long L;
static inline float q8(float v){v=v<0?0:v>1?1:v;return floorf(v*255.f+.5f)*(1.f/255.f);}
void cm_f(const float*P x,float*P y,const float*M,const float*b,L B,L H,L W){L n=H*W;
#pragma omp parallel for collapse(2) schedule(static)
 for(L k=0;k<B;k++)for(L h=0;h<H;h++){const float*P a=x+k*3*n+h*W,*P c=a+n,*P d=a+2*n;float*P o=y+k*3*n+h*W;
  for(int r=0;r<3;r++){float m0=M[r*3],m1=M[r*3+1],m2=M[r*3+2],bb=b[r];float*P p=o+r*n;for(L i=0;i<W;i++)p[i]=q8(m0*a[i]+m1*c[i]+m2*d[i]+bb);}}}
void cm_b(const float*P x,const float*P g,float*P gx,const float*M,const float*b,float*gM,float*gb,L B,L H,L W){L n=H*W;double S[12]={0};
#pragma omp parallel for collapse(2) schedule(static) reduction(+:S[:12])
 for(L k=0;k<B;k++)for(L h=0;h<H;h++){const float*P a=x+k*3*n+h*W,*P c=a+n,*P d=a+2*n;const float*P go=g+k*3*n+h*W;float*P u=gx+k*3*n+h*W,*P v=u+n,*P w=u+2*n;
  memset(u,0,W*4);memset(v,0,W*4);memset(w,0,W*4);
  for(int r=0;r<3;r++){float m0=M[r*3],m1=M[r*3+1],m2=M[r*3+2],bb=b[r],s0=0,s1=0,s2=0,s3=0;const float*P p=go+r*n;
   for(L i=0;i<W;i++){float t=m0*a[i]+m1*c[i]+m2*d[i]+bb,e=p[i]*((t>=0&&t<=1)?1.f:LEAK);u[i]+=m0*e;v[i]+=m1*e;w[i]+=m2*e;s0+=e*a[i];s1+=e*c[i];s2+=e*d[i];s3+=e;}
   S[r*3]+=s0;S[r*3+1]+=s1;S[r*3+2]+=s2;S[9+r]+=s3;}}
 for(int i=0;i<9;i++)gM[i]=S[i];for(int i=0;i<3;i++)gb[i]=S[9+i];}
void add_f(const float*P a,const float*P b,float*P y,const float*K,L N){float k1=K[0],k2=K[1],k3=K[2],k4=K[3];
#pragma omp parallel for schedule(static)
 for(L i=0;i<N;i++)y[i]=q8(k1*a[i]*b[i]+k2*a[i]+k3*b[i]+k4);}
void add_b(const float*P a,const float*P b,const float*P g,float*P ga,float*P gb,const float*K,float*gK,L N){float k1=K[0],k2=K[1],k3=K[2],k4=K[3];double S[4]={0};L T=4096;
#pragma omp parallel for schedule(static) reduction(+:S[:4])
 for(L j=0;j<N;j+=T){L e=j+T<N?j+T:N;float s0=0,s1=0,s2=0,s3=0;
  for(L i=j;i<e;i++){float t=k1*a[i]*b[i]+k2*a[i]+k3*b[i]+k4,q=g[i]*((t>=0&&t<=1)?1.f:LEAK);ga[i]=q*(k1*b[i]+k2);gb[i]=q*(k1*a[i]+k3);s0+=q*a[i]*b[i];s1+=q*a[i];s2+=q*b[i];s3+=q;}
  S[0]+=s0;S[1]+=s1;S[2]+=s2;S[3]+=s3;}
 for(int i=0;i<4;i++)gK[i]=S[i];}
// max over a (2r+1) square by doubling; ch keeps which side won, one byte per pixel and stage
static int stages(int n,int*t){int w=1,k=0;while(w<n){t[k]=w<n-w?w:n-w;w+=t[k++];}return k;}
L morph_bytes(int r,L N){int t[16];return 2*stages(2*r+1,t)*N;}
void morph_f(const float*P x,float*P y,unsigned char*P ch,int r,int neg,L B,L H,L W){int t[16],ns=stages(2*r+1,t);L n=H*W,N=B*3*n;float s=neg?-1:1;
#pragma omp parallel for schedule(static)
 for(L p=0;p<B*3;p++){float*z=y+p*n;const float*a=x+p*n;for(L i=0;i<n;i++)z[i]=s*a[i];
  // the window starts at i-r: do it causally to the right, shifted at the end by reading from the padded row
  float*row=malloc((W+4*r+64)*4);
  for(L h=0;h<H;h++){float*o=z+h*W;L w=W+2*r;for(L i=0;i<w;i++){L j=i-r;row[i]=o[j<0?0:j>=W?W-1:j];}
   for(int k=0;k<ns;k++){L d=t[k];w-=d;unsigned char*c=ch+k*N+p*n+h*W;for(L i=0;i<w;i++){float u=row[i],v=row[i+d];row[i]=u>v?u:v;}(void)c;}
   memcpy(o,row,W*4);}
  free(row);
  float*buf=malloc((H+2*r)*W*4);for(L h=0;h<H+2*r;h++){L j=h-r;memcpy(buf+h*W,z+(j<0?0:j>=H?H-1:j)*W,W*4);}
  L w=H+2*r;for(int k=0;k<ns;k++){L d=t[k];w-=d;for(L h=0;h<w;h++){float*P u=buf+h*W,*v=buf+(h+d)*W;for(L i=0;i<W;i++)u[i]=u[i]>v[i]?u[i]:v[i];}}
  for(L i=0;i<n;i++)z[i]=s*buf[i];free(buf);}}
// gradient: goes to the pixels in the window that hold the maximum. Redo the forward pass and keep the choices.
void morph_b(const float*P x,const float*P g,float*P gx,int r,int neg,L B,L H,L W){int t[16],ns=stages(2*r+1,t);L n=H*W;float s=neg?-1:1;L HH=H+2*r,WW=W+2*r;
#pragma omp parallel for schedule(static)
 for(L p=0;p<B*3;p++){const float*a=x+p*n;const float*go=g+p*n;float*out=gx+p*n;
  float*z=malloc(n*4),*buf=malloc(HH*W*4),*gb=calloc(HH*W,4),*gz=calloc(n,4);unsigned char*cv=malloc(ns*HH*W+1),*ck=malloc(ns*WW+1);float*row=malloc(WW*4+64),*gr=malloc(WW*4+64);
  for(L i=0;i<n;i++)z[i]=s*a[i];
  float*zx=malloc(n*4);
  for(L h=0;h<H;h++){float*o=z+h*W;L w=WW;for(L i=0;i<w;i++){L j=i-r;row[i]=o[j<0?0:j>=W?W-1:j];}for(int k=0;k<ns;k++){L d=t[k];w-=d;for(L i=0;i<w;i++){float u=row[i],v=row[i+d];row[i]=u>v?u:v;}}memcpy(zx+h*W,row,W*4);}
  for(L h=0;h<HH;h++){L j=h-r;memcpy(buf+h*W,zx+(j<0?0:j>=H?H-1:j)*W,W*4);}
  L w=HH;for(int k=0;k<ns;k++){L d=t[k];w-=d;for(L h=0;h<w;h++){float*P u=buf+h*W,*v=buf+(h+d)*W;unsigned char*P c=cv+(k*HH+h)*W;for(L i=0;i<W;i++){c[i]=v[i]>u[i];u[i]=u[i]>v[i]?u[i]:v[i];}}}
  memcpy(gb,go,n*4);
  for(int k=ns-1;k>=0;k--){L d=t[k];for(L h=w-1;h>=0;h--){float*P u=gb+h*W,*v=gb+(h+d)*W;unsigned char*P c=cv+(k*HH+h)*W;for(L i=0;i<W;i++){float e=u[i];v[i]+=c[i]?e:0;u[i]=c[i]?0:e;}}w+=d;}
  for(L h=0;h<HH;h++){L j=h-r;j=j<0?0:j>=H?H-1:j;float*P u=gz+j*W,*v=gb+h*W;for(L i=0;i<W;i++)u[i]+=v[i];}
  for(L h=0;h<H;h++){float*o=z+h*W;L w=WW;for(L i=0;i<w;i++){L j=i-r;row[i]=o[j<0?0:j>=W?W-1:j];}
   for(int k=0;k<ns;k++){L d=t[k];w-=d;unsigned char*c=ck+k*WW;for(L i=0;i<w;i++){float u=row[i],v=row[i+d];c[i]=v>u;row[i]=u>v?u:v;}}
   memset(gr,0,WW*4);memcpy(gr,gz+h*W,W*4);
   for(int k=ns-1;k>=0;k--){L d=t[k];unsigned char*c=ck+k*WW;static __thread float tmp[8192];for(L i=0;i<w;i++){tmp[i]=c[i]?gr[i]:0;gr[i]=c[i]?0:gr[i];}for(L i=0;i<w;i++)gr[i+d]+=tmp[i];w+=d;}
   float*q=out+h*W;for(L i=0;i<W;i++)q[i]=gr[i+r];for(L i=0;i<r;i++){q[0]+=gr[i];q[W-1]+=gr[W+r+i];}}
  free(z);free(zx);free(buf);free(gb);free(gz);free(cv);free(ck);free(row);free(gr);}}
// blur: average down by f, gauss, bilinear up. T = its transpose.
static int kern(float s,float*k){int r=(int)ceilf(3*s);float S=0;for(int i=-r;i<=r;i++)S+=k[i+r]=expf(-.5f*i*i/(s*s));for(int i=0;i<=2*r;i++)k[i]/=S;return r;}
#define CL(i,n) ((i)<0?0:(i)>=(n)?(n)-1:(i))
void blur_f(const float*P x,float*P y,float s,L B,L H,L W,int quantize){int f=1;while(s/f>5)f*=2;float k[64];int r=kern(s/f,k);L h=(H+f-1)/f,w=(W+f-1)/f,n=H*W;
#pragma omp parallel for schedule(static)
 for(L p=0;p<B*3;p++){const float*a=x+p*n;float*o=y+p*n;float*d=calloc(h*w,4),*e=malloc(h*w*4),*pad=malloc((w+2*r+16)*4);
  if(f==1)memcpy(d,a,n*4);else{float c=1.f/(f*f);for(L i=0;i<h*f;i++){const float*q=a+CL(i,H)*W;float*u=d+i/f*w;L j=0;for(;j<W/f;j++){float t=0;for(int m=0;m<f;m++)t+=q[j*f+m];u[j]+=t*c;}if(j<w){float t=0;for(int m=0;m<f;m++)t+=q[CL(j*f+m,W)];u[j]+=t*c;}}}
  for(L i=0;i<h;i++){float*u=d+i*w;for(L j=0;j<w+2*r;j++)pad[j]=u[CL(j-r,w)];float*P v=e+i*w;memset(v,0,w*4);for(int m=0;m<=2*r;m++){float c=k[m];const float*P q=pad+m;for(L j=0;j<w;j++)v[j]+=c*q[j];}}
  memset(d,0,h*w*4);for(L i=0;i<h;i++){float*P v=d+i*w;for(int m=-r;m<=r;m++){float c=k[m+r];const float*P q=e+CL(i+m,h)*w;for(L j=0;j<w;j++)v[j]+=c*q[j];}}
  if(f==1)memcpy(o,d,n*4);else{float*R=malloc(w*4);for(L i=0;i<H;i++){float t=(i+.5f)/f-.5f;L i0=(L)floorf(t);float c=t-i0;const float*u=d+CL(i0,h)*w,*v=d+CL(i0+1,h)*w;for(L j=0;j<w;j++)R[j]=u[j]*(1-c)+v[j]*c;
    float*z=o+i*W;for(int m=0;m<f;m++){float g=(m+.5f)/f-.5f;int j0=g<0?-1:0;float cc=g-j0;for(L j=m,b=0;j<W;j+=f,b++)z[j]=R[CL(b+j0,w)]*(1-cc)+R[CL(b+j0+1,w)]*cc;}}free(R);}
  if(quantize)for(L i=0;i<n;i++)o[i]=q8(o[i]);
  free(d);free(e);free(pad);}}
void blur_b(const float*P g,float*P gx,float s,L B,L H,L W){int f=1;while(s/f>5)f*=2;float k[64];int r=kern(s/f,k);L h=(H+f-1)/f,w=(W+f-1)/f,n=H*W;
#pragma omp parallel for schedule(static)
 for(L p=0;p<B*3;p++){const float*a=g+p*n;float*o=gx+p*n;float*d=calloc(h*w,4),*e=calloc(h*w,4),*pad=malloc((w+2*r+16)*4);
  if(f==1)memcpy(d,a,n*4);else{float*R=malloc(w*4);for(L i=0;i<H;i++){float t=(i+.5f)/f-.5f;L i0=(L)floorf(t);float c=t-i0;memset(R,0,w*4);const float*z=a+i*W;
    for(int m=0;m<f;m++){float q=(m+.5f)/f-.5f;int j0=q<0?-1:0;float cc=q-j0;for(L j=m,b=0;j<W;j+=f,b++){R[CL(b+j0,w)]+=z[j]*(1-cc);R[CL(b+j0+1,w)]+=z[j]*cc;}}
    float*u=d+CL(i0,h)*w,*v=d+CL(i0+1,h)*w;for(L j=0;j<w;j++)u[j]+=R[j]*(1-c);for(L j=0;j<w;j++)v[j]+=R[j]*c;}free(R);}
  for(L i=0;i<h;i++){const float*P v=d+i*w;for(int m=-r;m<=r;m++){float c=k[m+r];float*P q=e+CL(i+m,h)*w;for(L j=0;j<w;j++)q[j]+=c*v[j];}}
  memset(d,0,h*w*4);for(L i=0;i<h;i++){memset(pad,0,(w+2*r)*4);const float*P v=e+i*w;for(int m=0;m<=2*r;m++){float c=k[m];float*P q=pad+m;for(L j=0;j<w;j++)q[j]+=c*v[j];}float*u=d+i*w;for(L j=0;j<w+2*r;j++)u[CL(j-r,w)]+=pad[j];}
  if(f==1)memcpy(o,d,n*4);else{memset(o,0,n*4);float c=1.f/(f*f);for(L i=0;i<h*f;i++){float*q=o+CL(i,H)*W;const float*u=d+i/f*w;L j=0;for(;j<W/f;j++)for(int m=0;m<f;m++)q[j*f+m]+=u[j]*c;if(j<w)for(int m=0;m<f;m++)q[CL(j*f+m,W)]+=u[j]*c;}}
  free(d);free(e);free(pad);}}
