import csv,statistics as st
from collections import defaultdict
from pathlib import Path
root=Path(__file__).resolve().parent
med=st.median
with (root/'summary.csv').open('w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('cpu,phase,candidate,n,sign,mode,baseline_ns,candidate_ns,paired_saving_pct,wins,selected,baseline_selected,max_l2'.split(','))
 for cpu in ['turin','granite']:
  for mode in ('pilot','stock','direct'):
   dirs=sorted((root/cpu/'results'/mode).glob('*'))
   assert len(dirs)==(6 if mode=='pilot' else 1)
   for d in dirs:
    def key(x):return int(x['n']),int(x['sign']),x['mode'],x['seed']
    nseed=4 if mode=='pilot' else 10
    with (d/'plans.csv').open() as fp:plans={(key(x),int(x['patched'])):x['plan'] for x in csv.DictReader(fp)}
    assert len(plans)==32*nseed
    pairs=defaultdict(list)
    with (d/'rows.csv').open() as fp:
     for x in csv.DictReader(fp):
      k=key(x)
      assert int(x['round'])==len(pairs[k]) and int(x['loops'])*k[0]==2**20
      assert (mode=='direct' or 'reflect16_' not in plans[k,0]) and int(x['reflect'])==int('reflect16_' in plans[k,1])
      assert float(x['relative_l2'])<1e-12
      pairs[k].append((float(x['before_ns']),float(x['after_ns']),float(x['relative_l2']),int(x['patched_first'])))
    results=defaultdict(list)
    for k,pr in pairs.items():
     a,b,e,o=zip(*pr)
     assert len(pr)==20 and sum(o)==10 and min(a)>0 and min(b)>0
     results[k[:-1]].append((med(a),med(b),med(100*(1-y/x) for x,y in zip(a,b)),int('reflect16_' in plans[k,1]),int('reflect16_' in plans[k,0]),max(e)))
    assert len(results)==16
    for k,r in sorted(results.items()):
     assert len(r)==nseed
     a,b,z,u,t,e=zip(*r)
     w.writerow([cpu,mode,d.name,*k,round(med(a),3),round(med(b),3),round(med(z),3),sum(x>0 for x in z),sum(u),sum(t),max(e)])
