// Runs of per-pixel primitives (matrices and arithmetic) done tile by tile, so that everything stays in the cache.
// The backward pass works the forward pass out again instead of keeping it.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define T 2048
#define LEAK .05f
typedef long L;
typedef struct {int op,a,b,p;} Op;   // op 0: matrix (12 numbers at p) of a; op 1: arithmetic (4 numbers at p) of a and b. a,b: >=0 a register, <0 input ~a
static inline float q8(float v){v=v<0?0:v>1?1:v;return floorf(v*255.f+.5f)*(1.f/255.f);}
typedef float R[3][T];
static inline float*src(R*r,float**in,int a,L n,L i,int c){return a>=0?r[a][c]:in[~a]+c*n+i;}
static void fwd(R*r,float**in,L n,L i,int m,const Op*P,int np,const float*q){
 for(int k=0;k<np;k++){const float*w=q+P[k].p;float*restrict y0=r[k][0],*restrict y1=r[k][1],*restrict y2=r[k][2];const float*a0=src(r,in,P[k].a,n,i,0),*a1=src(r,in,P[k].a,n,i,1),*a2=src(r,in,P[k].a,n,i,2);
  if(P[k].op==0){for(int j=0;j<m;j++){float a=a0[j],b=a1[j],c=a2[j];y0[j]=q8(w[0]*a+w[1]*b+w[2]*c+w[9]);y1[j]=q8(w[3]*a+w[4]*b+w[5]*c+w[10]);y2[j]=q8(w[6]*a+w[7]*b+w[8]*c+w[11]);}}
  else for(int c=0;c<3;c++){const float*a=src(r,in,P[k].a,n,i,c),*b=src(r,in,P[k].b,n,i,c);float*restrict y=r[k][c];for(int j=0;j<m;j++)y[j]=q8(w[0]*a[j]*b[j]+w[1]*a[j]+w[2]*b[j]+w[3]);}}}
void seg_f(float**in,const Op*P,int np,const float*q,float*out,L B,L n){
#pragma omp parallel
 {R*r=aligned_alloc(64,sizeof(R)*np);
#pragma omp for collapse(2) schedule(static)
 for(L b=0;b<B;b++)for(L i=0;i<n;i+=T){int m=n-i<T?n-i:T;float*I[16];int ni=0;for(int k=0;k<np;k++){if(P[k].a<0&&~P[k].a>=ni)ni=~P[k].a+1;if(P[k].op&&P[k].b<0&&~P[k].b>=ni)ni=~P[k].b+1;}for(int k=0;k<ni;k++)I[k]=in[k]+b*3*n;
  fwd(r,I,n,i,m,P,np,q);for(int c=0;c<3;c++)memcpy(out+(b*3+c)*n+i,r[np-1][c],m*4);}
 free(r);}}
static inline float ok(float t){return t>=0&&t<=1?1.f:LEAK;}
// gin[k] may be NULL: that input is the page and needs no gradient
static void bwd(R*r,R*g,float**in,float**gin,L n,L i,int m,const Op*P,int np,const float*q,float*gq){
 for(int k=np-1;k>=0;k--){const float*w=q+P[k].p;float*u=gq+P[k].p;int a=P[k].a,b=P[k].b;
  if(P[k].op==0){const float*x0=src(r,in,a,n,i,0),*x1=src(r,in,a,n,i,1),*x2=src(r,in,a,n,i,2);float e[3][T];
   for(int c=0;c<3;c++){const float*restrict s=g[k][c];float*restrict ec=e[c];float w0=w[c*3],w1=w[c*3+1],w2=w[c*3+2],w3=w[9+c],s0=0,s1=0,s2=0,s3=0;for(int j=0;j<m;j++){float v=s[j]*ok(w0*x0[j]+w1*x1[j]+w2*x2[j]+w3);ec[j]=v;s0+=v*x0[j];s1+=v*x1[j];s2+=v*x2[j];s3+=v;}u[c*3]+=s0;u[c*3+1]+=s1;u[c*3+2]+=s2;u[9+c]+=s3;}
   if(a>=0||gin[~a])for(int c=0;c<3;c++){float*restrict o=a>=0?g[a][c]:gin[~a]+c*n+i;for(int j=0;j<m;j++)o[j]=e[0][j]*w[c]+e[1][j]*w[3+c]+e[2][j]*w[6+c];}}
  else for(int c=0;c<3;c++){const float*restrict xa=src(r,in,a,n,i,c),*restrict xb=src(r,in,b,n,i,c);const float*restrict s=g[k][c];float e[T],s0=0,s1=0,s2=0,s3=0,k1=w[0],k2=w[1],k3=w[2],k4=w[3];
   for(int j=0;j<m;j++){float v=s[j]*ok(k1*xa[j]*xb[j]+k2*xa[j]+k3*xb[j]+k4);e[j]=v;s0+=v*xa[j]*xb[j];s1+=v*xa[j];s2+=v*xb[j];s3+=v;}u[0]+=s0;u[1]+=s1;u[2]+=s2;u[3]+=s3;
   if(a>=0||gin[~a]){float*restrict o=a>=0?g[a][c]:gin[~a]+c*n+i;for(int j=0;j<m;j++)o[j]=e[j]*(k1*xb[j]+k2);}
   if(b>=0||gin[~b]){float*restrict o=b>=0?g[b][c]:gin[~b]+c*n+i;for(int j=0;j<m;j++)o[j]=e[j]*(k1*xa[j]+k3);}}}}
void seg_b(float**in,float**gin,int ni,const Op*P,int np,const float*q,float*gq,int nq,const float*gout,L B,L n){double*S=calloc(nq,8);
#pragma omp parallel
 {R*r=aligned_alloc(64,sizeof(R)*np),*g=aligned_alloc(64,sizeof(R)*np);float*G=calloc(nq,4);double*D=calloc(nq,8);
#pragma omp for collapse(2) schedule(static)
 for(L b=0;b<B;b++)for(L i=0;i<n;i+=T){int m=n-i<T?n-i:T;float*I[16],*J[16];for(int k=0;k<ni;k++){I[k]=in[k]+b*3*n;J[k]=gin[k]?gin[k]+b*3*n:0;}
  fwd(r,I,n,i,m,P,np,q);for(int c=0;c<3;c++)memcpy(g[np-1][c],gout+(b*3+c)*n+i,m*4);bwd(r,g,I,J,n,i,m,P,np,q,G);for(int k=0;k<nq;k++){D[k]+=G[k];G[k]=0;}}
#pragma omp critical
 for(int k=0;k<nq;k++)S[k]+=D[k];
 free(r);free(g);free(G);free(D);}
 for(int k=0;k<nq;k++)gq[k]=S[k];free(S);}
// The end of the network: mask = clip(h . c + b), out = page*mask + dark(page)*(1-mask), and the loss against the labels.
// gh gets the gradient for h; gc[4] for c and b. res: sum of colour error, sum of mask error, sum of weights
void end_fb(const float*h,const float*x,const unsigned char*y,const unsigned char*w,const float*c,const float*M,const float*D,float aux,float*gh,float*gc,double*res,L B,L n){double r0=0,r1=0,r2=0,s0=0,s1=0,s2=0,s3=0,W=0;
#pragma omp parallel for reduction(+:W)
 for(L i=0;i<B*n;i++)W+=y[i]!=2?w[i]:0;
 float iw=W>0?1.f/W:0;
#pragma omp parallel for collapse(2) schedule(static) reduction(+:r0,r1,s0,s1,s2,s3)
 for(L b=0;b<B;b++)for(L i0=0;i0<n;i0+=T){L e=i0+T<n?i0+T:n;const float*H0=h+b*3*n,*H1=H0+n,*H2=H1+n,*X0=x+b*3*n,*X1=X0+n,*X2=X1+n;float*G0=gh+b*3*n,*G1=G0+n,*G2=G1+n;const unsigned char*Y=y+b*n,*V=w+b*n;float t0=0,t1=0,u0=0,u1=0,u2=0,u3=0;
  for(L i=i0;i<e;i++){float v=(Y[i]!=2?V[i]:0)*iw,keep=Y[i]==1,t=c[0]*H0[i]+c[1]*H1[i]+c[2]*H2[i]+c[3],m=q8(t),g=0,a0=X0[i],a1=X1[i],a2=X2[i],q=0;
   for(int k=0;k<3;k++){float d=M[k*3]*a0+M[k*3+1]*a1+M[k*3+2]*a2+D[k];d=d<0?0:d>1?1:d;float xx=k==0?a0:k==1?a1:a2,dd=xx-d,er=(m-keep)*dd;q+=fabsf(er);g+=er>0?dd:er<0?-dd:0;}
   t0+=v*q*(1/3.f);t1+=v*(m-keep)*(m-keep);g=v*(g*(1/3.f)+aux*2*(m-keep))*ok(t);G0[i]=g*c[0];G1[i]=g*c[1];G2[i]=g*c[2];u0+=g*H0[i];u1+=g*H1[i];u2+=g*H2[i];u3+=g;}
  r0+=t0;r1+=t1;s0+=u0;s1+=u1;s2+=u2;s3+=u3;}
 res[0]=r0;res[1]=r1;res[2]=W;gc[0]=s0;gc[1]=s1;gc[2]=s2;gc[3]=s3;}
