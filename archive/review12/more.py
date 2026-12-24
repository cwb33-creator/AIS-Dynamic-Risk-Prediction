from base import *
import ast
for d in 'ME':
 z=[x for x in read(P/'证据.csv') if x['库']==d]
 for c in ('持续未决','无直接正速','时序未决','新启动候选','既往未决'):
  y=[x for x in z if x['分类']==c]
  print(d,c,Counter((x['原'],any(k[2] in ['started','delayed started'] for k in ast.literal_eval(x['给药'])),any(k[2].startswith('stopped') for k in ast.literal_eval(x['给药'])),any(k[-1]>=30 for k in ast.literal_eval(x['链'])),bool(int(x['正速'])>1)) for x in y))
print(Counter((r['k'],float(r['t'])<0) for r in read(P/'Eprev.csv')))
print(Counter(r['k'] for r in read(P/'Edetail.csv') if any(x['id']==r['id'] and x['分类']=='新启动候选' and x['原']=='0' for x in z)))
