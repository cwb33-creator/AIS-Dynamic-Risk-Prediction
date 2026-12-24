from lock import *
import numpy as np
check()
for d in 'ME':
 a=[x for x in rows(L/'private/候选分析队列.csv') if x['库']==d and x['基础']=='1']
 ids=sorted(set(x['id'] for x in a));ix={i:j for j,i in enumerate(ids)}
 folds={}
 for f in range(1,6):
  for y in [0,1]:
   keep={x['id'] for x in a if x['折']!=str(f) and int(x['单项'])}
   ev={x['id'] for x in a if x['折']!=str(f) and int(x['单项']) and int(x['候选'])}
   for j,i in enumerate(sorted(ev if y else keep-ev,key=lambda i:hashlib.sha256((str(f)+'v01'+i).encode()).digest())):folds[i,f]=j%5+1
 with open(P/(d+'.txt'),'w') as file:
  for x in a:print(ix[x['id']],x['折'] or 0,x['候选'],x['单项'],x['hr'],x['rr'],x['spo'],x['时点'],x['趋势'] or 0,*[folds.get((x['id'],f),0) for f in range(1,6)],file=file)
 print(d,len(a),len(set(x['站点'] for x in a)))
