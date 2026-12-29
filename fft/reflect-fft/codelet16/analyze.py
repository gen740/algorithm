from pathlib import Path
import csv,collections,statistics,sys
base=Path(__file__).resolve().parent
med=statistics.median
def rows(file):
 with file.open() as f:yield from csv.DictReader(f)
def out(file,heads,values):
 with (base/file).open('w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(heads.split());w.writerows(values)
def key(x):return (int(x['n']),int(x['sign']),x['plan'])
def trial(x):return int(x['seed']),int(x['off'])
def group():return collections.defaultdict(list)
auto=[];fixed=[];counter=[];effects=[]
for cpu in ('turin','granite','m3max'):
 p=base/cpu
 if not p.exists():continue
 paths=('auto/regss',) if cpu=='m3max' else ('auto/regss','auto/only','direct/only')
 for path in paths:
  d=p/path
  def k(x):return (int(x['n']),int(x['sign']),x['mode'],x['seed'])
  plans={(k(x),int(x['patched'])):x['plan'] for x in rows(d/'plans.csv')}
  assert len(plans)==320
  tt=group()
  for x in rows(d/'rows.csv'):
   a,b=k(x),float(x['relative_l2'])
   assert b<1e-12 and int(x['round'])==len(tt[a])
   assert int(x['reflect'])==int('reflect16_' in plans[a,1])
   if 'only' in path:assert 'reflect16_n' not in plans[a,1]
   if 'auto' in path:assert 'reflect16_' not in plans[a,0]
   tt[a].append((float(x['before_ns']),float(x['after_ns']),b))
  g=group()
  for a,rr in tt.items():
   assert len(rr)==20
   g[a[:-1]].append((med(r[0] for r in rr),med(r[1] for r in rr),med(100*(1-r[1]/r[0]) for r in rr),int('reflect16_' in plans[a,1]),int(plans[a,0]==plans[a,1]),max(r[2] for r in rr)))
  for t,li in sorted(g.items()):
   assert len(li)==10
   b,a,z,r,l,e=zip(*li)
   auto.append((cpu,path,*t,round(med(b),3),round(med(a),3),round(med(z),3),sum(v>0 for v in z),sum(r),sum(l),max(e)))
 if cpu=='m3max':continue
 timing=group()
 verified={}
 for tag in ('time-regss','shuffle-count','pmu-regss','pmu-old'):
  f=p/(tag+'-plans.csv')
  for x in rows(f):
   if not x.get('text'):continue
   if x['ok']=='1':
    idx=key(x)
    assert verified.setdefault(idx,x['text'])==x['text'],idx
   else:print('unmatched',cpu,key(x))
 for x in rows(p/'time-regss.csv'):
  assert key(x) in verified
  timing[key(x),trial(x)].append(float(x['ns']))
 sh={key(x):int(x['shuffles']) for x in rows(p/'shuffle-count.csv')}
 g=group()
 for (a,j),values in timing.items():
  assert len(values)==20
  g[a].append(med(values))
 for a,v in sorted(g.items()):
  fixed.append((cpu,*a,len(v),round(med(v),3),sh.get(a,''),verified[a]))
 for a,v in sorted(g.items()):
  n,s,plan=a
  for b in ({256:['4','8','16','T'],512:['4','8','16'],1024:['4','8','16'],4096:['2x64x32','2x32x64','8x8x64','8x16x32']}[n]):
   if plan not in ['T','TN','8xTx32'] or b==plan:continue
   gains=[]
   for k,j in timing:
    if k!=a or ((n,s,b),j) not in timing:continue
    gains.append(med(100*(1-u/v) for u,v in zip(timing[a,j],timing[(n,s,b),j])))
   if gains:effects.append((cpu,n,s,b,plan,len(gains),sum(x>0 for x in gains),round(med(gains),3)))
 for v in ('old','regss'):
  pm=group();err=collections.Counter()
  for x in rows(p/('pmu-'+v+'.csv')):
   a=(*key(x),x['event'])
   if int(x['error']) or float(x['running'])==0:err[x['event'],x['error']]+=1;continue
   pm[a].append(float(x['count'])/int(x['reps'])*float(x['enabled'])/float(x['running']))
  for a,li in sorted(pm.items()):counter.append((cpu,v,*a,len(li),round(med(li),5)))
  print(cpu,v,'counter groups',len(pm),'errors',err)
out('auto.csv','cpu comparison n sign mode before_ns after_ns saved_pct wins reflect same_plan max_L2',auto)
out('fixed.csv','cpu n sign plan samples ns shuffle_count fftw_plan',fixed)
out('effects.csv','cpu n sign before after samples wins saved_pct',effects)
out('counters.csv','cpu variant n sign plan event samples per_fft',counter)
