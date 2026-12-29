from pathlib import Path
import os,subprocess as sp,sys,csv,time,statistics as st
root=Path.cwd()
out=root/'results'
out.mkdir(exist_ok=True)
os.environ.update(LC_ALL='C',OMP_NUM_THREADS='1')
cpu=sys.argv[1]
info=sp.check_output(['lscpu'],text=True)
(out/'host.txt').write_text(info)
assert ('AMD EPYC 9B45' if cpu=='turin' else '6985P-C') in info and os.sched_getaffinity(0)=={0}
assert all(k in info.split() for k in ['avx2','fma','avx512vl','avx512f'])
variants=['prev','compact','rot','wide','wr','combo']
def cmd(v):
 return ['lib/ld-linux-x86-64.so.2','--inhibit-cache','--inhibit-rpath','', '--library-path',str(root/'lib')+':'+str(root/v)]
def run(group,v,seed,base='stock'):
 d=out/group/v;d.mkdir(parents=True,exist_ok=True)
 with (d/'rows.csv').open('a') as f,(d/'plans.csv').open('a') as g:
  if not f.tell():
   print('seed,n,sign,mode,round,patched_first,loops,reflect,before_ns,after_ns,relative_l2',file=f,flush=True)
   print('seed,n,sign,mode,patched,order,planning_ms,add,mul,fma,plan',file=g,flush=True)
  sp.run(cmd(v)+['./paired' if base=='stock' else './revision','./'+base+'.so','./'+v+'.so',str(seed),'20','2','256','512','1024','4096'],stdout=f,stderr=g,check=True)
 print(time.strftime('%H%M%S'),group,v,seed,flush=True)
def report(group,v):
 with (out/group/v/'rows.csv').open() as f: rr=[x for x in csv.DictReader(f) if x['mode']=='measure' and x['sign']=='-1']
 a=[st.median(st.median(100*(1-float(x['after_ns'])/float(x['before_ns'])) for x in rr if x['n']==n and x['seed']==s) for s in set(x['seed'] for x in rr)) for n in ['256','512','1024','4096']]
 print(group,v,[round(x,2) for x in a],flush=True)
 return sum(a)/len(a)
for i,seed in enumerate([70001,71023,75043,77171]):
 for v in variants[::1-2*(i%2)]:run('pilot',v,seed)
scores={v:report('pilot',v) for v in variants}
best=max(variants[1:6],key=scores.get)
print('selected',best,flush=True)
for i,s in enumerate([134117,133657,147409,104849,181123,139547,109871,120371,153521,179543]):
 for g,b in [('stock','stock'),('direct','prev')][::1-2*(i%2)]:run(g,best,s,b)
for g in ['stock','direct']:report(g,best)
