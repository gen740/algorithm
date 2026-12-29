import csv,statistics as st
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parent
med=st.median
with (root/'summary.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('trial,n,sign,mode,stock_ns,patched_ns,saved_pct,wins,selected,max_relative_l2'.split(','))
 for trial in ['original','heldout']:
  p=root/trial/'auto/regss'
  def key(x):return int(x['n']),int(x['sign']),x['mode'],x['seed']
  with (p/'plans.csv').open() as fp:plans={(key(x),int(x['patched'])):x['plan'] for x in csv.DictReader(fp)}
  assert len(plans)==320
  pairs=defaultdict(list)
  with (p/'rows.csv').open() as fp:
   for x in csv.DictReader(fp):
    k=key(x)
    assert int(x['round'])==len(pairs[k]) and int(x['loops'])*k[0]==2**20
    assert 'reflect16_' not in plans[k,0] and int(x['reflect'])==int('reflect16_' in plans[k,1])
    assert float(x['relative_l2'])<1e-12
    pairs[k].append((float(x['before_ns']),float(x['after_ns']),float(x['relative_l2']),int(x['patched_first'])))
  results=defaultdict(list)
  for k,pr in pairs.items():
   a,b,e,o=zip(*pr)
   assert len(pr)==20 and sum(o)==10
   results[k[:-1]].append((med(a),med(b),med(100*(1-y/x) for x,y in zip(a,b)),int('reflect16_' in plans[k,1]),max(e)))
  assert len(results)==16
  for k,r in sorted(results.items()):
   assert len(r)==10
   a,b,z,u,e=zip(*r)
   w.writerow([trial,*k,round(med(a),3),round(med(b),3),round(med(z),3),sum(x>0 for x in z),sum(u),max(e)])
