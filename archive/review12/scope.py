from base import *
for d in 'ME':
 a=[r for r in read(U.parent/'review11/private/标签核对.csv') if r['药待核']=='1' and r['库']==d]
 print(d,len(set(x['id'] for x in a)),Counter(tuple(x[k] for k in ['升压','持续','严升压','弱线索']) for x in a))
for fn,ks in [('Mdetail','k status unit'),('Edetail','k'),('Eord','c route freq prn'),('Memar','v route act cont unit')]:
 if (P/(fn+'.csv')).exists():print(fn,Counter(tuple(x[k] for k in ks.split()) for x in read(P/(fn+'.csv'))).most_common(28))
