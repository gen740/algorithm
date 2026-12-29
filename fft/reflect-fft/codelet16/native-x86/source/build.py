from pathlib import Path
import sys,subprocess as sp,concurrent.futures as futures,os,time,shutil
start=time.monotonic()
def log(*msg):print(round(time.monotonic()-start,2),*msg,flush=True)
root=Path.cwd()
lib=root/'lib'
ldr=[str(lib/'ld-linux-x86-64.so.2'),'--inhibit-cache','--inhibit-rpath','','--library-path',str(lib)]
cc=ldr+[str(root/'clang'),'-nostdinc','-isystem','inc/clang','-isystem','inc/sys','-Ifftw','-Ifftw/api','-O3','-march=native','-ffp-contract=fast','-fPIC','-DPIC','-DHAVE_CONFIG_H']
def run(a):sp.run(a,check=True)
def compile(src,out,flags=[]):
 cpp=src.endswith('.cpp')
 run(cc+(['-std=c++20','-Iinc/cxx'] if cpp else ['-std=gnu23'])+flags+['-c',src,'-o',out])
def link(out,objs,exe=False):
 opts=['-pie','--dynamic-linker','/lib64/ld-linux-x86-64.so.2','lib/Scrt1.o'] if exe else ['-shared','-soname','libfftw3.so.3']
 run(ldr+['./ld','-o',out,*opts,'lib/crti.o','lib/crtbeginS.o',*objs,'-Llib','-rpath-link','lib','--as-needed','-l:libc++.so.1','-l:libc++abi.so.1','-l:libm.so.6','-l:libgcc_s.so.1','-l:libc.so.6','lib/libc_nonshared.a','lib/libgcc.a','lib/crtendS.o','lib/crtn.o'])
log(sp.check_output(cc+['--version'],text=True).splitlines()[0])
desc=sp.run(cc+['-###','-c','fftw/api/execute-dft.c'],capture_output=True,text=True).stderr
Path('results/target.txt').write_text(desc)
if 'smoke' not in sys.argv:
 assert ('"znver5"' if sys.argv[1]=='turin' else '"graniterapids"') in desc,desc[:500]
for name,src in [('paired','bench.cpp'),('revision','paired-revision.cpp')]:
 compile(src,name+'.o')
 link(name,[name+'.o'],True)

log('drivers')
units=Path('list').read_text().splitlines()
def obj(f):return 'obj/'+f.replace('/','_')+'.o'
def unit(f):compile('fftw/'+f,obj(f))
Path('obj').mkdir(exist_ok=True)
codelets=[f for f in units if f.endswith('/reflect16.c')]
lists=[f for f in units if f.startswith('dft/simd/') and f.endswith('/codlist.c')]
assert len(lists)==len(codelets)==4
if 'smoke' in sys.argv:
 for f in codelets+lists+['kernel/alloc.c','api/execute-dft.c','dft/direct.c','rdft/simd/avx2/hc2cfdftv_2.c']:unit(f)
 link('sample.so',[obj(f) for f in codelets])
 log('smoke ok');sys.exit()
cod=Path('fftw/dft/simd/common/codlist.c')
patched=cod.read_bytes()
cod.write_bytes(Path('stock.c').read_bytes())
def batch(files):
 with futures.ThreadPoolExecutor(max_workers=2) as pool:
  for i,_ in enumerate(pool.map(unit,files)):
   if i%200==199:log(i+1,'compiled')
batch([f for f in units if f not in codelets])
link('stock.so',[obj(f) for f in units if f not in codelets])
log('stock linked')
cod.write_bytes(patched)
batch(lists)
for v in ['prev','compact','rot','wide','wr','combo']:
 shutil.copyfile('src/'+v+'/reflect16.c','fftw/dft/simd/common/reflect16.c')
 batch(codelets)
 shutil.copyfile(obj('dft/simd/avx2/reflect16.c'),'results/'+v+'.o')
 link(v+'.so',[obj(f) for f in units])
 Path(v).mkdir(exist_ok=True)
 Path(v+'/libfftw3.so.3').unlink(missing_ok=True)
 Path(v+'/libfftw3.so.3').symlink_to('../'+v+'.so')
 for suffix in ['avx2','avx2-128']:
  compile('kernel-test.c','check.o',['-Isrc/'+v,'-DSIMD_HEADER="simd-support/simd-'+suffix+'.h"'])
  link(v+'/check-'+suffix,['check.o',v+'.so'],True)
  log(v,suffix,sp.check_output(ldr[:-1]+[str(lib)+':'+str(root/v),'./'+v+'/check-'+suffix],text=True).strip())
 log('candidate linked',v)
log('build complete')
