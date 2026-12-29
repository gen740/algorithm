/* Diagnostic process only. Force solver choices via the same hook as
   tests/hook.c. The ordinary benchmark never installs this hook. */
#define CALLING_FFTW
#include "api/api.h"
#include "dft/dft.h"
#include <stdio.h>
#include <time.h>
#include <string.h>
#include <math.h>
#include <assert.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <errno.h>
#include <dlfcn.h>
#include <stdlib.h>
#include <stdint.h>
/* perf_event_attr ABI v0, self only, exclude kernel and hypervisor. */
struct attr { unsigned type,size; uint64_t config,sample,st,fmt,bits,pad[2]; };
static int n,dir,off,seed,outer,inner,reflect;
static char top[64],mid[64],leaf[64];
static const char *label;
static double ns(void){struct timespec t;assert(!clock_gettime(CLOCK_MONOTONIC_RAW,&t));return t.tv_sec*1e9+t.tv_nsec;}
static int exact(const char*p){
 const char *t=strstr(p,top),*q=t&&inner?strstr(t+strlen(top),mid):t;
 return !strncmp(p,"(dft-ct-dit/",12)&&q&&strstr(q,leaf)&&!strstr(p,"directbuf");
}
static void hook(planner *a,plan *pl,const problem *pb,int best){
 if(best||pb->adt->problem_kind!=PROBLEM_DFT||ESTIMATEP(a))return;
 const problem_dft *d=(const problem_dft*)pb;
 if(d->sz->rnk!=1)return;
 int len=d->sz->dims[0].n;
 if(len!=n&&len!=n/outer&&len!=n/(outer*(inner?inner:1)))return;
 apiplan api={pl,(problem*)pb,1,dir};
 char *p=fftw_sprint_plan(&api);
 if((len==n&&exact(p))||
 (len==n/outer&&inner&&strstr(p,mid)&&strstr(p,leaf)&&!strstr(p,"directbuf")&&!strncmp(p,"(dft-ct-dit/",12))||
 (len==n/(outer*(inner?inner:1))&&!strncmp(p,"(dft-direct-",12)&&strstr(p,leaf)))pl->pcost=1e-8;
 free(p);
}
static _Alignas(4096) double xx[10000],yy[10000],bak[8192],ref[8192];
struct spec{const char*what;int a,b,t,l;} defs[10];
static fftw_plan ps[10];
static int m;
static void add(const char*s,int a,int b,int t,int l){defs[m++]=(struct spec){s,a,b,t,l};}
static int make(int i,double*x,double*y){
 struct spec s=defs[i];outer=s.a;inner=s.b;reflect=s.t;label=s.what;
 int z=n/outer/(inner?inner:1);char c=dir<0?'f':'b';
 snprintf(top,64,"\"t2%cv_%d_neon\"",c,outer);
 snprintf(mid,64,"\"t%d%cv_%d_neon\"",inner==64?1:2,c,inner);
 if(reflect)snprintf(inner?mid:top,64,"\"reflect16_t%c_neon\"",c);
 snprintf(leaf,64,"\"n%d%cv_%d_neon\"",s.l,c,z);
 if(!s.l)snprintf(leaf,64,"\"reflect%d_n%c_neon\"",z,c);
 fftw_forget_wisdom();X(the_planner)()->hook=hook;
 ps[i]=fftw_plan_dft_1d(n,(fftw_complex*)x,(fftw_complex*)y,dir,FFTW_MEASURE|FFTW_PRESERVE_INPUT);
 X(the_planner)()->hook=0;assert(ps[i]);
 char*p=fftw_sprint_plan(ps[i]);for(char*q=p;*q;q++)if(*q=='\n'||*q==',')*q=' ';
 int ok=exact(p);
 fprintf(stderr,"%d,%d,%d,%d,%s,%d,%s\n",seed,n,dir,off,label,ok,p);
 free(p);return ok;
}
#include <pthread.h>
int main(int argc,char**argv){
 assert(argc==7);
 seed=atoi(argv[1]);n=atoi(argv[2]);dir=atoi(argv[3]);off=atoi(argv[4]);int mode=atoi(argv[5]),intel=atoi(argv[6]);
 double*x=xx+48,*y=yy+48+off/8;
 srand(seed);
 assert(pthread_set_qos_class_self_np(QOS_CLASS_USER_INTERACTIVE,0)==0);
 add("S1",16,0,0,1);add("T1",16,0,1,1);
 add("S2",16,0,0,2);add("T2",16,0,1,2);
 if(intel){add("SR",16,0,0,0);add("TR",16,0,1,0);}
 int ok[10];
 for(int j=0;j<m;j++){int i=(j+seed)%m;ok[i]=make(i,x,y);}
 for(int i=0;i<2*n;i++)x[i]=bak[i]=rand()/(double)RAND_MAX-.5;
 fftw_execute(ps[0]);memcpy(ref,y,2*n*sizeof(double));
 int loops=1048576/n;
 for(int j=0;j<m;j++)if(ok[j]){
   for(int k=0;k<2*n;k++)y[k]=NAN;
   fftw_execute(ps[j]);double e=0,w=0;
   for(int k=0;k<2*n;k++){double d=y[k]-ref[k];e+=d*d;w+=ref[k]*ref[k];}
   assert(sqrt(e/w)<1e-12&&!memcmp(bak,x,2*n*sizeof(double)));
 }
 if(!mode)for(int r=0;r<20;r++)for(int j=0;j<m;j++){
  int i=(seed+r/2+(r%2?m-j-1:j))%m;if(!ok[i])continue;
  for(int a=0;a<128;a++)fftw_execute(ps[i]);
  double t=ns();for(int a=0;a<loops;a++)fftw_execute(ps[i]);double elapsed=(ns()-t)/loops;
  assert(!memcmp(bak,x,2*n*sizeof(double)));
  printf("%d,%d,%d,%d,%s,%d,%.6f\n",seed,n,dir,off,defs[i].what,r,elapsed);
 }
 for(int i=0;i<m;i++)fftw_destroy_plan(ps[i]);
}
