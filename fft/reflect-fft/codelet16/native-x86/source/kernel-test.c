/* Direct unit tests of both paths, independent of fftw_plan choices. */
#include <math.h>
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "reflect16.c"

#define TAU 6.283185307179586476925286766559005768L
static double worst;
static int tests;
static void verify(int back, int twiddle, int place, int pitch, int off)
{
     _Alignas(64) double in[8192], out[8192], original[8192], W[60*64];
     const int m = 64, count = 4*VL, sign = back ? 1 : -1;
     int is = place && !twiddle ? 2 : pitch;
     int ovs = place && !twiddle ? 32 : 64;
     int ivs = place && !twiddle ? 32 : 2;
     if (twiddle) ivs=ovs=2;
     stride str = X(mkstride)(16,is);
     stride os = X(mkstride)(16,2);
     double *dst = place ? in : out;
     for (int j=0;j<m;j+=VL) for(int k=1;k<=15;k++) for(int l=0;l<VL;l++) {

          long double angle=TAU*k*(j+l)/(16*m);
#if R16_TWVL == VL
          double *w=W+30*j+2*VL*(k-1)+2*l;
          w[0]=cosl(angle); w[1]=sinl(angle);
#else
          double *w=W+60*j+4*VL*(k-1)+2*l;
          w[0]=w[1]=cosl(angle); w[2*VL]=-sinl(angle); w[2*VL+1]=sinl(angle);
#endif
     }
     for (int basis=-1;basis<32;basis++) {
          for (int i=0;i<8192;i++) original[i]=in[i]=out[i]=777.;
          for(int v=0;v<count;v++) for(int j=0;j<32;j++)
              in[ivs*v+is*(j/2)+(j%2)]=basis<0?sin(2.715*j+1.71*v):(j==basis)*(1.+.31*v);
          memcpy(original,in,sizeof(in));
          if (twiddle)
            {
            (back?t_b:t_f)(in+back,in+!back,W,str,off,off+count,2);
#ifdef SELECT
            double other[8192];
            memcpy(other,original,sizeof(original));
            (back?SELECT(b):SELECT(f))(other+back,other+!back,W,str,off,off+count,2);
            for (int k=0;k<8192;k++) assert(fabs(in[k]-other[k])<1e-12);
#endif
          }
          else
            (back?n_b:n_f)(in+back,in+!back,dst+back,dst+!back,str,os,count,ivs,ovs);
          if (!place) assert(!memcmp(original,in,sizeof(in)));
          for(int v=0;v<count;v++) for(int k=0;k<16;k++) {
              long double rr=0,ii=0;
              for(int j=0;j<16;j++){
                  double *z=original+v*ivs+is*j;
                  long double a=sign*TAU*j*(k+(twiddle?(off+v)/(long double)m:0))/16;
                  rr+=z[0]*cosl(a)-z[1]*sinl(a);
                  ii+=z[0]*sinl(a)+z[1]*cosl(a);
              }
              int k0=v*ovs+k*(twiddle?is:2);
              double err=hypot(dst[k0]-rr,dst[k0+1]-ii);
              if(!(err<1e-12)) {
                 fprintf(stderr,"error sign=%d t=%d place=%d is=%d offset=%d basis=%d v=%d k=%d err=%g got=(%g,%g) ref=(%Lg,%Lg)\n",sign,twiddle,place,is,off,basis,v,k,err,dst[k0],dst[k0+1],rr,ii);
                 abort();
              }
              if (err>worst) worst=err;
              tests++;
          }
     }
     X(stride_destroy)(str); X(stride_destroy)(os);
}
int main(void)
{
     for(int sign=0;sign<2;sign++) {
         for(int p=16;p<=128;p*=2) {
             verify(sign,0,0,p,0);
             verify(sign,1,1,p,0);
             verify(sign,1,1,p,3*VL);
         }
         if (VL==1) verify(sign,0,1,2,0);
     }
     printf("VL=%d checked %d complex outputs worst_abs=%.12g\n",VL,tests,worst);
}
